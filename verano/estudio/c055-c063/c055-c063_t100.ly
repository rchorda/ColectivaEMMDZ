\version "2.24.0"
\language "espanol"
\include "esquema-digitacion.ily"
\include "miniatura-digitacion.ily"
% Fuente: ../../verano.ly; voz única de violín; intervalo [55,64).
% Copia controlada: regenerar los medios NO actualiza las notas desde la obra.
% Clave de sol, si bemol mayor, 3/4, negra = 100 y dinámica f.
% Entrada: 12 golpes de semicorchea en 3/4 sobre un compás de silencio MIDI.
% Una pasada. Los extremos han sido revisados para no añadir notas de otros compases.
% Digitación de ../completa/verano-estudio-120.ly en primera posición.
% Se conservan los cuartos dedos de los mi bemoles del 60 y del 61.
% Regenerar desde la raíz con los dos comandos siguientes.
% python3 verano/estudio/preparar_escalas.py c055-c063
% python3 verano/estudio/render_tempos.py c055-c063
\header { title = "Verano" subtitle = "Estudio · compases 55–63" tagline = ##f }
#(set-global-staff-size 19)
\paper { #(set-paper-size "a5landscape") page-count = 1 indent = 0\mm ragged-last = ##f
  system-system-spacing.basic-distance = #25
  markup-system-spacing.padding = #3
  score-markup-spacing.padding = #4
}
alterada = { \once \override Fingering.color = #red }
cambioCuerda = { \once \override Fingering.color = #blue }
subir = ^\markup \with-color #red \char #8593
bajar = ^\markup \with-color #red \char #8595
\score {
  \new Staff \with { midiInstrument = "violin" } \absolute {
    \clef treble \key sib \major \time 3/4 \tempo "Presto" 4 = 100
    \set Score.currentBarNumber = #54
    \once \omit Score.BarNumber
    R2.^\markup { \small \bold "Entrada · claqueta en semicorcheas" }
    \bar "||"
    \set Score.currentBarNumber = #55
    \override Score.BarNumber.break-visibility = ##(#f #t #t)
    \set Score.barNumberVisibility = #all-bar-numbers-visible
    \override Score.BarNumber.padding = #2
    \once \override Score.BarNumber.extra-offset = #'(-1.6 . 0)
    \dynamicDown
    \autoLineBreaksOff
    \cambioCuerda la''8\f-3\miniaturaDigitacionMarcaI[ \cambioCuerda re'-0 re' \cambioCuerda re''-3 \cambioCuerda fa''-1 la''] | % 55
  sib''8[ \cambioCuerda re'-0 re' \cambioCuerda re''-3 \cambioCuerda sol''-2 sib''] | % 56
  sib''8[ \cambioCuerda mi'!-1\subir \alterada mi'-1\subir \cambioCuerda mi''!-0\subir sol'' sib''] | % 57
  la''8[ \cambioCuerda fa'-2 fa' \cambioCuerda do''-2 \cambioCuerda fa''-1 la''] | \break % 58
  la''8[ \cambioCuerda re'-0 re' \cambioCuerda re''-3 \cambioCuerda fa''-1 la''] | % 59
  % Los bemoles recordatorios a lápiz de 60–61 reiteran la armadura.
  sol''8[ \cambioCuerda mib'-1 mib' \cambioCuerda sib'-1 mib''?-4 \cambioCuerda sol''-2] | % 60
  sol''8[ \cambioCuerda do'-3 do' \cambioCuerda do''-2 mib''?-4 \cambioCuerda sol''-2] | % 61
  sol''8[ \cambioCuerda re'-0 re' \cambioCuerda si'!-1\subir re'' \cambioCuerda sol''-2] | % 62
  fa''8[ \cambioCuerda re'-0 re' \cambioCuerda si'!-1\subir re'' \cambioCuerda fa''-1] | % 63
    \barNumberCheck #64
    \once \omit Score.BarNumber
    \bar "|."
  }
  \layout {} \midi {}
}

\markup \esquemaDigitacion
