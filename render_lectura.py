#!/usr/bin/env python3
"""Genera un MP4 de estudio y su mapa de compases desde una edición y un audio locales."""
import argparse
import hashlib
from itertools import pairwise
import json
import math
from pathlib import Path
import re
from tempfile import TemporaryDirectory

from PIL import Image, ImageOps

from render_compas_activo import engraved_layout, measure_regions, run
import render_doble_sistema as doble

FPS = 30


def sidecar(video):
    return video.with_suffix('.mp4.lectura.json')


def sha256(path):
    digest = hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b''):
            digest.update(chunk)
    return digest.hexdigest()


def write_map(video, times, duration, *, first=1, labels=None, **selectors):
    """Los tiempos son los PTS de inicio reales. La entrada queda antes del primer compás."""
    if (not times or any(not math.isfinite(t) or not 0 <= t < duration for t in times)
            or any(a >= b for a, b in pairwise(times)) or type(first) is not int or first < 1
            or labels is not None and (len(labels) != len(times) or not all(labels))):
        raise ValueError(f'Marcas de lectura inválidas en {video.name}')
    record = dict(version=1, sha256=sha256(video), duration=duration,
                  times=times, first=first, **selectors)
    if labels is not None:
        record['labels'] = labels
    sidecar(video).write_text(json.dumps(record, ensure_ascii=False, indent=2, allow_nan=False) + '\n')
    sidecar(video).chmod(0o600)


def install(staged, output, replace=False):
    """Instala juntos el vídeo y las marcas ya verificados desde el mismo volumen."""
    staged.chmod(0o600)
    if replace:
        staged.replace(output)
        sidecar(staged).replace(sidecar(output))
        return
    output.hardlink_to(staged)
    try:
        sidecar(output).hardlink_to(sidecar(staged))
    except OSError:
        output.unlink()  # Solo deshacer el enlace creado en esta llamada.
        raise


