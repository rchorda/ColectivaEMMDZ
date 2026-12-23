#!/usr/bin/env python3
"""Preparar, cerrar y evaluar dos transcripciones de oído. No decide las notas."""
import argparse
import csv
import hashlib
import json
import re
import shutil
import subprocess as sp
import tempfile
from collections import Counter, defaultdict, deque
from datetime import datetime, timezone
from fractions import Fraction as F
from pathlib import Path

ETAPAS = ('01_escucha_A', '02_escucha_B', '03_consenso')
CIERRE = 'cierre.json'


def exigir(condicion, mensaje):
    if not condicion:
        raise ValueError(mensaje)


def fecha():
    return datetime.now(timezone.utc).isoformat(timespec='seconds')


def huella(f):
    with f.open('rb') as lector:
        h = hashlib.sha256()
        for bloque in iter(lambda: lector.read(1024 * 1024), b''):
            h.update(bloque)
        return h.hexdigest()


def json_nuevo(f, datos):
    with f.open('x', encoding='utf-8') as out:
        json.dump(datos, out, ensure_ascii=False, indent=2)
        out.write('\n')


def leer(f):
    return json.loads(f.read_text(encoding='utf-8'))


def inventario(p):
    archivos = sorted(p.rglob('*'))
    exigir(not any(f.is_symlink() for f in archivos), 'Las fuentes deben ser ficheros locales sin enlaces')
    return {f.relative_to(p).as_posix(): huella(f) for f in archivos
            if f.is_file() and f != p / CIERRE and f.name != '.DS_Store'}


def verificar(base, etapa):
    p = base / ETAPAS[etapa - 1]
    firma = p / CIERRE
    exigir(firma.exists(), f'Antes hay que cerrar {p.name}')
    exigir(huella(firma) == (base / (p.name + '.sha256')).read_text().strip(),
           f'Cambió el cierre de {p.name}')
    exigir(leer(firma)['archivos'] == inventario(p), f'Cambió una entrada o una entrega cerrada en {p.name}')
    return p


def preparar_entrada(base, p):
    contenido = inventario(p)
    meta = base / (p.name + '.json')
    json_nuevo(meta, contenido)
    for f in contenido:
        (p / f).chmod(0o444)


def iniciar(a):
    """Preparar dos copias idénticas y anónimas de la toma autorizada."""
    exigir(a.audio.is_file(), 'Falta el audio autorizado')
    exigir(not a.caso.exists(), 'Elige una carpeta nueva para cada prueba')
    exigir(all(c.strip() for c in (a.credito, a.origen, a.uso)), 'Documenta crédito, origen y uso')
    exigir(a.inicio >= 0 and (a.fin is None or a.fin > a.inicio), 'Intervalo de escucha inválido')
    voces = [v.strip() for v in a.voces.split(',')]
    exigir(all(voces) and 'Total' not in voces and len(set(voces)) == len(voces)
           and not any('\n' in v for v in voces), 'Identifica cada voz por separado')
    a.caso.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=a.caso.parent) as tmp:
        base = Path(tmp) / 'caso'
        p = base / ETAPAS[0]
        p.mkdir(parents=True)
        salida = p / 'audio.wav'
        cmd = ['ffmpeg', '-nostdin', '-v', 'error', '-n', '-i', a.audio.resolve(),
               '-ss', str(a.inicio)]
        if a.fin is not None:
            cmd += ['-t', str(a.fin - a.inicio)]
        sp.run(cmd + ['-map', '0:a:0', '-map_metadata', '-1', '-map_chapters', '-1',
                      '-vn', '-c:a', 'pcm_s24le', salida], check=True)
        exigir(salida.stat().st_size > 256, 'No hay sonido en el intervalo seleccionado')
        dur = float(sp.check_output(['ffprobe','-v','error','-show_entries','format=duration',
                                     '-of','csv=p=0',salida], text=True))
        exigir(a.fin is None or abs(dur - (a.fin - a.inicio)) < .02,
               'El intervalo rebasa el audio disponible')
        (p / 'voces.txt').write_text('\n'.join(voces) + '\n', encoding='utf-8')
        q = base / ETAPAS[1]
        q.mkdir()
        for nombre in ('audio.wav', 'voces.txt'):
            shutil.copyfile(p / nombre, q / nombre)
        for etapa in (p, q):
            preparar_entrada(base, etapa)
        exigir(inventario(p) == inventario(q), 'Las entradas no son idénticas')
        base.chmod(0o700)
        json_nuevo(base / 'ficha.json', dict(utc=fecha(), credito=a.credito, origen=a.origen, uso=a.uso,
                   sha256_audio=huella(a.audio), inicio=a.inicio, fin=a.inicio + dur, voces=voces,
                   criterios=['voz, posición en negras y altura MIDI', 'los tres campos y duración en negras']))
        base.rename(a.caso)
    for nombre in ETAPAS[:2]:
        print('Paquete independiente', a.caso / nombre)


