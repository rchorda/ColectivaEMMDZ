# ColectivaEMMDZ

[Prompt de digitación de estudio para violín](skills/lilypond-estudio/references/digitacion-de-estudio.md) · [Cambios de posición](skills/lilypond-estudio/references/cambios-de-posicion.md)

## Organización de las partituras

Cada obra tiene una carpeta en la raíz. Incluye las fuentes LilyPond, las
inclusiones locales, el PDF, el MIDI y los documentos relacionados. Las variantes
de una misma obra, como `hey_jude`, `verano` y `Compendio`, comparten carpeta.
La plantilla `base.ly`, los scripts y los SoundFonts son recursos comunes y
permanecen en la raíz.

```text
celtic_carol/
  celtic_carol.ly
  celtic_carol.pdf
  celtic_carol.midi
  out/
    celtic_carol.wav
    celtic_carol.mp4
    ... imágenes y tiempos del pase de hojas
```

Los resultados del antiguo `out/` común se conservan en el `out/` de cada obra,
incluidos sus PDF y MIDI históricos. En `tu_pieza/out/legacy-root/` se conservan
el WAV y las imágenes que estaban en la raíz, además del MP4 vacío de un intento
fallido, para evitar sobrescribir archivos del mismo nombre. Los nuevos
renderizados actualizan PDF y MIDI junto al `.ly` y guardan el audio, el vídeo y
los archivos auxiliares del vídeo en `out/`.

Los movimientos de archivos versionados se han realizado con `git mv`.
Git conserva el historial en los commits anteriores y reconoce los cambios de
ruta al comparar versiones; para seguir una fuente puede usarse, por ejemplo,
`git log --follow -- celtic_carol/celtic_carol.ly`.
Los directorios `out/` vacíos se crean al renderizar y no necesitan versionarse.

## Renderizado

Los comandos de renderizado comparten la biblioteca `render_lib.sh`.
El WAV generado se normaliza a un pico de −3 dBFS con una ganancia uniforme,
por lo que conserva los contrastes dinámicos de la interpretación MIDI. El MP4
utiliza ese audio; al partir de un PDF y un WAV existentes, normaliza una copia
temporal para el vídeo sin modificar el WAV original.

Para el flujo completo se necesitan LilyPond, FluidSynth, SoX, FFmpeg
(`ffmpeg` y `ffprobe`) y Poppler (`pdftoppm`). En Debian y Ubuntu los paquetes
son `lilypond fluidsynth sox ffmpeg poppler-utils`. En macOS con Homebrew son
`lilypond fluid-synth sox ffmpeg poppler`. El SoundFont de violín predeterminado
está versionado en la raíz.

Uso directo:

```bash
./render_wav.sh celtic_carol/celtic_carol.ly
./render_mp4.sh celtic_carol/celtic_carol.ly
./render_mp4.sh celtic_carol/celtic_carol.ly "" "" 20,40
./render_wav.sh "The First Noel/The First Noel.midi"
```

Uso como biblioteca desde otro script:

```bash
source ./render_lib.sh

render_wav "celtic_carol/celtic_carol.ly"
render_mp4 "celtic_carol/celtic_carol.ly" "" "$RENDER_DEFAULT_SF2" "20,40"
```

Funciones principales:

- `render_wav <archivo.ly|archivo.mid|archivo.midi> [outdir] [sf2_path]`
- `render_mp4 <archivo.ly|archivo.pdf> [outdir] [sf2_path] [T]`

Sin `outdir` (o pasando `""`), la salida es `out/` junto a la entrada. Si la
entrada ya está en una carpeta llamada `out`, se reutiliza esa carpeta. Un
`outdir` explícito sigue siendo relativo al directorio de trabajo, o puede ser
una ruta absoluta. El SoundFont predeterminado se localiza junto a los scripts,
sin depender de la ubicación del repositorio ni del directorio de trabajo.

Los scripts pueden invocarse también desde dentro de una obra:

```bash
cd celtic_carol
../render_wav.sh celtic_carol.ly
../render_mp4.sh celtic_carol.pdf
```

Para generar el vídeo a partir de un PDF, se busca su WAV en la salida elegida,
en el `out/` junto al PDF o junto al propio PDF. El parámetro `T` conserva el
control de los tiempos del pase de hojas: sin él, la duración del audio se
reparte por igual entre páginas; no se calcula seguimiento por notas.
El comando antiguo `b.midi2wav` delega en `render_wav.sh` y acepta tanto una
ruta base sin extensión como un archivo `.mid` o `.midi`.

### Cuartetos de cuerda

Para los materiales de estudio de cuartetos, la biblioteca estándar es
[Virtual Playing Orchestra (VPO)](https://virtualplaying.com/virtual-playing-orchestra/).
Se usan sus instrumentos solistas para violín I, violín II, viola y chelo,
renderizados con un motor SFZ. Para cada instrumento se preparan tres vistas
de estudio con la misma claqueta al tempo de la obra.

- Partichela con su audio solista.
- Partichela con el audio del cuarteto.
- Partitura general con el audio solista del instrumento.

## Transcripción y revisión con fotografías en Codex

La skill [lilypond-transcripcion](skills/lilypond-transcripcion/SKILL.md)
organiza la lectura de fotografías y escaneos, la escritura en LilyPond y el
cotejo con los originales. También permite revisar una partitura existente con
nuevas fotos, detalles ampliados o anotaciones añadidas. Usa los
[criterios de notación del proyecto](skills/notacion-lilypond.md).
Su fuente se mantiene en `skills/lilypond-transcripcion/` y se descubre mediante
el enlace `.agents/skills/lilypond-transcripcion`.

Ejemplo de petición:

> Usa $lilypond-transcripcion para continuar esta obra con las fotografías:
> primero notas y duraciones, después anotaciones a lápiz. Indica las dudas,
> conserva los bloques musicales y actualiza LilyPond, PDF, MIDI, WAV y MP4.

### Imágenes de referencia

Conservamos las fotos y los escaneos recibidos para cada edición. Desde la raíz:

```bash
python3 guardar_referencia.py intermezzo/intermezzo.ly /ruta/a/la/foto.jpg \
  --titulo "Detalle de la marca 49" --parte "Violín I" --compases "17 y 19"
```

Indica la fuente principal a la que corresponde la imagen. Se puede archivar
antes de escribir el primer compás de una transcripción. Título, parte y
compases son opcionales. Usa la numeración de la edición y menciona en el título
cualquier desfase con la foto. El original se conserva byte por byte en
`<obra>/referencias/<nombre-de-la-fuente>/`, con su nombre de origen, fecha de
alta y huella SHA-256 en `indice.json`. Dos fotos diferentes con el mismo
nombre se conservan por separado. Repetir el comando para la misma foto permite
completar sus datos. Incluye la carpeta y el índice en Git solo si la obra y
sus referencias se pueden compartir. Para ediciones privadas usa `--local`
al importar las imágenes y mantenlas junto a sus fuentes privadas.

El comando usa Python 3, ImageMagick 7 (`magick`) y Poppler para los PDF.
Admite JPEG, PNG, WebP, HEIC, TIFF y PDF. La web muestra el PDF original completo
con una miniatura de su primera página. Para fotografías genera una miniatura
y una copia a resolución completa orientada para lectura, sin metadatos de cámara.
En imágenes de varias tomas usa la primera para la vista web y archiva el fichero entero.

La importación habitual incorpora las referencias. Para una obra que ya está
en el catálogo, también puedes sincronizar únicamente las imágenes:

```bash
cd sites/entre-cuerdas
python3 scripts/sync-library.py --work intermezzo --solo-referencias
```

En las ediciones públicas, publica la actualización en el sitio existente. Las imágenes se consultan en
**Referencias** dentro de la ficha y, desde los ejercicios, mediante el enlace
**Imágenes de referencia**.

Para revisar una fuente existente:

> Usa $lilypond-transcripcion para revisar verano/verano.ly con estas nuevas
> fotografías. Localiza los compases, compara notas y anotaciones y señala las
> discrepancias y dudas. Aplica las correcciones confirmadas y actualiza los
> archivos manteniendo las tres páginas y los bloques musicales.

Si se pide solo revisar, entrega los hallazgos; si se pide corregir, aplica
los cambios confirmados. Una nueva fotografía no sustituye automáticamente
las decisiones interpretativas anteriores ni la maquetación acordada.

La skill distingue errores confirmados, lecturas pendientes y diferencias
entre ediciones. Es un procedimiento de trabajo, no un OCR automático.
Para preparar ejercicios desde una fuente ya transcrita, usa `lilypond-estudio`.

## Transcripción de oído con Codex

La skill [lilypond-desde-audio](skills/lilypond-desde-audio/SKILL.md) prepara
dos escuchas independientes de una misma grabación autorizada. Cada agente
parte de un historial vacío y recibe solo el audio y la lista de voces.
Cada uno guarda su LilyPond, PDF, MIDI, registro y dudas por compás.
Tras cerrar las dos lecturas se puede preparar una tercera versión de consenso
volviendo al audio. La partitura original se abre solo para la evaluación final.

> Usa $lilypond-desde-audio con esta grabación de *El poder del arte*.
> Saca el violín en dos escuchas a ciegas y prepara una propuesta de consenso.
> Al final, compara con nuestra partitura de ensayo sin sobrescribirla.

Para revisar una obra necesitamos una grabación independiente de su MIDI.
Si solo tenemos la edición de ensayo, el informe indica diferencias y dudas
pendientes de comprobar. Para medir aciertos hace falta una referencia fiable.
El [procedimiento](skills/lilypond-desde-audio/references/flujo.md) incluye
los comandos, el formato de los datos y los criterios de comparación.
El enlace `.agents/skills/lilypond-desde-audio` apunta a
`skills/lilypond-desde-audio/`.

## Partichelas y vídeos de estudio

La skill [lilypond-partichelas](skills/lilypond-partichelas/SKILL.md) enlaza la
transcripción por voces con la preparación de las partes y sus vídeos.
El [flujo común de vídeo y alta local](skills/lilypond-estudio/references/renderizado.md#vídeos-de-lectura-y-catálogo-local)
se aplica a las generales, partichelas y fragmentos de todas las obras.
Cada vídeo usa el formato 16:9 de *murmures* C, la cabecera y el pie verdes,
el compás en menta y el anticipo gris del sistema siguiente. Las partichelas
ofrecen la parte sola, el conjunto, el acompañamiento sin el instrumento propio
y la grabación de referencia según las pistas disponibles.
El manifiesto agrupa las partes en el índice de estudio de la general y las
clasifica como Estudios en la biblioteca local.

Guarda junto a cada MP4 su mapa `*.mp4.lectura.json`. El importador con
`--local` valida la huella y las marcas y añade cada variante a **Vídeos**.
El reproductor agrupa las variantes por obra y permite cambiar de mezcla sin
perder el compás. Las altas nuevas funcionan con independencia del índice
histórico y se conservan al actualizar otras fichas. Para la misma obra usa
una ruta nueva cuando ya exista un vídeo distinto.

> Usa $lilypond-partichelas para preparar este pasaje con sus partes,
> los vídeos de estudio individuales y la grabación. Conserva los vídeos
> anteriores y añade el resultado al catálogo local.

## Segmentos de estudio con Codex

La skill [lilypond-estudio](skills/lilypond-estudio/SKILL.md) prepara
fragmentos con claqueta y genera PDF, MIDI, WAV y MP4.
Su fuente se mantiene en `skills/lilypond-estudio/`. El registro de proyecto
en `.agents/skills/lilypond-estudio` enlaza a esa carpeta.

Ejemplo de petición:

> Usa $lilypond-estudio para generar Celtic Carol desde el compás 52 hasta el
> 60, excluido, con un compás de claqueta, PDF, WAV y MP4.

La selección usa límites `[inicio, fin)` y los nombres indican los compases
realmente incluidos: este ejemplo se guarda en `celtic_carol/estudio/c052-c059/`.
La fuente, PDF y MIDI quedan en esa carpeta; WAV y MP4, en su `out/`.
La skill contiene instrucciones reutilizables y un caso de referencia;
no incorpora todavía un extractor automático general.
Las cuatro skills se descubren desde la raíz del checkout mediante los enlaces
de `.agents/skills/`. Sus instrucciones y referencias están en el repositorio.
En Cloud, comprueba los binarios de renderizado en una tarea del entorno
publicado. Si faltan, instálalos y prueba el flujo en la edición del entorno
antes de republicarlo. En Cloud puedes cotejar las referencias versionadas
con la obra y adjuntar nuevas imágenes al chat para archivarlas.

[Celtic Carol completo a negra con puntillo = 60, 90 y 120](celtic_carol/estudio/completa/README.md).

También están disponibles los vídeos completos de [Verano](verano/estudio/completa/README.md),
[Intermezzo](intermezzo/estudio/completa/README.md) y
[Träumerei](traumerei_violin_i/estudio/completa/README.md). El recuadro resalta el compás
activo y sigue las repeticiones o los silencios múltiples donde figuran.
El renderizador `render_compas_activo.py` usa LilyPond, Poppler, FFmpeg y Pillow.

Para usar `render_doble_sistema.py` en partes de un
pentagrama, adapta los inicios de sistema, los silencios, los márgenes de
recorte y los tiempos del MIDI al PDF de cada edición.

El primer ejercicio generado es [Celtic Carol, compases 52–59](celtic_carol/estudio/c052-c059/c052-c059.pdf),
con [WAV](celtic_carol/estudio/c052-c059/out/c052-c059.wav) y
[MP4](celtic_carol/estudio/c052-c059/out/c052-c059.mp4). Incluye las dos últimas
corcheas del 51 (mi–fa), reescritas como semicorcheas dentro de la preparación
en 6/8, a negra con puntillo = 60. La claqueta prepara el pulso de destino:
seis corcheas con acentos en 1 y 4; mi–fa ocupa la última corchea.
Esta reescritura conserva la duración real de las dos corcheas originales
a negra con puntillo = 120. Las 38 notas mantienen sus alturas, tiempos reales
y velocidades MIDI. La preparación ocupa 2 s,
la música termina a los 18 s y el WAV dura 20,91 s con la cola de sonido.
El vídeo muestra la partitura completa del ejercicio en una página y resalta el compás activo.

Para regenerar todos sus medios, incluida la mezcla de claqueta:

```bash
python3 celtic_carol/estudio/c052-c059/render.py
```

La fuente del ejercicio es una copia controlada: este comando no vuelve a
extraer las notas de la obra. La revisión inicial verificó compilación,
correspondencia MIDI, pulsos, duraciones y presentación visual; la escucha
queda pendiente.

También están preparados estos ejercicios en 12/8, a negra con puntillo = 120,
con un compás de claqueta de cuatro pulsos subdivididos en corcheas:

| Selección | Compases incluidos | PDF | WAV | MP4 |
| --- | --- | --- | --- | --- |
| `[29,33)` | 29–32 | [Partitura](celtic_carol/estudio/c029-c032/c029-c032.pdf) | [Audio](celtic_carol/estudio/c029-c032/out/c029-c032.wav) | [Vídeo](celtic_carol/estudio/c029-c032/out/c029-c032.mp4) |
| `[60,64)` | 60–63 | [Partitura](celtic_carol/estudio/c060-c063/c060-c063.pdf) | [Audio](celtic_carol/estudio/c060-c063/out/c060-c063.wav) | [Vídeo](celtic_carol/estudio/c060-c063/out/c060-c063.mp4) |
| `[64,68)` | 64–67 | [Partitura](celtic_carol/estudio/c064-c067/c064-c067.pdf) | [Audio](celtic_carol/estudio/c064-c067/out/c064-c067.wav) | [Vídeo](celtic_carol/estudio/c064-c067/out/c064-c067.mp4) |
| `[68,76)` | 68–75 | [Partitura](celtic_carol/estudio/c068-c075/c068-c075.pdf) | [Audio](celtic_carol/estudio/c068-c075/out/c068-c075.wav) | [Vídeo](celtic_carol/estudio/c068-c075/out/c068-c075.mp4) |

Las cinco partituras de estudio conservan las cifras de la fuente y añaden
digitaciones de referencia, cruces de cuerda en azul y números romanos donde
cambia la mano. En el compás 55 se propone hacer el glissando con el dedo 3
en la cuerda de re, de III en el si a I en el sol sostenido. En 62–63 y
64–66, las posiciones añadidas se apoyan en las digitaciones escritas y en el
recorrido de cuerda propuesto. Los estudios 29–32 y 68–75 se tocan en I.

En los ejercicios 60–63 y 64–67 se comprobaron respectivamente 41 y 38 notas frente al MIDI de la fuente,
con igualdad de alturas, tiempos y velocidades. Ambos tienen 2 s de entrada,
8 s de música y una duración WAV de 12,906 s incluida la cola. El segundo
cierra el crescendo del 67 hacia el `f` del límite final, sin añadir notas
del 68; la adaptación se indica en la partitura. PDF y fotogramas del vídeo
revisados visualmente; escucha pendiente.

El ejercicio 29–32 conserva sus cambios `ff`–`f`, arcos y articulaciones;
se cotejaron 46 notas con igualdad de alturas, tiempos y velocidades MIDI.
Su WAV dura 12,739 s, incluida la cola; el 32 termina con un silencio de
corchea. PDF y fotograma de vídeo revisados; escucha pendiente.

El ejercicio 68–75 conserva `f` en el 68, `mf` en el 72 y las notas de
adorno del 73. Se cotejaron sus 85 notas con la obra completa: alturas,
duraciones y velocidades MIDI idénticas. Tiene 2 s de claqueta y 16 s de
música; WAV de 20,907 s incluida la cola, normalizado a −3 dBFS. El PDF
ocupa una página A4 horizontal. Se revisaron el PDF y los tres vídeos,
con doce golpes de claqueta y cuatro pulsos acentuados; escucha pendiente.

Para regenerar los cuatro ejercicios en 12/8, o uno indicando su nombre:

```bash
python3 celtic_carol/estudio/render_12_8.py
python3 celtic_carol/estudio/render_12_8.py c029-c032
python3 celtic_carol/estudio/render_12_8.py c064-c067
python3 celtic_carol/estudio/render_12_8.py c068-c075
```

### Vídeos a tempo reducido

Cada segmento dispone de vídeos al 50 % (`_t050.mp4`) y 75 % (`_t075.mp4`).
El segmento 64–67 también dispone de una [versión al 25 %](celtic_carol/estudio/c064-c067/out/c064-c067_t025.mp4).
Se recompila la partitura con el tempo visible correcto y se vuelve a
sintetizar el MIDI, conservando alturas, articulaciones y velocidades.
La claqueta y la entrada anacrúsica se escalan junto con el pasaje.
El resaltado sigue el compás activo desde la preparación.
Los valores de la tabla corresponden a la negra con puntillo:

| Compases | 1/2 del tempo original | 3/4 del tempo original |
| --- | --- | --- |
| 29–32 | [60](celtic_carol/estudio/c029-c032/out/c029-c032_t050.mp4) | [90](celtic_carol/estudio/c029-c032/out/c029-c032_t075.mp4) |
| 52–59, con entrada del 51 | [30](celtic_carol/estudio/c052-c059/out/c052-c059_t050.mp4) | [45](celtic_carol/estudio/c052-c059/out/c052-c059_t075.mp4) |
| 60–63 | [60](celtic_carol/estudio/c060-c063/out/c060-c063_t050.mp4) | [90](celtic_carol/estudio/c060-c063/out/c060-c063_t075.mp4) |
| 64–67 | [60](celtic_carol/estudio/c064-c067/out/c064-c067_t050.mp4) | [90](celtic_carol/estudio/c064-c067/out/c064-c067_t075.mp4) |
| 68–75 | [60](celtic_carol/estudio/c068-c075/out/c068-c075_t050.mp4) | [90](celtic_carol/estudio/c068-c075/out/c068-c075_t075.mp4) |

Regeneración de las variantes de tempo, con selección opcional de segmentos:

```bash
python3 celtic_carol/estudio/render_tempos.py
python3 celtic_carol/estudio/render_tempos.py c052-c059
```

El script genera PDF/MIDI/WAV intermedios en una carpeta temporal y conserva
los MP4 en `out/`. Requiere los MIDI originales actualizados: compara todos
los eventos de canal antes de renderizar. Verifica el tempo en microsegundos
por negra y corrige el redondeo observado en LilyPond 2.24.4 para negra con
puntillo = 45 (negra = 67,5), sin cambiar los eventos musicales.
Las variantes tienen comprobación de pistas y duración, golpes de claqueta
en audio decodificado y revisión visual del tempo y la partitura. Escucha
pendiente. Las colas de sonido se sintetizan de nuevo y no se estiran con
el tempo, por lo que la duración total no es un múltiplo exacto del MP4 original.

## Biblioteca web: Entre cuerdas

El sitio de partituras se mantiene en un repositorio independiente, situado localmente en `sites/entre-cuerdas/`. Su README contiene el detalle del sitio. Reúne PDF, audio de estudio, fuentes LilyPond e inclusiones, además de un cuaderno de trucos y una guía para seguir editando con Codex y LilyPond Maestro.

### Biblioteca local

En el Mac, haz doble clic en [Entre cuerdas.command](Entre%20cuerdas.command).
Se abre [Entre cuerdas local](http://127.0.0.1:8765/). Deja la ventana de
Terminal abierta mientras estudias y pulsa `Ctrl+C` en ella para cerrar el
servidor. También puedes iniciar la biblioteca desde la raíz del proyecto.

```bash
python3 entre_cuerdas_local.py --abrir
```

El primer arranque genera la biblioteca. Los siguientes reutilizan la última
copia. Tras cambiar fuentes o añadir obras, ejecuta desde la raíz
`./"Entre cuerdas.command" --actualizar`. Si ya tienes abierto el servidor,
también puedes regenerar el catálogo y recargar la página.

```bash
python3 sites/entre-cuerdas/scripts/sync-library.py --local
```

La portada enlaza a [Nina](http://127.0.0.1:8765/#partitura/nina) y a
[El poder del arte](http://127.0.0.1:8765/#partitura/el-poder-del-arte-violin).
Usa **Solo locales** para filtrar y **Partitura o parte instrumental** para
cambiar de edición. El servidor escucha en la dirección local del equipo y
solo sirve `.entre-cuerdas-local/www/`. Los PDF, audios, vídeos, fuentes y
ejercicios se leen del disco. Los enlaces a canales oficiales y documentación
externa sí necesitan Internet. Las notas y los marcadores se guardan por
navegador y dirección, con datos separados de los de Sites.

Guarda las nuevas partituras privadas en `privadas/<obra>/`, con la misma
estructura que las obras convencionales y nombres base distintos para cada
parte. Las fuentes privadas y la biblioteca generada se excluyen de Git.
Conserva una copia privada de los originales si cambias de equipo.
Las partituras de Robe se conservan en `el_poder_del_arte/` y las pruebas de
oído en `pruebas_oido/robe_el_poder_del_arte/`. Ambas carpetas son privadas y
están excluidas de Git, al igual que `nina/`. Las indicaciones para generar
los vídeos de Robe están en el README de la propia obra.

### Acceso temporal desde el móvil o la tableta

1. Conecta el dispositivo a la misma red privada que el Mac. Haz doble clic
   en [Entre cuerdas WiFi.command](Entre%20cuerdas%20WiFi.command) en el Mac.
2. Escanea el QR del panel que se abre en el navegador. Si cierras la pestaña,
   vuelve a abrir la dirección del panel que muestra Terminal.
3. Mantén el Mac despierto y la ventana de Terminal abierta. Para terminar,
   pulsa **Cerrar acceso wifi** en el panel o `Ctrl+C` en Terminal.

El enlace dura 24 horas como máximo. Al volver a ejecutar este lanzador se
genera otro QR y deja de funcionar el anterior. El lanzador habitual
`Entre cuerdas.command` mantiene su acceso independiente en el Mac.

Usa una red de confianza. El acceso es por HTTP y cualquier persona de la
misma subred con el enlace puede consultar y descargar **toda la biblioteca**,
incluidas las obras privadas. El QR se genera en el Mac con Swift y Core Image.
El panel solo se abre en el Mac. La biblioteca se sirve en el puerto 8766 de
la interfaz wifi o, si no está disponible, de la conexión Ethernet al router.
Si cambias de red, cierra la sesión y vuelve a abrir el lanzador.

El catálogo se reutiliza por defecto. Para regenerarlo antes de compartirlo
ejecuta `./"Entre cuerdas WiFi.command" --actualizar` desde la raíz del proyecto.

### Catálogo de Sites

[Entre cuerdas en Sites](https://entre-cuerdas-archivo.rchorda.chatgpt.site)
tiene acceso público. La selección de partituras se mantiene en
`sites/entre-cuerdas/scripts/partituras-publicas.txt`. Una nueva edición queda
fuera de Sites hasta que se incluya expresamente en esa lista. Revisa también
sus variantes, estudios, inclusiones y referencias.

Los MP4 de lectura de obras públicas y sus mapas `*.mp4.lectura.json` están
en `<obra>/estudio/lectura/`. La pestaña [Vídeos](https://entre-cuerdas-archivo.rchorda.chatgpt.site/#videos)
los reproduce desde un commit concreto de GitHub. Tras verificar y subir los
archivos públicos, sigue el apartado «Vídeos de lectura» del README de Sites
para actualizar los enlaces. Las copias del Mac funcionan sin conexión.

Las ediciones sin vídeo previo usan el identificador de su ficha como
nombre de archivo en esa misma carpeta. El MP4 y su mapa de compases se
acompañan, cuando corresponde, del MP3, el WAV y el MIDI de estudio.
El catálogo público fija una revisión de GitHub por edición. Para una
obra con varias ediciones, comprueba el identificador y la fuente de
cada una antes de añadir sus medios. La carpeta de la biblioteca local
queda fuera de ambos repositorios.

Usa frecuencia de imagen constante y comprueba la duración de cada compás
con la claqueta y el mapa de tempo. En los tramos regulares conviene usar un
número entero de fotogramas por compás. El cambio de sistema debe coincidir
con el inicio del compás aunque la línea se vea antes en gris.

**Partituras de uso local.** En Sites se prepara una única ficha de escucha
por obra, como [Nina](https://entre-cuerdas-archivo.rchorda.chatgpt.site/#partitura/nina)
y [El poder del arte](https://entre-cuerdas-archivo.rchorda.chatgpt.site/#partitura/el-poder-del-arte).
Verifica el intérprete y la grabación en su canal oficial de YouTube. Añade
solo los metadatos y ese enlace a `sites/entre-cuerdas/scripts/fichas-escucha.json`.
Si no hay un enlace oficial confirmado, deja la ficha pendiente. Las partes,
estudios, imágenes y demás archivos de la obra permanecen en la biblioteca
local, fuera de GitHub y de la lista de partituras públicas.

Los segmentos se consultan desde **Estudio** en el menú del sitio y desde la
ficha de su obra, mediante el acceso **Segmentos de estudio** y la pestaña
**Estudio**. Ambos llevan al mismo ejercicio. El índice se encuentra en
[Segmentos de estudio](https://entre-cuerdas-archivo.rchorda.chatgpt.site/#estudio).
Cada ejercicio ofrece PDF, escucha con claqueta, vídeos al tempo preparado y
descargas. El catálogo incorpora los segmentos declarados en
`<obra>/estudio/segments.json`; al crear o modificar un ejercicio, actualiza su
manifiesto antes de importar y publicar el sitio. Las fuentes y los medios
locales siguen siendo los originales del proyecto.

Para preparar y verificar la copia que se podrá publicar en Sites, ejecuta

```bash
cd sites/entre-cuerdas
python3 scripts/sync-library.py
python3 scripts/sync-library.py --check
```

Estos comandos preparan `dist/`. Para que el cambio aparezca en la web, pedir a Codex que publique el sitio existente con Sites, conservando su configuración y permisos. Los detalles del flujo y sus comprobaciones están en el README del sitio.

El importador admite las carpetas por obra, busca el audio en su `out/` y
conserva los identificadores de las fichas existentes. La reorganización local
no modifica el catálogo publicado.

## Organización de Git

Se utilizan dos repositorios independientes, cada uno con su remoto `origin`:

| Repositorio | Carpeta local | Rama habitual | Remoto |
| --- | --- | --- | --- |
| Partituras y renderizado | Raíz de ColectivaEMMDZ | `develop` | `git@github.com:rchorda/ColectivaEMMDZ.git` |
| Sitio Entre cuerdas | `sites/entre-cuerdas/` | `main` | Repositorio de código de Sites, vinculado en `.openai/hosting.json` |

La carpeta del sitio está excluida mediante el `.gitignore` del proyecto principal. No es un submódulo y no se añade al índice de ColectivaEMMDZ. Los archivos de las partituras permanecen en el repositorio principal; el sitio conserva una copia preparada para su publicación.

### Trabajo habitual

1. Editar, revisar y guardar las partituras en este proyecto. Incluir en los commits para `origin/develop` de GitHub únicamente los materiales que se pueden compartir.
2. Cuando una edición deba aparecer en la web, actualizar el catálogo dentro de `sites/entre-cuerdas/` y revisar el resultado.
3. Pedir a Codex que sincronice y publique **el sitio existente** con Sites. Ese flujo guarda los cambios en el remoto del sitio y despliega su versión. No crear otro sitio ni cambiar su `project_id`.

Un push a GitHub no publica la web. Publicar la web no guarda los cambios pendientes de las partituras en GitHub. El estado de cada repositorio puede consultarse con `git status` desde su carpeta; las ramas siguen respectivamente a `origin/develop` y `origin/main`.

El remoto de Sites utiliza credenciales temporales obtenidas mediante las herramientas de Sites. La URL de `origin` no contiene credenciales; no guardar tokens en archivos, URLs ni configuración de Git. Para consultar o sincronizar ese remoto desde Codex, pedirle que utilice el acceso de Sites, en lugar de intentar un push sin autenticación.

### Recuperar el sitio en otro equipo

Clonar ColectivaEMMDZ desde GitHub recupera las partituras y los scripts versionados. Para recuperar también la web, abrir en Codex el sitio existente `appgprj_6adb02b2bda081918fa8614d830a1074` y pedir que restaure su repositorio en `sites/entre-cuerdas/`, usando las herramientas de Sites. Son dos recuperaciones independientes; no hace falta registrar un nuevo sitio.

Los directorios temporales, los metadatos de macOS y el MP4 vacío de un render fallido quedan fuera del control de versiones. Las fuentes y los resultados de renderizado útiles mantienen el criterio de archivo que ya utilizaba el proyecto.