def systems_from_page(page_no, png, svg, starts, *, staves=1, rests=(), gap=1,
                      cuts=None, inset=None, headless=False, extras=None):
    """Separa sistemas por espacios sin tinta. Admite cortes medidos en el PNG a 200 ppp."""
    with Image.open(png) as bitmap:
        page = bitmap.convert('RGB')
    gray = page.convert('L')
    boxes = {n: rect for n, rect, _ in measure_regions(
        None, svg, gray, starts, multirests=rests, staves=staves, join_gap=gap,
        first_inset=lambda n: inset if inset is not None else (8 if page_no == 1 and n == starts[0] else 4),
        tolerance=round(gray.width * .025))}
    ink = gray.point(lambda x: 255 if x < 240 else 0)
    occupied = [i for i, val in enumerate(ink.getprojection()[1]) if val]
    blank = [(a+1, b) for a, b in pairwise(occupied) if b-a > 2]
    band = [(boxes[k][1], boxes[k][3]) for k in starts[:-1]]
    if cuts is None:
        # Quita títulos y pies editoriales separados de los pentagramas.
        def space(lo, hi, default=None):
            # Un hueco amplio puede empezar antes de la caja de búsqueda o
            # terminar después de ella. Corta dentro de la intersección limpia.
            gaps = ((max(lo, a), min(hi, b)) for a,b in blank)
            options = [(b-a, (a+b)//2) for a,b in gaps if b-a >= 2]
            if not options and default is None:
                raise ValueError(f'No hay separación limpia en {png.name} entre {lo} y {hi}. '
                                 'Aumenta la separación de sistemas en la copia de lectura.')
            return max(options)[1] if options else default

        # Las cajas se extienden 6,3 espacios desde el centro de cada pentagrama.
        # Busca el hueco desde fuera de las cinco líneas, también con varios pentagramas.
        margin = 35
        top = 0 if headless else space(0, band[0][0]+margin, 0)
        bottom = space(band[-1][1]-margin, page.height, page.height)
        cuts = [top] + [space(a[1]-margin, b[0]+margin) for a,b in pairwise(band)] + [bottom]
    if (len(cuts) != len(starts) or any(type(y) is not int or not 0 <= y <= page.height for y in cuts)
            or any(ink.crop((0,y,page.width,y+1)).getbbox() for y in cuts if y < page.height)):
        raise ValueError(f'Revisa los cortes de {png.name}. Se necesita un límite por sistema y el final sin tinta')
    if extras is not None:
        footer = page.crop((0, cuts[-1], page.width, page.height))
        bounds = ink.crop((0, cuts[-1], page.width, page.height)).getbbox()
        if not bounds:
            raise ValueError(f'Revisa el esquema de digitación al pie de {png.name}')
        extras.append(footer.crop(bounds))
    for (a,b), (y,z), (lo,hi) in zip(pairwise(starts), pairwise(cuts), band, strict=True):
        if not y < (lo+hi)/2 < z:
            raise ValueError(f'El recorte no contiene el sistema {a}–{b-1}')
        area = ink.crop((0,y,page.width,z)).getbbox()
        top, bottom = y+area[1], y+area[3]
        line = page.crop((0, top, page.width, bottom))
        regions = {n:(x1, max(0,y1-top), x2, min(line.height,y2-top))
                   for n,(x1,y1,x2,y2) in boxes.items() if a <= n < b}
        preview = ImageOps.colorize(line.convert('L'), '#879692', doble.PAPER)
        yield doble.System(page_no, a, b, line, preview, regions)


def frame_grid(times, duration, fps=FPS):
    if (not times or times[0] != 0 or not math.isfinite(duration) or duration <= 0
            or any(not math.isfinite(t) for t in times)):
        raise ValueError('El primer fotograma debe comenzar en cero')
    points = [round(t*fps) for t in [*times, duration]]
    if any(a >= b for a,b in pairwise(points)):
        raise ValueError('Se solapan cambios de compás o falta el final del audio')
    return points


def encode(folder, files, times, duration, audio, output, *, entry=False, first=1,
           labels=None, selectors=None, replace=False):
    """Cada cambio coincide con la misma rejilla de fotogramas que usa el reproductor."""
    points = frame_grid(times, duration)
    if len(files) != len(times) or len(times) <= int(entry):
        raise ValueError('Deben coincidir los compases y sus imágenes')
    concat = ['ffconcat version 1.0']
    for name, (a,b) in zip(files, pairwise(points), strict=True):
        concat.extend([f"file '{name}'", f'option framerate {FPS}', f'duration {(b-a)/FPS:.9f}'])
    concat.extend([f"file '{files[-1]}'", f'option framerate {FPS}'])
    spec = folder/'marcas.txt'
    spec.write_text('\n'.join(concat)+'\n')
    staged = folder/output.name
    run('ffmpeg', '-nostdin', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', spec,
        '-i', audio, '-map', '0:v:0', '-map', '1:a:0', '-vf', f'fps={FPS},setsar=1',
        '-t', str(duration), '-c:v', 'libx264', '-preset', 'veryfast', '-threads', '4',
        '-crf', '15', '-tune', 'stillimage', '-pix_fmt', 'yuv420p', '-g', str(3*FPS),
        '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', staged)
    info = json.loads(run('ffprobe', '-v', 'error', '-show_entries',
        'stream=codec_type,start_time,duration,width,height,nb_frames:format=duration', '-of', 'json', staged))
    video, sound = info['streams'][:2]
    if (video['codec_type'] != 'video' or sound['codec_type'] != 'audio'
            or video['width']*9 != video['height']*16 or int(video['nb_frames']) != points[-1]
            or any(float(s['start_time']) or abs(float(s['duration'])-duration) > .05 for s in (video,sound))):
        raise ValueError(f'Revisa el formato o la duración de {output.name}')
    marks = [round(frame/FPS,6) for frame in points[int(entry):-1]]
    write_map(staged, marks, float(info['format']['duration']), first=first,
              labels=labels, **(selectors or {}))
    install(staged, output, replace)


def page_order(path):
    number = re.search(r'-(\d+)$', path.stem)
    return int(number[1]) if number else 0


def render(config, work):
    """Recorrido explícito para generales, partes y audios con tempo propio."""
    source, pdf, audio, output = (work/config[k] for k in ('fuente','pdf','audio','salida'))
    if output.suffix != '.mp4' or output.exists() or sidecar(output).exists():
        raise ValueError(f'Usa un nombre MP4 nuevo para conservar las entregas previas: {output}')
    duration = float(run('ffprobe','-v','error','-select_streams','a:0','-show_entries',
                         'stream=duration','-of','csv=p=0',audio))
    times = config['tiempos']
    entry = config.get('entrada', False)
    first = config.get('primero', 1)
    count = len(times)-1-int(entry)
    if (type(entry) is not bool or type(first) is not int or first < 1 or count < 1
            or times[0] != 0 or not 0 < times[-1] <= duration+.001 or times[-2] >= times[-1]):
        raise ValueError('Indica la entrada, los inicios desde cero y el límite musical final')
    frame_grid(times[:-1],duration)
    order = config.get('orden', list(range(first-int(entry),first+count)))
    if (len(order) != len(times)-1 or not all(type(k) is int for k in order)
            or set(order) != set(range(min(order),max(order)+1))):
        raise ValueError('El recorrido debe cubrir las barras grabadas sin huecos')
    custom = config.get('etiquetas')
    if custom is None and order != list(range(first-int(entry),first+count)):
        raise ValueError('Indica las etiquetas musicales de cada pasada')
    labels = custom or [f'Compás {i}' for i in range(first,first+count)]
    if len(labels) != count or not all(isinstance(s,str) and s.strip() for s in labels):
        raise ValueError('Revisa las etiquetas musicales, una por marca sin la entrada')
    part = config['parte']
    staves = config.get('pentagramas',1)
    lines = config.get('lineas',2)
    if type(staves) is not int or staves < 1 or lines not in (2,4):
        raise ValueError('Revisa pentagramas y líneas')
    selectors = dict(part=part, mode=config['modo'], section=config.get('pasaje','Obra completa'),
                     tempo=config.get('version',''), layout=config.get('vista',''))
    if config.get('obra'):
        selectors['key'] = config['obra']
    output.parent.mkdir(exist_ok=True, parents=True)
    with TemporaryDirectory(dir=output.parent, prefix='.lectura-') as tmp:
        folder = Path(tmp)
        run('lilypond','-I',source.parent,'-dbackend=svg','-dno-point-and-click','-o',folder/'mapa',source)
        run('pdftoppm','-r','200','-png',pdf,folder/'pagina')
        svgs = sorted(folder.glob('mapa*.svg'),key=page_order)
        pngs = sorted(folder.glob('pagina-*.png'),key=page_order)
        layout = config.get('sistemas') or engraved_layout(svgs,min(order),max(order)+1,1.15,staves=staves)
        systems = []
        for i,(svg,png,starts) in enumerate(zip(svgs,pngs,layout,strict=True),1):
            systems.extend(systems_from_page(i,png,svg,starts,staves=staves,gap=1.15,
                rests=config.get('silencios',()), cuts=config.get('cortes',{}).get(str(i)),
                inset=config.get('sangria')))
        captions = (['Entrada'] if entry else []) + labels
        hints = [config.get('nota','Estudio')] * len(order)
        if entry:
            hints[0] = 'Preparación'
        files = doble.reading_frames(systems, folder, order, title=config['titulo'],
            composer=config.get('autor',''),part=part,labels=captions,lines=lines,
            tempos=[config.get('tempo','')]*len(order),hints=hints)
        encode(folder,files,times[:-1],duration,audio,output,entry=entry,
               first=first,labels=custom,selectors=selectors)
    print(f'{output} · {count} marcas · {duration:.2f} s')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('configuracion', type=Path)
    path = parser.parse_args().configuracion.resolve()
    render(json.loads(path.read_text(encoding='utf-8')),path.parent)
