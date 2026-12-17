\version "2.24.4"
\language "espanol"

% Parte de la edición completa revisada el 17-12-2026.
% Fuentes de las notas y anotaciones: el_poder_del_arte_{conjunto,estrofas,c058_c117,c118_c272}.ly
% En los silencios se conserva la duración y se separan los cambios de tempo.
\header {
  title = "El poder del arte"
  subtitle = "Violín"
  composer = "Robe"
  tagline = ##f
}
#(set-global-staff-size 20)
\paper {
  #(set-paper-size "a4")
  left-margin = 15\mm
  right-margin = 15\mm
  top-margin = 12\mm
  bottom-margin = 13\mm
  indent = 0\mm
  ragged-last-bottom = ##f
  ragged-last = ##f
  system-system-spacing.basic-distance = #16
  oddHeaderMarkup = \markup \unless \on-first-page \fill-line {
    "El poder del arte" \italic "Violín" \fromproperty #'page:page-number-string
  }
  evenHeaderMarkup = \oddHeaderMarkup
}

guia = {
  \numericTimeSignature
  \autoLineBreaksOff
  \autoPageBreaksOff
  \barNumberCheck #1
  \time 4/4
  \tempo "Introducción" 4 = 114
  s1*4 | \break
  \barNumberCheck #5
  s1 |
  \time 2/4
  s2 |
  \time 4/4
  s1*4 | \break
  \barNumberCheck #11
  s1*4 | \break
  \barNumberCheck #15
  s1*4 | \break
  \barNumberCheck #19
  s1*5 | \break
  \barNumberCheck #24
  s1 |
  \time 2/4
  s2 |
  \time 4/4
  s1*3 | \break
  \barNumberCheck #29
  \tempo "Estrofa I" 4 = 101
  s1*4 |
  \tempo "Más libre" 4 = 95
  s1*2 | \break
  \barNumberCheck #35
  s1*2 |
  \tempo "Estrofa II" 4 = 111
  s1*9 | \pageBreak
  \barNumberCheck #46
  \tempo "Interludio" 4 = 122
  s1*8 | \break
  \barNumberCheck #54
  s1*4 |
  \tempo "Con pulso" 4 = 123
  s1*2 | \break
  \barNumberCheck #60
  s1*10 | \break
  \barNumberCheck #70
  s1*8 | \break
  \barNumberCheck #78
  \mark \markup \small \italic "Voz y conjunto"
  s1*28 |
  \mark \markup \small \italic "Guitarra"
  s1*12 | \break
  \barNumberCheck #118
  \mark \markup \small \italic "Voz y conjunto"
  s1*20 | \break
  \barNumberCheck #138
  s1*6 | \break
  \barNumberCheck #144
  s1*6 | \pageBreak
  \barNumberCheck #150
  \mark \markup \small \italic "Voz y conjunto"
  s1*23 |
  \time 2/4
  s2 |
  \time 4/4
  \tempo "Más libre" 4 = 101
  s1*6 | \break
  \barNumberCheck #180
  s1*6 | \break
  \barNumberCheck #186
  s1*4 |
  \tempo "Creciendo" 4 = 112
  s1*4 | \break
  \barNumberCheck #194
  \tempo "A tempo" 4 = 123
  s1*14 |
  \mark \markup \small \italic "Guitarra"
  s1*8 | \break
  \barNumberCheck #216
  s1*4 | \break
  \barNumberCheck #220
  \mark \markup \small \italic "Conjunto"
  s1*24 |
  \mark \markup \small \italic "Final"
  s1*5 | \break
  \barNumberCheck #249
  s1*7 | \break
  \barNumberCheck #256
  s1*17 |
  \bar "|."
}

