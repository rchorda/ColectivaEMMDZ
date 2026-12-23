"""Comprobaciones del servidor con una biblioteca ficticia y un puerto efímero."""
import tempfile
import threading
import unittest
from http.client import HTTPConnection
from io import StringIO
from pathlib import Path
from unittest.mock import patch

import entre_cuerdas_local as local


class LibraryServerTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(temp.cleanup)
        www = Path(temp.name).resolve() / 'www'
        www.mkdir()
        (www / 'index.html').write_text('Violín', encoding='utf-8')
        (www / 'catalog.json').write_text('{"local":true}')
        (www / 'assets').mkdir()
        for ext in ('mp4', 'wav', 'mp3', 'pdf'):
            (www / 'assets' / f'prueba.{ext}').write_bytes(b'0123456789')
        (www / '.oculto').write_bytes(b'secreto')
        outside = www.parent / 'fuera'
        outside.write_bytes(b'privado')
        (www / 'enlace').symlink_to(outside)
        cls.enterClassContext(patch.object(local, 'WWW', www))
        cls.enterClassContext(patch.object(local.LibraryHandler, 'log_message'))
        server = cls.enterClassContext(local.ThreadingHTTPServer((local.HOST, 0), local.LibraryHandler))
        cls.port = server.server_port
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        cls.addClassCleanup(thread.join)
        cls.addClassCleanup(server.shutdown)

    def request(self, route='/', method='GET', **headers):
        connection = HTTPConnection(local.HOST, self.port, timeout=3)
        try:
            connection.request(method, route, headers=headers)
            response = connection.getresponse()
            return response.status, response.headers, response.read()
        finally:
            connection.close()

    def test_library(self):
        status, headers, body = self.request()
        self.assertEqual((status, body.decode()), (200, 'Violín'))
        self.assertIn('charset=utf-8', headers['Content-Type'])
        self.assertEqual(self.request('/catalog.json?v=2')[2], b'{"local":true}')
        self.assertTrue(local.already_running(self.port))

    def test_second_launch(self):
        argv = ['entre_cuerdas_local.py', '--puerto', str(self.port), '--abrir']
        with patch('sys.argv', argv), patch('webbrowser.open') as browser, patch('builtins.print'):
            local.main()
            browser.assert_called_once_with(f'http://127.0.0.1:{self.port}/')
            browser.reset_mock()
            with patch.object(local, 'HTTPConnection') as other, patch('sys.stderr', new=StringIO()):
                response = other.return_value.getresponse.return_value
                response.status = 200
                response.getheader.return_value = 'otra biblioteca'
                with self.assertRaises(SystemExit):
                    local.main()
                browser.assert_not_called()

    def test_media(self):
        for ext in ('mp4', 'wav', 'mp3', 'pdf'):
            route = f'/assets/prueba.{ext}'
            status, headers, body = self.request(route, 'HEAD')
            self.assertEqual((status, headers['Content-Length'], body), (200, '10', b''))
            for value, start, end in [('0-1', 0, 1), ('7-', 7, 9), ('-2', 8, 9), ('8-15', 8, 9)]:
                status, headers, body = self.request(route, Range='bytes=' + value)
                self.assertEqual((status, body), (206, b'0123456789'[start:end+1]))
                self.assertEqual(int(headers['Content-Length']), end - start + 1)
                self.assertEqual(headers['Content-Range'], f'bytes {start}-{end}/10')
            for invalid in ('10-', '5-4', '-0', '-', 'a-b', '0-1,4-5'):
                status, headers, body = self.request(route, Range='bytes=' + invalid)
                self.assertEqual((status, headers['Content-Range'], body), (416, 'bytes */10', b''))

    def test_isolation(self):
        for route in ('/assets/', '/.oculto', '/%2eoculto', '/enlace', '/../fuera',
                      '/%2e%2e%2ffuera', '/assets/%2e%2e/index.html', '/x%00'):
            self.assertEqual(self.request(route)[0], 404, route)
        for headers in ({'Host': 'example.org'}, {'Origin': 'https://example.org'},
                        {'Sec-Fetch-Site': 'cross-site'}, {'Sec-Fetch-Site': 'same-site'}):
            self.assertEqual(self.request('/catalog.json', **headers)[0], 403)
        navigation = {'Sec-Fetch-Site': 'cross-site', 'Sec-Fetch-Mode': 'navigate'}
        self.assertEqual(self.request('/', **navigation)[0], 200)
        self.assertEqual(self.request('/assets/prueba.mp3', **navigation)[0], 403)


if __name__ == '__main__':
    unittest.main()
