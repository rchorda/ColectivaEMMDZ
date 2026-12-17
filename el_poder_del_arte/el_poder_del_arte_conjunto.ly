\version "2.24.4"
\language "espanol"

% Arreglo de estudio, 15-12-2026. Fuente sonora de la versión solista:
% https://www.youtube.com/watch?v=HFIwMQkDR4I
% Referencias de las voces, Songsterr, revisión de 24-05-2025:
% https://www.songsterr.com/a/wsa/robe-el-poder-del-arte-tab-s682928t0
% https://www.songsterr.com/a/wsa/robe-el-poder-del-arte-tab-s682928t1
% https://www.songsterr.com/a/wsa/robe-el-poder-del-arte-tab-s682928t2
% https://www.songsterr.com/a/wsa/robe-el-poder-del-arte-tab-s682928t3
% Las notas del violín siguen el MIDI de el_poder_del_arte.ly sin las
% dos notas opcionales. Se simplifican solapamientos, arpegios y duraciones.
% Dinámica, articulación y panorámica de estudio. Para los dos WAV usar
% ./render_wav.sh con cada MIDI y GeneralUser-GS.sf2 como tercer argumento.
% https://github.com/mrbumpy409/GeneralUser-GS
% SHA256 9575028c7a1f589f5770fccc8cff2734566af40cd26ed836944e9a5152688cfe

\header {
  title = "El poder del arte"
  subtitle = "Introducción · Arreglo para violín, clarinete y guitarras"
  composer = "Robe · Se nos lleva el aire (2023)"
  tagline = ##f
}
#(set-global-staff-size 16.5)
\paper {
  #(set-paper-size "a4")
  top-margin = 13\mm
  bottom-margin = 14\mm
  left-margin = 15\mm
  right-margin = 15\mm
  indent = 30\mm
  short-indent = 13\mm
  ragged-last-bottom = ##f
  system-system-spacing.basic-distance = #16
  markup-system-spacing.basic-distance = #14
}

compases = {
  \numericTimeSignature
  \time 4/4 s1*5 | \time 2/4 s2 |
  \time 4/4 s1*18 | \time 2/4 s2 |
  \time 4/4 s1*3 \bar "|."
}
sistemas = {
  \tempo "Aprox." 4 = 114
  s1*4 \break
  s1 s2 s1*4 \break
  s1*4 \pageBreak
  s1*4 \break
  s1*5 \break
  s1 s2 s1*3
}

violin = \absolute {
  \key sib \major
  R1 | r4. fa''2\mp re''8 |
  sib'8 sol'4. sib'8[ re''8] fa''4~ |
  fa''2. re''8[ sib'8] |
  sol'4. sib'8 re''8
  \shape #'((0 . 0) (0 . 2) (0 . 2) (0 . 0)) Tie sib'4.^~ |
  sib'4 sib'8[ sol'8] | % 6
  sib'1 | la'2 sol'2 | fa'1 | mib'1 |
  re'8 fa''4.~ fa''2~ | fa''4 re''8[ sib'8] sol'2 |
  \acciaccatura sib'8 sol''2.\mf mib''8[ re''8] |
  sol'1 | % 14
  sol'8[ sib'8 mib''8] re''4. mib''4 | do''1 |
  fa'8[ do''8 mib''8] re''4. mib''4 | la'1 |
  r2 r4 r8 fa''8~\mp | fa''2 r4 sib'8[ sol''8~] |
  sol''2. mib''4 | fa''4. mib''4. re''4 |
  r2 r4 fa'8[ do''8~] | % 23
  do''8[ sib'8. do''8.] sol''2~\mf | sol''2~ |
  sol''2. mib''8[ mib''16 re''16] |
  re''8[ do''8 do''8 sib'8] sib'8[ la'8 sol'8 fa'8~] |
  fa'8 fa''4.~\mp fa''2 |
}

% Sonido real. Solo se transporta en la partitura impresa.
% En 19–20 la referencia superpone si bemol y re. El clarinete sostiene
% el re y el si bemol queda en la resonancia de la guitarra.
clarinete = \absolute {
  \key sib \major
  R1*5 | r4 fa'8(\mp re'8) |
  mib'1 | re'2 do'2 | la1 | sol1 |
  r4. fa8 do'4. sib8~ | sib1 |
  r4 fa8 mib'4. re'4~ | re'1 | % 14
  r2. r8 mib'8\mf |
  mib'8[ re'8 re'8 do'8] do'8[ sib8 la8 sib8] |
  la2. r8 do'8 |
  do'8[ sib8 sib8 la8] la8[ sol8 sol8 fa8] |
  r4 fa8\mp do'4. re'4~ | re'4 fa8 mib'4. re'4 |
  r4 fa8 mib'4. re'4 | la4. sib4. do'4 |
  r4 fa8 do'4. sib4 | % 23
  fa'8[ sol'8. la'8.] sib'2~\mf | sib'2~ |
  sib'2. sol'8[ sol'16 fa'16] |
  fa'8[ mib'8 mib'8 re'8] re'8[ do'8 sib8 la8~] |
  la4 r2. |
}

