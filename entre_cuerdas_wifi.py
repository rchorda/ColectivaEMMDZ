#!/usr/bin/env python3
"""Acceso temporal a Entre cuerdas desde la red privada del Mac."""
import argparse
import base64
import errno
import ipaddress
import os
import re
import secrets
import selectors
import subprocess
import sys
import tempfile
import time
import webbrowser
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import entre_cuerdas_local as local


PORT = 8766
DAY = 24 * 60 * 60
PRIVATE = tuple(map(ipaddress.ip_network, ('10.0.0.0/8', '172.16.0.0/12', '192.168.0.0/16')))


def network_for(config):
    """Escoge una IPv4 privada con su máscara real, nunca una dirección de enlace global."""
    for ip, mask in re.findall(r'\binet ([\d.]+) netmask (0x[\da-fA-F]+)', config):
        interface = ipaddress.IPv4Interface(f'{ip}/{ipaddress.IPv4Address(int(mask, 16))}')
        if any(interface.network.subnet_of(block) for block in PRIVATE):
            return interface
    return None


def mac_network():
    def output(*cmd):
        return subprocess.run(cmd, capture_output=True, text=True, timeout=5).stdout

    ports = output('/usr/sbin/networksetup', '-listallhardwareports')
    candidates = re.findall(r'(?:Wi-Fi|AirPort)[^\n]*\n[^\n]*\b(en\d+)\b', ports)
    # El Mac puede estar conectado al router por cable y la tableta por wifi.
    route = output('/sbin/route', '-n', 'get', 'default')
    candidates += re.findall(r'interface:\s*(en\d+)\b', route)
    for device in dict.fromkeys(candidates):
        interface = network_for(output('/sbin/ifconfig', device))
        if interface:
            return interface
    raise ValueError('Conecta el Mac a una red wifi o Ethernet con IPv4 privada y vuelve a abrir el lanzador.')


def qr_png(url):
    result = subprocess.run(['/usr/bin/swift', str(local.ROOT / 'entre_cuerdas_qr.swift')],
                            input=(url + '\n').encode(), capture_output=True, timeout=120)
    if result.returncode or not result.stdout.startswith(b'\x89PNG\r\n\x1a\n'):
        raise ValueError('No se pudo generar el QR. Comprueba que Swift esté instalado en el Mac.')
    return result.stdout


class Session:
    def __init__(self, interface):
        self.interface = interface
        self.path = '/' + secrets.token_urlsafe(24) + '/'
        self.url = f'http://{interface.ip}:{PORT}{self.path}'
        self.panel_path = '/' + secrets.token_urlsafe(24) + '/'
        self.marker = local.WWW.parent / 'wifi-sesion'
        self.expires = 0
        self.stopped = False

    def activate(self):
        # Solo se guarda el número del proceso, nunca la clave del enlace.
        # Sustituir la marca cierra el lanzador anterior sin enviar señales a otros procesos.
        with tempfile.NamedTemporaryFile(dir=self.marker.parent, delete=False) as handle:
            handle.write(str(os.getpid()).encode())
            self.stamp = os.fstat(handle.fileno())
        os.replace(handle.name, self.marker)
        self.expires = time.time() + DAY

    def active(self):
        try:
            return (not self.stopped and time.time() < self.expires
                    and os.path.samestat(self.stamp, self.marker.lstat()))
        except OSError:
            return False


class NetworkHandler(local.LibraryHandler):
    def log_message(self, *args):
        pass  # Las rutas contienen la clave de esta sesión.

    def do_GET(self):
        session = self.server.session
        if not session.active() or not self.path.startswith(session.path):
            return self.send_error(404)
        self.path = self.path[len(session.path) - 1:]
        if self.path.startswith('//'):
            return self.send_error(400)
        super().do_GET()

    do_HEAD = do_GET


class NetworkServer(ThreadingHTTPServer):
    def verify_request(self, request, address):
        return ipaddress.ip_address(address[0]) in self.session.interface.network


