"""Vídeo de lectura con anticipación para partes de un solo pentagrama."""
from dataclasses import dataclass
from itertools import pairwise

from PIL import Image, ImageChops, ImageDraw, ImageFont, ImageOps

from render_compas_activo import mark_measure, measure_regions, run

PAPER, INK, ACCENT = '#fffefb', '#202b29', '#a0472e'
GRAY, RULE = '#717c79', '#ccd2cc'
WIDTH, HEIGHT = 1920, 1080
MARGIN = 80


@dataclass
class System:
    page: int
    start: int
    stop: int
    active: Image.Image
    preview: Image.Image
    boxes: dict


def read_page(page, svg, png, starts, multirests, *, first_inset, margins, above, below,
              first_above=None, color=False):
    """Recorta el PDF a resolución fija. starts incluye el límite exclusivo de página."""
    source = Image.open(png).convert('RGB' if color else 'L')
    gray = source.convert('L') if color else source
    boxes = {n: rect for n, rect, _ in measure_regions(
        None, svg, gray, starts, multirests=multirests, first_inset=first_inset,
        tolerance=round(gray.width * .025))}
    left, right = margins
    scale = (WIDTH - 2*MARGIN) / (gray.width - left - right)
    height = round((above + below) * scale)
    for start, stop in pairwise(starts):
        _, y1, _, y2 = boxes[start]
        center = round((y1+y2)/2)
        top = center - above
        line = source.crop((left, top, gray.width-right, center+below))
        if start == starts[0] and first_above is not None:
            line.paste('white', (0, 0, line.width, above-first_above))
        line = line.resize((WIDTH-2*MARGIN, height), Image.Resampling.LANCZOS)
        regions = {}
        for n in range(start, stop):
            x1, y1, x2, y2 = boxes[n]
            regions[n] = (round((x1-left)*scale), round((y1-top)*scale),
                          round((x2-left)*scale), round((y2-top)*scale))
        active = (ImageChops.multiply(line, Image.new('RGB', line.size, PAPER))
                  if color else ImageOps.colorize(line, INK, PAPER))
        yield System(page, start, stop, active.convert("RGBA"),
                     ImageOps.colorize(line.convert('L'), GRAY, PAPER), regions)