arpegioDo = \absolute {
  do8[ sib8 mib'8] re'4. mib'4 | sib1 |
}
arpegioFa = \absolute {
  fa8[ la8 mib'8] re'4. mib'4 | la1 |
}
enlaceDo = \absolute {
  do8[ mib8 fa8] sib4 fa8 do4 |
}

guitarra = \absolute {
  \clef "treble_8" \key sib \major
  re8\mp^\markup \italic "Dejar resonar" [ fa8 do'8 sib8] re'8.[ re'8. sib8~] |
  sib16[ fa8.] re2.~ | re1 |
  mib8[ sol8 re'8 sib'8] re'8.[ re'8. sib8~] |
  sib16[ sol8.] mib2.~ | mib2 | % 6
  \arpegioDo \arpegioFa
  re8[ fa8 sib8 fa'8] re'2~ | re'1 |
  mib8[ sol8 sib8 sol'8] re'2~ | re'1 | % 14
  \arpegioDo \arpegioFa
  re8[ fa8 do'8 sib8~] sib2 |
  mib8[ fa8 sib8 re'8~] re'2 |
  \enlaceDo | <la, do fa>1 |
  re8[ fa8 do'8 sib8~] sib2 | % 23
  mib8[ sol8. re'8.] re'2~ | re'2 |
  mi8[ sib8 re'8 sib8~] sib2 |
  \enlaceDo | <la, do fa>1 |
}

guitarraDos = \absolute {
  \clef "treble_8" \key sib \major
  R1*5 | R2 | R1*15 |
  r4. do''4(\p fa'8 do'4) | fa'1 |
  r2 sib'2~ | sib'2 | R1 |
  <sol do' mib'>1\arpeggio | r4. do''4( fa'8 do'4) |
}

% La resonancia es exclusiva del MIDI de la guitarra I. Se libera
% el pedal justo antes de cada cambio de armonía.
resonar =
#(define-music-function (pulsos) (integer?)
  #{
    s4*#(- pulsos 1)\sustainOn s8. s16\sustainOff
  #})
pedal = {
  \resonar 12 \resonar 10
  \repeat unfold 6 { \resonar 8 }
  \repeat unfold 5 { \resonar 4 }
  \resonar 6 \repeat unfold 3 { \resonar 4 }
}

base = <<
  \new Staff = "Clarinete" \with {
    midiInstrument = "clarinet" midiPanPosition = #-0.24
    midiMinimumVolume = #0.35 midiMaximumVolume = #0.82
  } << \compases \clarinete >>
  \new Staff = "Guitarra I" \with {
    midiInstrument = "electric guitar (clean)" midiPanPosition = #0.35
    midiMinimumVolume = #0.41 midiMaximumVolume = #0.88
  } << \compases \guitarra \pedal >>
  \new Staff = "Guitarra II" \with {
    midiInstrument = "electric guitar (jazz)" midiPanPosition = #-0.45
    midiMinimumVolume = #0.32 midiMaximumVolume = #0.78
  } << \compases \guitarraDos >>
>>

\book {
  \score {
    \new StaffGroup <<
      \new Staff \with { instrumentName = "Violín" shortInstrumentName = "Vl." }
        << \compases \sistemas \violin >>
      \new Staff \with {
        instrumentName = \markup { "Clarinete en Si" \hspace #-0.6 \flat }
        shortInstrumentName = "Cl."
      } << \compases \transpose do re \clarinete >>
      \new Staff \with { instrumentName = "Guitarra I" shortInstrumentName = "Guit. I" }
        << \compases \guitarra >>
      \new Staff \with {
        \RemoveAllEmptyStaves
        instrumentName = "Guitarra II"
        shortInstrumentName = "Guit. II"
      } << \compases \guitarraDos >>
    >>
    \layout {
      ragged-last = ##f
      \context {
        \StaffGroup
        \override StaffGrouper.staff-staff-spacing.basic-distance = #14
        \override StaffGrouper.staff-staff-spacing.stretchability = #3
      }
    }
  }
  \markup \small \italic "La guitarra II es opcional. Entra en el compás 22."

  \score {
    <<
      \new Staff = "Violin" \with {
        midiInstrument = "violin" midiPanPosition = #0.06
        midiMinimumVolume = #0.43 midiMaximumVolume = #0.93
      } << \compases \violin >>
      \base
    >>
    \midi { \tempo 4 = 114 }
  }
}
\book {
  \bookOutputSuffix "sin-violin"
  \score { \base \midi { \tempo 4 = 114 } }
}
