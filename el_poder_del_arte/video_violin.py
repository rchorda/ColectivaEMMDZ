"""Renderizar desde el PDF, MIDI y WAV de violín y la mezcla de la obra completa."""
import argparse
from itertools import accumulate
from pathlib import Path
import tempfile

from video_completo import AUDIO, BASE, LENGTHS, encode, font, midi_events, run, seconds_at, timing
from render_doble_sistema import four_lines, frames, read_page

SOURCE = BASE.with_name('el_poder_del_arte_violin')
SOLO = AUDIO.with_name(SOURCE.name + '.wav')
PAGES = [(1, 5, 11, 15, 19, 24, 29, 35, 46),
         (46, 54, 60, 70, 78, 118, 138, 144, 150),
         (150, 180, 186, 194, 216, 220, 249, 256, 273)]
# Límites inclusivos de cada silencio impreso. Un cambio de tempo puede dividir la espera.
RESTS = [(1, 1), (29, 31), (35, 36), (37, 39), (43, 45), (46, 49), (60, 63),
         (69, 69), (78, 105), (106, 110), (113, 117), (118, 131), (141, 141),
         (149, 149), (150, 165), (166, 172), (173, 173), (174, 179), (182, 183),
         (190, 193), (194, 207), (208, 213), (220, 243), (244, 246), (252, 255),
         (259, 259), (261, 272)]


def check_part():
    def track(base, channel):
        data, tempos = midi_events(base.with_suffix('.midi'))
        notes = sorted((beat, status == 144+channel and msg[1] > 0, msg[0])
                       for beat, status, msg in data if status in (128+channel, 144+channel))
        beats = list(accumulate(LENGTHS, initial=0))
        return notes, [seconds_at(q, tempos) for q in beats]

    if track(SOURCE, 0) != track(BASE, 1):
        raise ValueError('El violín y la edición de conjunto no coinciden')


def rest_hints():
    silent = {n for a, b in RESTS for n in range(a, b+1)}
    hints = {}
    for a, b in RESTS:
        entry = b+1
        while entry in silent:
            entry += 1
        cue = f'Entrada en el {entry}' if entry <= len(LENGTHS) else 'Hasta el final'
        for n in range(a, b+1):
            count = f' {n-a+1} de {b-a+1}' if b > a else ''
            hints[n] = f'Silencio{count}    ·    {cue}'
    return hints


def prepare(folder, lines=2):
    check_part()
    times, bpm = timing()
    run('lilypond', '-dbackend=svg', '-dno-point-and-click', '-o', folder/'map',
        SOURCE.with_suffix('.ly'))
    run('pdftoppm', '-r', '288', '-gray', '-png', SOURCE.with_suffix('.pdf'), folder/'score')
    systems = []
    for page, starts in enumerate(PAGES, 1):
        systems.extend(read_page(page, folder/f'map-{page}.svg', folder/f'score-{page}.png',
                                 starts, RESTS, first_inset=lambda n: 8.8 if n == 1 else 6,
                                 margins=(80, 80), above=205, below=134,
                                 first_above=(116, 182, 166)[page-1]))
    options = dict(title='El poder del arte', part='Robe   ·   Violín', bpm=bpm, hints=rest_hints())
    if lines == 4:
        # Mantener la escala en las tres páginas y dejar espacio para las indicaciones altas.
        crops = {}
        for system in systems:
            ink = system.active.convert('L').point(lambda x: 255 if x < 235 else 0)
            top = min(system.active.height - 240, ink.getbbox()[1] - 5)
            crops[system.start] = (top, 240, 1640)
        four_lines(systems, folder, crops=crops, **options)
    else:
        frames(systems, folder, font=font, **options)
    return times


def videos(folder, times, lines=2):
    # FluidSynth deja colas de distinta duración en las dos mezclas.
    pad = times[-1] - float(run('soxi', '-D', SOLO))
    if not 0 <= pad < 5:
        raise ValueError('Comprobar la duración de la pista de violín')
    padded = folder/'violin.wav'
    run('sox', SOLO, padded, 'pad', '0', str(pad))
    suffix = '-4-lineas.mp4' if lines == 4 else '.mp4'
    solo = SOLO.with_name(SOURCE.name + suffix)
    ensemble = SOLO.with_name(SOURCE.name + '_con_conjunto' + suffix)
    encode(folder, times, audio=padded, output=solo, title='El poder del arte · Violín solo')
    run('ffmpeg', '-v', 'error', '-i', solo, '-i', AUDIO, '-map', '0:v', '-map', '1:a',
        '-map_chapters', '0', '-map_metadata', '0', '-c:v', 'copy', '-c:a', 'aac',
        '-b:a', '192k', '-metadata', 'title=El poder del arte · Violín con conjunto',
        '-movflags', '+faststart', folder/ensemble.name)
    (folder/ensemble.name).replace(ensemble)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--lineas', type=int, choices=(2, 4), default=2)
    lines = parser.parse_args().lineas
    with tempfile.TemporaryDirectory(dir=SOLO.parent) as tmp:
        folder = Path(tmp)
        videos(folder, prepare(folder, lines), lines)
