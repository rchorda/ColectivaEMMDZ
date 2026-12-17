"""Vídeo de la edición completa. Ejecutar después de ensamblar.py y render_wav.sh."""
from itertools import accumulate, pairwise
from pathlib import Path
import tempfile

from PIL import Image, ImageDraw, ImageOps
from video_conjunto import HERE, PAPER, INK, RED, font
from render_compas_activo import (engraved_barlines, mark_measure, midi_events,
                                  raster_staff_lines, run, seconds_at)

BASE = HERE / "el_poder_del_arte_completo"
AUDIO = HERE / "out" / (BASE.name + ".wav")
OUTPUT = AUDIO.with_suffix(".mp4")
LENGTHS = [2 if bar in (6, 25, 173) else 4 for bar in range(1, 273)]
# Compases por sistema, en el orden de las páginas del PDF reunido.
LAYOUT = [(4, 6, 4), (4, 5, 5), (4, 4, 4, 5), (4, 4, 4),
          *([(4, 4, 4, 4)] * 3), (4, 4, 4), *([(4, 4, 4, 4)] * 8),
          (5, 3), (4, 4), (4, 3, 4)]
SECTIONS = {1: "Introducción", 29: "Primeras estrofas", 46: "Interludio",
            58: "Voz y conjunto", 106: "Guitarra y respuesta", 114: "Voz y conjunto",
            132: "Instrumental", 150: "Voz y conjunto", 174: "Más libre",
            194: "A tempo", 208: "Guitarra y conjunto", 222: "Voz y conjunto",
            246: "Guitarra y violín", 258: "Final"}


def timing():
    events, tempos = midi_events(BASE.with_suffix(".midi"))
    beats = list(accumulate(LENGTHS, initial=0))
    if events[-1][0] != beats[-1] or any(t not in beats for t, _ in tempos):
        raise ValueError("Revisar métrica y cambios de tempo del MIDI")
    bpm = [round(60_000_000 / next(rate for t, rate in reversed(tempos) if t <= q))
           for q in beats[:-1]]
    times = [float(seconds_at(q, tempos)) for q in beats]
    end = float(run("soxi", "-D", AUDIO))
    if not 0 <= end - times[-1] < 5:
        raise ValueError("La duración de la mezcla difiere de la partitura")
    times[-1] = end
    return times, bpm


def systems(gray, counts, page):
    # La segunda línea y la guitarra solista se ocultan durante los silencios.
    rows = raster_staff_lines(gray, 0, 16)
    # El cifrado puede abrir más espacio dentro de un sistema que entre dos.
    # Las barras verticales unen todos los pentagramas del mismo sistema.
    boundaries = [0]
    for j in range(5, len(rows), 5):
        gap = gray.crop((300, round(rows[j-1])+2, gray.width-160, round(rows[j])-2))
        cols = gap.resize((gap.width, 1), Image.Resampling.BOX)
        if cols.getextrema()[0] >= 100:
            boundaries.append(j)
    boundaries.append(len(rows))
    if len(boundaries) != len(counts) + 1:
        raise ValueError(f"Revisar los sistemas de la página {page}: {boundaries}")
    for (i, j), count in zip(pairwise(boundaries), counts, strict=True):
        if j-i not in (15, 20, 25, 30):
            raise ValueError(f"Revisar los pentagramas de la página {page}")
        top, bottom = round(rows[i]), round(rows[j-1])
        cols = gray.crop((0, top, gray.width, bottom)).resize((gray.width, 1), Image.Resampling.BOX)
        edges = engraved_barlines([x for x in range(gray.width) if cols.getpixel((x, 0)) < 100], 24)
        if len(edges) != count + 1:
            raise ValueError(f"Revisar barras de la página {page} en y={top}: {edges}")
        # Conservar claves y armadura fuera del resaltado.
        edges[0] += 154 if not i and page in (1, 3, 5, 9) else 107
        above = min(110, round((top-rows[i-1])*.60)) if i else 110
        below = min(82, round((rows[j]-bottom)*.40)) if j < len(rows) else 82
        crop = gray.crop((122, top-above, 2258, bottom+below))
        if not i:
            # La cabecera del vídeo sustituye a los folios de los cuatro PDF.
            clean = ImageDraw.Draw(crop)
            clean.rectangle((0, 0, 106, 76), fill=255)
            clean.rectangle((crop.width-100, 0, crop.width, 76), fill=255)
            if page in (1, 3, 5, 9):
                clean.rectangle((crop.width-650, 0, crop.width, 65), fill=255)
        score = ImageOps.colorize(crop, "#151c19", PAPER).convert("RGBA")
        for a, b in pairwise(edges):
            yield mark_measure(score, (a-122, above-34, b-122, above+bottom-top+min(55, below-1)), 0, False)


