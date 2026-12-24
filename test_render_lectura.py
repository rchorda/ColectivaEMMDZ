"""Pruebas de la plantilla y las marcas, sin música ni biblioteca de usuario."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from PIL import Image, ImageChops, ImageColor, ImageDraw

import render_doble_sistema as doble
from render_lectura import frame_grid, install, sha256, sidecar, systems_from_page, write_map


class LecturaTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)

    def test_grid(self):
        self.assertEqual(frame_grid([0, 2, 4.65], 6.2), [0, 60, 140, 186])
        for starts in ([.1], [0, .002], [0, 2, 1], [0, 6.2]):
            with self.assertRaises(ValueError):
                frame_grid(starts, 6.2)

    def test_prepare_and_keep(self):
        src, dst = self.folder/'base.mp4', self.folder/'final.mp4'
        src.write_bytes(b'prueba')
        write_map(src, [2, 3.5], 5.2, first=52)
        install(src, dst)
        row = json.loads(sidecar(dst).read_text())
        self.assertEqual((row['first'],row['times'],row['sha256']), (52,[2,3.5],sha256(dst)))
        with self.assertRaises(FileExistsError):
            install(src, dst)
        with self.assertRaises(ValueError):
            write_map(src, [0, 2], 2)
        with self.assertRaises(ValueError):
            write_map(src, [0, 1], 2, labels=['Anacrusa'])

    def test_wide_gap_and_touching_systems(self):
        image = Image.new('RGB', (250, 500), 'white')
        draw = ImageDraw.Draw(image)
        path = self.folder / 'pagina.png'
        regions = [(1, (5,40,245,160), False), (2, (5,340,245,460), False)]
        for center in (100, 400):
            draw.rectangle((8,center-16,240,center+16), 'black')
        with patch('render_lectura.measure_regions', return_value=regions):
            image.save(path)
            lines = list(systems_from_page(1, path, None, [1,2,3]))
            self.assertEqual([line.active.height for line in lines], [33,33])
            draw.line((28,110,28,390), 'black')
            image.save(path)
            with self.assertRaisesRegex(ValueError, 'separación limpia'):
                list(systems_from_page(1, path, None, [1,2,3]))

    def test_position_color_and_repeats(self):
        paper = Image.new('RGB',(1400,225),'white')
        ImageDraw.Draw(paper).rectangle((640,60,780,180),'red')
        gray = paper.convert('L').convert('RGB')
        systems = [doble.System(n+1,n,n+1,paper,gray,{n:(125,0,1100,225)}) for n in (0,1,2)]
        files = doble.reading_frames(systems, self.folder, [0,1,2,1], title='Lectura',
            composer='', part='Violín', labels=['Entrada','Compás 1','Compás 2','Compás 1 · vuelta'],
            hints=['']*4, tempos=['']*4)
        self.assertEqual(len(files),4)
        def panel(n):
            with Image.open(self.folder/files[n]) as image:
                self.assertEqual(image.size,(1920,1080))
                self.assertEqual(image.getpixel((0,0)),ImageColor.getrgb('#133c3b'))
                return image.crop((0,640,1920,992))
        # La tinta del segundo sistema ocupa la misma posición antes y después del cambio de página.
        preview, active = panel(0),panel(1)
        def position(image):
            # Aislar el signo de prueba sin incluir el indicador verde de la izquierda.
            return image.crop((400,0,1500,350)).convert('L').point(lambda i: 255 if i < 130 else 0).getbbox()
        self.assertIsNotNone(position(preview))
        # Al interpolar gris o rojo puede cambiar un píxel de antialiasing.
        for before, after in zip(position(preview),position(active),strict=True):
            self.assertLessEqual(abs(before-after),1)
        self.assertEqual(active.getpixel((960,175)),(255,0,0))
        self.assertIn(ImageColor.getrgb(doble.MINT), {c for _,c in active.getcolors(100000)})
        self.assertIsNone(ImageChops.difference(active,panel(3)).getbbox())


if __name__ == '__main__':
    unittest.main()
