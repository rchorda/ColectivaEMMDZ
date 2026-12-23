#!/usr/bin/env python3
"""Prueba de integración del flujo. Los datos artificiales solo ejercitan el proceso."""
import json
import subprocess
import sys
import tempfile
import unittest
import wave
from pathlib import Path


class PruebaFlujo(unittest.TestCase):
    def setUp(self):
        temporal = tempfile.TemporaryDirectory()
        self.addCleanup(temporal.cleanup)
        self.raiz = Path(temporal.name)
        self.caso = self.raiz / 'caso'
        self.tabla = self.raiz / 'externa.csv'

    def ejecutar(self, orden, *opciones, fallo=None):
        cmd = [sys.executable, '-B', Path(__file__).with_name('flujo.py'), orden, self.caso, *opciones]
        r = subprocess.run(cmd, capture_output=True, text=True)
        if fallo:
            self.assertNotEqual(r.returncode, 0)
            self.assertIn(fallo, r.stderr)
        else:
            self.assertEqual(r.returncode, 0, r.stderr)

    def entrega(self, p, notas):
        texto = r'''\version "2.24.4"
\language "espanol"
\score {
  <<
    \new Staff \absolute { \time 4/4 NOTAS | }
    \new Staff \absolute { mi'1 | }
    \new Staff \absolute { \clef alto s1 | }
    \new Staff \absolute { \clef bass do2 do2 | }
  >>
  \layout { }
  \midi { }
}
'''.replace('NOTAS', notas)
        (p / 'partitura.ly').write_text(texto, encoding='utf-8')
        (p / 'escucha.md').write_text('Prueba. Viola sin resolver en c. 1.', encoding='utf-8')

    def test_ciclo(self):
        wav = self.raiz / 'ejemplo.wav'
        with wave.open(str(wav), 'wb') as audio:
            audio.setparams((1, 2, 8000, 0, 'NONE', ''))
            audio.writeframes(b'\x00\x00' * 8000)
        self.ejecutar('iniciar', wav, '--voces', 'Violín I,Violín II,Viola,Chelo',
                      '--credito', 'Prueba', '--origen', 'Interno', '--uso', 'Prueba local')
        a, b = self.caso / '01_escucha_A', self.caso / '02_escucha_B'
        for p in (a, b):
            self.assertEqual({x.name for x in p.iterdir()}, {'audio.wav', 'voces.txt'})
        for f in a.iterdir():
            self.assertEqual(f.read_bytes(), (b / f.name).read_bytes())
        self.ejecutar('evaluar', '--referencia', self.tabla, fallo='Ejecuta bloquear')
        self.entrega(b, "do''4 sib'4 la'2")
        self.ejecutar('cerrar', 'B')
        self.ejecutar('cerrar', 'B', fallo='ya está cerrada')
        self.ejecutar('consenso', fallo='Antes hay que cerrar')
        self.ejecutar('bloquear', fallo='Antes hay que cerrar')
        self.entrega(a, "do''2 la'2")
        self.ejecutar('cerrar', 'A')
        self.ejecutar('consenso')
        self.ejecutar('bloquear', fallo='Antes hay que cerrar')
        self.entrega(self.caso / '03_consenso', "do''4 si'4 la'2")
        self.ejecutar('cerrar', 'consenso')
        self.ejecutar('bloquear')
        self.ejecutar('consenso', fallo='tras la evaluación')
        self.ejecutar('evaluar', '--referencia', a / 'eventos.csv', fallo='ajena')
        self.tabla.write_text('voz,inicio,midi,duracion\n1,0,72,1\n1,1,71,1\n1,2,69,2\n'
                              '2,0,64,4\n3,0,55,4\n4,0,48,2\n4,2,48,2\n', encoding='utf-8')
        self.ejecutar('evaluar')
        self.ejecutar('evaluar', '--previa', self.tabla)
        self.ejecutar('evaluar', '--referencia', self.tabla)

        def resultado(modo):
            return json.loads((self.caso / ('04_' + modo) / 'resultado.json').read_text(encoding='utf-8'))

        for modo in ('sin_referencia', 'con_version_previa'):
            for criterio in ('ataques', 'con_duracion'):
                for fila in resultado(modo)[criterio].values():
                    self.assertNotIn('aciertos_comunes', fila)
                    for version in ('A', 'B', 'consenso'):
                        self.assertNotIn('aciertos', fila.get(version, {}))
        self.assertEqual(resultado('con_version_previa')['ataques']['Total']['B']['solo_propuesta'], 1)
        ref = resultado('con_referencia')
        self.assertEqual(ref['ataques']['Total']['A']['aciertos'], 5)
        self.assertEqual(ref['con_duracion']['Total']['A']['aciertos'], 4)
        self.assertEqual(ref['ataques']['Total']['B']['sobran'], 1)
        self.assertEqual(ref['con_duracion']['Total']['consenso']['aciertos'], 6)
        self.assertEqual(ref['ataques']['Viola']['consenso']['faltan'], 1)
        self.ejecutar('evaluar', fallo='No se sobrescribe')
        (a / 'partitura.ly').write_text('alterada', encoding='utf-8')
        self.ejecutar('evaluar', fallo='Cambió una entrada')


if __name__ == '__main__':
    unittest.main()
