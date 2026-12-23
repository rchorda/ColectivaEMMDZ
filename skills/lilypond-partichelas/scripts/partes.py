#!/usr/bin/env python3
"""Genera ediciones privadas desde un .ily de confianza y la ficha JSON del renderizador.

El campo general identifica el nombre base de la general. Cada parte añade
instrumento (nombre MIDI de LilyPond), sonido (expresión a sonido real si hay
transposición) y, opcionalmente, breve y nota. Para piano se mantiene la
izquierda en sonido real. El tempo del MIDI se ajusta por compás, con inicio
musical en el tiempo cero del MIDI. Los WAV conservan el margen inicial y el
final de la grabación. Para usar fuentes preexistentes omitir --crear-fuentes.
"""
from pathlib import Path
import argparse
import json
import re
import subprocess as sp
import tempfile
import warnings
from io import BytesIO
from collections import Counter
from itertools import pairwise
from fractions import Fraction
import numpy as np
from scipy.io import wavfile
from renderizar import timing, eventos, require, boundaries, pulsos


def quoted(s):
    return json.dumps(str(s), ensure_ascii=False)


def score(c, parts, label, general):
    times, starts = timing(c)
    points = boundaries(c)
    beats, times = pulsos(c, times)
    ticks = " ".join(
        rf"\set Score.tempoWholesPerMinute = #(ly:make-moment {round(60_000_000*float(meter)/(b-a))} 1000000) s1*{meter}"
        for (a,b),meter in zip(pairwise(times),(y-x for x,y in pairwise(beats))))
    per_page = c.get("sistemas_por_pagina_general", 0) if general else 0
    require(type(per_page) is int and per_page >= 0, "Sistemas por página no válido")
    lines = []
    for j,(a,b) in enumerate(pairwise(starts)):
        if j:
            lines.append(r"\pageBreak" if per_page and j % per_page == 0 else r"\break")
        lines.append(f"s1*{points[b-1]-points[a-1]}")
    dotted = c["denominador"] == 8 and c["numerador"] in (6,9,12)
    tempo = rf'\tempo {"4." if dotted else "4"} = {round(c["bpm"]/(1.5 if dotted else 1))}'
    breaks = " ".join([tempo]+lines)
    def staves(midi):
        groups = []
        for i,p in enumerate(parts):
            sound = p.get("sonido",p["expresion"])
            expr = sound if midi or general else p["expresion"]
            clef = p.get("clave_real",p["clave"]) if midi or general else p["clave"]
            aux = ("{ "+(ticks if midi else breaks)+" }") if i == 0 else ""
            names = (f'instrumentName = {quoted(p.get("nombre_general",p["nombre"]))} shortInstrumentName = {quoted(p.get("breve",p["nombre"]))}'
                     if general and not midi else "")
            inst = "midiInstrument = "+quoted(p["instrumento"])
            piano = bool(p.get("izquierda"))
            top = rf'\new Staff \with {{ {inst} {"" if piano else names} }} << {{ \clef "{clef}" {expr} \bar "|." }} {aux} >>'
            if piano:
                left = rf'\new Staff \with {{ {inst} }} {{ \clef "bass" {p["izquierda"]} \bar "|." }}'
                top = rf"\new PianoStaff \with {{ {names} }} << {top} {left} >>"
            groups.append(top)
        return "\n    ".join(groups)
    size = c.get("tamano_general",16) if general else 19
    return rf'''\version "2.24.0"
\language "espanol"
\include "{c['incluir']}"
#(set-global-staff-size {size})
\header {{
  title = {quoted(c["titulo"])}
  composer = {quoted(c["autor"])}
  instrument = {quoted(label)}
  subtitle = {quoted(c.get("subtitulo","Transcripción para estudio"))}
  pdfsubject = {quoted(c.get("subtitulo","Transcripción para estudio"))}
  tagline = ##f
}}
\paper {{
  #(set-paper-size "a4")
  left-margin = 15\mm right-margin = 15\mm
  top-margin = 13\mm bottom-margin = 14\mm
  indent = {c.get("sangria",34) if general else 0}\mm short-indent = {14 if general else 0}\mm
  ragged-last = ##f
  system-system-spacing.basic-distance = #19
}}
\score {{
  <<
    {staves(False)}
  >>
  \layout {{ }}
}}
\markup \vspace #0.8
\markup \small \wordwrap-string {quoted(c.get("nota","") if general else parts[0].get("nota",c.get("nota","")))}
\score {{
  <<
    {staves(True)}
  >>
  \midi {{ }}
}}
'''


