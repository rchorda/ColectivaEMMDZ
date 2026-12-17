"""Vídeo de la introducción a partir del PDF, MIDI y WAV del conjunto."""
from pathlib import Path
import sys
import tempfile
from itertools import accumulate, pairwise
from PIL import Image, ImageDraw, ImageFont, ImageOps

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from render_compas_activo import (engraved_barlines, mark_measure, midi_events,
                                  raster_staff_lines, run, seconds_at)

BASE = HERE / 'el_poder_del_arte_conjunto'
AUDIO = HERE / 'out' / (BASE.name + '.wav')
OUTPUT = AUDIO.with_suffix('.mp4')
# (número de pentagramas, compases), agrupados por página.
LAYOUT = [[(3, 4), (3, 6), (3, 4)], [(3, 4), (4, 5), (4, 5)]]
LENGTHS = [2 if bar in (6, 25) else 4 for bar in range(1, 29)]
INK, RED, PAPER = '#292e2a', '#a9553d', '#fffefb'


def font(face, size):
    try:
        return ImageFont.truetype('/System/Library/Fonts/Supplemental/' + face + '.ttf', size)
    except OSError:
        return ImageFont.truetype(run('fc-match', '-f', '%{file}', face).strip(), size)


def frames(folder):
    run('pdftoppm', '-r', '288', '-png', BASE.with_suffix('.pdf'), folder / 'score')
    bar = 0
    for page, systems in enumerate(LAYOUT, 1):
        gray = Image.open(folder / f'score-{page}.png').convert('L')
        count = sum(n for n, _ in systems)*5
        rows = raster_staff_lines(gray, count, 16.5)
        if len(rows) != count:
            raise ValueError(f'Comprueba los pentagramas de la página {page}')
        for staves, measures in systems:
            y0, y1 = round(rows[0]), round(rows[5*staves-1])
            rows = rows[5*staves:]
            # Las barras verticales atraviesan el grupo instrumental.
            cols = gray.crop((0, y0, gray.width, y1)).resize((gray.width, 1), Image.Resampling.BOX)
            edges = engraved_barlines([i for i in range(gray.width) if cols.getpixel((i, 0)) < 100], 24)
            if len(edges) != measures + 1:
                raise ValueError(f'Comprueba las barras antes del compás {bar+1}: {edges}')
            edges[0] += 151 if bar == 0 else 99
            staff = gray.crop((126, y0-108, 2256, y1+108))
            if bar == 14:  # Número de página, fuera de la música.
                ImageDraw.Draw(staff).rectangle((0, 0, 95, 78), fill=255)
            staff = ImageOps.colorize(staff, '#151c19', PAPER).convert('RGBA')
            for left, right in pairwise(edges):
                bar += 1
                system = mark_measure(staff, (left-126, 40, right-126, staff.height-40), bar, False)
                system = system.resize((1850, round(system.height*1850/staff.width)), Image.Resampling.LANCZOS)
                canvas = Image.new('RGB', (1920,1080), PAPER)
                canvas.paste(system, (35, 538-system.height//2))
                draw = ImageDraw.Draw(canvas)
                draw.text((74, 69), 'El poder del arte', fill=INK, font=font('Georgia', 55), anchor='lm')
                draw.text((537, 75), 'Robe   /   Introducción', fill=RED, font=font('Arial', 31), anchor='lm')
                draw.text((1846, 71), f'Compás {bar} de 28', fill=INK, font=font('Arial Bold', 32), anchor='rm')
                draw.line((74, 127, 1846, 127), fill='#dedfd3', width=2)
                for i in range(28):
                    x = 74 + 63.5*i
                    draw.rounded_rectangle((x, 981, x+57, 990), 4, RED if i<bar else '#e2e4da')
                draw.text((74, 1031), 'Entre cuerdas', font=font('Georgia Italic', 30), fill=INK, anchor='lm')
                draw.text((1846, 1031), f'{LENGTHS[bar-1]}/4     ·     114 bpm', font=font('Arial', 28), fill=INK, anchor='rm')
                canvas.save(folder / f'c{bar}.png', compress_level=2)


def main():
    events, tempos = midi_events(BASE.with_suffix('.midi'))
    assert events[-1][0] == sum(LENGTHS) and tempos == [(0, 60_000_000//114)]
    duration = float(run('soxi', '-D', AUDIO))
    times = [float(seconds_at(q, tempos)) for q in accumulate(LENGTHS, initial=0)]
    assert 0 < duration - times[-1] < 5
    times[-1] = duration
    with tempfile.TemporaryDirectory(dir=OUTPUT.parent) as tmp:
        folder = Path(tmp)
        frames(folder)
        spec = ['ffconcat version 1.0']
        for bar, (start, end) in enumerate(pairwise(times), 1):
            spec.extend([f"file 'c{bar}.png'", "option framerate 1000", f"duration {end-start:.6f}"])
        spec.extend(["file 'c28.png'", "option framerate 1000"])
        playlist = folder / 'frames.txt'
        playlist.write_text('\n'.join(spec)+'\n')
        target = folder / OUTPUT.name
        run('ffmpeg', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', playlist, '-i', AUDIO,
            '-vf', 'fps=24', '-t', str(duration), '-c:v', 'libx264', '-threads', '4',
            '-crf', '16', '-preset', 'fast', '-tune', 'stillimage', '-pix_fmt', 'yuv420p',
            '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', target)
        target.replace(OUTPUT)


if __name__ == '__main__':
    main()
