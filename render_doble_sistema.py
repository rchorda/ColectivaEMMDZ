"""Plantilla de Entre cuerdas para partituras y partes con anticipo fijo."""
from dataclasses import dataclass
from functools import lru_cache
from itertools import groupby, pairwise
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

from PIL import Image, ImageChops, ImageDraw, ImageFont, ImageOps

PAPER, INK, ACCENT = '#fffefb', '#202b29', '#09695e'
GRAY, RULE = '#879692', '#ccd9d5'
MINT, MUTED = '#d6efe5', '#657b74'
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
    from render_compas_activo import measure_regions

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


@lru_cache(maxsize=120)
def font_file(face, size):
    try:
        return ImageFont.truetype('/System/Library/Fonts/Supplemental/' + face + '.ttf', size)
    except OSError:
        path = subprocess.check_output(['fc-match', '-f', '%{file}', face], text=True)
        return ImageFont.truetype(path.strip(), size)


def _text(draw, x, y, value, size, face, width, anchor, color):
    while size > 14 and draw.textlength(value, font=font_file(face, size)) > width:
        size -= 1
    if draw.textlength(value, font=font_file(face, size)) > width:
        raise ValueError(f'Abreviar rótulo de lectura: {value}')
    draw.text((round(x), round(y)), value, font=font_file(face, size), anchor=anchor, fill=color)


def bands(width, top, bot, title, composer, part, left, middle, right, progress):
    """Cabecera y pie juntos, listos para separar a la altura de top."""
    strip = Image.new('RGB', (width, top+bot), '#133c3b')
    draw = ImageDraw.Draw(strip)
    scale = width/1920

    def line(x, y, value, size, face, limit, anchor, color=PAPER):
        _text(draw, x*scale, y, value, round(size*scale), face, limit*scale, anchor, color)

    line(39, top*.47, title, 44, 'Georgia', 715, 'lm')
    line(960, top*.49, composer, 29, 'Arial', 435, 'mm', '#d5eee6')
    line(1881, top*.49, part, 33, 'Arial Bold', 660, 'rm')
    y = top + bot*.46
    line(39, y, left, 29, 'Arial Bold', 460, 'lm')
    line(960, y, middle, 27, 'Georgia Italic', 900, 'mm', '#d5eee6')
    line(1881, y, right, 26, 'Arial', 450, 'rm')
    if round(width*progress) > 0:
        draw.rectangle((0, top+bot-round(scale*6), round(width*progress)-1, top+bot-1), '#6fdbac')
    return strip


def _span(labels, compact):
    """El índice de la caja impresa puede diferir del compás musical."""
    prefix = []
    while labels and labels[0] in ('Entrada', 'Anacrusa'):
        prefix.append(labels[0])
        labels = labels[1:]
    if not labels:
        return ' · '.join(prefix)
    if len(labels) == 1 and not compact:
        return ' · '.join([*prefix, labels[0]])
    numbers = [re.fullmatch(r'(?:(Compás|Introducción) )?(\d+)(?: de \d+)?(?: · (.+))?', label)
               for label in labels]
    if not all(numbers):
        # Los nombres libres del pie describen el instante, no toda la línea.
        return ''
    start, stop = numbers[0][2], numbers[-1][2]
    span = start if start == stop else f'{start}–{stop}'
    if compact:
        return span
    title = 'Compás' if start == stop else 'Compases'
    if all(n[1] == 'Introducción' for n in numbers):
        title = 'Introducción'
    suffixes = {n[3] for n in numbers}
    suffix = [numbers[0][3]] if len(suffixes) == 1 and numbers[0][3] else []
    return ' · '.join([*prefix, f'{title} {span}', *suffix])


def _mark(line, bar):
    """Aplica color solo en el papel, respetando digitaciones y señales en color."""
    ink = line.active.convert('RGB')
    x1, y1, x2, y2 = line.boxes[bar]
    box = max(0, x1), max(0, y1), min(ink.width, x2), min(ink.height, y2)
    if box[2]-box[0] < 2 or box[3]-box[1] < 2:
        raise ValueError(f'Revisar encuadre del compás {bar}')
    r, g, b = ink.split()
    paper = ImageChops.darker(ImageChops.darker(r, g), b)
    mask = paper.point(lambda p: max(0, min(255, round((p-210)*255/41))))
    shade = Image.new('RGB', ink.size, PAPER)
    draw = ImageDraw.Draw(shade)
    left, top, right, bottom = box
    draw.rounded_rectangle((left, top, right-1, bottom-1), 10, MINT)
    draw.rounded_rectangle((left, top, min(right-1, left+5), bottom-1), 3, ACCENT)
    return Image.composite(shade, ink, mask)


