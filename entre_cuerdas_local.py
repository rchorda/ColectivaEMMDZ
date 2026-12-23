#!/usr/bin/env python3
"""Abre la biblioteca de Entre cuerdas en este equipo, sin publicar en Sites."""
import argparse
import errno
import hashlib
import mimetypes
import re
import subprocess
import sys
import webbrowser
from http.client import HTTPConnection, HTTPException
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlsplit


ROOT = Path(__file__).resolve().parent
WWW = ROOT / '.entre-cuerdas-local' / 'www'
HOST = '127.0.0.1'
IDENTITY = hashlib.sha256(bytes(WWW)).hexdigest()


def byte_range(header, size):
    """Intervalo [inicio, fin) para la reproducción y el salto en vídeos."""
    if header is None:
        return 0, size
    match = re.fullmatch(r'bytes=([0-9]*)-([0-9]*)', header.strip(), re.I)
    if not match:
        raise ValueError
    left, right = match.groups()
    start = int(left) if left else max(0, size - int(right))
    stop = min(size, int(right) + 1) if left and right else size
    if start >= stop:
        raise ValueError
    return start, stop


class LibraryHandler(BaseHTTPRequestHandler):
    def end_headers(self):
        self.send_header('Cache-Control', 'no-store')
        self.send_header('Cross-Origin-Resource-Policy', 'same-origin')
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.send_header('Referrer-Policy', 'no-referrer')
        self.send_header('Content-Security-Policy', "frame-ancestors 'none'")
        super().end_headers()

    def do_GET(self):
        host = self.server.server_address[0]
        if self.server.server_port != 80:
            host += f':{self.server.server_port}'
        if (self.headers.get_all('Host') != [host] or
                self.headers.get('Origin', 'http://' + host) != 'http://' + host):
            return self.send_error(403)
        try:
            url = urlsplit(self.path)
            route = unquote(url.path, errors='strict')
            # Solo la portada admite navegación desde un enlace externo.
            if (self.headers.get('Sec-Fetch-Site', 'none') not in ('none', 'same-origin')
                    and not (route == '/' and self.headers.get('Sec-Fetch-Mode') == 'navigate')):
                return self.send_error(403)
            file = WWW / ('index.html' if route == '/' else route[1:])
            if (url.scheme or url.netloc or not route.startswith('/') or
                    any(part.startswith('.') for part in file.relative_to(WWW).parts)
                    or file.resolve() != file or not file.is_file()):
                return self.send_error(404)
            stream = file.open('rb')
        except (ValueError, OSError, RuntimeError):
            return self.send_error(404)

        with stream:
            size = stream.seek(0, 2)
            header = self.headers.get('Range')
            try:
                start, stop = byte_range(header, size)
            except ValueError:
                self.send_response(416)
                self.send_header('Content-Range', f'bytes */{size}')
                self.send_header('Content-Length', '0')
                self.end_headers()
                return
            mime = mimetypes.guess_type(file.name)[0] or 'application/octet-stream'
            if file.suffix in ('.ly', '.ily'):
                mime = 'text/plain'
            if mime.startswith('text/'):
                mime += '; charset=utf-8'
            self.send_response(206 if header else 200)
            if header:
                self.send_header('Content-Range', f'bytes {start}-{stop - 1}/{size}')
            self.send_header('X-Entre-Cuerdas', IDENTITY)
            self.send_header('Content-Type', mime)
            self.send_header('Content-Length', str(stop - start))
            self.send_header('Accept-Ranges', 'bytes')
            self.end_headers()
            if self.command == 'HEAD':
                return
            stream.seek(start)
            try:
                while stream.tell() < stop:
                    chunk = stream.read(min(stop - stream.tell(), 256 * 1024))
                    if not chunk:
                        break
                    self.wfile.write(chunk)
            except (BrokenPipeError, ConnectionResetError):
                pass  # El reproductor ha cambiado de posición o de pista.

    do_HEAD = do_GET


def already_running(port):
    connection = HTTPConnection(HOST, port, timeout=2)
    try:
        connection.request('HEAD', '/catalog.json')
        result = connection.getresponse()
        return result.status == 200 and result.getheader('X-Entre-Cuerdas') == IDENTITY
    except (OSError, HTTPException):
        return False
    finally:
        connection.close()


def prepare_library(update=False):
    if WWW.resolve() != WWW:
        raise ValueError('La carpeta local no puede ser un enlace simbólico.')
    if update or not (WWW / 'catalog.json').is_file():
        importer = ROOT / 'sites' / 'entre-cuerdas' / 'scripts' / 'sync-library.py'
        subprocess.run([sys.executable, str(importer), '--local'], cwd=ROOT, check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--puerto', type=int, default=8765, help='Puerto local (8765 por defecto)')
    parser.add_argument('--actualizar', action='store_true', help='Regenerar el catálogo local')
    parser.add_argument('--abrir', action='store_true', help='Abrir en el navegador')
    args = parser.parse_args()
    if not 1 <= args.puerto <= 65535:
        parser.error('Elige un puerto entre 1 y 65535.')
    try:
        prepare_library(args.actualizar)
    except ValueError as error:
        parser.error(str(error))
    url = f'http://{HOST}:{args.puerto}/'
    try:
        server = ThreadingHTTPServer((HOST, args.puerto), LibraryHandler)
    except OSError as error:
        if error.errno != errno.EADDRINUSE:
            raise
        if not already_running(args.puerto):
            parser.error('El puerto está ocupado por otro servicio. Elige otro con --puerto.')
        print(f'Entre cuerdas ya está disponible en {url}')
        if args.abrir:
            webbrowser.open(url)
        return
    with server:
        print(f'Entre cuerdas local en {url} · Ctrl+C para cerrar', flush=True)
        if args.abrir:
            webbrowser.open(url)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == '__main__':
    main()
