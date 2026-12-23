# De una toma a dos lecturas independientes

El coordinador usa Python 3.10 o posterior, FFmpeg con ffprobe, LilyPond y lilymidi (probado con 2.24.4). El análisis espectral opcional requiere NumPy. Los comandos se ejecutan desde la raíz de ColectivaEMMDZ.

## 1. Preparar el experimento

Usa un directorio nuevo por prueba fuera del catálogo. Escoge el tramo con el oído. Para una obra larga, empieza por una frase completa de 20 a 40 segundos, conserva el instante absoluto de cada corte y solapa un compás al cambiar de tramo. No cuentes dos veces el solapamiento. Aclara qué voces se quieren obtener, incluso si hay más instrumentos en la grabación. Guarda fuera de los paquetes el criterio de evaluación y las condiciones reales de uso.

```sh
flujo=skills/lilypond-desde-audio/scripts/flujo.py
caso=privadas/pruebas/oido-01
python3 "$flujo" iniciar "$caso" /ruta/toma.flac \
  --inicio 12.5 --fin 40 --voces 'Violín I,Violín II,Viola,Chelo' \
  --credito 'Intérpretes y autoría' --origen 'Procedencia de la copia' \
  --uso 'Licencia o autorización de uso'
```

Sustituye los datos de ejemplo. Los tiempos son segundos del medio original en el intervalo `[inicio, fin)`. Si omites ambos se utiliza toda la toma. `ficha.json` guarda crédito, procedencia, uso, tiempos, voces y huella de la fuente. Mantén el audio, sus derivados y cualquier material privado fuera de publicaciones y commits salvo permiso expreso.

## 2. Encargar y cerrar A y B

Entrega a cada contexto nuevo el texto de [escucha.md](escucha.md), la ruta absoluta de `scripts/analizar.py` y solo su directorio. Ambos reciben `audio.wav` y `voces.txt` idénticos. Evita títulos, nombres reveladores de carpeta y pistas en los mensajes. No les dirijas a la raíz del proyecto. Si puedes, restringe físicamente la lectura a cada paquete. La separación de historiales y las instrucciones de acceso por sí solas no aíslan el sistema de archivos. Registra el grado de aislamiento, las herramientas empleadas y si cada transcriptor pudo escuchar o solo analizar la señal.

Comprueba que cada transcriptor ha dejado `partitura.ly` y `escucha.md`. La fuente debe ser autónoma, sin `\include`, con `\layout` y `\midi`, una pista por voz en el orden de `voces.txt` y las repeticiones desplegadas en el MIDI. Conserva el pentagrama de una voz inaudible, con huecos de duración medida. Cierra cada entrega cuando esté lista, en cualquier orden.

```sh
python3 "$flujo" cerrar "$caso" B
python3 "$flujo" cerrar "$caso" A
```

El cierre recompila el fichero, guarda PDF, MIDI, log y `eventos.csv` y registra huellas SHA-256. Si falla, corrige el problema en ese mismo contexto antes de cerrar. Los cierres detectan cambios posteriores, incluidas nuevas salidas dentro del paquete. Guarda informes y renders posteriores fuera de estos directorios.

## 3. Resolver diferencias y fijar las versiones

Si se busca una propuesta unificada, ejecuta `python3 "$flujo" consenso "$caso"`. El directorio `03_consenso` contiene copias de las lecturas A y B, el WAV y la plantilla. Vuelve a oír los desacuerdos y los puntos débiles que coincidan. Justifica por compás, voz y segundo cada cambio. Ante una duda sin evidencia conserva el interrogante o el hueco. Escribe allí una nueva `partitura.ly` y `escucha.md` y ejecuta `python3 "$flujo" cerrar "$caso" consenso`.

Con o sin consenso, ejecuta **antes de abrir la edición, incluidas las versiones de ensayo** lo siguiente.

```sh
python3 "$flujo" bloquear "$caso"
```

