#!/usr/bin/env python3
r"""Genera dos MP4 por partichela con la misma imagen, tiempos y capítulos.

Uso desde el repositorio: python3 skills/lilypond-partichelas/scripts/renderizar.py
obra/configuracion.json [--parte BASE] [--solo] [--reemplazar]. Requiere Python 3.10+, Pillow 9.1+,
LilyPond 2.24, lilymidi y FFmpeg/ffprobe con libx264 y AAC. Para las fuentes
se usan Georgia y Arial del sistema o el sustituto que encuentre fc-match.

El JSON y las expresiones LilyPond deben ser de confianza. Rutas relativas
a la carpeta del JSON. Campos de la obra:
  titulo, autor, album (opcional), incluir (archivo .ily), original (WAV),
  compases, numerador, denominador, bpm (negras/min), inicio (s, por defecto 0),
  duracion (s, incluida la cola), partes (lista). Sin anacrusa.
  numeradores (opcional, un entero por compás, con denominador común).
  sistemas (opcional, primer compás de cada sistema, desde el 1).
  tiempos (opcional) sustituye a inicio y bpm para la sincronización. Debe
  contener compases + 1 marcas absolutas en segundos, incluido el final musical.
  anclas (opcional) añade puntos [compás, unidad del denominador, segundo]
  dentro de los compases. La primera unidad de cada compás es la 1.
  compases_por_sistema (opcional, máximo deseado, por defecto 4).
  sufijo_original (opcional, predeterminado "_original"). Con --solo se
  conservan la imagen y los capítulos del vídeo que lleva este sufijo.
Cada parte:
  nombre, base (sin extensión), clave, expresion (música escrita exacta,
  con armadura y compás, sin tempo ni saltos), izquierda (opcional, segunda
  expresión de piano en clave de fa), transposicion (semitonos escritos por
  encima del MIDI sonante, por defecto 0). No se transpone la expresión.
  Ejemplo de valor JSON para expresion: "\\transpose do re { \\voz }".
  Se requieren BASE.ly, BASE.midi (una pista por pentagrama y la de tempo)
  y out/BASE.wav. Los dos WAV deben estar sincronizados y medir duracion.
Solo con --reemplazar se sobrescriben out/BASE_estudio.mp4 y out/BASE_original.mp4.
La posición entre columnas impresas se interpola dentro de cada compás.
"""
import argparse
from bisect import bisect_right
from collections import Counter
from fractions import Fraction
from functools import lru_cache
from itertools import pairwise, accumulate
import json
import math
from pathlib import Path
import re
import subprocess as sp
import sys
import tempfile

from PIL import Image, ImageDraw, ImageOps

ROOT = Path(__file__).resolve().parents[3]
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "skills/lilypond-desde-audio/scripts"))
from flujo import eventos
import render_doble_sistema as doble
from render_compas_activo import raster_staff_lines, raster_barline

FPS, DPI, MARGIN = 30, 310, 9
W, H, X = doble.WIDTH, doble.HEIGHT, doble.MARGIN
Y, GAP, HEIGHT = 170, 443, 344
WIDTH = W - 2*X
STEP = DPI * 20 / (4 * 72.27)
BAND, ACCENT, MUTED = "#133c3b", "#087866", "#647974"
PAPER, INK = doble.PAPER, doble.INK


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def boundaries(cfg):
    """Posiciones exactas en redondas de las barras, desde el inicio al final."""
    nums = cfg.get("numeradores", [cfg["numerador"]]*cfg["compases"])
    require(len(nums) == cfg["compases"] and nums[0] == cfg["numerador"] and
            all(type(n) is int and n>0 for n in nums), "Revisar numeradores por compás")
    return [Fraction(k,cfg["denominador"]) for k in accumulate(nums,initial=0)]