def frames(folder, times, bpm):
    bar = 0
    title, sub = font("Georgia", 53), font("Arial", 31)
    counter, label = font("Arial Bold", 32), font("Arial", 27)
    signature = font("Georgia Italic", 30)
    for page, counts in enumerate(LAYOUT, 1):
        gray = Image.open(folder / f"score-{page:02}.png").convert("L")
        for score in systems(gray, counts, page):
            bar += 1
            section = SECTIONS[max(i for i in SECTIONS if i <= bar)]
            score.thumbnail((1850, 796), Image.Resampling.LANCZOS)
            frame = Image.new("RGB", (1920, 1080), PAPER)
            frame.paste(score, ((1920-score.width)//2, 542-score.height//2))
            draw = ImageDraw.Draw(frame)
            draw.text((74, 67), "El poder del arte", INK, title, anchor="lm")
            draw.text((522, 72), f"Robe   /   {section}", RED, sub, anchor="lm")
            draw.text((1846, 70), f"Compás {bar} de 272", INK, counter, anchor="rm")
            draw.line((74, 123, 1846, 123), "#dedfd3", 2)
            draw.rounded_rectangle((74, 972, 1846, 982), 5, "#e2e4da")
            draw.rounded_rectangle((74, 972, 74+round(1772*times[bar]/times[-1]), 982), 5, RED)
            for start in SECTIONS:
                if start > 1:
                    x = 74+round(1772*times[start-1]/times[-1])
                    draw.line((x, 971, x, 983), PAPER, 4)
            draw.text((74, 1026), "Entre cuerdas", INK, signature, anchor="lm")
            draw.text((960, 1026), f"Página {page} de {len(LAYOUT)}", "#526059", label, anchor="mm")
            draw.text((1846, 1026), f"{LENGTHS[bar-1]}/4     ·     {bpm[bar-1]} bpm", INK, label, anchor="rm")
            frame.save(folder / f"c{bar}.png", compress_level=2)
    if bar != len(LENGTHS):
        raise ValueError("Numeración incompleta")


def encode(folder, times, *, audio=AUDIO, output=OUTPUT, title="El poder del arte · Partitura de ensayo"):
    spec = ["ffconcat version 1.0"]
    for bar, (start, end) in enumerate(pairwise(times), 1):
        spec.extend([f"file 'c{bar}.png'", "option framerate 1000", f"duration {end-start:.6f}"])
    spec.extend([f"file 'c{bar}.png'", "option framerate 1000"])
    playlist = folder / "frames.txt"
    playlist.write_text("\n".join(spec)+"\n")
    chapters = folder / "chapters.txt"
    meta = [";FFMETADATA1", f"title={title}", "composer=Robe"]
    for start, end in pairwise([*SECTIONS, bar+1]):
        meta.extend(["[CHAPTER]", "TIMEBASE=1/1000", f"START={round(times[start-1]*1000)}",
                     f"END={round(times[end-1]*1000)}", f"title={SECTIONS[start]} · c. {start}"])
    chapters.write_text("\n".join(meta)+"\n")
    target = folder / output.name
    run("ffmpeg", "-v", "error", "-f", "concat", "-safe", "0", "-i", playlist,
        "-i", audio, "-i", chapters, "-map", "0:v", "-map", "1:a", "-map_metadata", "2",
        "-map_chapters", "2", "-vf", "fps=24", "-t", str(times[-1]), "-c:v", "libx264",
        "-threads", "5", "-crf", "16", "-preset", "fast", "-tune", "stillimage",
        "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", target)
    target.replace(output)


def main():
    times, bpm = timing()
    with tempfile.TemporaryDirectory(dir=OUTPUT.parent) as tmp:
        folder = Path(tmp)
        run("pdftoppm", "-r", "288", "-gray", "-png", BASE.with_suffix(".pdf"), folder / "score")
        frames(folder, times, bpm)
        encode(folder, times)


if __name__ == "__main__":
    main()
