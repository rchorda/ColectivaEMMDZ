---
name: lilypond-partichelas
description: "Prepara en Entre cuerdas partichelas de estudio a partir de una grabación o de una transcripción de conjunto. Separa las partes, sincroniza cada una con su audio sintetizado y con el original, genera las parejas de MP4 y actualiza el catálogo local conservando las versiones previas."
---

# Partichelas de estudio en Entre cuerdas

Trabaja desde la raíz de ColectivaEMMDZ. Aplica la parte solicitada del flujo. Si ya hay partitura, WAV individuales o un vídeo válido, comprueba su correspondencia con la edición antes de reutilizarlos. Evita volver a transcribir una fuente que el usuario quiere conservar. Mantén las obras de uso local fuera de Git y de la salida de Sites. Para una obra privada nueva usa `privadas/<obra>/`. Elige nombres base únicos en todo el catálogo.

## Obtener una lectura

- Con un enlace identifica la pista concreta, el intérprete, el origen y el intervalo. Una lista puede apuntar a un vídeo distinto del que reproduce a continuación. Usa una copia disponible para estudio o la escucha autorizada. Un enlace sin sonido accesible sirve para identificar la pista. Si falta la grabación, pide una copia y adelanta lo que permitan las fuentes existentes.
- Si hace falta transcribir, sigue [lilypond-desde-audio](../lilypond-desde-audio/SKILL.md) con dos escuchas independientes y un consenso contrastado de nuevo con el audio. Conserva los desacuerdos por voz y compás. No atribuyas a una parte lo que solo sugieren el registro o los créditos. Distingue el silencio escrito de una voz sin aislar. Identifica la reducción o las agrupaciones provisionales que uses. En una prueba breve delimita una frase musical y rotula su alcance y tiempos originales.
- Mantén una única fuente compartida de voces y una edición de cada parte con PDF y MIDI. Comprueba los instrumentos transpositores, las octavas, las dos manos del piano y los cambios de timbre. La partitura general y los MIDI de referencia deben sonar en tono real. Sigue los [criterios de notación](../notacion-lilypond.md).
- Mide los ataques de principio, centro y final. Conserva el rubato con un mapa común de tiempos de compás. Los dos vídeos de una parte deben poder alternarse sin saltos. Respeta las esperas, los silencios, el fundido y la cola. Para dos escuchas paralelas no añadas claqueta a una sola. Para otros ejercicios, velocidades o digitaciones usa [lilypond-estudio](../lilypond-estudio/SKILL.md).

## Preparar el material

Necesitas Python 3.10 o posterior con NumPy, SciPy y Pillow, LilyPond 2.24, lilymidi, FFmpeg y ffprobe. Para sintetizar utiliza FluidSynth con un banco General MIDI que incluya los instrumentos solicitados. Los scripts ejecutan LilyPond. Revisa las fuentes y expresiones antes de usarlas.

En la carpeta de la obra, crea un archivo JSON según este ejemplo. Las rutas son relativas a dicho archivo. Usa una inclusión de confianza, con expresiones en español que contengan la armadura y la métrica, sin saltos ni tempo. Evita nombres de obra o números de compás propios de otra edición. En una prueba con música ya empezada, indica que la numeración es local al fragmento.

```json
{
  "general": "ejemplo",
  "titulo": "Ejercicio de cámara",
  "autor": "Autor de la obra",
  "subtitulo": "Transcripción de oído · Pasaje de estudio",
  "incluir": "musica.ily",
  "original": "out/referencia.wav",
  "compases": 4, "numerador": 3, "denominador": 4,
  "bpm": 120, "inicio": 0.1, "duracion": 6.4,
  "tiempos": [0.1, 1.6, 3.16, 4.65, 6.15],
  "partes": [
    {"nombre":"Clarinete en si bemol", "breve":"Cl.", "base":"ejemplo_clarinete",
     "instrumento":"clarinet", "clave":"treble", "transposicion":2,
     "sonido":"\\melodia", "expresion":"\\transpose do re { \\melodia }"},
    {"nombre":"Piano", "breve":"Pno.", "base":"ejemplo_piano",
     "instrumento":"acoustic grand", "clave":"treble",
     "expresion":"\\derecha", "izquierda":"\\izquierda"}
  ]
}
```

