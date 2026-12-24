#!/usr/bin/env python3
"""Regenera los vídeos a tempos alternativos de los segmentos de Verano."""

import argparse
import json
from pathlib import Path
import re
from runpy import run_path
import shutil
import sys
import tempfile
import zipfile

from preparar_escalas import HERE, ROOT, check_click, click, run

midi_events = run_path(str(ROOT / 'celtic_carol/estudio/render_tempos.py'))['midi_events']


def render(name, source_bpm, bpm, suffix):
    folder = HERE / name
    source = (folder / f'{name}.ly').read_text()
    pattern = rf'(\\tempo\s+"Presto"\s+4\s*=\s*){source_bpm}\b'
    source, count = re.subn(pattern, lambda match: f'{match[1]}{bpm}', source)
    if count != 1:
        raise ValueError(f'El tempo de {name} no coincide con el manifiesto')
    source = source.replace(f'negra = {source_bpm} y dinámica', f'negra = {bpm} y dinámica')
    original, _ = midi_events(folder / f'{name}.midi')
    stem = f'{name}{suffix}'

    with tempfile.TemporaryDirectory(prefix=f'{stem}-') as temp:
        work = Path(temp)
        ly = work / f'{stem}.ly'
        ly.write_text(source)
        log = run('lilypond', '-I', work, '-I', folder, '-o', work / stem, ly)
        if 'warning:' in log.lower():
            raise ValueError(f'Advertencia LilyPond en {stem}: {log}')

        midi = work / f'{stem}.midi'
        events, tempos = midi_events(midi)
        if events != original:
            raise ValueError(f'Eventos musicales distintos en {stem}')
        if len(tempos) != 1 or tempos[0][0] != 0 or abs(tempos[0][1] - 60_000_000 / bpm) > 1:
            raise ValueError(f'Tempo MIDI incorrecto en {stem}: {tempos}')

        pdf = work / f'{stem}.pdf'
        if not re.search(r'^Pages:\s+1\s*$', run('pdfinfo', pdf), re.M):
            raise ValueError(f'{stem} no tiene una página')
        clickfile = work / 'claqueta.wav'
        click(clickfile, bpm)
        run('bash', ROOT / 'render_wav.sh', midi, work)
        wav = work / f'{stem}.wav'
        mix = work / 'mezcla.wav'
        run('sox', '-m', wav, clickfile, '-b', '16', mix, 'gain', '-n', '-3')
        mix.replace(wav)
        check_click(wav, bpm)
        video = work / f'{stem}.mp4'
        run(sys.executable, ROOT / 'render_compas_activo.py', 'verano', '--segmento', ly, pdf, midi, wav, video,
            '--include-dir', folder)
        media = json.loads(run('ffprobe', '-v', 'error', '-show_entries',
                               'stream=codec_type:format=duration', '-of', 'json', video))
        if {stream['codec_type'] for stream in media['streams']} != {'audio', 'video'}:
            raise ValueError(f'Faltan pistas en {stem}')
        shutil.copy2(ly, folder / ly.name)
        shutil.copy2(pdf, folder / pdf.name)
        shutil.copy2(video, folder / 'out' / video.name)
        shutil.copy2(video.with_suffix(".mp4.lectura.json"), folder / 'out' / (video.name + ".lectura.json"))
        print(f'{stem}: negra = {bpm}, {len(events)} eventos MIDI coincidentes, '
              f'12 golpes de claqueta, MP4 {media["format"]["duration"]} s', flush=True)


def package_study(entry):
    """Agrupa todos los tempos para la descarga completa desde Git."""
    base = entry['id']
    folder = HERE / base
    output = folder / entry['archivePath']
    if output != folder / 'out' / f'{base}.zip':
        raise ValueError(f'Ruta de descarga incorrecta en {base}')
    files = [folder / f'{base}.midi', folder / 'out' / f'{base}.wav',
             *sorted(folder.glob('*.ily')), folder / 'esquema-digitacion.json']
    for video in entry['videos']:
        files.append(folder / 'out' / f"{base}{video['suffix']}.mp4")
        files.extend(folder / name for name in video['resources'].values())
    with tempfile.TemporaryDirectory(dir=output.parent) as temp:
        path = Path(temp) / output.name
        with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED) as archive:
            for file in files:
                archive.write(file, file.name)
            archive.writestr('LEEME.txt', '\n'.join([
                f"Verano · Violín · Compases {entry['startBar']}–{entry['endBarExclusive'] - 1}",
                entry['preparation'], *entry['notes'],
                'Conserva los archivos .ily junto a las fuentes .ly para compilar la partitura.',
                'El WAV y los vídeos incluyen la claqueta. En el MIDI la entrada es un silencio.', ''
            ]))
        path.replace(output)


def main():
    manifest = json.loads((HERE / 'segments.json').read_text())
    segments = {entry['id']: entry for entry in manifest['segments']}
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('segments', nargs='*', metavar='SEGMENTO')
    args = parser.parse_args()
    for name in args.segments:
        if name not in segments:
            parser.error(f'Segmento desconocido: {name}')
    for name in dict.fromkeys(args.segments or segments):
        entry = segments[name]
        source_bpm = entry['tempo']['bpm']
        for video in entry['videos']:
            if video.get('suffix'):
                bpm = round(source_bpm * video['ratio'])
                render(name, source_bpm, bpm, video['suffix'])
        if entry.get('archivePath'):
            package_study(entry)


if __name__ == '__main__':
    main()
