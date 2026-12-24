#!/usr/bin/env python3
"""Verifica sin escribir la sincronía MIDI y la correspondencia de los audios.

Uso: python verificar.py configuracion.json. Se aplica el mismo mapa de
compases que en renderizar.py. El sufijo de la segunda versión se puede
indicar con sufijo_original (por defecto "_original", sin extensión).
Se integra el tempo de la pista 1 de cada MIDI de LilyPond. Los límites
de compás admiten 1 ms de error. Se compara cada WAV completo con el audio
del MP4 en bloques estéreo a 48 kHz, sin realinearlos. Se mide el retardo
por canal en el bloque de mayor energía. No verifica la interpretación
musical de la grabación ni ajusta automáticamente los archivos.
"""
import argparse
import json
from pathlib import Path
import re
import subprocess as sp
import sys

import numpy as np
from scipy.signal import correlate

sys.dont_write_bytecode = True
from renderizar import timing, eventos, require, original_suffix, pulsos, FPS
from render_lectura import frame_grid, sidecar, sha256

RATE = 48000


def check_midi(path, staves, cfg, times):
    # lilymidi muestra los tempos SMF en microsegundos por negra.
    text = sp.check_output(["lilymidi", "--pretty", path], text=True).split("\nTrack 2:")[0]
    division = re.search(r"Divisions:\s+(\d+) per whole note", text)
    require(division, f"{path.name} sin resolución MIDI en notas enteras")
    whole = int(division[1])
    positions, times = pulsos(cfg, times)
    ticks = np.array([float(x*whole) for x in positions])
    rates = {0: 500000}
    tick = 0
    for event in re.finditer(r"^\s*(Time|Tempo):?\s+(\d+)", text, re.M):
        if event[1] == "Time":
            tick = int(event[2])
        else:
            rates[tick] = int(event[2])
    require(tick == ticks[-1], f"{path.name} final de pista fuera del último compás")
    # Integrar también los cambios internos a un compás y los tempos que
    # continúan vigentes sin repetirse en la siguiente barra.
    points = np.union1d(ticks, list(rates))
    starts = np.array(sorted(rates))
    speeds = np.array([rates[x] for x in starts])
    segments = speeds[np.searchsorted(starts, points[:-1], side="right")-1]
    elapsed = np.r_[0, np.cumsum(np.diff(points)*segments)] * 4e-6 / whole
    drift = np.abs(elapsed[np.searchsorted(points, ticks)] + times[0] - times)
    worst = int(np.argmax(drift))
    label = f"punto temporal {worst+1}" if worst < len(times)-1 else "final"
    require(drift[worst] <= .001, f"{path.name} deriva de {drift[worst]*1000:.3f} ms al {label}")
    notes = eventos(path, staves)
    require(all(0 <= start < start+length <= ticks[-1]*4/whole for _,start,_,length in notes),
            f"{path.name} contiene notas fuera del intervalo")
    print(f"{path.name} · {len(notes)} ataques · error máximo {drift[worst]*1e6:.2f} µs")


def decode(path, duration):
    return sp.Popen(["ffmpeg", "-nostdin", "-v", "error", "-xerror", "-i", path, "-map", "0:a:0",
                     "-t", str(duration), "-ac", "2", "-ar", str(RATE), "-f", "f32le", "-"],
                    stdout=sp.PIPE)


def check_audio(wav, video, duration):
    energy = np.zeros((3, 2))
    peak = np.zeros(2)
    loudest = [None, None]
    frames = 0
    with decode(wav, duration) as src, decode(video, duration) as dst:
        while True:
            x, y = [np.frombuffer(p.stdout.read(8*RATE), "<f4").reshape(-1, 2) for p in (src,dst)]
            n = min(len(x), len(y))
            if not n:
                break
            frames += n
            x, y = x[:n].astype(float), y[:n].astype(float)
            power = (x*x).sum(axis=0)
            energy += np.array([power, (y*y).sum(axis=0), (x*y).sum(axis=0)])
            for ch in range(2):
                if power[ch] > peak[ch]:
                    peak[ch] = power[ch]
                    loudest[ch] = x[:,ch].copy(), y[:,ch].copy()
    require(src.returncode == dst.returncode == 0 and abs(frames/RATE-duration) <= .001,
            f"Audio incompleto en {wav.name} o {video.name}")
    active = energy[0] > 1e-10
    require(active.any() and np.all(energy[1,~active] < 1e-8), f"Canales mudos distintos en {video.name}")
    a, b, xy = energy[:,active]
    corr = xy / np.sqrt(a*b)
    lag = [int(correlate(y,x,method="fft").argmax())+1-len(x)
           for x,y in (pair for pair in loudest if pair is not None)]
    report = f"{video.name} · correlación mínima {corr.min():.7f} · retardo en muestras {lag}"
    require(np.all(corr >= .995) and not any(lag), report)
    print(report, flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("configuracion", type=Path)
    path = parser.parse_args().configuracion.resolve()
    cfg = json.loads(path.read_text(encoding="utf-8"))
    times, _ = timing(cfg)
    out = path.parent / "out"
    parts = {p["base"]: 1+bool(p.get("izquierda")) for p in cfg["partes"]}
    require(parts and len(parts) == len(cfg["partes"]), "Se requieren bases únicas")
    if cfg.get("general"):
        check_midi(path.parent/(cfg["general"]+".midi"), sum(parts.values()), cfg, times)
    grid = frame_grid([0, *times[1:-1]], cfg["duracion"], FPS)
    starts = [round(frame/FPS, 6) for frame in grid[:-1]]
    suffix = original_suffix(cfg)

    def check_video(wav, video, optional=False):
        if optional and not sidecar(video).is_file():
            return
        if sidecar(video).is_file():
            record = json.loads(sidecar(video).read_text())
            require(record["times"] == starts and record["sha256"] == sha256(video),
                    f"Mapa de lectura obsoleto o mal sincronizado en {video.name}")
        check_audio(wav, video, cfg["duracion"])

    full = cfg.get("general")
    if full:
        check_video(out/(full+".wav"), out/(full+"_estudio.mp4"), optional=True)
        check_video(path.parent/cfg["original"], out/(full+suffix+".mp4"), optional=True)
    for base, staves in parts.items():
        check_midi(path.parent/(base+".midi"), staves, cfg, times)
        check_video(out/(base+".wav"), out/(base+"_estudio.mp4"))
        check_video(path.parent/cfg["original"], out/(base+suffix+".mp4"))
        if full:
            check_video(out/(full+".wav"), out/(base+"_conjunto.mp4"), optional=True)
        check_video(out/(base+"_sin.wav"), out/(base+"_sin.mp4"), optional=True)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, TypeError, KeyError, sp.CalledProcessError) as error:
        sys.exit(f"Verificación fallida · {error}")