def bar_index(points, position):
    """Índice desde cero y fracción transcurrida del compás."""
    require(points[0] <= position <= points[-1], "Posición fuera del mapa musical")
    j = bisect_right(points,position)-1
    return j if j==len(points)-1 else j+(position-points[j])/(points[j+1]-points[j])


def pulsos(cfg, times):
    """Posiciones en redondas y segundos absolutos, incluidas las anclas de rubato."""
    bars = boundaries(cfg)
    points = list(zip(bars, times, strict=True))
    for n, unit, sec in cfg.get("anclas", []):
        require(type(n) is int and 1 <= n < len(bars) and type(unit) is int and unit > 1
                and type(sec) in (float, int) and times[n-1] < sec < times[n],
                f"Ancla fuera de compás: {n}, {unit}, {sec}")
        pos = bars[n-1] + Fraction(unit-1, cfg["denominador"])
        require(pos < bars[n], f"Unidad fuera del compás {n}")
        points.append((pos, sec))
    points.sort()
    require(all(x < y and a < b for (x,a),(y,b) in pairwise(points)),
            "Revisar el orden de las anclas y los tiempos")
    return tuple(zip(*points))


def interpolate(x, keys, values):
    """Interpolar entre dos marcas, limitando el cálculo a los extremos."""
    i = max(0, min(len(keys)-2, bisect_right(keys,x)-1))
    u = min(1, max(0, (x-keys[i])/(keys[i+1]-keys[i])))
    return values[i]+u*(values[i+1]-values[i])


def timing(cfg):
    bars, num, den = (cfg[k] for k in ("compases", "numerador", "denominador"))
    limit = cfg.get("compases_por_sistema", 4)
    require(all(type(x) is int and x > 0 for x in (bars, num, den, limit)),
            "Métrica, compases y tamaño de sistema deben ser enteros positivos")
    duration = cfg["duracion"]
    points = boundaries(cfg)
    if "tiempos" in cfg:
        t = cfg["tiempos"]
    else:
        require(cfg["bpm"] > 0, "Se requieren negras por minuto positivas")
        t = [cfg.get("inicio", 0) + float(point) * 240 / cfg["bpm"] for point in points]
    require(len(t) == bars+1 and all(math.isfinite(x) for x in [*t, duration])
            and 0 <= t[0] and t[-1] <= duration + .001
            and all(b-a >= 1/FPS for a, b in pairwise(t)), "Revisar tiempos y duración")
    if cfg.get("anclas"):
        pulsos(cfg, t)
    # Distribuir los compases para no dejar una última línea muy corta.
    count = min(bars, max(2, math.ceil(bars / limit)))
    starts = [1 + round(j*bars/count) for j in range(count+1)]
    if "sistemas" in cfg:
        starts = cfg["sistemas"]+[bars+1]
        require(starts[0] == 1 and all(type(a) is int and a<b for a,b in pairwise(starts)),
                "Los sistemas deben empezar en el compás 1 y seguir en orden")
    return t, starts


def notation(cfg, part, starts):
    points = boundaries(cfg)
    skips = r" \pageBreak ".join(f"s1*{points[b-1]-points[a-1]}" for a, b in pairwise(starts))
    end = rf'\barNumberCheck #{cfg["compases"]+1} \bar "|."'
    right = rf'\new Staff << {{ \clef "{part["clave"]}" {part["expresion"]} {end} }} {{ {skips} }} >>'
    piano = bool(part.get("izquierda"))
    if piano:
        left = rf'\new Staff {{ \clef "bass" {part["izquierda"]} {end} }}'
        right = rf'\new PianoStaff << {right} {left} >>'
    return rf'''\version "2.24.0"
\language "espanol"
\include "{cfg['incluir']}"
#(set-global-staff-size 20)
\header {{ tagline = ##f }}
\paper {{
  paper-width = {246 if piano else 186}\mm paper-height = 125\mm
  left-margin = {MARGIN}\mm right-margin = {MARGIN}\mm
  top-margin = 10\mm bottom-margin = 10\mm
  indent = 0 short-indent = 0
  ragged-right = ##f ragged-last = ##f
  ragged-bottom = ##t ragged-last-bottom = ##t print-page-number = ##f
}}
#(define (posicion tipo)
  (lambda (grob)
    (let* ((col (ly:item-get-column grob))
           (mom (ly:grob-property col 'when))
           (sys (ly:grob-system grob)))
      (if (ly:moment? mom)
          (ly:message "LECTURA ~a ~a ~a" tipo (ly:moment-main mom)
            (ly:grob-relative-coordinate grob sys X))))))
\score {{
  {right}
  \layout {{
    \context {{ \Score
      \remove "Bar_number_engraver"
      \remove "Metronome_mark_engraver"
      \override PaperColumn.after-line-breaking = #(posicion "T")
    }}
    \context {{ \Staff \override BarLine.after-line-breaking = #(posicion "B") }}
  }}
  \midi {{ }}
}}
'''


