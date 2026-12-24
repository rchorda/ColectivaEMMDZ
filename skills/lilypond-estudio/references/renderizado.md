# Renderizado en ColectivaEMMDZ

Trabaja desde la raíz con las fuentes y las pistas locales de la edición.
Comprueba las dependencias de las salidas solicitadas. Los vídeos requieren
Python 3.10+, Pillow, LilyPond, Poppler, FFmpeg y ffprobe. En el Mac se ha probado
el entorno `emulab_aceite`. Para la tipografía usa Georgia y Arial o los
sustitutos que resuelva `fc-match`.

Para generar PDF, MIDI y WAV desde una fuente ya preparada se puede usar
`./render_wav.sh obra/estudio/c012-c015/c012-c015.ly`. Si ya existe un WAV
con la entrada y la mezcla finales, consérvalo y pásalo directamente al vídeo.
En Celtic Carol, el helper `celtic_carol/estudio/c052-c059/render.py` prepara
la entrada con anacrusa. Revisa los destinos antes de regenerar.

## Claqueta

El SoundFont predeterminado es `Violin STR VI (5,353KB).sf2`; no presupongas
que contiene percusión. Opciones:

- Usar MIDI de percusión si se comprueba que el SoundFont reproduce los golpes.
- Sintetizar una pista de claqueta aparte con SoX o una herramienta local y
  mezclarla con el audio del violín, controlando acentos y volumen.

Mantén un único compás de preparación. Si el MIDI del violín ya contiene el
silencio de entrada, mezcla la claqueta en ese silencio sin añadir otro.
Si contiene notas anacrúsicas al final de la preparación, mezcla la claqueta
en el mismo intervalo de tiempo, conservando la entrada de esas notas.
Si el audio empieza directamente con el pasaje, desplázalo exactamente la
duración de un compás antes de mezclar. Calcula esa duración a partir de la
métrica y la unidad del tempo; evita silencios iniciales accidentales.

Para un WAV de estudio nuevo, aplica una ganancia uniforme a la mezcla final
(pico de −3 dBFS) para respetar la dinámica. Conserva intactas las grabaciones.

## Vídeos de lectura y catálogo local

La referencia de todas las obras es *murmures* C. Usa
[`render_doble_sistema.py`](../../../render_doble_sistema.py) para la cabecera,
el pie y la barra de progreso verdes, el formato panorámico 16:9, el papel
claro, el compás menta y el siguiente sistema gris. El rótulo identifica obra,
autor y partitura. La parte inferior muestra la entrada o el compás, la ayuda
y el tempo. Conserva el cursor si hay datos de posición fiables. Mantén los
controles fuera de la música.

- Prueba dos sistemas alternos en posiciones fijas, incluso entre páginas.
  En generales altas usa dos columnas. Para una sola línea, céntrala. Conserva
  las vistas de cuatro líneas donde se lean con claridad. Si la plantilla es
  demasiado densa, ajusta la copia de lectura y anticipa al menos un compás.
- Usa el audio final de cada interpretación. Respeta anacrusas, vueltas, cambios
  de tempo, silencios y cola. La claqueta figura como **Entrada**, sin desplazar
  la numeración musical. No añadas entrada a una grabación por sistema.
- Trabaja en una carpeta o base nueva para nuevas ediciones. Guarda con cada
  MP4 el archivo `nombre.mp4.lectura.json` generado. Si mueves o copias un
  vídeo, lleva ambos. Si cambia el contenido del MP4, regenera sus marcas y
  huella. Reserva `render_mp4.sh` para pases de páginas expresamente pedidos.

### Elegir el renderizador

Para un **segmento** de métrica constante con un compás de entrada impreso,
usa el MIDI del ejercicio y la mezcla final. La fuente se llama `cNNN-cMMM.ly`
o `cNNN-cMMM_t075.ly` para una variante de tempo. Usa una carpeta nueva
cuando ya haya una versión que conservar.

```bash
d=privadas/ejemplo/estudio/c012-c015
b=c012-c015
python3 render_compas_activo.py ejemplo --segmento "$d/$b.ly" "$d/$b.pdf" \
  "$d/$b.midi" "$d/out/$b.wav" "$d/out/$b.mp4"
```

Para **partichelas de conjunto** con fuentes compartidas, sigue
[`lilypond-partichelas`](../../lilypond-partichelas/SKILL.md). Usa las variantes
disponibles en este orden, **Parte sola**, **Conjunto completo**, **Sin mi
instrumento**, **Grabación original**. La **Partitura general** admite
**Conjunto completo** y **Grabación original**. Distingue la grabación de la
transcripción y comprueba la ausencia real de la voz en el acompañamiento.

Para **otra edición o grabación**, usa
[`render_lectura.py`](../../../render_lectura.py) con un JSON por vídeo.
Ejemplo de cuatro compases de una general de dos pentagramas, con tiempos
ilustrativos que deben sustituirse por los medidos en el audio.

```json
{
  "obra": "ejemplo", "titulo": "Ejercicio de cámara", "autor": "Autor",
  "parte": "Partitura general", "modo": "Conjunto completo",
  "fuente": "ejemplo.ly", "pdf": "ejemplo.pdf",
  "audio": "out/ejemplo.wav", "salida": "out/ejemplo.mp4",
  "pentagramas": 2, "tiempos": [0, 1.5, 3.1, 4.65, 6.2],
  "tempo": "Tempo variable"
}
```

