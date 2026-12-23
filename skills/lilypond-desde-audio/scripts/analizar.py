#!/usr/bin/env python3
"""Preparar escuchas y localizar cambios de espectro en el WAV de una etapa abierta."""
import argparse
import csv
import subprocess as sp
from pathlib import Path
import numpy as np


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('etapa',type=Path)
    parser.add_argument('--inicio',type=float,default=0,help='Segundos desde el comienzo del fragmento')
    parser.add_argument('--fin',type=float,help='Final de la selección en segundos')
    parser.add_argument('--carpeta',default='analisis',help='Nombre nuevo para guardar las medidas locales')
    opt=parser.parse_args()
    p=opt.etapa
    wav=p/'audio.wav'
    if (p/'cierre.json').exists() or not wav.is_file():
        parser.error('Se necesita una etapa abierta con su copia de audio')
    if not opt.carpeta or opt.carpeta in ('.','..') or Path(opt.carpeta).name!=opt.carpeta:
        parser.error('Indica un nombre simple para la carpeta de resultados')
    if opt.inicio < 0 or (opt.fin is not None and opt.fin<=opt.inicio):
        parser.error('Selección de tiempos no válida')
    ff=['ffmpeg','-nostdin','-v','error','-n','-i',wav,'-ss',str(opt.inicio)]
    if opt.fin is not None:
        ff += ['-t',str(opt.fin-opt.inicio)]
    canales=int(sp.check_output(['ffprobe','-v','error','-select_streams','a:0',
                                '-show_entries','stream=channels','-of','csv=p=0',wav],text=True))
    out=p/opt.carpeta
    out.mkdir()
    filtros={'lento':'atempo=0.8','graves':'lowpass=f=330,atempo=0.8'}
    if canales==2:
        filtros.update(centro='pan=mono|c0=0.5*c0+0.5*c1',lados='pan=mono|c0=0.5*c0-0.5*c1')
    for nombre,filtro in filtros.items():
        sp.run(ff+['-af',filtro,'-c:a','pcm_s16le',out/(nombre+'.wav')],check=True)
    # Sumar potencias por canal evita cancelar parciales que se encuentran en oposición de fase.
    sr=16000
    datos=sp.check_output(ff+['-ar',str(sr),'-ac',str(min(2,canales)),'-f','f32le','-'])
    x=np.frombuffer(datos,dtype='<f4').reshape(-1,min(2,canales))
    N,salto=2048,320
    if len(x)<N:
        parser.error('Selecciona al menos 128 ms de audio válido')
    frec=np.fft.rfftfreq(8192,1/sr)
    ventana=np.hanning(N)[:,None]
    tiempos=[]
    cambios=[]
    anterior=None
    with (out/'espectro.csv').open('x',newline='') as f:
        csvout=csv.writer(f)
        csvout.writerow(['segundos','flujo_espectral']+[f'pico_{i}_hz' for i in range(1,9)])
        for k in range(0,len(x)-N+1,salto):
            t=round(opt.inicio+(k+N/2)/sr,5)
            spc=np.sqrt(np.mean(abs(np.fft.rfft(x[k:k+N]*ventana,n=8192,axis=0))**2,axis=1))
            spc[(frec<35)|(frec>5000)]=0
            loc=np.flatnonzero((spc[1:-1]>spc[:-2]) & (spc[1:-1]>=spc[2:]))+1
            loc=loc[(spc[loc]>.03*spc.max()) & (spc[loc]>1e-4)]
            indices=loc[np.argsort(-spc[loc])[:8]]
            z=np.log1p(spc)
            delta=0. if anterior is None else float(np.maximum(z-anterior,0).sum())
            anterior=z
            tiempos.append(t)
            cambios.append(delta)
            csvout.writerow([t,round(delta,5),*np.round(frec[indices],1),*['']*(8-len(indices))])
    # Umbral local para señalar ventanas que merecen otra escucha. No asigna notas a las voces.
    with (out/'cambios.csv').open('x',newline='') as f:
        w=csv.writer(f)
        w.writerow(['segundos','flujo_espectral'])
        for i,v in enumerate(cambios):
            alrededor=np.array(cambios[max(0,i-24):i+25])
            media=np.median(alrededor)
            if v>media+2.5*np.median(abs(alrededor-media)) and v==max(cambios[max(0,i-2):i+3]):
                w.writerow([tiempos[i],round(v,5)])
    print('Medidas de la señal y escuchas de trabajo en',out)


if __name__=='__main__':
    main()