def engrave(work, folder, cfg, part, starts):
    (folder/"lectura.ly").write_text(notation(cfg, part, starts), encoding="utf-8")
    process = sp.run(["lilypond", "-I", work, "-fpng", f"-dresolution={DPI}", "lectura.ly"],
                     cwd=folder, text=True, stdout=sp.PIPE, stderr=sp.STDOUT)
    log = process.stdout
    require(not process.returncode and not re.search(r"error:|warning:|advertencia:|aviso:", log, re.I),
            "\n".join(s for s in log.splitlines() if not s.startswith("LECTURA "))[-2200:])
    tracks = 2 if part.get("izquierda") else 1
    delta = part.get("transposicion", 0)
    expected = eventos(work/(part["base"]+".midi"), tracks)
    actual = eventos(folder/"lectura.midi", tracks)
    require(Counter((v,t,h-delta,d) for v,t,h,d in actual) == Counter(expected),
            f'{part["base"]} no coincide con su MIDI sonante. Revisar expresión y transposición')
    print(f'{part["nombre"]} · {len(expected)} ataques y duraciones cotejados', flush=True)
    points = boundaries(cfg)
    bars, events = {}, {}
    for kind, moment, x in re.findall(r"LECTURA ([BT]) ([0-9/]+) ([-.0-9]+)", log):
        u = 1 + bar_index(points,Fraction(moment))
        if kind == "B":
            bars[u] = float(x)
        else:
            events[u] = float(x)
    require(set(bars) == set(range(2, cfg["compases"]+2)),
            "Las barras impresas no coinciden con el compás y la duración configurados")
    require(len(list(folder.glob("lectura*.png"))) == len(starts)-1,
            "No se obtuvo una página por sistema. Reduce compases_por_sistema")
    return bars, events