def eventos(midi, n):
    """Una pista LilyPond por voz. Conserva acordes, repeticiones y silencios."""
    s = sp.check_output(['lilymidi', '--pretty', midi], text=True)
    division = re.search(r'Divisions:\s+(\d+) per whole note', s)
    exigir(division, 'Revisa la versión de lilymidi y las divisiones del archivo')
    d = int(division[1])
    tracks = re.split(r'^Track \d+:', s, flags=re.MULTILINE)[1:]
    exigir(len(tracks) == n + 1 and 'Note on:' not in tracks[0], 'Se requiere una pista por voz y la de tempo')
    notas = []
    for voz, track in enumerate(tracks[1:], 1):
        abiertas = defaultdict(deque)
        cantidad = len(notas)
        for linea in track.splitlines():
            if m := re.search(r'Time (\d+):', linea):
                t = F(4 * int(m[1]), d)
            if ev := re.search(r'Note (on|off): Channel (\d+), [^(]+\((\d+)\)(?:@(\d+))?', linea):
                altura = int(ev[3])
                q = abiertas[ev[2], altura]
                if ev[1] == 'on' and ev[4] != '0':
                    q.append(t)
                else:
                    exigir(q and t > q[0], 'Fin de nota sin inicio o duración nula')
                    comienzo = q.popleft()
                    notas.append((voz, comienzo, altura, t - comienzo))
        exigir(not any(abiertas.values()), 'Hay notas sin cerrar')
        exigir(len(notas) - cantidad == track.count('Note on:'),
               'No se pudieron leer todos los ataques de la pista')
    # Una parte puede quedar en blanco si no se oye con seguridad.
    return sorted(notas)