`evaluacion.json` fija las entregas. Si se ha iniciado el consenso también debe estar cerrado. A partir de aquí quedan bloqueados nuevos cierres y consensos. No uses la referencia para seleccionar tomas, decidir el compás, completar voces, ajustar el consenso o descartar una lectura.

## 4. Evaluar

Si existe una edición independiente de la misma versión musical, identifica edición, fuente y correspondencia temporal. Si recibes una foto o escaneo para esta fase, aplica el procedimiento del proyecto para [imágenes de referencia](../../../README.md#imágenes-de-referencia). Prepara una tabla externa solo después del bloqueo. Conserva una nota metodológica sobre anacrusa, pasos repetidos, transposición y cualquier diferencia de versión. Aplica la misma alineación a todas las lecturas, sin corregirlas para que coincidan.

```csv
voz,inicio,midi,duracion
1,0,69,1/2
1,1/2,71,3/2
2,0,50,2
```

La voz es el número de línea en `voces.txt` desde 1. Inicio y duración son negras, con origen 0 en el comienzo musical acordado. Usa fracciones exactas y altura MIDI sonante. Cada nota de un acorde ocupa una fila. Una ligadura de prolongación produce un solo ataque. Si el MIDI tiene acortamientos de interpretación, declara la comparación de duraciones como sonora. Para medir las figuras completas, usa un MIDI sin esos acortamientos o las ramas `\removeWithTag #'papel` y `\removeWithTag #'midi` con los mismos ataques. Comprueba visualmente el resultado.

Si ya hay un MIDI de LilyPond de la edición, puedes pasarlo directamente en lugar del CSV. Debe cubrir exactamente el mismo fragmento, con la misma anacrusa, una pista de tempo y una por voz en el mismo orden. Para cotejar un solo pasaje o una línea de una partitura más extensa, aísla el tramo y la voz después del bloqueo. Usa CSV si hace falta adaptar la alineación. Conserva la procedencia de la edición y documenta cada ajuste.

Escoge el modo según la fuente disponible.

```sh
python3 "$flujo" evaluar "$caso"
python3 "$flujo" evaluar "$caso" --previa /ruta/ensayo.midi
python3 "$flujo" evaluar "$caso" --referencia /ruta/edicion-verificada.csv
```

- **Sin referencia**, informa de acuerdos y discrepancias. Una nota común puede estar equivocada.
- **Con versión previa**, el informe añade diferencias frente a la partitura de trabajo. No atribuyas el error a una versión sin comprobarlo. Para mejorar una obra existente, presenta una tabla de cambios propuestos con compás, voz, tiempo de escucha, versión previa, A, B, consenso, evidencia y revisión humana pendiente.
- **Con referencia fiable**, mide coincidencias exactas de voz, ataque y altura, y por separado las que además tienen la misma duración. Precisión es la proporción de propuestas correctas, cobertura la proporción de notas recuperadas y F1 su media armónica. Un denominador nulo queda sin valor. Un hueco cuenta como omisión si había una nota en la referencia.

Cada modo produce una carpeta `04_*` propia. `comparacion.csv` recoge el número de apariciones de cada evento por versión y `resultado.json` resume el total y cada voz. Si hay una fuente de contraste se guarda su tabla de eventos y su huella. Traduce las posiciones a compases con los mapas de escucha. Evalúa también silencios, compás, ortografía, articulación y fraseo por separado. La igualdad de eventos MIDI no basta para decidir esos aspectos. Entrega al usuario las diferencias concretas y separa los cambios derivados de la referencia de cualquier resultado a ciegas.

## Comprobar la instalación

Ejecuta `python3 -B skills/lilypond-desde-audio/scripts/prueba.py` para comprobar los cierres, el consenso, las tres modalidades de comparación y la detección de modificaciones. La prueba usa datos ficticios en un directorio temporal. Para comprobar la capacidad de escucha se necesita además una prueba musical independiente.