def systems(folder, starts, tracks, bars, events):
    # La escala es común incluso si alguna línea lleva notas adicionales.
    crops = []
    pad = round(DPI*2/25.4)
    for j in range(1, len(starts)):
        src = folder/("lectura.png" if len(starts) == 2 else f"lectura-page{j}.png")
        with Image.open(src) as source:
            im = source.convert("L")
        l, top, r, bottom = ImageOps.invert(im).getbbox()
        require(min(l, top, im.width-r, im.height-bottom) > pad, f"Sistema {j} recortado")
        rows = raster_staff_lines(im, 5*tracks, STEP)
        require(len(rows) == 5*tracks, f"Pentagrama incompleto en el sistema {j}")
        crops.append((im.crop((pad, top-pad, im.width-pad, bottom+pad)), rows[2]-top+pad))
    scale = min(min(WIDTH/im.width, HEIGHT/im.height) for im,_ in crops)
    require(scale*STEP >= 9, "Pentagramas demasiado pequeños. Revisa la música o la plantilla")
    systems, anchors = [], {}
    for j, (a, b) in enumerate(pairwise(starts)):
        im, center = crops[j]
        size = round(im.width*scale), round(im.height*scale)
        x0, y0 = (WIDTH-size[0])//2, (HEIGHT-size[1])//2

        def raw(x):
            return MARGIN*DPI/25.4 + x*STEP - pad

        def pixel(x):
            return x0 + round(x*scale)

        # Control cruzado de las barras de LilyPond con los píxeles impresos.
        edges = {n: pixel(raster_barline(im, raw(bars[n]), center, STEP, 10))
                 for n in range(a+1, b+1)}
        first = events.get(a)
        edges[a] = pixel(raw(first-1.6 if first is not None else 7))
        boxes = {}
        for n in range(a, b):
            x1, x2 = edges[n], edges[n+1]
            require(x2-x1 > 10, f"Compás {n} sin espacio suficiente")
            boxes[n] = (x1, 0, x2, HEIGHT)
            points = sorted((float(u-n), pixel(raw(x+.56))) for u,x in events.items() if n <= u < n+1)
            if not points or points[0][0] != 0:
                points.insert(0, (0, x1+4))
            points.append((1, x2))
            anchors[n] = points
        line = Image.new("L", (WIDTH, HEIGHT), 255)
        line.paste(im.resize(size, Image.Resampling.LANCZOS), (x0, y0))
        systems.append(doble.System(j+1, a, b, line,
                                    ImageOps.colorize(line, "#889692", PAPER), boxes))
    return systems, anchors


@lru_cache(maxsize=96)
def font(face, size):
    return doble.font_file(face, size)


def text(draw, x, y, label, size, color, width, face="Arial", anchor="lm"):
    while size > 16 and draw.textlength(label, font(face, size)) > width:
        size -= 1
    require(draw.textlength(label, font(face, size)) <= width, f"Rótulo demasiado largo: {label}")
    draw.text((x, y), label, color, font(face, size), anchor=anchor)


