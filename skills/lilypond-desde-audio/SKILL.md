---
name: lilypond-desde-audio
description: "Transcribe grabaciones de oído a LilyPond y revisa una obra desde una toma independiente. Haz dos escuchas a ciegas sin compartir borradores y reserva la partitura original para evaluar al final. Para leer imágenes usa lilypond-transcripcion. Para practicar desde un .ly usa lilypond-estudio."
---

# LilyPond desde audio

## Elegir las fuentes

- Parte de una copia de audio obtenida por una vía autorizada. Identifica tramo, plantilla, crédito, procedencia y condiciones de uso. Para una obra larga, trabaja por tramos enlazados en segundos del audio. No inventes un arreglo para cubrir una voz que no se distingue.
- Si se trata de mejorar un trabajo anterior, comprueba la procedencia del sonido. Un render del propio LilyPond o MIDI sirve para comparar reproducciones, pero reproduce los errores de la transcripción. Si solo existe ese render, pide la toma independiente. No uses vídeo con partitura visible para la escucha.
- **No consultes la partitura original, una edición local, sus MIDI, imágenes, vídeos de lectura ni otras transcripciones hasta la evaluación final.** Evita búsquedas que revelen notas, resultados del caso, catálogos y memoria musical del arreglo. Si ya conoces alguna respuesta, coordina y evalúa sin orientar las decisiones de los transcriptores.
- Sigue los [criterios de notación](../notacion-lilypond.md) en lo aplicable a sonido. Aplaza cualquier cotejo visual. Conserva intactos el catálogo, las versiones previas y las grabaciones. Trabaja en una carpeta nueva. No publiques ni hagas push sin petición.

## Dos escuchas independientes

Usa el [flujo de trabajo](references/flujo.md) para preparar dos paquetes idénticos con `scripts/flujo.py iniciar`. Al elegir el fragmento, fija también si se evaluarán duraciones escritas o solo eventos de reproducción.

1. Encarga A y B a dos transcriptores independientes. Para agentes, usa dos contextos nuevos sin historial heredado (`fork_turns="none"` cuando esté disponible) y sin mensajes entre ellos. Cada agente recibe exclusivamente su carpeta, el [encargo de escucha](references/escucha.md), la ruta del analizador local y los datos técnicos estrictamente necesarios. No le pases esta conversación, una respuesta esperada ni información de la otra escucha. En particular, **B no recibe el borrador de A**, aunque A ya haya terminado.
2. Si el entorno no permite delegar o falta autorización, deja los paquetes listos para dos sesiones separadas. Declara qué falta. Dos lecturas en un mismo historial no son independientes.
3. Recoge en cada carpeta `partitura.ly` y `escucha.md`. Comprueba en cada contexto la compilación, el PDF y el MIDI propio antes de cerrar. Cierra A y B por separado, en cualquier orden, sin redistribuir las respuestas. Registra el alcance real de la separación. Las huellas detectan cambios, no prueban qué leyó una persona o un agente.
4. Si hace falta una sola propuesta mejorada, crea **antes de evaluar** un consenso aparte. Contrasta las discrepancias con el sonido y exige evidencias temporales. Si el coordinador conoce la solución, usa un revisor sin ese historial. Conserva desacuerdos sin resolver. El consenso es una síntesis de las dos lecturas. Evita elegir una ganadora mediante la edición.

## Evaluar y entregar

- Ejecuta `bloquear` tras ambos cierres y, en su caso, el del consenso. Solo entonces abre la referencia. Evalúa todas las entregas fijadas con la misma alineación, sin enviar los errores a los transcriptores ni retocar el material evaluado.
- Distingue la edición original de una partitura de ensayo previa. Esta última solo permite localizar diferencias. Si no hay referencia fiable, informa de acuerdos y discrepancias sin porcentaje de acierto. Documenta por voz y compás los casos pendientes de revisión humana.
- Entrega los archivos editables, PDF, MIDI, registros, evidencias y evaluación. Identifica las síntesis y la grabación. Si se piden audios, vídeos o material de práctica, aplica [lilypond-estudio](../lilypond-estudio/SKILL.md) a copias fuera de las carpetas cerradas. Una versión corregida desde la edición debe quedar aparte, rotulada como tal.
