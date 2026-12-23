"""Pruebas con direcciones de bucle local, sin abrir la biblioteca a la red."""
import ipaddress
import tempfile
import threading
import unittest
from http.client import HTTPConnection
from pathlib import Path
from unittest.mock import patch

import entre_cuerdas_local as local
import entre_cuerdas_wifi as wifi


class WifiTest(unittest.TestCase):
    def setUp(self):
        root = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        www = root / 'www'
        www.mkdir()
        (www / 'index.html').write_bytes(b'prueba')
        (www / 'video.mp4').write_bytes(b'0123456789')
        self.enterContext(patch.object(local, 'WWW', www))
        self.session = wifi.Session(ipaddress.ip_interface('127.0.0.1/24'))
        self.session.activate()

    def serve(self, server_class, handler):
        server = self.enterContext(server_class((local.HOST, 0), handler))
        server.session = self.session
        thread = threading.Thread(target=server.serve_forever, args=(.03,), daemon=True)
        thread.start()
        self.addCleanup(thread.join)
        self.addCleanup(server.shutdown)
        return server

    def request(self, server, path, method='GET', **headers):
        client = HTTPConnection(local.HOST, server.server_port, timeout=2)
        try:
            client.request(method, path, headers=headers)
            response = client.getresponse()
            return response.status, response.read()
        finally:
            client.close()

    def test_mask_and_private_address(self):
        lan = wifi.network_for('inet 192.168.3.20 netmask 0xfffffe00 broadcast 192.168.3.255')
        self.assertEqual(str(lan), '192.168.3.20/23')
        for config in ('', 'inet 203.0.113.1 netmask 0xffffff00',
                       'inet 192.168.2.3 netmask 0xff000000', 'inet 169.254.1.1 netmask 0xffff0000'):
            self.assertIsNone(wifi.network_for(config))

    def test_wifi_before_wired_and_skip_vpn(self):
        ports = 'Hardware Port: Wi-Fi\nDevice: en2\n'
        default = '  interface: en4\n'
        address = 'inet 10.1.2.3 netmask 0xffffff00'
        with patch.object(wifi.subprocess, 'run') as command:
            def outputs(*texts):
                command.side_effect = [wifi.subprocess.CompletedProcess([], 0, stdout=t) for t in texts]
            outputs(ports, default, address)
            self.assertEqual(str(wifi.mac_network()), '10.1.2.3/24')
            self.assertEqual(command.call_args.args[0][-1], 'en2')
            outputs(ports, default, '', address)
            self.assertEqual(str(wifi.mac_network()), '10.1.2.3/24')
            self.assertEqual(command.call_args.args[0][-1], 'en4')
            outputs(ports, '  interface: utun3\n', '')
            with self.assertRaises(ValueError):
                wifi.mac_network()

    def test_network(self):
        server = self.serve(wifi.NetworkServer, wifi.NetworkHandler)
        link = self.session.path
        self.assertFalse(server.verify_request(None, ('192.168.1.20', 45712)))
        self.assertEqual(self.request(server, link), (200, b'prueba'))
        self.assertEqual(self.request(server, link + 'video.mp4', Range='bytes=1-3'), (206, b'123'))
        for path in ('/', '/video.mp4', link + '%2e%2e/wifi-sesion', self.session.panel_path):
            self.assertEqual(self.request(server, path)[0], 404)
        self.assertEqual(self.request(server, link, Host='example.org')[0], 403)
        self.assertEqual(self.request(server, link, Origin='http://example.org')[0], 403)
        self.session.expires = 1
        self.assertEqual(self.request(server, link + 'video.mp4', 'HEAD')[0], 404)

    def test_new_session(self):
        second = wifi.Session(self.session.interface)
        second.activate()
        self.assertTrue(second.active())
        self.assertFalse(self.session.active())
        self.assertNotEqual(second.url, self.session.url)
        self.assertNotIn(second.path, second.marker.read_text())

    def test_close_only_from_panel(self):
        panel = self.serve(wifi.ThreadingHTTPServer, wifi.PanelHandler)
        panel.page = b'QR'
        path = self.session.panel_path
        self.assertEqual(self.request(panel, path), (200, b'QR'))
        self.assertEqual(self.request(panel, self.session.path, 'POST')[0], 404)
        self.assertEqual(self.request(panel, path, 'POST', Origin='http://example.org')[0], 404)
        self.assertTrue(self.session.active())
        origin = f'http://{local.HOST}:{panel.server_port}'
        self.assertEqual(self.request(panel, path, 'POST', Origin=origin)[0], 200)
        self.assertFalse(self.session.active())

    def test_open_panel_on_mac(self):
        def display(url):
            self.assertTrue(url.startswith('http://127.0.0.1:'))
            self.assertTrue(url.endswith(self.session.panel_path))
            self.assertNotIn(self.session.path, url)
            self.session.stopped = True

        with (patch.object(wifi, 'PORT', 0), patch('builtins.print'),
              patch.object(wifi, 'qr_png', return_value=b'qr') as generate,
              patch.object(wifi.webbrowser, 'open', side_effect=display) as browser):
            wifi.run(self.session)
            generate.assert_called_once_with(self.session.url)
            browser.assert_called_once()


if __name__ == '__main__':
    unittest.main()