def reading_frames(systems, folder, order, *, title, composer, part, labels, tempos, hints, lines=2, extra=None):
    """Genera c0.png, c1.png… en orden de escucha, incluso en saltos y repeticiones.

    Cada identificador impreso pertenece a un solo System.boxes. El orden, los
    rótulos, los tempos y las ayudas contienen un valor por ocurrencia.
    """
    if lines not in (2, 4) or not order or not len(order) == len(labels) == len(tempos) == len(hints):
        raise ValueError('Revisar el número de líneas, compases y rótulos de lectura')
    lookup = {}
    for i, line in enumerate(systems):
        for bar in line.boxes:
            if bar in lookup:
                raise ValueError(f'El compás impreso {bar} pertenece a dos sistemas')
            lookup[bar] = i
    missing = set(order).difference(lookup)
    if missing:
        raise ValueError(f'Faltan cajas de lectura para {sorted(missing)}')

    # Se asigna una posición a cada visita, no a cada línea del PDF. Así la
    # anticipación sigue realmente la segunda vuelta, las casillas y los saltos.
    visits = [(i, list(positions)) for i, positions in groupby(
        range(len(order)), key=lambda pos: lookup[order[pos]])]
    count = min(lines, len(visits))
    used = {i for i, _ in visits}
    pages = max(systems[i].page for i in used)
    width = max(systems[i].active.width for i in used)
    height = max(systems[i].active.height for i in used)
    band = 80
    body = HEIGHT - 2*band
    if extra is not None:
        extra = extra.copy()
        extra.thumbnail((1560, 360 if count == 1 else 260), Image.Resampling.LANCZOS)
        body -= extra.height + 28
    compact = lines == 4 and count > 1
    columns = lines == count == 2 and width/height < 2.45
    cols, rows = (2, 1) if columns else (1, count)
    w, h = WIDTH//cols, body//rows
    inset = 227 if compact else (40 if columns else MARGIN)
    heading = 0 if compact else (66 if extra is not None else 94)
    available = 1660 if compact else w-2*inset
    scale = min(available/width, (h-heading-4)/height)
    template = Image.new('RGB', (WIDTH, HEIGHT), PAPER)
    draw = ImageDraw.Draw(template)
    if extra is not None:
        draw.line((32,band+body,WIDTH-32,band+body), RULE, 2)
        template.paste(extra, ((WIDTH-extra.width)//2, band+body+14))
    if columns:
        draw.line((w, band+25, w, band+body-25), RULE, 2)
    for k in range(1, rows):
        draw.line((32, band+k*h, WIDTH-32, band+k*h), RULE, 2)

    def paste(image, j, current, bar):
        index, positions = visits[j]
        line = systems[index]
        here = j == current
        x, y = (j % cols)*w, band + ((j % count)//cols)*h
        status = ('AHORA' if here else 'ANTERIOR' if j < current else
                  'SIGUE' if j == current+1 else 'DESPUÉS')
        span = _span([labels[p] for p in positions], compact)
        source = line.page if pages > 1 else index+1
        total = pages if pages > 1 else len(systems)
        label = ('Pág.' if compact else 'Página') if pages > 1 else 'Línea'
        canvas = ImageDraw.Draw(image)
        tone = ACCENT if here else MUTED
        if compact:
            cy = y+h//2
            if here:
                canvas.rounded_rectangle((18, cy-99, 25, cy+99), 4, ACCENT)
            _text(canvas, 43, cy-37, status, 26, 'Arial Bold', 174, 'lm', tone)
            _text(canvas, 43, cy, span, 32, 'Arial Bold', 174, 'lm', INK if here else MUTED)
            _text(canvas, 43, cy+38, f'{label} {source}', 24, 'Arial', 174, 'lm', MUTED)
        else:
            cy = y+(34 if extra is not None else 57)
            if here:
                canvas.rounded_rectangle((x+inset-27, cy-19, x+inset-20, cy+19), 4, ACCENT)
            _text(canvas, x+inset, cy, status, 32, 'Arial Bold', 189, 'lm', tone)
            _text(canvas, x+inset+221, cy, span, 30, 'Arial', available-474, 'lm',
                  INK if here else MUTED)
            if total > 1:
                _text(canvas, x+w-inset, cy, f'{label} {source} de {total}',
                      27, 'Arial', 227, 'rm', MUTED)
        score = _mark(line, bar) if here else line.preview
        size = round(line.active.width*scale), round(line.active.height*scale)
        if score.size != size:
            score = score.resize(size, Image.Resampling.LANCZOS)
        image.paste(score, (x+inset+(available-size[0])//2, y+heading+(h-heading-size[1])//2))

    entry = int(labels[0] == 'Entrada')
    files = []
    for current, (_, positions) in enumerate(visits):
        background = template.copy()
        first = min(current, len(visits)-count)
        for j in range(first, first+count):
            if j != current:
                paste(background, j, current, None)
        for p in positions:
            image = background.copy()
            paste(image, current, current, order[p])
            progress = (p+1-entry)/max(1, len(order)-entry)
            strip = bands(WIDTH, band, band, title, composer, part, labels[p], hints[p], tempos[p], progress)
            image.paste(strip.crop((0, 0, WIDTH, band)), (0, 0))
            image.paste(strip.crop((0, band, WIDTH, 2*band)), (0, HEIGHT-band))
            name = f'c{p}.png'
            image.save(folder/name, compress_level=2)
            files.append(name)
    return files


def _numbered_frames(systems, folder, title, part, bpm, hints, lines):
    """Conservar los nombres por número impreso que esperan los montajes existentes."""
    order = [n for s in systems for n in range(s.start, s.stop)]
    tempos = [bpm[max(0, n-1)] if isinstance(bpm, (list, tuple)) else bpm for n in order]
    labels = [f'Compás {n} de {order[-1]}' if n else 'Entrada' for n in order]
    with TemporaryDirectory(dir=folder) as temp:
        names = reading_frames(systems, Path(temp), order, title=title, composer='Entre cuerdas',
                               part=part, labels=labels, tempos=[f'Negra = {t}' for t in tempos],
                               hints=[hints.get(n, 'Estudio') for n in order], lines=lines)
        for name, bar in zip(names, order, strict=True):
            (Path(temp)/name).replace(folder/f'c{bar}.png')


def frames(systems, folder, *, title, part, bpm, font, hints):
    """El argumento font se conserva por compatibilidad con los montajes anteriores."""
    _numbered_frames(systems, folder, title, part, bpm, hints, 2)


def four_lines(systems, folder, bpm, hints, *, title, part, crops, heading_box=None):
    """Conservar los recortes de las ediciones revisadas y la numeración impresa."""
    cropped = []
    for line in systems:
        top, height, width = crops[line.start]
        active, preview = line.active, line.preview
        ink = active.convert('L').point(lambda x: 255 if x < 235 else 0)
        if heading_box and line is systems[0]:
            # En Verano, el epígrafe cabe a la derecha del tempo dentro de la fila.
            ink.paste(0, heading_box)
            if ink.crop((805, top+1, 1337, top+43)).getbbox():
                raise ValueError('Revisar la posición del epígrafe en la primera línea')
            active, preview = active.copy(), preview.copy()
            for image in (active, preview):
                heading = image.crop(heading_box).resize((532, 42), Image.Resampling.LANCZOS)
                image.paste(PAPER, heading_box)
                image.paste(heading, (805, top+1))
        bounds = ink.getbbox()
        scale = width/active.width
        if not bounds or bounds[1] < top or bounds[3] > top+height or height*scale > 225:
            raise ValueError(f'Revisar encuadre del sistema que comienza en {line.start}: {bounds}')
        size = width, round(height*scale)
        box = (0, top, active.width, top+height)
        boxes = {n: (round(a*scale), 0, round(b*scale), size[1]) for n, (a, _, b, _) in line.boxes.items()}
        cropped.append(System(line.page, line.start, line.stop,
                              active.crop(box).resize(size, Image.Resampling.LANCZOS),
                              preview.crop(box).resize(size, Image.Resampling.LANCZOS), boxes))
    _numbered_frames(cropped, folder, title, part, bpm, hints, 4)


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
        tops = {0: 75, 109: 102, 41: 75, 85: 70, 25: 62, 21: 60}
        crops = {s.start: (tops.get(s.start, 52), 238 if s.start == 0 else 230, 1660) for s in systems}
        four_lines(systems, folder, bpm, hints, title='Verano', part='Estudio completo   ·   Violín',
                   crops=crops, heading_box=(160, 0, 1110, 75))
    else:
        frames(systems, folder, title='Verano', part='Estudio completo   ·   Violín',
               bpm=[bpm]*(layout[-1][-1]-1), font=font_file, hints=hints)
    return {n: f'c{n}.png' for n in range(layout[-1][-1])}


def intermezzo_frames(folder, png, svg, layout, bpm, lines, general):
    """Las barras del PDF cuentan la introducción. El MIDI numera el primer fa original como 1."""
    starts = [n+4 for n in layout]
    systems = list(read_page(1, svg, png, starts, (), first_inset=lambda n: 8 if n == 1 else 4.7,
                             margins=(36, 65), above=232, below=150 if general else 202, color=True))
    title = 'Intermezzo n.º 6'
    part = 'Violín I' if general else 'Violín I   ·   Estudio con digitaciones'
    hints = {n: f'Introducción   ·   {n} de 4' if n <= 4 else f'Transcripción   ·   {n-4} de 48'
             for n in range(1, 53)}
    if lines == 4:
        # Conservar una escala uniforme en los diez sistemas, incluidos los cambios a VII.
        crops = {}
        for system in systems:
            ink = system.active.convert('L').point(lambda x: 255 if x < 235 else 0)
            _, y1, _, y2 = ink.getbbox()
            height = 282
            top = max(0, min(ink.height-height, (y1+y2-height)//2))
            crops[system.start] = (top, height, 1395)
        four_lines(systems, folder, bpm, hints, title=title, part=part, crops=crops)
    else:
        frames(systems, folder, title=title, part=part, bpm=[bpm]*52, font=font_file, hints=hints)
    return {n: f'c{n+4}.png' for n in range(-3, 49)}
