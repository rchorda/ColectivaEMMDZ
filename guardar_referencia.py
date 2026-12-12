#!/usr/bin/env python3
"""Guarda una foto de referencia de una edición LilyPond."""
import argparse
from datetime import datetime, timezone
import fcntl
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile


FORMATS = {'jpg': 'JPEG', 'jpeg': 'JPEG', 'png': 'PNG', 'webp': 'WEBP',
           'heic': 'HEIC', 'heif': 'HEIC', 'tif': 'TIFF', 'tiff': 'TIFF'}


def atomic_write(path, data):
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as stream:
        temporary = Path(stream.name)
        try:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        except BaseException:
            temporary.unlink(missing_ok=True)
            raise
    try:
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)


def save_reference(score, image, title=None, part=None, bars=None):
    if score.suffix.lower() != '.ly':
        raise ValueError('Indica la fuente .ly de la edición.')
    ext = image.suffix.lower().lstrip('.')
    if ext == 'pdf':
        check = ['pdfinfo', str(image.resolve())]
    elif ext in FORMATS:
        check = ['magick', 'identify', '-ping', f'{FORMATS[ext]}:{image.resolve()}[0]']
    else:
        raise ValueError('Se admiten JPEG, PNG, WebP, HEIC, TIFF y PDF.')
    subprocess.run(check, check=True, stdout=subprocess.DEVNULL)
    data = image.read_bytes()
    digest = hashlib.sha256(data).hexdigest()
    folder = score.parent / 'referencias' / score.stem
    folder.mkdir(parents=True, exist_ok=True)
    index = folder / 'indice.json'
    lock = os.open(folder, os.O_RDONLY)
    try:
        fcntl.flock(lock, fcntl.LOCK_EX)
        items = json.loads(index.read_text(encoding='utf-8')) if index.exists() else []
        entry = next((item for item in items if item['sha256'] == digest), None)
        if entry is None:
            canonical_ext = {'jpeg': 'jpg', 'heif': 'heic', 'tif': 'tiff'}.get(ext, ext)
            entry = {'archivo': f'{digest}.{canonical_ext}', 'sha256': digest,
                     'nombreOriginal': image.name, 'fecha': datetime.now(timezone.utc).date().isoformat(),
                     'titulo': f'Referencia {len(items) + 1}'}
            items.append(entry)
        original = folder / entry['archivo']
        if original.parent != folder or original.stem != digest:
            raise ValueError(f'Ruta incoherente en {index}')
        if original.exists() and original.read_bytes() != data:
            raise ValueError(f'El contenido archivado difiere de su huella: {original}')
        if not original.exists():
            atomic_write(original, data)
        for field, value in [('titulo', title), ('parte', part), ('compases', bars)]:
            if value:
                entry[field] = value
        contents = (json.dumps(items, ensure_ascii=False, indent=2) + '\n').encode()
        if not index.exists() or index.read_bytes() != contents:
            atomic_write(index, contents)
        return original
    finally:
        os.close(lock)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('obra', type=Path, help='Ruta a la fuente .ly principal, incluso antes de crearla.')
    parser.add_argument('imagen', type=Path)
    parser.add_argument('--titulo')
    parser.add_argument('--parte')
    parser.add_argument('--compases', help='Numeración de la edición, por ejemplo «17 y 19».')
    args = parser.parse_args()
    print(save_reference(args.obra, args.imagen, args.titulo, args.parte, args.compases))
