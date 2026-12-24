#!/usr/bin/env python3
"""Renderiza obras y segmentos de estudio con el compás activo sobre el PDF."""

import argparse
from collections import defaultdict
from fractions import Fraction
from itertools import accumulate, pairwise
from pathlib import Path
from shutil import copy2
import re
from runpy import run_path
import subprocess
from tempfile import TemporaryDirectory
from xml.etree import ElementTree

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
midi_events = run_path(str(ROOT / "celtic_carol/estudio/render_tempos.py"))["midi_events"]
# Comienzo de cada sistema y límite exclusivo de la última línea de cada página.
SYSTEMS = {
    "celtic-carol": (
        (0, 8, 14, 18, 22, 26, 30, 37),
        (37, 42, 46, 51, 57, 62, 65, 68, 71, 74),
        (74, 77, 81, 85, 89, 95, 101, 107, 113),
    ),
    "verano": (
        (0, 3, 6, 10, 12, 16, 20),
        (20, 21, 25, 29, 32, 35, 38, 41),
        (41, 45, 49, 55, 58, 61, 64, 67),
        (67, 70, 74, 85, 89, 93, 97, 101),
        (101, 105, 109, 113, 117, 120),
        (120, 121, 124, 127, 131),
    ),
    "intermezzo": ((-3, 1, 5, 9, 14, 20, 27, 32, 38, 43, 49),),
}
MULTIRESTS = {
    "celtic-carol": ((33, 36),),
    "verano": ((49, 54), (74, 84), (98, 100), (117, 119)),
    "intermezzo": (),
}
TEMPOS = {
    "celtic-carol": (60, 90, 120),
    "verano": (80, 90, 100, 110, 120),
    "intermezzo": (36, 54, 72),
}
FOLDERS = {
    "celtic-carol": ROOT / "celtic_carol/estudio/completa",
    "verano": ROOT / "verano/estudio/completa",
    "intermezzo": ROOT / "intermezzo/estudio/completa",
}
TRANSLATE = re.compile(r"translate\(([-.\d]+),\s*([-.\d]+)\)")


def run(*command):
    result = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    if result.returncode:
        raise RuntimeError(result.stdout)
    return result.stdout


def seconds_at(quarter, tempos):
    bounds = [start for start, _ in tempos[1:]] + [quarter]
    return sum((min(end, quarter) - start) * rate
               for (start, rate), end in zip(tempos, bounds) if start < quarter) / 1_000_000


def start_beat(work, bar):
    if work == "celtic-carol":
        return bar * 6 - max(0, min(8, bar - 52)) * 3
    if work == "intermezzo":
        return (bar + 3) * 3
    return bar * 3


def score_geometry(svg):
    root = ElementTree.parse(svg).getroot()
    _, _, width, height = map(float, root.attrib["viewBox"].split())
    staff_lines = []
    barlines = defaultdict(list)
    for group in root:
        transform = TRANSLATE.fullmatch(group.get("transform", ""))
        if not transform or not len(group):
            continue
        x, y = map(float, transform.groups())
        item = group[0]
        if (item.tag.endswith("}line") and item.get("y1") == item.get("y2") == "0"
                and float(item.get("x2", 0)) - float(item.get("x1", 0)) > width / 2):
            staff_lines.append((y, x))
        # La primera barra de un grupo unido se prolonga bajo la quinta línea.
        if (item.tag.endswith("}rect") and item.get("y") == "-2.0000"
                and item.get("ry") == "0.0000" and 4 <= float(item.get("height")) < 4.07):
            barlines[y].append(x + float(item.get("x", 0)))
    lines = sorted(staff_lines)
    if len(lines) % 5:
        raise ValueError(f"Pentagramas incompletos en {svg.name}")
    return width, height, lines, barlines


