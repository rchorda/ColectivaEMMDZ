# Intermezzo · Vídeos de estudio

Parte de Violín I con cuatro compases de introducción y los 48 compases de la transcripción. El recuadro amarillo sigue el compás activo desde la introducción.

### Lectura anticipada

| Edición | Negra por minuto | Dos líneas | Cuatro líneas |
| --- | ---: | --- | --- |
| General | 72 | [MP4](../../out/intermezzo-2-lineas.mp4) | [MP4](../../out/intermezzo-4-lineas.mp4) |
| Estudio | 36 | [MP4](intermezzo-estudio-36-2-lineas.mp4) | [MP4](intermezzo-estudio-36-4-lineas.mp4) |
| Estudio | 54 | [MP4](intermezzo-estudio-54-2-lineas.mp4) | [MP4](intermezzo-estudio-54-4-lineas.mp4) |
| Estudio | 72 | [MP4](intermezzo-estudio-72-2-lineas.mp4) | [MP4](intermezzo-estudio-72-4-lineas.mp4) |

El contador de la izquierda incluye los cuatro compases de introducción. A partir del primer fa del original, el contador central indica la numeración de la transcripción. La versión de estudio incorpora las miniaturas de posición.

Desde la raíz, `python3 intermezzo/video_lectura.py` regenera las ocho versiones. La hoja temporal deja espacio entre los sistemas para separar las digitaciones y las dinámicas. Los PDF y los vídeos de página completa se conservan.

### Página completa

| Negra por minuto | Proporción | Partitura | Vídeo |
| ---: | ---: | --- | --- |
| 36 | 50 % | [PDF](intermezzo-estudio-36.pdf) | [MP4](intermezzo-estudio-36.mp4) |
| 54 | 75 % | [PDF](intermezzo-estudio-54.pdf) | [MP4](intermezzo-estudio-54.mp4) |
| 72 | 100 % | [PDF](intermezzo-estudio-72.pdf) | [MP4](intermezzo-estudio-72.mp4) |

### Digitación de Violín I

Los compases de esta tabla cuentan desde el inicio del PDF de estudio. El c. 5 corresponde al primer fa de la [página 30 del original anotado](../../referencias/intermezzo/877cee548997bf0f03b465ee6ea100bcbb23bcdf2a8165a879cfb6b5e5cf78b4.pdf). Las cifras a lápiz sirven de referencia. Los números romanos y los cruces de cuerda son una propuesta de estudio.

| Compases | Recorrido de la mano |
| --- | --- |
| 1–4 | Introducción añadida en I. En el c. 5, entrar en III con el fa, dedo 3 en la cuerda de la. |
| 5–16 | III como posición de base. En el c. 11, tomar el la con 3 y el sol con 2 en la cuerda de la, en V. Volver a III sobre el si♭ del cinquillo, con 2 en la cuerda de mi. En el c. 14, el 3–2–4 sobre fa–mi–sol concuerda con el lápiz. La cifra del la grave está repasada y se propone 2 en la cuerda de re. |
| 17–32 | Seguir en III. En los cc. 17 y 19, tocar el primer mi en la cuerda de la, sin cifra impresa. Tras el silencio, tocar do–si♮–la con 3–2–1 en mi y volver a la cuerda de la para el mi final. El 2 del si natural va medio tono por encima del si♭. |
| 33–35 | Pasar a V en el sol con 2 sobre la cuerda de la. El si♭ con 4 del c. 34 queda sobre la misma cuerda. Volver a III en el re con 1 al final de ese compás. |
| 36–48 | Subir a V en el do del c. 36. Volver a III en el la de los cc. 38, 42 y 46. En los cc. 39 y 43, preparar V en el fa grave con 1 en la cuerda de la y cruzar a mi para el fa agudo con 4. |
| 49–52 | V desde el re con 2 en mi. El si♭ con 4 cae en la cuerda de la. Volver a mi y subir a VII en el fa con 2, que prepara el la final con 4. |

Los tempos de práctica toman como referencia la negra = 72 de la [partitura de Violín I](../../intermezzo.pdf). Desde la raíz, `python3 render_compas_activo.py intermezzo` regenera los tres PDF y vídeos desde la copia de estudio. Las variantes imprimen el tempo propio de cada vídeo.
