# Verano · Estudio de la obra completa

130 compases en 3/4. Antes del compás 1 suenan doce semicorcheas de claqueta, con acento en cada negra. Los vídeos ofrecen dos o cuatro líneas fijas. En la vista de cuatro líneas, «Ahora» indica la línea activa y «Sigue» la siguiente. El compás activo aparece en amarillo y la línea siguiente se anticipa en gris. Al activarse permanece en su sitio y recupera el color de las digitaciones. Los cambios de página coinciden con los compases 20, 41, 67, 101 y 120. Durante los silencios múltiples, el contador indica el avance y el compás de la próxima entrada.

| Negra por minuto | Partitura | Dos líneas | Cuatro líneas | Audio | MIDI | Fuente |
| ---: | --- | --- | --- | --- | --- | --- |
| 80 | [PDF](verano-estudio-80.pdf) | [MP4](verano-estudio-80.mp4) | [MP4](verano-estudio-80-4-lineas.mp4) | [WAV](verano-estudio-80.wav) | [MIDI](verano-estudio-80.midi) | [LilyPond](verano-estudio-80.ly) |
| 90 | [PDF](verano-estudio-90.pdf) | [MP4](verano-estudio-90.mp4) | [MP4](verano-estudio-90-4-lineas.mp4) | [WAV](verano-estudio-90.wav) | [MIDI](verano-estudio-90.midi) | [LilyPond](verano-estudio-90.ly) |
| 100 | [PDF](verano-estudio-100.pdf) | [MP4](verano-estudio-100.mp4) | [MP4](verano-estudio-100-4-lineas.mp4) | [WAV](verano-estudio-100.wav) | [MIDI](verano-estudio-100.midi) | [LilyPond](verano-estudio-100.ly) |
| 110 | [PDF](verano-estudio-110.pdf) | [MP4](verano-estudio-110.mp4) | [MP4](verano-estudio-110-4-lineas.mp4) | [WAV](verano-estudio-110.wav) | [MIDI](verano-estudio-110.midi) | [LilyPond](verano-estudio-110.ly) |
| 120 | [PDF](verano-estudio-120.pdf) | [MP4](verano-estudio-120.mp4) | [MP4](verano-estudio-120-4-lineas.mp4) | [WAV](verano-estudio-120.wav) | [MIDI](verano-estudio-120.midi) | [LilyPond](verano-estudio-120.ly) |

La primera posición inicial queda implícita. Los números romanos indican el comienzo de cada posición nueva. Las marcas de los compases 70 y 87 son propuestas de estudio: los dedos originales del do grave y del si♭ en 70–71 apoyan la tercera posición, y la vuelta a primera en el si natural del 87 prepara el registro grave siguiente.

Las dos vistas de cada tempo utilizan el mismo PDF, MIDI y WAV con claqueta. Desde la raíz se pueden regenerar por separado. Sin `--lineas` se mantiene la salida de dos líneas.

```bash
python3 render_compas_activo.py verano --lineas 2
python3 render_compas_activo.py verano --lineas 4
```

Para regenerar solo algunos tempos, indícalos después de `verano`, por ejemplo `verano 80 100 --lineas 4`. El renderizador comprueba los márgenes de los pentagramas y las miniaturas antes de codificar la vista de cuatro líneas.