def vlq(number):
    """Codificar una distancia de tiempo MIDI."""
    data = [number & 127]
    while number > 127:
        number >>= 7
        data.append(128 | (number & 127))
    return bytes(reversed(data))


def read_vlq(track):
    value = 0
    for _ in range(4):
        byte, = track.read(1)
        value = (value << 7) + (byte & 127)
        if byte < 128:
            return value
    raise ValueError("Distancia MIDI no válida")


def exact_tempos(path, cfg):
    """Restituir el rubato que LilyPond 2.24 cuantiza en negras por minuto enteras.

    Se conservan los metadatos de la primera pista y los bytes de las pistas
    musicales. Cada límite se calcula desde el principio para evitar deriva.
    """
    data = path.read_bytes()
    require(data[:10] == b"MThd\x00\x00\x00\x06\x00\x01" and data[14:18] == b"MTrk",
            "Se necesita un MIDI de LilyPond de tipo 1")
    ppq = int.from_bytes(data[12:14], "big")
    positions, times = pulsos(cfg, timing(cfg)[0])
    beats = [4*x for x in positions]
    require(0<ppq<32768 and all((pos*ppq).denominator==1 for pos in beats), "Resolución MIDI incompatible")
    stop = 22+int.from_bytes(data[18:22], "big")
    track = BytesIO(data[22:stop])
    meta = []
    tick = 0
    while track.tell() < stop-22:
        tick += read_vlq(track)
        flag,kind = track.read(2)
        require(flag == 255, "La pista de tempo contiene eventos musicales")
        n = read_vlq(track)
        payload = track.read(n)
        require(len(payload) == n, "Metadatos MIDI incompletos")
        if kind != 0x51:
            meta.append((tick,bytes([flag,kind])+vlq(n)+payload))
    require(meta and meta[-1] == (int(beats[-1]*ppq),b"\xff\x2f\x00"),
            "El final del MIDI no coincide con el número de compases")
    elapsed = Fraction(0)
    for j,end in enumerate(times[1:]):
        bar = beats[j+1]-beats[j]
        target = (end-times[0])*1_000_000
        micro = round((target-elapsed)/bar)
        require(0<micro<2**24, "Tempo fuera del rango MIDI")
        meta.append((int(beats[j]*ppq),b"\xff\x51\x03"+micro.to_bytes(3,"big")))
        elapsed += micro*bar
    result = bytearray()
    prev = 0
    for tick,payload in sorted(meta,key=lambda item:item[0]):
        result.extend(vlq(tick-prev)+payload)
        prev = tick
    path.write_bytes(data[:18]+len(result).to_bytes(4,"big")+result+data[stop:])