def raster_staff_lines(image, expected_count, step):
    """Ubica las líneas del PDF: el backend SVG puede variar el espaciado vertical."""
    px = image.load()
    xs = range(image.width * 55 // 100, image.width * 90 // 100, 4)
    rows = []
    for y in range(image.height):
        if sum(px[x, y] < 205 for x in xs) > len(xs) * .85:
            if rows and y == rows[-1][-1] + 1:
                rows[-1].append(y)
            else:
                rows.append([y])
    centers = [sum(row) / len(row) for row in rows]
    if len(centers) <= expected_count:
        return centers

    # Una regla horizontal de un pie puede parecer una línea aislada.
    # Nos quedamos con grupos de cinco a la distancia del pentagrama del SVG.
    staff = []
    tolerance = max(1.5, 0.15 * step)
    index = 0
    while index + 5 <= len(centers):
        group = centers[index:index + 5]
        if all(abs(right - left - step) <= tolerance for left, right in pairwise(group)):
            staff.extend(group)
            index += 5
        else:
            index += 1
    return staff


def raster_barline(gray, x, center, step, tolerance):
    px = gray.load()
    middle = round(x)
    ys = range(round(center - 1.75 * step), round(center + 1.75 * step))
    candidates = range(middle - 6, middle + 7)
    best = max(candidates, key=lambda col: (sum(255 - px[col, y] for y in ys), -abs(col-middle)))
    if sum(px[best, y] < 215 for y in ys) >= len(ys) * .65:
        return best
    # En el PDF, una etiqueta puede redistribuir el espacio de la entrada.
    for distance in range(7, tolerance + 1):
        for col in (middle + distance, middle - distance):
            if 0 <= col < gray.width and sum(px[col, y] < 215 for y in ys) >= len(ys) * .85:
                return col
    raise ValueError(f"No se localizó la barra del PDF junto a x={middle}, y={center:g}")


def engraved_barlines(columns, join_gap=1):
    edges = []
    for x in sorted(columns):
        if edges and x - edges[-1] < join_gap:
            edges[-1] = x
        else:
            edges.append(x)
    return edges


def measure_regions(work, svg, image, systems, *, segment=False, join_gap=1, staves=1,
                    multirests=None, first_inset=None, tolerance=None):
    width, _, lines, barlines = score_geometry(svg)
    gray = image.convert("L")
    lines_per_system = 5 * staves
    if len(lines) < 5 or len(lines) != lines_per_system * (len(systems) - 1):
        raise ValueError(f"Número de sistemas inesperado en {svg.name}")
    svg_step = (lines[4][0] - lines[0][0]) / 4
    rows = raster_staff_lines(gray, len(lines), svg_step * image.width / width)
    if len(rows) != len(lines):
        raise ValueError(f"No coinciden las líneas de pentagrama del PDF y el SVG en {svg.name}")
    if multirests is None:
        multirests = () if segment else MULTIRESTS[work]
    compressed = {bar: start for start, end in multirests for bar in range(start + 1, end + 1)}
    for index, ((start, end), (y, left)) in enumerate(zip(pairwise(systems), lines[2::lines_per_system])):
        first_row = index * lines_per_system
        center = rows[first_row + 2]
        last_center = rows[first_row + lines_per_system - 3]
        step = (rows[first_row + 4] - rows[first_row]) / 4
        edges = engraved_barlines(barlines[y], join_gap)
        visible_bars = [bar for bar in range(start, end) if bar not in compressed]
        if len(edges) != len(visible_bars):
            raise ValueError(f"{svg.name}, compases {start}–{end-1}: {len(edges)} barras para {len(visible_bars)} compases impresos")
        default_tol = round(image.width * .025) if segment or (work == "verano" and start == 0) else 6
        edges = [raster_barline(gray, x / width * image.width, center, step,
                                tolerance if tolerance is not None else default_tol) for x in edges]
        inset = first_inset(start) if first_inset else (11.8 if work != "intermezzo" and start == 0 else 3.1)
        first = round((left + inset) / width * image.width)
        if first >= edges[0] or edges != sorted(set(edges)):
            raise ValueError(f"Barras desordenadas en {svg.name}, sistema de {start}")
        rects = dict(zip(visible_bars, zip([first, *edges[:-1]], edges)))
        for bar in range(start, end):
            x1, x2 = rects[compressed.get(bar, bar)]
            label = any(low <= bar <= high for low, high in multirests)
            coords = (x1, round(center - 6.3 * step), x2, round(last_center + 6.3 * step))
            yield bar, coords, label


def mark_measure(page, coords, bar, label):
    x1, y1, x2, y2 = coords
    layer = Image.new("RGBA", (x2-x1, y2-y1))
    scale = page.width / 1654
    draw = ImageDraw.Draw(layer)
    draw.rounded_rectangle((0, 0, layer.width-2, layer.height-1),
                           radius=round(9*scale), fill=(255, 205, 43, 46))
    draw.rounded_rectangle((0, 4, round(6*scale), layer.height-5),
                           radius=round(3*scale), fill=(192, 121, 12, 185))
    if label:
        font = ImageFont.load_default(size=round(24*scale))
        draw.text((layer.width//2, layer.height-10), f"Compás {bar}",
                  font=font, anchor="mb", fill=(95, 60, 6, 255))
    frame = page.copy()
    frame.alpha_composite(layer, (x1, y1))
    return frame.convert("RGB")


def engraved_layout(svg_pages, first, end, join_gap=1, *, staves=1):
    current = first
    pages = []
    for svg in svg_pages:
        _, _, lines, barlines = score_geometry(svg)
        sizes = [len(engraved_barlines(barlines[y], join_gap)) for y, _ in lines[2::5 * staves]]
        if not sizes or not all(sizes):
            raise ValueError(f"Hay sistemas sin barras de compás en {svg.name}")
        boundaries = tuple(accumulate(sizes, initial=current))
        pages.append(boundaries)
        current = boundaries[-1]
    if current != end:
        raise ValueError(f"El último límite grabado es {current}; se esperaba {end}")
    return pages


def segment_layout(source, svg_pages):
    match = re.fullmatch(r"c(\d+)-c(\d+)(?:_t\d+)?", source.stem)
    meters = set(re.findall(r"\\time\s+(\d+)/(\d+)", source.read_text()))
    if not match or len(meters) != 1:
        raise ValueError(f"No se pudo identificar el intervalo y la métrica de {source.name}")
    first, last = map(int, match.groups())
    numerator, denominator = map(int, meters.pop())
    quarter_beats = Fraction(4 * numerator, denominator)
    # La entrada ocupa un compás completo, incluso cuando contiene anacrusa.
    return engraved_layout(svg_pages, first - 1, last + 1), lambda bar: (bar - first + 1) * quarter_beats


def render_video(work, source, pdf, midi, audio, output, *, segment=False, playback=None,
                 book=None, staves=1, include_dir=None, lines=2, intermezzo_part=None):
    """Graba los resaltados en orden musical. playback termina en (None, negra_final)."""
    import render_doble_sistema as doble
    from render_lectura import encode, page_order, systems_from_page
    events, tempos = midi_events(midi)
    if not tempos or tempos[0][0] != 0:
        raise ValueError(f"Falta el tempo inicial de {midi.name}")
    duration = float(run("ffprobe", "-v", "error", "-select_streams", "a:0", "-show_entries", "stream=duration",
                         "-of", "csv=p=0", audio))
    explicit_playback = playback is not None
    output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix=".compas-", dir=output.parent) as temp:
        folder = Path(temp)
        includes = ["-I", source.parent]
        if include_dir:
            includes.extend(["-I", include_dir])
        reading_source = source
        if segment:
            # Una copia temporal con la misma música y anchura deja aire alrededor
            # de las miniaturas que se solapan verticalmente en la hoja impresa.
            text = source.read_text()
            if r"\score" in text:
                paper = r"""
\paper {
  paper-height = 360\mm
  bookTitleMarkup = ##f
  scoreTitleMarkup = ##f
  print-page-number = ##f
  system-system-spacing.minimum-distance = #30
  score-markup-spacing.padding = #12
  score-markup-spacing.minimum-distance = #27
  markup-system-spacing.minimum-distance = #27
}
"""
                reading_source = folder / "lectura.ly"
                reading_source.write_text(text.replace(r"\score",paper+r"\score",1))
                run("lilypond", *includes, "-dno-point-and-click", "-o", folder/"lectura", reading_source)
                if midi_events(folder / "lectura.midi")[0] != events:
                    raise ValueError(f"La copia de lectura de {source.name} ha cambiado el contenido musical")
                pdf = folder/"lectura.pdf"
        run("lilypond", *includes, "-dbackend=svg", "-dno-point-and-click", "-o", folder/"mapa", reading_source)
        alternating = (work == "verano" or intermezzo_part) and not segment and not explicit_playback and staves == 1
        dpi = "288" if alternating else "200"
        run("pdftoppm", "-r", dpi, "-png", pdf, folder / "pagina")
        pdf_pages = sorted(folder.glob("pagina-*.png"))
        svg_pages = sorted(folder.glob("mapa*.svg"), key=page_order)
        if book:
            prefix = f"mapa-{re.escape(book)}"
            svg_pages = [path for path in svg_pages if re.fullmatch(prefix + r"(?:-\d+)?", path.stem)]
        join_gap = 1
        if playback is not None:
            bars = {bar for bar, _ in playback[:-1]}
            if bars != set(range(len(bars))) or playback[-1][0] is not None:
                raise ValueError("La secuencia debe cubrir los compases grabados y declarar su límite")
            # La barra de repetición tiene un trazo doble más separado que las demás.
            join_gap = 1.15
            layout = engraved_layout(svg_pages, 0, len(bars), join_gap, staves=staves)
        elif segment:
            layout, beat = segment_layout(source, svg_pages)
        else:
            layout = SYSTEMS[work]
            def beat(bar):
                return start_beat(work, bar)
        if len(pdf_pages) != len(svg_pages) or len(svg_pages) != len(layout):
            raise ValueError(f"Número de páginas inesperado en {source.name}")
        last_bar = layout[-1][-1]
        if playback is None:
            playback = [(bar, beat(bar)) for bar in range(layout[0][0], last_bar)]
            playback.append((None, beat(last_bar)))
        if playback[0][1] != 0 or any(left[1] >= right[1] for left, right in pairwise(playback)):
            raise ValueError("La secuencia de compases debe avanzar desde la entrada")
        score_end = seconds_at(playback[-1][1], tempos)
        last_event = seconds_at(events[-1][0], tempos)
        if not 0 <= score_end - last_event < 6 or not 0 < duration - score_end < 8:
            raise ValueError(f"El audio y el mapa de compases no coinciden para {source.name}")

        order = [n for n, _ in playback[:-1]]
        times = [float(seconds_at(t, tempos)) for _, t in playback[:-1]]
        entry = segment or order[0] == 0
        first = order[int(entry)]
        labels = None
        if work == "intermezzo" and not segment:
            first = 1
            labels = [f"Introducción {n+4} de 4" if n <= 0 else f"Compás {n} de 48" for n in order]
        elif work == "traumerei" and not segment:
            labels = (["Anacrusa"] + [f"Compás {n} · {k}.ª vuelta" for k in (1, 2) for n in range(1,9)]
                      + [f"Compás {n} de 24" for n in range(9,25)])
        elif len(set(order)) != len(order):
            labels = [f"Compás {n} · pasada {i+1}" for i,n in enumerate(order[int(entry):])]
        if labels and len(labels) != len(order)-int(entry):
            raise ValueError("Revisa las etiquetas musicales del recorrido")
        if intermezzo_part:
            frame_files = doble.intermezzo_frames(folder, pdf_pages[0], svg_pages[0], layout[0],
                                                    round(60_000_000 / tempos[0][1]), lines,
                                                    intermezzo_part == 'general')
            files = [frame_files[n] for n in order]
        elif alternating:
            bpm = round(60_000_000 / tempos[0][1])
            frame_files = doble.verano_frames(folder, pdf_pages, svg_pages, layout, MULTIRESTS[work], bpm, lines)
            files = [frame_files[n] for n in order]
        else:
            systems = []
            extras = [] if segment and "esquemaDigitacion" in source.read_text() else None
            rests = () if segment or explicit_playback else MULTIRESTS[work]
            for i, (png,svg,starts) in enumerate(zip(pdf_pages,svg_pages,layout,strict=True),1):
                systems.extend(systems_from_page(i,png,svg,starts,staves=staves,rests=rests,gap=join_gap,
                                                 headless=segment and reading_source != source,
                                                 extras=extras if i == len(pdf_pages) else None))
            text = source.read_text()
            def header(field, default):
                match = re.search(r'\b' + field + r'\s*=\s*"([^"]+)"', text)
                return match[1].strip() if match else default
            part = header("instrument",header("subtitle","Estudio").split("·")[0].strip())
            if book:
                part = {"violin-i":"Violín I", "violin-ii":"Violín II", "cuarteto":"Partitura general"}.get(book,book)
            captions = (["Entrada"] if entry else []) + (labels or [f"Compás {n}" for n in order[int(entry):]])
            timings = []
            for _, beat_at in playback[:-1]:
                rate = next(rate for tick,rate in reversed(tempos) if tick <= beat_at)
                dotted = work == "celtic-carol" or bool(re.search(r'\\tempo\s+(?:"[^"]*"\s+)?4\.\s*=', text))
                unit = "Negra con puntillo" if dotted else "Negra"
                bpm = (40_000_000 if dotted else 60_000_000) / rate
                timings.append(f"{unit} = {round(bpm,1):g}")
            hints = ["Estudio"] * len(order)
            if entry:
                hints[0] = "Preparación"
            for j,bar in enumerate(order):
                for start,end in rests:
                    if start <= bar <= end:
                        hints[j] = f"Silencio {bar-start+1} de {end-start+1}"
            files = doble.reading_frames(systems, folder, order, title=header("title",work),
                                          composer=header("composer",""), part=part, labels=captions,
                                          tempos=timings, hints=hints, lines=lines, extra=extras[0] if extras else None)
        print(f"Codificando {output.name} · {len(pdf_pages)} páginas · {duration:.2f} s", flush=True)
        encode(folder, files, times, duration, audio, output, entry=entry, first=first,
               labels=labels, replace=True)
    print(f"Verificado {output.name} · {output.stat().st_size / 1_000_000:.2f} MB", flush=True)


def render_edition(work, bpm, lines=2):
    base = FOLDERS[work] / f"{work}-estudio-{bpm}"
    output = base.with_name(base.name + ("-4-lineas" if lines == 4 else "") + ".mp4")
    if work != "intermezzo":
        render_video(work, base.with_suffix(".ly"), base.with_suffix(".pdf"),
                     base.with_suffix(".midi"), base.with_suffix(".wav"), output, lines=lines)
        return

    reference = ROOT / "intermezzo/intermezzo"
    study = base.parent / f"{work}-estudio-72.ly"
    score, count = re.subn(r'(\\tempo "Andante sostenuto" 4 = )72\b',
                           lambda match: match[1] + str(bpm), study.read_text())
    if count != 1:
        raise ValueError("No se encontró el tempo de Intermezzo")
    with TemporaryDirectory(prefix="intermezzo-compas-") as temp:
        edition = Path(temp) / base.name
        source = edition.with_suffix(".ly")
        source.write_text(score)
        run("lilypond", "-I", base.parent, "-o", edition, source)
        midi = edition.with_suffix(".midi")
        events, tempos = midi_events(midi)
        if events != midi_events(reference.with_suffix(".midi"))[0] or tempos[0] != (0, int(Fraction(60_000_000, bpm))):
            raise ValueError(f"Eventos o tempo inesperados en {source.name}")
        run("bash", ROOT / "render_wav.sh", midi, edition.parent)
        pdf = edition.with_suffix(".pdf")
        render_video(work, source, pdf, midi, edition.with_suffix(".wav"), output,
                     include_dir=base.parent)
        copy2(pdf, base.with_suffix(".pdf"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("obra", help="Identificador de la obra o del segmento")
    parser.add_argument("bpm", nargs="*", type=int)
    parser.add_argument("--lineas", type=int, choices=(2, 4), help="Líneas simultáneas de Verano completo")
    parser.add_argument("--segmento", nargs=5, type=lambda value: Path(value).resolve(),
                        metavar=("LY", "PDF", "MIDI", "WAV", "MP4"))
    parser.add_argument("--include-dir", type=lambda value: Path(value).resolve(),
                        help="carpeta de inclusiones del segmento cuando el LY es temporal")
    args = parser.parse_args()
    if args.lineas and (args.obra != "verano" or args.segmento):
        parser.error("--lineas se aplica a Verano completo")
    if args.segmento:
        if args.bpm:
            parser.error("El tempo del segmento se toma de su MIDI")
        render_video(args.obra, *args.segmento, segment=True, include_dir=args.include_dir)
        return
    if args.obra not in TEMPOS:
        parser.error("Para otra obra usa --segmento o render_lectura.py con sus tiempos")
    if set(args.bpm) - set(TEMPOS[args.obra]):
        parser.error(f"Tempos disponibles para {args.obra}: {TEMPOS[args.obra]}")
    for bpm in dict.fromkeys(args.bpm or TEMPOS[args.obra]):
        render_edition(args.obra, bpm, args.lineas or 2)


if __name__ == "__main__":
    main()