def frames(folder, cfg, part, lines):
    template = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(template)
    d.rectangle((0, 0, W, 98), BAND)
    text(d, X, 46, cfg["titulo"], 51, PAPER, 705, "Georgia")
    text(d, 801, 49, cfg["autor"], 31, "#c8e3dc", 522)
    text(d, W-X, 49, part["nombre"], 37, PAPER, 497, "Arial Bold", "rm")
    d.line((X, 540, W-X, 540), doble.RULE, 2)
    d.rectangle((0, 980, W, H), BAND)
    tempo = "Tempo variable" if "tiempos" in cfg else f'Negra = {cfg["bpm"]:g}'
    nums = cfg.get("numeradores",[cfg["numerador"]]*cfg["compases"])
    for j, current in enumerate(lines):
        for n in range(current.start, current.stop):
            frame = template.copy()
            d = ImageDraw.Draw(frame)
            text(d, W-X, 1026, f'{nums[n-1]}/{cfg["denominador"]}    ·    {tempo}',
                 30, PAPER, 470, anchor="rm")
            first = max(0, min(j, len(lines)-2))
            for k in range(first, min(first+2, len(lines))):
                line = lines[k]
                active = k == j
                y = Y + k%2 * GAP
                color = ACCENT if active else MUTED
                label = "AHORA" if active else ("SIGUE" if k > j else "ANTERIOR")
                text(d, X, y-35, label, 23, color, 147, "Arial Bold")
                for bar, (x1, _, x2, _) in line.boxes.items():
                    cx = X + (x1+x2)//2
                    if active and bar == n:
                        d.rounded_rectangle((cx-38, y-56, cx+38, y-14), 20, ACCENT)
                    text(d, cx, y-36, str(bar), 28, PAPER if active and bar == n else MUTED,
                         x2-x1, "Arial Bold" if active else "Arial", "mm")
                if active:
                    # La máscara conserva la tinta de notas, matices y digitaciones.
                    box = line.boxes[n]
                    panel = Image.new("RGB", line.active.size, PAPER)
                    ImageDraw.Draw(panel).rounded_rectangle(box, 14, "#ddf4e9")
                    panel.paste(INK, (0, 0, WIDTH, HEIGHT), ImageOps.invert(line.active))
                else:
                    panel = line.preview
                frame.paste(panel, (X, y))
            text(d, X, 1026, f'Compás {n} de {cfg["compases"]}', 32, PAPER, 470, "Arial Bold")
            text(d, W//2, 1026, cfg.get("album", ""), 30, "#c8e3dc", 760, "Georgia Italic", "mm")
            d.rectangle((0, H-7, round(W*n/cfg["compases"]), H), "#6fdbac")
            frame.save(folder/f"c{n}.png", compress_level=1)


def timeline(folder, cfg, t, starts, anchors):
    # La lista concat fija las transiciones al fotograma más próximo. El
    # fotograma repetido al final permite mantener la cola del último compás.
    count = round(cfg["duracion"]*FPS)
    bounds = [0] + [round(a*FPS) for a in t[1:-1]] + [count]
    sources = ["ffconcat version 1.0"]
    for i, (a, b) in enumerate(pairwise(bounds), 1):
        sources.extend([f"file c{i}.png", f"option framerate {FPS}", f"duration {(b-a)/FPS:.9f}"])
    sources.extend([f"file c{i}.png", f"option framerate {FPS}"])
    (folder/"fotos.txt").write_text("\n".join(sources)+"\n")
    mark = Image.new("RGBA", (20, HEIGHT+20))
    d = ImageDraw.Draw(mark)
    d.polygon([(0, 0), (19, 0), (10, 12)], ACCENT)
    d.rectangle((8, 10, 11, HEIGHT+10), "#0878669c")
    d.ellipse((4, HEIGHT+7, 16, HEIGHT+19), ACCENT)
    mark.save(folder/"cursor.png")
    positions, seconds = pulsos(cfg, t)
    bars = boundaries(cfg)
    commands = []
    for frame in range(count):
        now = (frame+.5)/FPS
        n = bisect_right(bounds, frame)
        y = Y + ((bisect_right(starts, n)-1)%2)*GAP - 10
        x = -50
        if t[0] <= now < t[-1]:
            pos = interpolate(now, seconds, positions)
            ratio = min(1, max(0, (pos-bars[n-1])/(bars[n]-bars[n-1])))
            for (a, x1), (b, x2) in pairwise(anchors[n]):
                if ratio <= b:
                    x = X + round(x1 + (x2-x1)*(ratio-a)/(b-a)) - 10
                    break
        commands.append(f"{max(0, frame-.25)/FPS:.7f} overlay@cur x {x}, overlay@cur y {y};")
    (folder/"cursor.txt").write_text("\n".join(commands)+"\n")
    metadata = [";FFMETADATA1"]
    ms = [0] + [round(t[n-1]*1000) for n in starts[1:-1]] + [round(cfg["duracion"]*1000)]
    titles = []
    for j, (a,b) in enumerate(pairwise(starts)):
        label = f"Compás {a}" if b == a+1 else f"Compases {a}–{b-1}"
        metadata.extend(["[CHAPTER]", "TIMEBASE=1/1000", f"START={ms[j]}",
                         f"END={ms[j+1]}", f"title={label}"])
        titles.append((label, ms[j], ms[j+1]))
    (folder/"capitulos.txt").write_text("\n".join(metadata)+"\n", encoding="utf-8")
    return titles


def probe(path):
    return json.loads(sp.check_output(["ffprobe", "-v", "error", "-show_chapters",
        "-show_entries", "stream=codec_type,duration,start_time:format=duration", "-of", "json", path]))


def chapter_times(data):
    return [(ch.get("tags",{}).get("title",""), round(float(ch["start_time"])*1000),
             round(float(ch["end_time"])*1000)) for ch in data.get("chapters",[])]


def original_suffix(cfg):
    suffix = cfg.get("sufijo_original","_original")
    require(re.fullmatch(r"[a-zA-Z0-9_-]*",suffix) and suffix != "_estudio",
            "El sufijo de la grabación no es válido")
    return suffix


def verify(path, duration, chapters):
    data = probe(path)
    for kind in ("audio", "video"):
        stream, = [s for s in data["streams"] if s["codec_type"] == kind]
        tolerance = .002 if kind == "audio" else .51/FPS
        require(float(stream["start_time"]) == 0 and abs(float(stream["duration"])-duration) <= tolerance,
                f"Inicio o duración incorrecta en {path.name} ({kind})")
    result = chapter_times(data)
    require(result == chapters, f"Revisar capítulos de {path.name}: {result}")
    hashes = sp.check_output(["ffmpeg", "-nostdin", "-v", "error", "-i", path, "-map", "0:v:0",
        "-map", "0:a:0", "-c", "copy", "-f", "streamhash", "-hash", "sha256", "-"], text=True)
    return hashes.splitlines()


def solo(folder, cfg, part, source, wav):
    """Conservar la imagen y los capítulos de una partichela con rótulos neutros."""
    chapters = chapter_times(probe(source))
    before = verify(source,cfg["duracion"],chapters)
    dest = folder/f'{part["base"]}_estudio.mp4'
    sp.run(["ffmpeg","-nostdin","-v","error","-i",source,"-i",wav,
            "-map","0:v:0","-map","1:a:0","-map_metadata:g","-1","-map_chapters","0",
            "-metadata",f'title={cfg["titulo"]} · {part["nombre"]} · Estudio individual',
            "-metadata","composer="+cfg["autor"],"-metadata","album="+cfg.get("album",""),
            "-c:v","copy","-c:a","aac","-b:a","256k","-ar","48000",
            "-movflags","+faststart",dest], check=True)
    after = verify(dest,cfg["duracion"],chapters)
    require(before[0] == after[0] and before[1] != after[1],
            "La imagen debe conservarse y el audio debe cambiar")
    return [dest],chapters


def encode(folder, cfg, part, wavs, chapters):
    count = round(cfg["duracion"]*FPS)
    graph = (f"[1:v]scale=out_color_matrix=bt709,format=yuv420p,fps={FPS},trim=end_frame={count},"
             "sendcmd=f=cursor.txt[bg];[bg][0:v]overlay@cur=x=-50:y=0:repeatlast=1:format=yuv420[v]")
    ffmpeg = ["ffmpeg", "-nostdin", "-v", "error", "-y"]
    keys = ",".join(str(a/1000) for _,a,_ in chapters)
    sp.run([*ffmpeg, "-filter_complex_threads", "1", "-threads", "1", "-i", "cursor.png",
            "-f", "concat", "-safe", "0", "-i", "fotos.txt", "-filter_complex", graph,
            "-map", "[v]", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "veryfast",
            "-crf", "15", "-tune", "stillimage", "-threads", "4", "-g", str(3*FPS),
            "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
            "-force_key_frames", keys, "imagen.mp4"], check=True, cwd=folder)
    results, streams = [], []
    for kind, label in (("estudio", "Estudio individual"), ("original", "Grabación original")):
        suffix = "_estudio" if kind == "estudio" else original_suffix(cfg)
        path = folder / f'{part["base"]}{suffix}.mp4'
        sp.run([*ffmpeg, "-i", "imagen.mp4", "-i", wavs[kind], "-f", "ffmetadata", "-i", "capitulos.txt",
                "-map", "0:v:0", "-map", "1:a:0", "-map_metadata", "2", "-map_chapters", "2",
                "-metadata", f'title={cfg["titulo"]} · {part["nombre"]} · {label}',
                "-metadata", "composer="+cfg["autor"], "-metadata", "album="+cfg.get("album", ""),
                "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-ar", "48000",
                "-movflags", "+faststart", path], cwd=folder, check=True)
        streams.append(verify(path, cfg["duracion"], chapters))
        results.append(path)
    require(streams[0][0] == streams[1][0] and streams[0][1] != streams[1][1],
            "Comprobar el par de vídeos. Deben compartir imagen y tener audios distintos")
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter,
                                     allow_abbrev=False)
    parser.add_argument("configuracion", type=Path)
    parser.add_argument("--parte", action="append", metavar="BASE", help="Procesar solo esta base. Se puede repetir.")
    parser.add_argument("--solo", action="store_true", help="Crear solo el estudio copiando la imagen de un MP4 previo con rótulos neutros.")
    parser.add_argument("--reemplazar", action="store_true", help="Sobrescribir los MP4 de las partes seleccionadas.")
    args = parser.parse_args()
    cfg = json.loads(args.configuracion.read_text(encoding="utf-8"))
    work = args.configuracion.resolve().parent
    t, starts = timing(cfg)
    out = work/"out"
    require(out.is_dir() and not out.is_symlink(), "Se requiere un directorio out local")
    bases = {p["base"] for p in cfg["partes"]}
    require(bases and len(bases) == len(cfg["partes"]) and set(args.parte or []) <= bases,
            "Se requieren bases únicas y partes conocidas")
    require((work/cfg["incluir"]).is_file(), "No se encuentra la inclusión de música")
    selected = [p for p in cfg["partes"] if not args.parte or p["base"] in args.parte]
    suffix = original_suffix(cfg)
    for p in selected:
        base = p["base"]
        require(base and Path(base).name == base and (work/f"{base}.ly").is_file()
                and (work/f"{base}.midi").is_file(), f"Falta la fuente o el MIDI de {base}")
        if args.solo:
            require((out/f"{base}{suffix}.mp4").is_file(), f"Falta el vídeo de referencia de {base}")
        if not args.reemplazar:
            for ending in (["_estudio"] if args.solo else ["_estudio",suffix]):
                dest = out/f"{base}{ending}.mp4"
                if dest.exists() or dest.is_symlink():
                    raise FileExistsError(f"Se conserva {dest}. Usa otra base o --reemplazar tras revisarlo.")
    for p in selected:
        base = p["base"]
        wavs = {"estudio": out/f"{base}.wav"}
        if not args.solo:
            wavs["original"] = work/cfg["original"]
        for wav in wavs.values():
            require(wav.is_file() and wav.suffix.lower() == ".wav" and
                    abs(float(probe(wav)["format"]["duration"])-cfg["duracion"]) <= .001,
                    f"Falta el WAV o su duración no coincide con la configurada: {wav}")
        with tempfile.TemporaryDirectory(dir=out, prefix=".lectura-") as tmp:
            folder = Path(tmp)
            if args.solo:
                results,chapters = solo(folder,cfg,p,out/f"{base}{suffix}.mp4",wavs["estudio"])
            else:
                bars, events = engrave(work, folder, cfg, p, starts)
                lines, anchors = systems(folder, starts, 2 if p.get("izquierda") else 1, bars, events)
                frames(folder, cfg, p, lines)
                chapters = timeline(folder, cfg, t, starts, anchors)
                results = encode(folder, cfg, p, wavs, chapters)
            for path in results:
                path.chmod(0o600)
                if args.reemplazar:
                    path.replace(out/path.name)
                else:
                    # Evita sobrescribir un fichero creado durante el renderizado.
                    (out/path.name).hardlink_to(path)
                count = "1 capítulo" if len(chapters) == 1 else f"{len(chapters)} capítulos"
                print(f"OK {path.name} · {cfg['duracion']:g} s · {count}", flush=True)


if __name__ == "__main__":
    try:
        main()
    except (OSError, KeyError, TypeError, ValueError, sp.CalledProcessError) as error:
        sys.exit(f"Error al renderizar: {error}")