def synthesis(folder, stem, bank, cfg):
    temp = folder / "toma.wav"
    rate = 44100
    sp.run(["fluidsynth","-ni","-R","1","-C","0","-g","0.35","-r",str(rate),
            "-T","wav","-O","float","-F",temp,bank,folder/(stem+".midi")],
           check=True,stdout=sp.DEVNULL)
    with warnings.catch_warnings():
        # libsndfile añade metadatos de software que no afectan a las muestras.
        warnings.filterwarnings("ignore",r"Chunk \(non-data\) not understood, skipping it\.",wavfile.WavFileWarning)
        fs,data = wavfile.read(temp)
    initial = round(timing(cfg)[0][0]*rate)
    out = np.zeros((round(rate*cfg["duracion"]),2),dtype=np.float32)
    count = min(len(data),len(out)-initial)
    require(rate == fs and data.dtype == np.float32 and count>0, "Formato de FluidSynth inesperado")
    out[initial:initial+count] = data[:count]
    # Evitar un corte brusco si el fragmento termina con una nota sostenida.
    ramp = min(round(rate*.035),count)
    out[-ramp:] *= np.linspace(1.,0.,ramp)[:,None]
    peak = np.max(abs(out))
    require(np.isfinite(peak) and peak>1e-6,f"Sin señal para {stem}")
    wavfile.write(folder/(stem+".wav"),rate,(out/peak*32767*10**(-3/20)).round().astype("<i2"))


def build(path, bank, create, replace):
    work = path.resolve().parent
    c = json.loads(path.read_text())
    general = c["general"]
    parts = c["partes"]
    base = [p["base"] for p in parts]+[general]
    require(parts and len(set(base)) == len(base) and all(re.fullmatch(r"[a-z0-9][a-z0-9_-]*",x) for x in base),
            "Usa nombres base distintos sin extensiones")
    require(bank.is_file(), "Indica un banco General MIDI en --sf2")
    require(Path(c["incluir"]).name == c["incluir"] and (work/c["incluir"]).is_file(), "Falta la música común")
    require(all(not p.get("transposicion") or p.get("sonido") for p in parts) or not create,
            "Proporciona sonido en las partes transpositoras")
    times,_ = timing(c)
    require(times[-1] <= c["duracion"]+.001,"Duración insuficiente")
    out = work/"out"
    require(not out.is_symlink(), "Usa un directorio out dentro de la obra")
    out.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out) as tmp:
        folder = Path(tmp)
        queue,expected = [],[]
        for i,stem in enumerate(base):
            full = stem == general
            group = parts if full else [parts[i]]
            num = sum(1+bool(p.get("izquierda")) for p in group)
            ly = work/(stem+".ly")
            if create:
                label = "00   Partitura general" if full else f"{i+1:02d}   {parts[i]['nombre']}"
                ly = folder/ly.name
                ly.write_text(score(c,group,label,full))
                queue.append((ly,work/ly.name))
            proc = sp.run(["lilypond","-dno-point-and-click","-I",work,"-o",folder/stem,ly],
                          cwd=work,stdout=sp.PIPE,stderr=sp.STDOUT,text=True)
            require(not proc.returncode and not re.search("error:|warning:|advertencia:|aviso:",proc.stdout,re.I),
                    proc.stdout[-2000:])
            for ext in (".pdf",".midi"):
                queue.append((folder/(stem+ext),work/(stem+ext)))
            exact_tempos(folder/(stem+".midi"), c)
            notes = eventos(folder/(stem+".midi"),num)
            require(notes,f"Sin notas verificables en {stem}")
            if full:
                require(Counter(notes)==Counter(expected),"La general y las partes difieren a sonido real")
            else:
                offset = sum(1+bool(x.get("izquierda")) for x in parts[:i])
                expected.extend((v+offset,t,h,d) for v,t,h,d in notes)
            synthesis(folder,stem,bank,c)
            queue.append((folder/(stem+".wav"),out/(stem+".wav")))
            print(stem,len(notes),"ataques",flush=True)
        for src,dst in queue:
            if dst.exists() and not replace and dst.read_bytes()!=src.read_bytes():
                raise FileExistsError(f"Se conserva {dst}. Usa otro destino o --reemplazar tras revisarlo.")
        for src,dst in queue:
            src.chmod(0o600)
            src.replace(dst)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    parser.add_argument("config",type=Path)
    parser.add_argument("--sf2",type=Path,required=True)
    parser.add_argument("--crear-fuentes",action="store_true")
    parser.add_argument("--reemplazar",action="store_true")
    args=parser.parse_args()
    build(args.config,args.sf2.resolve(),args.crear_fuentes,args.reemplazar)
