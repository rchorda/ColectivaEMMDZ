"""Vídeo de lectura a dos líneas alternas para partes de un solo pentagrama."""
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


def verano_frames(folder, pdf_pages, svg_pages, layout, rests, bpm):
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
    frames(systems, folder, title='Verano', part='Estudio completo   ·   Violín',
           bpm=[bpm]*(layout[-1][-1]-1), font=font_file, hints=hints)
    return {n: f'c{n}.png' for n in range(layout[-1][-1])}
