# Encargo para una sola escucha a ciegas

Trabaja únicamente en la carpeta asignada, con `audio.wav` y `voces.txt`. El orden de las voces es el orden de las pistas. No consultes carpetas vecinas, historial, web, catálogo, otras transcripciones, imágenes, partituras, MIDI ajenos o datos externos. No envíes indicaciones musicales a otros transcriptores. Puedes usar herramientas locales y generar auxiliares dentro de tu carpeta.

## Escuchar antes de escribir

1. Escucha el tramo entero y luego por frases. Anota comienzo audible, pulso, compás, anacrusa, cambios de tempo, pausas, repeticiones y finales. Da tiempos en segundos relativos al WAV recibido. No confundas el decaimiento de una nota con un silencio escrito.
2. Sigue las voces por continuidad, registro, timbre y posición estéreo. Empieza por lo que oigas con claridad. Contrasta lo demás con la mezcla a velocidad original. Escucha también los ataques muy breves al final de cada pulso.
3. Si dispones de NumPy, FFmpeg y el analizador local, ejecuta `python3 /ruta/analizar.py .` dentro de tu carpeta. Para una selección usa, por ejemplo, `--inicio 2 --fin 6 --carpeta detalle`. La copia lenta al 80 % mantiene el tono. Centro y lados son semisuma y semidiferencia, no instrumentos separados. La copia de graves usa un paso bajo.
4. En `espectro.csv` los picos en Hz se miden cada 20 ms con ventanas de 128 ms. `cambios.csv` propone instantes donde aumentó la energía espectral. Comprueba los ataques contra el sonido. Una fundamental y sus armónicos pueden parecer instrumentos distintos. Para unísonos y octavas compara pasajes en que cambie el bajo, los parciales impares, la envolvente y la fase entre canales. Ninguna de estas medidas por separado certifica el reparto de voces.
5. Contrasta las repeticiones sin obligarlas a ser iguales. Distingue una nota larga de dos ataques de la misma altura. Deja un hueco con duración y signo de interrogación si no puedes asignar una altura. No completes por armonía.

## Entrega en esta carpeta

- `partitura.ly` autónoma, en español, preferiblemente con `\absolute`, un compás por línea y numeración clara. Incluye bloques de maquetación y MIDI con una pista por voz. Conserva el orden real de las pasadas. Identifica con «?» las notas propuestas que siguen siendo dudosas. Un hueco sin altura no debe producir sonido. No declares que un hueco es un silencio de la edición.
- `escucha.md` con método, mapa de tiempos y una fila por pasaje dudoso o decisión relevante. Incluye compás y pulso, segundos, voz, evidencia, hipótesis, alternativa y confianza. Explica qué parte del audio no pudiste resolver y si solo pudiste analizar la señal sin oírla.
- Compila con `lilypond partitura.ly`, verifica la página, revisa advertencias, compases, tempo y MIDI. Si es posible, compara el render propio con la grabación. La compilación solo comprueba que la fuente se procesa. Para comparar duraciones, usa MIDI sin acortamientos de interpretación o separa las etiquetas `papel` y `midi`.

Cuando esté listo avisa al coordinador. No modifiques tu entrega tras el cierre.