```bash
python3 render_lectura.py privadas/ejemplo/lectura.json
```

Las rutas son relativas al JSON. `obra` es el identificador de la ficha
general. `pasaje` vale por defecto «Obra completa». Usa el mismo valor en
todas las partes de ese recorrido. `tiempos` contiene los inicios en segundos
desde cero y el límite musical final. La cola se mide en el audio. Para un
margen inicial sin claqueta, muestra el primer compás desde cero. Para una
entrada impresa usa `entrada: true`, incluye su inicio en cero y el del primer
compás real, e indica su número en `primero`. En una repetición, `orden`
enumera las barras impresas en orden de escucha, incluida la entrada si la hay.
`etiquetas` lleva un texto por aparición musical, sin la entrada. Distingue
las vueltas y las casillas. `version` distingue tempos o ediciones del mismo
pasaje. Para dos vistas usa `lineas` 2 o 4 y `vista` «2 líneas» o «4 líneas».

Si hay silencios múltiples, usa `silencios` con pares inclusivos y `sistemas`
con una lista por página de primeros compases más el límite exclusivo. Si
los sistemas se tocan, separa la maquetación temporal y coteja el MIDI.
`cortes` permite ajustar los límites verticales en píxeles a 200 ppp por
número de página, con claves como `"1"` y un límite más que sistemas.
Un montaje especial puede reutilizar `bands` y `write_map` con los mismos
criterios. No uses los números de la tirada histórica para obras nuevas.

### Alta y comprobación

1. Conserva las entradas de `<obra>/estudio/segments.json`. Usa `schemaVersion`
   1 y `workSource` relativo a `estudio/`. Los ejercicios se añaden a
   `segments` con su intervalo exclusivo, parte, métrica, tempo, preparación
   y `videos`. Para el ejemplo de segmento el registro mínimo sería

   ```json
   {
     "id":"c012-c015", "startBar":12, "endBarExclusive":16, "part":"Violín I",
     "meter":"4/4", "tempo":{"unit":"negra","bpm":80},
     "preparation":"Un compás de claqueta", "videos":[{"suffix":"","ratio":1}]
   }
   ```

   Para varias mezclas en una ficha, declara `videoVersions` con `id`, `label`
   y `suffix` en la general o en `editions["parte.ly"]`. Para reutilizar un
   MP4 de una edición en un ejercicio, usa `files`, `folder`, variantes con
   `path`, `ratio` y `label` y la misma base de descarga en ambos. En obras
   privadas nuevas usa `"downloadBase":"local"`. Para vistas vinculadas usa
   `fourLineSuffix` en la ficha y `fourLinePath` en el ejercicio.
2. En la biblioteca ya inicializada importa la general y las ediciones
   afectadas. Si se usó `catalogar.py --importar-local` ya están importadas.
   La primera carga completa se hace sin `--work`.

   ```bash
   python3 sites/entre-cuerdas/scripts/sync-library.py --local --work ejemplo
   ```

   El importador comprueba la huella SHA-256, duración, proporción y marcas de
   cada vídeo. Añade los datos a `localReading` en el catálogo local y los
   combina con el índice anterior al preparar el reproductor. No edites
   `www/app.js` ni el índice histórico a mano. Si ya hay otro vídeo en la
   misma URL, usa una nueva edición o sufijo y distingue su versión. Conserva
   las rutas previas. Mantén las fuentes y los medios privados fuera de GitHub
   y de `dist/`. El alta local no publica en Sites.
3. Revisa con ffprobe las pistas y los tiempos al principio, centro y final.
   Comprueba notas, digitaciones, silencios, cambios de sistema y de página.
   Contrasta cada WAV con su MP4. Distingue las mediciones de la escucha real.
4. Abre o recarga [Entre cuerdas](http://127.0.0.1:8765/). Si está parado,
   ejecuta `python3 entre_cuerdas_local.py`. En **Vídeos** comprueba desde la
   ficha y el ejercicio la selección de obra, pasaje, partitura, audio, tempo y
   vista según disponibilidad. Prueba saltos por compás, velocidad, repetición,
   PDF y descarga. Al alternar interpretaciones del mismo recorrido conserva
   la fracción del compás y la velocidad. Al cambiar de obra o pasaje empieza
   en pausa al principio. Verifica los enlaces anteriores y entrega la URL local.

## Variantes de tempo

Para los cinco ejercicios actuales de Celtic Carol, `render_tempos.py` en
`celtic_carol/estudio/` genera vídeos al 50 % y 75 %, y al 25 % para 64–67.
Sin argumentos procesa
los cinco; admite sus nombres de carpeta para limitar la selección.
Recompila fuentes temporales, modifica el tempo visible, vuelve a sintetizar
el MIDI y adapta la claqueta, incluida la entrada del 51. Conserva solo los
MP4 finales, con sufijos `_t050` y `_t075`, junto al vídeo original.

Verifica el tempo efectivo del MIDI, además del texto impreso: un tempo de
negra con puntillo puede equivaler a una cifra fraccionaria de negras por
minuto que el compilador redondee. El helper corrige el evento de tempo SMF
a la precisión de un microsegundo por negra y comprueba que el resto de los
eventos de canal coincide con el MIDI original. Los MIDI de referencia deben
estar actualizados; no elimina esa comprobación si detecta diferencias.
