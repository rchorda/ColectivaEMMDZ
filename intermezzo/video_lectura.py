"""Vídeos general y de estudio con las mismas notas y tiempos de Intermezzo."""
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from render_compas_activo import ROOT, TEMPOS, midi_events, render_video, run

# Separar los sistemas para recortarlos sin invadir las indicaciones del vecino.
# Sólo se amplía la hoja temporal, sin cambiar la anchura ni los saltos de línea.
PAPER = r"""\paper {
  paper-height = 540\mm
  page-count = 1
  ragged-bottom = ##f
  ragged-last-bottom = ##f
  markup-system-spacing.padding = #7
  system-system-spacing.minimum-distance = #23
}
"""


def edition(general, bpm):
    base = HERE / 'estudio/completa'
    original = HERE / 'intermezzo.ly' if general else base / 'intermezzo-estudio-72.ly'
    target = HERE / 'out/intermezzo' if general else base / f'intermezzo-estudio-{bpm}'
    music = original.read_text().split('\n\\markup \\scale')[0]
    music = music.replace('\\header {', PAPER + '\\header {', 1)
    music, count = re.subn(r'(\\tempo "Andante sostenuto" 4 = )72\b', lambda m: m[1]+str(bpm), music)
    if count != 1:
        raise ValueError('Revisar el tempo de Intermezzo')
    with TemporaryDirectory(prefix='intermezzo-lectura-') as tmp:
        path = Path(tmp) / 'score'
        source = path.with_suffix('.ly')
        source.write_text(music)
        run('lilypond', '-I', base, '-o', path, source)
        midi = path.with_suffix('.midi')
        events, tempos = midi_events(midi)
        if events != midi_events(HERE/'intermezzo.midi')[0] or tempos != [(0, 60_000_000//bpm)]:
            raise ValueError('Revisar notas, dinámicas o tempo del MIDI')
        audio = HERE / 'out/intermezzo.wav'
        if bpm != 72:
            run('bash', ROOT/'render_wav.sh', midi, path.parent)
            audio = path.with_suffix('.wav')
        for lines in (4, 2):
            output = target.with_name(f'{target.name}-{lines}-lineas.mp4')
            render_video('intermezzo', source, path.with_suffix('.pdf'), midi, audio,
                         output, include_dir=base, lines=lines,
                         intermezzo_part='general' if general else 'estudio')


if __name__ == '__main__':
    edition(True, 72)
    for tempo in reversed(TEMPOS['intermezzo']):
        edition(False, tempo)