def frames(systems, folder, *, title, part, bpm, font, hints):
    """La línea anticipada no se mueve al activarse, incluso al cambiar de página."""
    heading, italic = font('Georgia', 53), font('Georgia Italic', 34)
    bold, regular, small = font('Arial Bold', 32), font('Arial', 31), font('Arial', 28)
    total = systems[-1].stop-1
    pages = systems[-1].page
    right = WIDTH - MARGIN
    template = Image.new("RGB", (WIDTH, HEIGHT), PAPER)
    draw = ImageDraw.Draw(template)
    draw.text((MARGIN, 79), title, INK, heading, anchor='lm')
    draw.text((right, 80), part, ACCENT, italic, anchor='rm')
    for y in (142, 546, 950):
        draw.line((MARGIN, y, right, y), RULE, 2)
    for i, current in enumerate(systems):
        for n in range(current.start, current.stop):
            image = template.copy()
            draw = ImageDraw.Draw(image)
            # Al llegar a la última línea, atenuar la anterior sin sustituirla.
            first = min(i, len(systems)-2) if len(systems) > 1 else 0
            for j in range(first, min(first+2, len(systems))):
                line = systems[j]
                active = j == i
                y = 201 + (j%2)*404
                color = ACCENT if active else GRAY
                label = 'AHORA' if active else ('ANTERIOR' if j < i else 'A CONTINUACIÓN')
                draw.text((MARGIN, y), label, color, bold, anchor='lm')
                x = MARGIN + round(draw.textlength(label, bold))
                span = (f'Compás {line.start}' if line.start+1 == line.stop
                        else f'Compases {max(1, line.start)}–{line.stop-1}')
                draw.text((x+30, y), span,
                          INK if active else GRAY, regular, anchor='lm')
                page_text = f'Página {line.page} de {pages}'
                if j > i and line.page != current.page:
                    page_text = 'Cambio de página   ·   ' + page_text
                draw.text((right, y), page_text, color, small, anchor='rm')
                score = mark_measure(line.active, line.boxes[n], n, False) if active else line.preview
                image.paste(score, (MARGIN, y+45))
            count = f'Compás {n} de {total}' if n else 'Entrada'
            draw.text((MARGIN, 1008), count, INK, bold, anchor='lm')
            draw.text((WIDTH//2, 1008), hints.get(n, ''), ACCENT, regular, anchor='mm')
            draw.text((right, 1008), f'{bpm[max(0,n-1)]} bpm', INK, regular, anchor='rm')
            draw.rectangle((0, HEIGHT-9, WIDTH, HEIGHT), RULE)
            draw.rectangle((0, HEIGHT-9, round(WIDTH*n/total), HEIGHT), ACCENT)
            image.save(folder / f'c{n}.png', compress_level=2)


def font_file(face, size):
    try:
        return ImageFont.truetype('/System/Library/Fonts/Supplemental/' + face + '.ttf', size)
    except OSError:
        return ImageFont.truetype(run('fc-match', '-f', '%{file}', face).strip(), size)


def four_lines(systems, folder, bpm, hints):
    """Cuatro posiciones fijas. Sólo se sustituye la línea que acaba de sonar."""
    bold, normal = font_file("Arial Bold", 27), font_file("Arial", 26)
    head, label = font_file("Georgia", 41), font_file("Arial Bold", 31)
    total = systems[-1].stop-1
    template = Image.new("RGB", (WIDTH, HEIGHT), PAPER)
    draw = ImageDraw.Draw(template)
    draw.text((51, 41), 'Verano', INK, head, anchor='lm')
    draw.text((1866, 41), 'Estudio completo   ·   Violín', ACCENT, normal, anchor='rm')
    draw.text((1866, 1036), f'{bpm} bpm', INK, normal, anchor='rm')
    draw.rectangle((0, 1073, WIDTH, HEIGHT), RULE)
    for r in range(5):
        y = 79 + 230*r
        draw.line((42, y, 1878, y), RULE, 2)

    heading_box = (160, 0, 1110, 75)

    def crop_top(line):
        # La primera línea lleva el texto del Presto en la cabecera. Los esquemas
        # de posición bajo los demás pentagramas necesitan más margen inferior.
        return {0: 75, 109: 102, 41: 75, 85: 70, 25: 62, 21: 60}.get(line.start, 52)

    def crop(line, image):
        top = crop_top(line)
        height = 238 if line.start == 0 else 230
        return image.crop((0, top, image.width, top+height)).resize(
            (1660, round(height*1660/image.width)), Image.Resampling.LANCZOS)

    previews = []
    for line in systems:
        top = crop_top(line)
        ink = line.active.convert('L').point(lambda x: 255 if x < 235 else 0)
        if line.start == 0:
            ink.paste(0, heading_box)
        bounds = ink.getbbox()
        if not bounds or bounds[1] < top or bounds[3] > top+(238 if line.start == 0 else 230):
            raise ValueError(f'Revisar encuadre del sistema que comienza en {line.start}: {bounds}')
        previews.append(crop(line, line.preview))

    for i, current in enumerate(systems):
        background = template.copy()
        draw = ImageDraw.Draw(background)
        first = min(i, len(systems)-4)
        for j in range(first, first+4):
            line = systems[j]
            cy = 194 + 230*(j % 4)
            active = i == j
            color = ACCENT if active else GRAY
            if active:
                draw.rectangle((18, cy-101, 25, cy+101), ACCENT)
                position = (217, cy-109)
            else:
                background.paste(previews[j], (217, cy-109))
            status = {0: 'AHORA', 1: 'SIGUE'}.get(j-i, 'DESPUÉS' if j > i else 'ANTERIOR')
            span = str(line.start) if line.stop == line.start+1 else f'{max(1,line.start)}–{line.stop-1}'
            draw.text((52, cy-39), status, color, bold, anchor='lm')
            draw.text((52, cy), span, INK if active else GRAY, label, anchor='lm')
            draw.text((52, cy+41), f'Pág. {line.page}', color, normal, anchor='lm')
        if current.start == 0:
            background.paste(current.active.crop(heading_box), (395, 1))
        for n in range(current.start, current.stop):
            image = background.copy()
            score = mark_measure(current.active, current.boxes[n], n, False)
            image.paste(crop(current, score), position)
            draw = ImageDraw.Draw(image)
            count = f'Compás {n} de {total}' if n else 'Claqueta'
            draw.text((51, 1036), count, INK, label, anchor='lm')
            draw.text((960, 1036), hints.get(n, ''), ACCENT, normal, anchor='mm')
            draw.rectangle((0, 1073, round(WIDTH*n/total), HEIGHT), ACCENT)
            image.save(folder / f'c{n}.png', compress_level=2)


def verano_frames(folder, pdf_pages, svg_pages, layout, rests, bpm, lines=2):
    """Conservar las miniaturas de posición y los colores de la edición a 288 ppp."""
    systems = []
    for page, (png, svg, starts) in enumerate(zip(pdf_pages, svg_pages, layout, strict=True), 1):
        systems.extend(read_page(page, svg, png, starts, rests,
                                 first_inset=lambda n: 11.8 if n == 0 else 6,
                                 margins=(38, 65), above=224, below=208,
                                 first_above=(224, 114, 94, 143, 130, 94)[page-1], color=True))
    hints = {0: 'Claqueta   ·   12 semicorcheas'}
    for start, end in rests:
        for n in range(start, end+1):
            hints[n] = f'Silencio {n-start+1} de {end-start+1}    ·    Entrada en el {end+1}'
    if lines == 4:
        hints[0] = 'Entrada   ·   12 semicorcheas'
        four_lines(systems, folder, bpm, hints)
    else:
        frames(systems, folder, title='Verano', part='Estudio completo   ·   Violín',
               bpm=[bpm]*(layout[-1][-1]-1), font=font_file, hints=hints)
    return {n: f'c{n}.png' for n in range(layout[-1][-1])}