def escribir_notas(ruta, notas):
    with ruta.open('x', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(('voz','inicio','midi','duracion'))
        w.writerows(notas)


def cerrar(a):
    """Compilar una escucha o el consenso y registrar las huellas de la entrega."""
    base = a.caso
    etapa = {'A': 1, 'B': 2, 'consenso': 3}[a.etapa]
    if etapa == 3:
        verificar_par(base)
    exigir(not (base / 'evaluacion.json').exists(), 'La evaluación ya ha comenzado')
    p = base / ETAPAS[etapa - 1]
    sello = base / (p.name + '.sha256')
    exigir(not (p / CIERRE).exists() and not sello.exists(), 'La etapa ya está cerrada')
    exigir(not p.is_symlink() and not any(f.is_symlink() for f in p.rglob('*')),
           'La etapa contiene enlaces simbólicos')
    entradas = leer(base / (p.name + '.json'))
    exigir(all(huella(p / f) == h for f, h in entradas.items()), 'Han cambiado las entradas de la escucha')
    n = len((p / 'voces.txt').read_text(encoding='utf-8').splitlines())
    src = (p / 'partitura.ly').read_text(encoding='utf-8')
    exigir((p / 'escucha.md').read_text(encoding='utf-8').strip(), 'Documenta las dudas y decisiones')
    exigir(not re.search(r'\\include\b',src), 'Entrega una fuente autónoma, sin inclusiones externas')
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        informes = []
        def compilar(texto, nombre):
            (tmp / (nombre + '.ly')).write_text(texto,encoding='utf-8')
            r = sp.run(['lilypond','-dno-point-and-click', nombre+'.ly'],cwd=tmp,
                       stdout=sp.PIPE,stderr=sp.STDOUT,text=True)
            informes.append(r.stdout)
            exigir(r.returncode == 0, r.stdout)
            return eventos(tmp / (nombre + '.midi'), n)
        notas = compilar(src,'partitura')
        if r"\removeWithTag #'papel" in src:
            # La rama para imprimir lleva la figura completa y la de reproducción puede acortarla.
            impresas = compilar(src.replace(r"\removeWithTag #'papel",r"\removeWithTag #'midi"),'figuras')
            exigir([e[:3] for e in impresas] == [e[:3] for e in notas],
                   'Los ataques de la rama impresa y la audible difieren')
            notas = impresas
        (tmp / 'partitura.log').write_text('\n'.join(informes), encoding='utf-8')
        escribir_notas(tmp / 'eventos.csv', notas)
        archivos = ['partitura.pdf','partitura.midi','partitura.log','eventos.csv']
        exigir(all((tmp / f).is_file() for f in archivos), 'Falta una salida de LilyPond')
        for f in archivos:
            shutil.copyfile(tmp / f,p / f)
    if re.search(r'warning:|advertencia:|aviso:', '\n'.join(informes), re.I):
        print('Hay avisos de LilyPond. Revisa partitura.log antes de interpretar el resultado.')
    json_nuevo(p / CIERRE, dict(utc=fecha(), etapa=etapa, archivos=inventario(p)))
    with sello.open('x') as out:
        out.write(huella(p / CIERRE) + '\n')
    verificar(base, etapa)
    print('Entrega cerrada', p, '·', len(notas), 'ataques')


def csv_notas(ruta, n):
    with ruta.open(encoding='utf-8-sig',newline='') as fp:
        filas = csv.DictReader(fp)
        exigir(filas.fieldnames == ['voz', 'inicio', 'midi', 'duracion'], 'Cabecera CSV inválida')
        notas = [(int(r['voz']), F(r['inicio']), int(r['midi']), F(r['duracion'])) for r in filas]
    exigir(all(1 <= v <= n and t >= 0 and 0 <= h <= 127 and d > 0 for v, t, h, d in notas),
           'Revisa voces, posiciones, alturas y duraciones de la tabla')
    return notas


def verificar_par(base):
    uno, dos = (verificar(base, i) for i in (1, 2))
    for f in ('audio.wav', 'voces.txt'):
        exigir(huella(uno / f) == huella(dos / f), 'Entradas distintas entre las escuchas')
    return uno, dos


def consolidar(a):
    """Reunir copias de las dos lecturas cerradas para contrastarlas con el sonido."""
    base = a.caso
    uno, dos = verificar_par(base)
    exigir(not (base / 'evaluacion.json').exists(), 'No se puede iniciar consenso tras la evaluación')
    carpeta = base / ETAPAS[2]
    exigir(not carpeta.exists(), 'Ya existe la carpeta de consenso')
    with tempfile.TemporaryDirectory(dir=base) as tmp:
        paquete = Path(tmp) / ETAPAS[2]
        paquete.mkdir()
        for f in ('audio.wav', 'voces.txt'):
            shutil.copyfile(uno / f, paquete / f)
        for letra, origen in [('A', uno), ('B', dos)]:
            (paquete / letra).mkdir()
            for f in ('partitura.ly', 'escucha.md', 'eventos.csv'):
                shutil.copyfile(origen / f, paquete / letra / f)
        paquete.rename(carpeta)
    preparar_entrada(base, carpeta)
    print('Contrastar con el sonido y conservar las incertidumbres en', carpeta)


def candidatas(base):
    a, b = verificar_par(base)
    partes = {'A': a, 'B': b}
    if (base / ETAPAS[2]).exists() or (base / (ETAPAS[2]+'.json')).exists():
        partes['consenso'] = verificar(base, 3)
    return partes


def bloqueo(a):
    """Fijar todos los resultados antes de abrir o preparar la tabla de la edición."""
    partes = candidatas(a.caso)
    sellos = {k: huella(p / CIERRE) for k, p in partes.items()}
    f = a.caso / 'evaluacion.json'
    if f.exists():
        exigir(leer(f)['cierres'] == sellos, 'Los cierres ya no coinciden con la evaluación')
    else:
        json_nuevo(f, dict(utc=fecha(), cierres=sellos))
    print('Versiones definitivas verificadas', ', '.join(partes))
    return partes


def puntos(ref, pred):
    n, p, k = ref.total(), pred.total(), (ref & pred).total()
    return dict(escritos=n, propuestas=p, aciertos=k, faltan=n-k, sobran=p-k,
                cobertura=k/n if n else None, precision=k/p if p else None,
                f1=2*k/(n+p) if n+p else None)


def cotejar(series, voces):
    informe = {}
    for clave, campos in [('ataques', 3), ('con_duracion', 4)]:
        tabla = {}
        for i, nombre in enumerate(['Total', *voces]):
            datos = {k: Counter(nota[:campos] for nota in notas if i == 0 or nota[0] == i)
                     for k, notas in series.items()}
            a, b = datos['A'], datos['B']
            resumen = dict(comunes=(a & b).total(), solo_A=(a-b).total(), solo_B=(b-a).total())
            if 'previa' in datos:
                anterior = datos['previa']
                for version in ('A', 'B', 'consenso'):
                    if version in datos:
                        propuesta = datos[version]
                        resumen[version] = dict(comunes_con_previa=(anterior & propuesta).total(),
                                                solo_previa=(anterior - propuesta).total(),
                                                solo_propuesta=(propuesta - anterior).total())
            if 'referencia' in datos:
                r = datos['referencia']
                for version in ('A', 'B', 'consenso'):
                    if version in datos:
                        resumen[version] = puntos(r, datos[version])
                resumen.update(aciertos_comunes=(r & a & b).total(),
                               aciertos_solo_A=((a & r)-(b & r)).total(),
                               aciertos_solo_B=((b & r)-(a & r)).total())
            tabla[nombre] = resumen
        informe[clave] = tabla
    return informe


def evaluar(a):
    """Comparar A y B y, si existen, el consenso y la tabla externa."""
    exigir((a.caso / 'evaluacion.json').is_file(), 'Ejecuta bloquear antes de consultar la edición')
    partes = bloqueo(a)
    voces = (partes['A'] / 'voces.txt').read_text(encoding='utf-8').splitlines()
    series = {k: csv_notas(p / 'eventos.csv', len(voces)) for k, p in partes.items()}
    nombre = 'con_referencia' if a.referencia else ('con_version_previa' if a.previa else 'sin_referencia')
    salida = a.caso / ('04_' + nombre)
    exigir(not salida.exists(), 'Ya existe este informe. No se sobrescribe')
    info = dict(utc=fecha(), voces=voces, modo=nombre)
    # Solo se toca la fuente de contraste tras verificar de nuevo todas las entregas.
    if a.referencia or a.previa:
        ruta = a.referencia or a.previa
        exigir(not any(ruta.resolve().is_relative_to(p.resolve())
                       or ruta.samefile(p / 'eventos.csv') or ruta.samefile(p / 'partitura.midi')
                       for p in partes.values()),
               'Usa una fuente de contraste ajena a las escuchas y al consenso')
        fuente = 'referencia' if a.referencia else 'previa'
        formato = ruta.suffix.lower()
        exigir(formato in ('.csv', '.mid', '.midi'), 'Usa un CSV o un MIDI de LilyPond')
        lector = csv_notas if formato == '.csv' else eventos
        series[fuente] = lector(ruta, len(voces))
        exigir(series[fuente], 'La tabla de contraste está vacía')
        info['fuente'] = dict(nombre=ruta.name, sha256=huella(ruta))
    if not a.referencia:
        info['estado'] = 'Sin referencia independiente. Las coincidencias no son aciertos comprobados.'
    info.update(cotejar(series, voces))
    contadores = {k: Counter(v) for k, v in series.items()}
    with tempfile.TemporaryDirectory(dir=a.caso) as tmp:
        p = Path(tmp) / nombre
        p.mkdir()
        json_nuevo(p / 'resultado.json', info)
        if a.referencia or a.previa:
            escribir_notas(p / (fuente + '.csv'), series[fuente])
        with (p / 'comparacion.csv').open('x', encoding='utf-8', newline='') as f:
            w = csv.writer(f)
            w.writerow(['voz', 'inicio', 'midi', 'duracion', *series])
            for nota in sorted(set().union(*contadores.values())):
                w.writerow([*nota, *[c[nota] for c in contadores.values()]])
        p.rename(salida)
    print(info.get('estado', 'Evaluación de las entregas cerradas'), salida)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='orden', required=True)
    for cmd, fn in [('iniciar', iniciar), ('cerrar', cerrar), ('consenso', consolidar),
                    ('bloquear', bloqueo), ('evaluar', evaluar)]:
        op = sub.add_parser(cmd, help=fn.__doc__)
        op.add_argument('caso', type=Path)
        op.set_defaults(func=fn)
        if cmd == 'iniciar':
            op.add_argument('audio', type=Path)
            for k in ('voces', 'credito', 'origen', 'uso'):
                op.add_argument('--'+k, required=True)
            op.add_argument('--inicio', type=float, default=0)
            op.add_argument('--fin', type=float)
        if cmd == 'cerrar':
            op.add_argument('etapa', choices=('A', 'B', 'consenso'))
        if cmd == 'evaluar':
            grupo = op.add_mutually_exclusive_group()
            grupo.add_argument('--referencia', type=Path, help='CSV o MIDI de una edición independiente')
            grupo.add_argument('--previa', type=Path, help='CSV o MIDI de una versión de trabajo sin validar')
    a = parser.parse_args()
    try:
        a.func(a)
    except (ValueError, OSError, sp.CalledProcessError, KeyError, ZeroDivisionError, TypeError) as err:
        parser.error(str(err))


if __name__ == '__main__':
    main()
