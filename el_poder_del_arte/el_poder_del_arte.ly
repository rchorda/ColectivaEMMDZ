\version "2.24.4"
\language "espanol"

% Transcripción de estudio para un solo violín, 15-12-2026.
% Robe, Se nos lleva el aire (2023), introducción hasta la entrada de la voz.
% Grabación: https://www.youtube.com/watch?v=HFIwMQkDR4I
% Referencia de compases y contraste de instrumentos (Songsterr, 24-05-2025):
% https://www.songsterr.com/a/wsa/robe-el-poder-del-arte-tab-s682928t3
% https://www.songsterr.com/a/wsa/robe-el-poder-del-arte-tab-s682928t2
% Pulso regularizado a partir de los ataques del acompañamiento.
% Las ligaduras de prolongación no indican cambios de arco.

\header {
  title = "El poder del arte"
  subtitle = "Introducción · Violín"
  composer = "Robe · Se nos lleva el aire (2023)"
  tagline = ##f
}

#(set-global-staff-size 20)
\paper {
  #(set-paper-size "a4")
  top-margin = 16\mm
  bottom-margin = 16\mm
  left-margin = 17\mm
  right-margin = 17\mm
  indent = 0
  ragged-last-bottom = ##f
  markup-system-spacing.basic-distance = #16
  system-system-spacing.basic-distance = #20
}

violin = \absolute {
  \clef treble
  \key sib \major
  \numericTimeSignature
  \time 4/4
  \tempo "Aprox." 4 = 114
  R1 | % 1
  r4. fa''2 re''8 | % 2
  sib'8 sol'4. sib'8[ re''8] fa''4~ | % 3
  fa''2. re''8[ sib'8] | % 4
  sol'4. sib'8 re''8 sib'4.~ | % 5
  \time 2/4 sib'4 sib'8[ sol'8] | \break % 6

  \time 4/4 sib'1 | % 7
  la'2 sol'2 | % 8
  fa'1 | % 9
  mib'1 | % 10
  re'8 fa''4.~ fa''2~ | % 11
  fa''4 re''8[ sib'8] sol'2 | \break % 12

  \acciaccatura sib'8 sol''2. mib''8[ re''8] | % 13
  sol'1 | % 14
  sol'8[ sib'8 mib''8] re''4. mib''4 | % 15
  do''1 | % 16
  fa'8[ do''8 mib''8] re''4. mib''4 | % 17
  la'1 | \break % 18

  % En la mezcla se superponen re4/fa5 y sol5/si bemol4.
  % Se indican los ataques inferiores dudosos en pequeño, sin exigir
  % dobles cuerdas. El MIDI reproduce únicamente la línea principal.
  r2 r4
  \tag #'papel { \tiny re'8 \noBeam \normalsize }
  \tag #'audio { r8 }
  fa''8~ | % 19
  fa''2 r4 sib'8[ sol''8~] | % 20
  \tag #'papel {
    << { \voiceOne sol''2. } \new Voice { \voiceTwo \tiny s8 sib'8~ sib'2 } >>
    \oneVoice
  }
  \tag #'audio { sol''2. }
  mib''4 | % 21
  fa''4. mib''4. re''4 | % 22
  r2 r4 fa'8[ do''8~] | \break % 23

  do''8[ sib'8. do''8.] sol''2~ | % 24
  \time 2/4 sol''2~ | % 25
  \time 4/4 sol''2. mib''8[ mib''16 re''16] | % 26
  re''8[ do''8 do''8 sib'8] sib'8[ la'8 sol'8 fa'8~] | % 27
  fa'8 fa''4.~ fa''2 \bar "|." % 28
}

\score {
  \new Staff { \keepWithTag #'papel \violin }
  \layout { ragged-last = ##f }
}
\markup \small \column {
  \line { \bold "Compases 19–21" \hspace #0.6 "Las notas pequeñas son opcionales. En la mezcla se solapan varias voces." }
  \line { "El audio omite esas dos notas. El tempo y las duraciones son aproximados." }
}
\score {
  \new Staff \with { midiInstrument = "violin" } { \keepWithTag #'audio \violin }
  \midi { }
}