class PanelHandler(BaseHTTPRequestHandler):
    """El QR y el botón de cierre solo se sirven a este Mac."""
    def log_message(self, *args):
        pass

    def valid(self):
        host = f'{local.HOST}:{self.server.server_port}'
        return (self.path == self.server.session.panel_path
                and self.headers.get_all('Host') == [host]
                and self.headers.get('Origin', 'http://' + host) == 'http://' + host)

    def reply(self, body):
        self.send_response(200)
        self.send_header('Content-Type', 'text/html; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Cache-Control', 'no-store')
        # El POST de cierre necesita el origen del panel. No se envía al enlace wifi.
        self.send_header('Referrer-Policy', 'same-origin')
        self.send_header('Content-Security-Policy', "default-src 'none'; img-src data:; "
                         "style-src 'unsafe-inline'; frame-ancestors 'none'; form-action 'self'")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if not self.valid() or not self.server.session.active():
            return self.send_error(404)
        self.reply(self.server.page)

    def do_POST(self):
        if not self.valid():
            return self.send_error(404)
        self.server.session.stopped = True
        self.reply('<meta charset="utf-8"><title>Entre cuerdas</title><h1>Acceso wifi cerrado</h1>'
                   '<p>El enlace y el QR ya no funcionan. Puedes cerrar esta pestaña.</p>'.encode())


def bind_library(session):
    # Si hay una sesión anterior, dale tiempo a ver la nueva marca y liberar el puerto.
    for attempt in range(21):
        if not session.active():
            raise ValueError('Ya se ha abierto una sesión más reciente.')
        try:
            server = NetworkServer((str(session.interface.ip), PORT), NetworkHandler)
            server.session = session
            return server
        except OSError as error:
            if error.errno != errno.EADDRINUSE:
                raise
            if attempt == 20:
                raise ValueError(f'El puerto {PORT} está ocupado. No se ha abierto el acceso wifi.') from error
            time.sleep(0.1)


def run(session, show=True):
    print('Preparando el código QR en este Mac…', flush=True)
    png = qr_png(session.url)
    template = (local.ROOT / 'entre_cuerdas_wifi.html').read_text(encoding='utf-8')
    session.activate()
    with bind_library(session) as library, ThreadingHTTPServer((local.HOST, 0), PanelHandler) as panel:
        panel.session = session
        expiry = datetime.fromtimestamp(session.expires).strftime('%d/%m/%Y · %H:%M')
        panel.page = (template.replace('@@URL@@', session.url).replace('@@EXPIRY@@', expiry)
                      .replace('@@PNG@@', base64.b64encode(png).decode()).encode())
        panel_url = f'http://{local.HOST}:{panel.server_port}{session.panel_path}'
        print(f'Entre cuerdas · Acceso wifi hasta el {expiry}')
        print('Abre este panel en el Mac para ver el QR y el enlace privado.')
        print(panel_url, flush=True)
        print('Mantén el Mac despierto y esta ventana abierta. Pulsa Ctrl+C para cerrar.', flush=True)
        if show:
            webbrowser.open(panel_url)
        with selectors.DefaultSelector() as selector:
            for server in (library, panel):
                server.timeout = 0
                selector.register(server, selectors.EVENT_READ)
            while session.active():
                for key, _ in selector.select(timeout=0.4):
                    key.fileobj.handle_request()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--actualizar', action='store_true', help='Regenerar la biblioteca antes de abrirla')
    parser.add_argument('--sin-abrir', action='store_true', help='Mostrar la dirección del panel en Terminal')
    args = parser.parse_args()
    try:
        local.prepare_library(args.actualizar)
        run(Session(mac_network()), not args.sin_abrir)
    except KeyboardInterrupt:
        pass
    except (ValueError, OSError, subprocess.SubprocessError) as error:
        sys.exit(f'Entre cuerdas · {error}')
    print('\nSesión wifi finalizada. El enlace de esta sesión ya no funciona.')


if __name__ == '__main__':
    main()