violinInicio = \absolute {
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

violinEstrofas = \absolute {
  R1*3 |
  r4 sib'4.\mp^\markup \small \italic "¿violín?" ( la'4. |
  re''4.) fa''8~ fa''2~ |
  fa''2. r4 |
  R1*2 | R1*3 |
  % 40
  r4. fa''4.\mp^\markup \small \italic "¿violín?" ( sol'4) |
  fa'1~ | fa'4 r4 r2 |
  R1*3 |
  % 46
  R1*4 |
  fa''1\mf^\markup \small \italic "cantabile" ~ |
  fa''8 sol''8( fa''8 mib''4. re''4~ |
  re''1~ |
  re''8 mib''8 re''8 do''4 la'8 sib'4~) |
  sib'4.( fa'8~ fa'2) |
  r8 sol'4( mib'4 re'4.) |
  fa'4.( re'4. do'4) |
  mib'2\> r2\! |
}

violinCentro = \absolute {
  % 58–65. Cola de la frase anterior y figuración bajo la voz.
  r2 fa'2\p~ | fa'4 r2. | R1*4 |
  r2^\markup \small \italic "aprox." mib''8( re''8 mib''8 sol''8) |
  sib''8( sol''8 fa''4 do''8 sib'4.) |
  % 66–69
  sib'1\mp |
  fa''2( mib''4 re''4~ | re''2.) r4 | R1 |
  % 70–77
  r2 sib''2~ | sib''8 fa''4. sol''4 fa''4 |
  sib''2. r4 | r2 sol''2 |
  sib''2. r4 | r2 fa''2~ | fa''2 re''2 | sib''2 r2 |
  % 78–105
  R1*28 |
  % 106–113. Se conserva solo la respuesta al solo de guitarra.
  R1*5 |
  r2 mib''4\mp^\markup \small \italic "aprox." ( re''4 |
  do''2) r2 | R1*5 |
}

violinA = \absolute {
  R1*14 |
  % 132. La nota mantenida y el arrastre se oyen sobre guitarras.
  r2 do''2\mp^\markup \small \italic "¿violín?" ~ |
  do''4 \glissando reb''4 do''4( re''4~ |
  re''1~ | re''1~ | re''1~ | re''2.) r4 |
  mib''2( re''2 | mib''2 re''2) |
  do''2. r4 | R1 |
}

violinB = \absolute {
  mib''2\mp^\markup \small \italic "atribución dudosa" ( re''2 | mib''4 re''4 do''2) |
  sib'2( do''2 | sib'2 do''2) |
  sib'2.( do''4 | sib'4) r4 r2 |
  do''2. r4 | R1 |
  R1*16 |
}

violinC = \absolute {
  R1*7 | R2 | R1*6 |
  % 180–181. Vibrato sobre el re de la segunda línea.
  r2 fa''2\p( | sib'8 sol'4. fa'2) |
  R1*2 |
  % 184–187
  r2 la'2~ | la'1( | sib'1~ | sib'2) r2 |
  % 188–189
  r4 sib'4.( la'4. | re''4. sol'8~ sol'2) |
  R1*4 |
}

violinD = \absolute {
  R1*14 |
  % 208–213. La línea más expuesta pertenece a la guitarra eléctrica.
  R1*6 |
  % 214–219. Se reduce el fondo sostenido, de atribución incierta.
  r2 sib'2\p^\markup \small \italic "aprox." ( | sol'1) |
  sol'2( mi'2 | mi''2 sib'2) |
  mib'1~ | mib'2 r2 |
}

violinE = \absolute { R1*24 | }

violinF = \absolute {
  R1*3 |
  % Anacrusa del 248.
  r2. re''8\mp( mib''8 |
  do''8 sib'4.~ sib'2) |
  % 249–251
  do''4( re''2) fa''16\mf( sol'' sib'' do''' \glissando |
  re'''2 sib''4 sol''4) |
  do''4( sib'4 sol'4 fa'4) |
  R1*4 |
  % 256–260. Respuestas breves por debajo de la guitarra.
  r2. do''4\mp^\markup \small \italic "aprox." ~ |
  do''2 r4 do''4 | sib'4 mib''4 r2 | R1 |
  re''1\p^\markup \small \italic "¿violín?" |
  R1*12 |
}

violinFinal = {
  \barNumberCheck #118 \violinA
  \barNumberCheck #142 \violinB
  \barNumberCheck #166 \violinC
  \barNumberCheck #194 \violinD
  \barNumberCheck #220 \violinE
  \barNumberCheck #244 \violinF
  \barNumberCheck #273
}

\score {
  \new Staff \with {
    midiInstrument = "violin"
    midiMinimumVolume = #0.40
    midiMaximumVolume = #0.85
  } <<
    \guia
    \compressMMRests { \violinInicio \violinEstrofas \violinCentro \violinFinal }
  >>
  \layout {
    \context {
      \Score
      \override BarNumber.break-visibility = ##(#f #f #t)
    }
  }
  \midi { }
}