- `bpm` está en negras por minuto. `tiempos` contiene segundos desde el comienzo del WAV, uno por compás más el límite final. Prevalece sobre `inicio` y el tempo nominal. Para pulso constante se puede omitir. La duración incluye todo el audio y debe coincidir entre archivos.
- Para el rubato dentro del compás, añade `anclas` con filas `[compás, unidad del denominador, segundo absoluto]`. En 6/8, `[2, 4, 2.45]` sitúa la cuarta corchea del segundo compás en 2,45 s. Se cuenta desde 1 y solo se admiten puntos interiores, sin duplicados y en orden temporal creciente. El MIDI, el cursor, el cálculo de las entradas y la verificación usan las mismas marcas.
- Si cambia el compás con un denominador común, escribe cada cambio de `\time` en la música de todas las voces e indica en `numeradores` un entero por compás. El primero debe coincidir con `numerador`. Por ejemplo, `[6, 9, 6, 3]` con `denominador` igual a 8 sirve para un 6/8, un 9/8, un 6/8 y un 3/8. Para distribuir las frases a mano usa `sistemas` con los números de compás iniciales en orden desde el 1, sin añadir el límite final. Revisa las barras impresas, la pista de tempo y el cursor a ambos lados de cada cambio. Las anacrusas, los saltos y los cambios de denominador requieren adaptar y verificar la rejilla.
- En `transposicion` indica los semitonos escritos por encima del sonido real. En ese caso facilita también `sonido`. Para piano, `izquierda` es un segundo pentagrama de fa. Usa `nota` para indicar dudas concretas por parte. `officialUrl` admite el enlace directo de YouTube verificado de la obra, sin parámetros de lista.
- Usa `sistemas_por_pagina_general` para fijar los saltos de página de la general y `nombre_general` en una parte para identificarla a sonido real.
- En una carpeta nueva, ejecuta las etapas necesarias. Los nombres `_estudio.mp4` y `_original.mp4` se reservan para la pareja nueva. El renderizador comprueba los destinos antes de empezar. Usa `--reemplazar` solo para regenerar una entrega revisada que se pueda sobreescribir.

```sh
s=skills/lilypond-partichelas/scripts
cfg=privadas/ejemplo/configuracion.json
python3 "$s/partes.py" "$cfg" --crear-fuentes --sf2 "$BANCO_GM"
python3 "$s/renderizar.py" "$cfg"
python3 "$s/verificar.py" "$cfg"
python3 "$s/catalogar.py" "$cfg"
```

1. [partes.py](scripts/partes.py) genera las fuentes desde la música común con `--crear-fuentes`. Sin esa opción utiliza las fuentes existentes. Coteja ataques y duraciones de las partes frente a la general. Genera WAV de estudio a partir de los MIDI. Si los WAV ya están preparados, omite esta etapa. Revisa cualquier diferencia antes de usar `--reemplazar`.
2. [renderizar.py](scripts/renderizar.py) graba dos sistemas alternos fijos y anticipa el siguiente en gris. Admite `--parte BASE` y `compases_por_sistema`. Comparte la imagen en los dos MP4 y compara los flujos y capítulos. Si la imagen anterior ya está sincronizada y sus rótulos sirven para ambos audios, añade `--solo`. Se copia la pista de vídeo con sus capítulos y se añade el WAV individual en un MP4 nuevo. Configura `sufijo_original` si la toma previa lleva otro sufijo. Si sus rótulos nombran la grabación, genera la imagen del estudio con el renderizador de esa edición y conserva el vídeo anterior.
3. [verificar.py](scripts/verificar.py) integra la pista de tempo del MIDI y contrasta cada compás con el mapa. LilyPond puede redondear las negras por minuto. El generador corrige el tempo MIDI en microsegundos antes de sintetizar. Comprueba los MIDI generados con el script, ya que una recompilación directa puede reintroducir la deriva. El verificador también compara los dos MP4 completos con sus WAV y mide el retardo en el segundo de más energía de cada canal.
4. [catalogar.py](scripts/catalogar.py) escribe `estudio/segments.json`. Revisa las ediciones, la categoría Estudios para las partichelas, la primera entrada, los vídeos anteriores y los ejercicios de la general. Con el catálogo local inicializado y cuando se haya pedido el alta, repite el comando con `--importar-local`. El alta directa se limita a `privadas/<obra>/`. Para una obra anterior en otra ubicación usa el importador de Entre cuerdas con `--local --work` por edición. Una ficha pública de escucha sigue el [flujo independiente de Sites](../../README.md#catálogo-de-sites).

## Comprobar antes de entregar

Revisa el PDF, las entradas, los silencios, un cambio de sistema y el final. Contrasta cada audio decodificado con su WAV a velocidad original. Escucha las discrepancias, documenta las correcciones y comprueba la sincronía tras ellas. Si se solicita comparativa, alterna los mismos tiempos de la referencia y la síntesis, identificando cada escucha. Mantén separados el audio original, la síntesis y las dudas de la transcripción.

Comprueba las descargas, el selector de la ficha y el índice de estudio. Contrasta las huellas de los medios anteriores y de la carpeta pública. Entrega el índice local, los enlaces útiles, el tramo exacto y los límites reales de la lectura.
