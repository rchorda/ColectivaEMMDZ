\version "2.24.4"
\language "espanol"

% 15-12-2026 · Lectura de oído de la mezcla de estudio.
% https://www.youtube.com/watch?v=HFIwMQkDR4I&t=238s
% Sigue al archivo el_poder_del_arte_c058_c117.ly, sin solapamiento.
% Referencias aproximadas en el disco y numeración de esta edición:
% 118 3:58 / 132 4:25 / 150 5:00 / 174 5:46 / 190 6:24
% 194 6:33 / 208 7:00 / 220 7:24 / 244 8:10 / 260 8:42 / 269 9:00.
% La métrica en 173, el rubato y el número de compases del acorde final
% son decisiones de edición. La duración del calderón es orientativa.
% Canto sin letra. Se reducen portamentos, desdoblamientos y rasgueos.
% Revisión de la mezcla, 17-12-2026. En 132–149 se mantiene la atribución provisional.
% 180–189 separa las dos líneas. El si bemol de paso y el registro en 189 son aproximados.
% En 208–221 y 246–260 la guitarra solista se escribe a altura real como guía.
% 249–250 regulariza la subida al re6 y el descenso. El portamento se indica solo en papel.
% Un silencio indica que no se ha identificado una línea independiente.
% El clarinete del MIDI sirve para separar la segunda línea del violín.
% Render con GeneralUser-GS.sf2, como en la introducción.

\header {
  title = "El poder del arte"
  subtitle = "Voz y conjunto · Compases 118–272"
  composer = "Robe · Se nos lleva el aire (2023)"
  tagline = ##f
}
#(set-global-staff-size 15)
\paper {
  #(set-paper-size "a4")
  top-margin = 12\mm
  bottom-margin = 13\mm
  left-margin = 15\mm
  right-margin = 15\mm
  indent = 23\mm
  short-indent = 13\mm
  ragged-last-bottom = ##f
  system-system-spacing.basic-distance = #16
  markup-system-spacing.basic-distance = #13
}

comun = { \key sib \major \numericTimeSignature \time 4/4 }
guia = {
  \set Score.currentBarNumber = #118
  \bar ""
  \tempo "Con pulso" 4 = 123
  s1*4 \break s1*4 \break s1*4 \break s1*2 \bar "||" s1*2 \pageBreak
  s1*4 \break s1*4 \break s1*4 \break s1*4 \bar "||" \pageBreak
  \mark \markup \small \bold "Voz"
  s1*4 \break s1*4 \break s1*4 \break s1*4 \pageBreak
  s1*4 \break s1*3 \time 2/4 s2 \bar "||" \break
  \time 4/4 \tempo "Más libre" 4 = 101
  s1*4 \break s1*4 \pageBreak
  s1*4 \break s1*4 \break
  \tempo "Creciendo" 4 = 112 s1*4 \bar "||" \break
  \tempo "A tempo" 4 = 123 s1*4 \pageBreak
  s1*4 \break s1*4 \break s1*2 \bar "||" s1*2 \break s1*4 \pageBreak
  s1*4 \break s1*2 \bar "||" s1*2 \break s1*4 \break s1*4 \pageBreak
  s1*4 \break s1*4 \break s1*4 \break s1*2 \bar "||" s1*2 \pageBreak
  % El glissando de 249 a 250 queda dentro del mismo sistema.
  s1*5 \break s1*3 \pageBreak
  s1*4 \break s1*2 \bar "||" s1*2 \pageBreak
  s1*4 \break s1*3 \break s1*4 \bar "|."
}

arpegioRe = \absolute { re8 fa do' re' sib fa do' sib | }
arpegioSib = \absolute { sib,8 re fa do' re' sib fa re | }
arpegioMib = \absolute { mib8 sol sib re' mib' sib sol do' | }

% Reducción rítmica. Cada grupo de acordes corresponde a un compás.
sincopa =
#(define-music-function (acorde) (ly:music?)
  #{ \fixed do { $acorde q16 r8 q8~ q4 q8 r8 } #})
% La primera duración de cada patrón sincopado es una corchea con puntillo.
baseSib = \absolute { \sincopa <fa sib re'>8. | }
baseMib = \absolute { \sincopa <mib sol sib>8. | }
baseMi = \absolute { \sincopa <mi sol sib re'>8. | }
abierto = \absolute {
  <fa sib re'>4 q8 <fa sib do'>8~ q4 <fa sib re'>8 q |
  <sol do' mib'>4 q8 q8~ q8 <sol sib mib'>8 <sol do' mib'>4 |
  <sol sib re'>4 q8 q8~ q4 <sol la re'>8 <sol sib re'> |
  <mi la do'>4 <mi la re'>8 <mi la do'>8~ q4 <fa la do'>4 |
}
bajoSib = \absolute { sib,,8. sib,,16 r8 sib,8~ sib,4 sib,,8 fa, | }
bajoMib = \absolute { mib,8. mib,16 re8 do8~ do8 sib,8 sib, fa, | }
bajoAbierto = \absolute {
  sib,4 sib,8 sib,~ sib,4 sib,8 sib, |
  do4 do8 do~ do4 do8 re, |
  sol,4 sol,8 sol,~ sol,4 sol,8 sol, |
  la,4 la,8 la,~ la,4 la,8 la, |
}

menor = \absolute {
  <sol do' mib'>4 q8 q~ q4 q8 <sol sib mib'> |
  <sol do' mib'>4 q8 q~ q8 <sol sib mib'>8 <sol do' mib'>4 |
}
mayor = \absolute {
  <sol do' mi'>4 q8 q~ q4 q8 q |
  <sol do' mi'>4 q8 q~ q8 q q4 |
}
dominante = \absolute {
  <fa la do'>4 q8 q~ q4 q8 q |
  q4 q8 q~ q8 q q4 |
}
septima = \absolute {
  <fa la mib'>4 q8 q~ q4 q8 q |
  q4 q8 q~ q8 q q4 |
}
bemol = \absolute {
  <mib sol sib>4 q8 q~ q4 q8 q |
  <sol sib mib'>4 q8 q~ q8 q q4 |
}
relativo = \absolute {
  <sol sib re'>4 q8 q~ q4 q8 q |
  q4 q8 q~ q8 q q4 |
}
bajada = \absolute {
  <fa sib re'>4 q8 q~ q4 q8 q |
  <mi la do'>4 q8 q~ q4 q8 q |
  <sol sib re'>4 q8 q~ q4 q8 q |
  <fa la do'>4 q8 q~ q4 q8 q |
}
raizDo = \absolute { do4 sol,8 do~ do4 sol,8 do | do4 do8 sol,~ sol,4 do4 | }
raizFa = \absolute { fa,4 do8 fa,~ fa,4 do8 fa, | fa,4 fa,8 do~ do4 fa,4 | }
raizMib = \absolute { mib,4 sib,8 mib,~ mib,4 sib,8 mib, | mib,4 mib,8 sib,~ sib,4 mib,4 | }
raizSol = \absolute { sol,4 re8 sol,~ sol,4 re8 sol, | sol,4 sol,8 re~ re4 sol,4 | }
descenso = \absolute {
  sib,4 sib,8 sib,~ sib,4 sib,,4 |
  la,4 la,8 la,~ la,4 la,,4 |
  sol,4 sol,8 sol,~ sol,4 sol,,4 |
  fa,4 fa,8 fa,~ fa,4 fa,4 |
}

% 118–141
vozA = \absolute {
  r8 sol4.~ sol4 r4 |
  re'4\mf mib'8 re' do'4 do' |
  la2. r4 | r2 r4 r8 do' |
  re'4. r8 r2 |
  re'8 mib' re'4 do'8 sib re'4 |
  re'4. do'8 r2 |
  re'4 re'8 re' do'4 sib |
  re'4( do'2.) | r2 r4 r8 re'8 |
  re'2 do'4 r | re'4 re'8 do' sib4 r8 sol' |
  re'4. r8 do'4 r |
  re'4 re' do'8 sib r4 |
  re'2( do'2) |
  R1*9 |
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
otraA = \absolute {
  R1*16 |
  sol'1\p~ | sol'1~ | sol'1~ | sol'1~ |
  sol'1~ | sol'1 | R1*2 |
}
acordesA = \chordmode {
  \repeat unfold 3 { do1:m do:m fa fa mib mib }
  do1 do mib mib fa fa |
}
guitarraA = { \repeat unfold 3 { \menor \dominante \bemol } \mayor \bemol \dominante }
bajoA = { \repeat unfold 3 { \raizDo \raizFa \raizMib } \raizDo \raizMib \raizFa }

% 142–165
vozB = \absolute {
  R1*8 |
  la4\mf sib8 la r8 sib la4 |
  r8 la8 sib4 la8 r8 sib4 |
  r8 la8 r8 la sib8 r8 la4 |
  r4 re'8( do'8) sol4 r4 |
  la4 sib8 la r8 sib la4 |
  r8 la8 sib4 la8 sib sib4 |
  la4 sib8 la r4 la8( sib) |
  do'8( re'4.) r4 sib4 |
  re'4. r8 r2 |
  re'8 mib' re'4 re'8 do' do'4 |
  re'4. r8 r2 |
  r8 re'8 re'8 mib' re'8 do' do'4 |
  r8 mib'4.~ mib'4 re'4 |
  do'8 r8 r2 r4 |
  re'4 r4 r2 |
  re'4 re'8 mib' re'8 do' do'4 |
}
violinB = \absolute {
  mib''2\mp^\markup \small \italic "atribución dudosa" ( re''2 | mib''4 re''4 do''2) |
  sib'2( do''2 | sib'2 do''2) |
  sib'2.( do''4 | sib'4) r4 r2 |
  do''2. r4 | R1 |
  R1*16 |
}
otraB = \absolute { R1*24 | }
acordesB = \chordmode {
  mib1 mib do:m do:m mib mib fa fa |
  \repeat unfold 2 { mib1 mib sol:m sol:m }
  mib1 mib do:m do:m fa:7 fa:7 mib mib |
}
guitarraB = {
  \bemol \menor \bemol \dominante
  \repeat unfold 2 { \bemol \relativo }
  \bemol \menor \septima \bemol
}
bajoB = {
  \raizMib \raizDo \raizMib \raizFa
  \repeat unfold 2 { \raizMib \raizSol }
  \raizMib \raizDo \raizFa \raizMib
}

% 166–193. La breve transición antes de la guitarra se cuenta en 2/4.
vozC = \absolute {
  re'4. r8 r2 | re'4 re' do' sib |
  mib'1 | re'1 | r8 re'2. r8 |
  r4. do'8~ do'2~ | do'8 r8 r2. | r4 re'4~ |
  % 174
  re'1\p |
  re'8 do'4 sib8 la4 sol4 |
  fa4 r4 r2 |
  r8 sib4 la8 sol4 r4 |
  r8 fa4 r8 r2 |
  r4 sol4 fa8 mib4 mib8 |
  R1*2 |
  % 182
  re'1\mp~ | re'4 do'8 sib~ sib4 la4 |
  fa4 sib8 r8 r2 |
  r8 sib4 la8 sol4 fa4 |
  r4 fa8 r8 r2 |
  r4 sol4 fa4 mib4 |
  R1 | r2. sib4~ |
  % 190
  sib2. r4 | r4 sib8( re'8) do'4 do'4 |
  r2. sol4 | sib4 re'2 r4 |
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
otraC = \absolute {
  R1*7 | R2 | R1*6 |
  r2 re''2\p | r2 re'2 |
  R1*2 |
  r2 do'2~ | do'1( | re'1~ | re'2) r2 |
  R1*6 |
}
acordesC = \chordmode {
  do1:m do:m fa:7 fa:7 fa fa fa fa2 |
  \repeat unfold 2 { sib1/re mib:maj7 sib/re mib:maj7 sib/re do:m7 sib/re mib:maj7 }
  do1:m7 do:m7 fa:sus4 fa |
}
guitarraC = \absolute {
  \menor \septima \dominante
  <fa la do'>2 q4 q | <fa la do'>2 |
  \repeat unfold 2 {
    \arpegioRe \arpegioMib \arpegioRe \arpegioMib
    \arpegioRe do8 sol sib mib' do' sib sol mib |
    \arpegioRe \arpegioMib
  }
  do8 sol sib mib' do' sib sol mib |
  do8 mib sol sib do' mib' sol' mib' |
  <fa sib do'>2 q4 q | <fa la do'>2 q4 q |
}
bajoC = \absolute {
  \raizDo \raizFa \raizFa
  fa,2 do4 fa, | fa,2 |
  R1*16 |
  do4 sol,8 do~ do4 sol,8 do |
  do4 sol,8 do~ do4 sib,4 |
  fa,2 do4 fa, | fa,2 do4 fa, |
}

% 194–219
vozD = \absolute {
  re'8\mf r8 fa4 r2 |
  r4 fa4 sib4 re'4~ |
  re'4 r4 sib2 |
  re'4 do' sib la |
  sib2. r4 | r4 sol4 sib4 do'4 |
  re'4 mib'4 r2 | r4 sol4 sib4 do'4 |
  re'4 re'8 re'~ re'4 r4 |
  do'4 sib8 r8 do'4 re'4~ |
  re'4 r4 sib4 re'4 |
  re'4 do' sib la |
  sib2. re'4~ | re'4 sib8 sol8 r2 |
  R1*12 |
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
otraD = \absolute {
  R1*6 |
  fa'2\p( mib'2 | re'2 do'2) |
  R1*12 |
  re'1\p( | mib'1) | re'1 | mi'1 |
  sib'1~ | sib'2 r2 |
}

solista = \absolute {
  \comun
  R1*55 | R2 | R1*34 |
  \barNumberCheck #208
  fa'4.\mf^\markup \small \italic "guitarra eléctrica" ( do''8~ do''8 sib'8 fa'4) |
  fa'4. mib''8~ mib''4 fa'4 |
  re''4( fa''8 re''8 do''4 sib'4) |
  re''2( do''4 re''4) |
  fa''2 do''4 fa''4 |
  do''2 fa''4 sol''4 |
  fa''4( mib''8 sib'8 mib'4 sib'4) |
  do''4( sib'4 sol'2) |
  mi'2 fa'4 sol'4 |
  re''2( sib'2) |
  sol''4( fa''4 sol''4 fa''4) |
  mib''4 re''4 do''4 sib'4 |
  fa''4( mib''4 do''4 sib'4) | sol'2 r2 |
  R1*24 |
  \barNumberCheck #246
  r2 sib'2\mf | re''4( mib''4 sol''2) |
  R1*4 |
  \barNumberCheck #252
  re''4( sol''4 mib''4 do''4) |
  re''2 sol''4 do''4 |
  fa''4( sol''4 fa''2 | mib''4 fa''4 do''4 re''4) |
  mi'2( sol'4 re''4 | mi''2 sol''2) |
  mib''2( sol''2 | sol''4 la''4 sib''4 do'''4) |
  sib''2\> r2\! |
  R1*12 | \barNumberCheck #273
}
acordesD = \chordmode {
  sib1 la:m sol:m fa do:m do:m fa:sus4 fa |
  sib1 la:m sol:m fa do:m7 do:m7 |
  \repeat unfold 4 { sib1 mib }
  mi1:m7.5- mi:m7.5- mib mib |
}
guitarraD = {
  \bajada \menor
  \absolute { <fa sib do'>4 q8 q~ q4 q4 | <fa la do'>4 q8 q~ q4 q4 | }
  \bajada \menor
  \repeat unfold 4 { \baseSib \baseMib }
  \baseMi \baseMi \baseMib \baseMib
}
bajoD = {
  \descenso \raizDo \raizFa \descenso \raizDo
  \repeat unfold 4 { \bajoSib \absolute { mib,4 mib,8 mib,~ mib,4 mib,8 fa, | } }
  \absolute { mi,4 mi,8 mi,~ mi,4 sib,4 | mi,4 mi,8 mi,~ mi,2 | }
  \raizMib
}

% 220–243
vozE = \absolute {
  R1 | r2 r4 do'4 |
  mib'8\f re'4. sib4 r8 do'8 |
  do'8 re' re'4 mib'4 mib'8( fa'~ |
  fa'4) re'4 do'4 r8 fa'8~ |
  fa'8 mib' re'4 re'8 do' do'4 |
  re'4. r8 r4 r8 re'8 |
  mib'8 re' re'4 do'8 do' do'4 |
  re'4 sib4 do'2 |
  do'4 re'8 mib' mib'4 mib'8( fa'~ |
  fa'4) r4 r2 |
  do'8 re'4 mib'8~ mib'4 mib'8 fa'~ |
  fa'4 re'4 do'4 sib4 |
  fa'8 mib' re'4 re'8 do' do'4 |
  re'4 re'4. r8 r4 |
  mib'8 re' re'4 do'4 do'4 |
  sib2. r4 |
  r4 re'8 mib' mib'4 mib'8( fa'~ |
  fa'4) r4 r2 |
  do'8 re'4 mib'8~ mib'4 mib'8 fa'~ |
  fa'4 re'4 do'4 sib4 |
  fa'8 mib' re'4 r8 do'8 do'4 |
  re'2 re'4 r4 |
  mib'8 re' re'4 do'4 do'4 |
}
violinE = \absolute { R1*24 | }
otraE = \absolute { R1*24 | }
acordesE = \chordmode {
  \repeat unfold 6 { sib1 do:m sol:m la2.:m fa4/la }
}
guitarraE = { \repeat unfold 6 { \abierto } }
bajoE = { \repeat unfold 6 { \bajoAbierto } }

% 244–272. Los últimos compases representan la resonancia del acorde final.
vozF = \absolute {
  sib1\mf | re'4 re'8 re'~ re'4 re'4 | re'4 r4 r2 | R1 |
  R1*10 |
  sib1~\mp | sib1~ | sib1 |
  re'2. do'4 | sib2. r4 |
  sib8( do' re'4) do'2 | sib2. r4 |
  r8 re'4. re'4 do'4 | sib2. r4 |
  sib8 do' sib2. |
  fa4 r4 sib8 r8 r4 |
  R1*4 |
}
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
otraF = \absolute {
  R1*4 |
  \repeat unfold 4 { fa'2\p sib'2 | sol'2 fa'2 | }
  mi'2 sib'4 sol'4 | mi'2 sol'2 |
  mib'2 sol'2 | sib'2 do''2 |
  R1*13 |
}
acordesF = \chordmode {
  \repeat unfold 2 { sib1 mib }
  \repeat unfold 4 { sib1 mib/sib }
  mi1:m7.5- mi:m7.5- mib mib |
  \repeat unfold 4 { sib1 mib/sib }
  mib1/sib | mib1*4/sib |
}
guitarraF = \absolute {
  \repeat unfold 6 { \baseSib \baseMib }
  \baseMi \baseMi \baseMib \baseMib
  \repeat unfold 4 { \arpegioSib \arpegioMib }
  <sib, mib sol sib>4 q8 q~ q4 q |
  <sib, mib sol sib mib'>1\arpeggio\> ~ q1~ q1~ q1\fermata\! |
}
bajoF = \absolute {
  \repeat unfold 2 { \bajoSib mib,4 mib,8 mib,~ mib,4 mib,8 fa, | }
  \repeat unfold 8 { sib,,8. sib,,16 r8 sib,8~ sib,4 sib,,4 | }
  mi,4 mi,8 mi,~ mi,4 sib,4 | mi,4 mi,8 mi,~ mi,2 |
  \raizMib
  \repeat unfold 4 { sib,,2 sib,4 sib,,4 | sib,2 sib,,4 sib,4 | }
  sib,4 sib,8 sib,~ sib,4 sib, |
  sib,1~ sib,1~ sib,1~ sib,1\fermata |
}

canto = {
  \comun \clef "treble_8"
  \barNumberCheck #118 \vozA
  \barNumberCheck #142 \vozB
  \barNumberCheck #166 \vozC
  \barNumberCheck #194 \vozD
  \barNumberCheck #220 \vozE
  \barNumberCheck #244 \vozF
  \barNumberCheck #273
}
violin = {
  \comun
  \barNumberCheck #118 \violinA
  \barNumberCheck #142 \violinB
  \barNumberCheck #166 \violinC
  \barNumberCheck #194 \violinD
  \barNumberCheck #220 \violinE
  \barNumberCheck #244 \violinF
  \barNumberCheck #273
}
respuesta = {
  \comun
  \barNumberCheck #118 \otraA
  \barNumberCheck #142 \otraB
  \barNumberCheck #166 \otraC
  \barNumberCheck #194 \otraD
  \barNumberCheck #220 \otraE
  \barNumberCheck #244 \otraF
  \barNumberCheck #273
}
guitarra = {
  \comun \clef "treble_8"
  \barNumberCheck #118 \guitarraA
  \barNumberCheck #142 \guitarraB
  \barNumberCheck #166 \guitarraC
  \barNumberCheck #194 \guitarraD
  \barNumberCheck #220 \guitarraE
  \barNumberCheck #244 \guitarraF
  \barNumberCheck #273
}
bajo = {
  \comun \clef bass
  \barNumberCheck #118 \bajoA
  \barNumberCheck #142 \bajoB
  \barNumberCheck #166 \bajoC
  \barNumberCheck #194 \bajoD
  \barNumberCheck #220 \bajoE
  \barNumberCheck #244 \bajoF
  \barNumberCheck #273
}
armonia = {

  \barNumberCheck #118 \acordesA
  \barNumberCheck #142 \acordesB
  \barNumberCheck #166 \acordesC
  \barNumberCheck #194 \acordesD
  \barNumberCheck #220 \acordesE
  \barNumberCheck #244 \acordesF
  \barNumberCheck #273
}
partes = <<
  \new Staff = "Voz" \with {
    instrumentName = "Voz" shortInstrumentName = "Voz"
    midiInstrument = "voice oohs"
    midiMinimumVolume = #0.50 midiMaximumVolume = #0.92
  } << \guia \canto >>
  \new Staff = "Violin" \with {
    instrumentName = "Violín" shortInstrumentName = "Vl."
    midiInstrument = "violin" midiPanPosition = #0.12
    midiMinimumVolume = #0.40 midiMaximumVolume = #0.85
  } \violin
  \new Staff = "Respuesta" \with {
    \RemoveAllEmptyStaves
    instrumentName = "2.ª línea" shortInstrumentName = "2.ª"
    midiInstrument = "clarinet" midiPanPosition = #-0.27
    midiMinimumVolume = #0.25 midiMaximumVolume = #0.67
  } \respuesta
  \new Staff = "Solista" \with {
    \RemoveAllEmptyStaves
    instrumentName = "Guit. solista" shortInstrumentName = "G. sol."
    midiInstrument = "overdriven guitar" midiPanPosition = #-0.13
    midiMinimumVolume = #0.26 midiMaximumVolume = #0.63
  } \solista
  \tag #'papel \new ChordNames \with {
    \override ChordName.font-size = #-0.6
    \override VerticalAxisGroup.nonstaff-unrelatedstaff-spacing.padding = #1.5
  } { \armonia }
  \new Staff = "Guitarra" \with {
    instrumentName = "Guitarra" shortInstrumentName = "Guit."
    midiInstrument = "electric guitar (clean)" midiPanPosition = #0.3
    midiMinimumVolume = #0.32 midiMaximumVolume = #0.73
  } \guitarra
  \new Staff = "Bajo" \with {
    instrumentName = "Bajo" shortInstrumentName = "B."
    midiInstrument = "electric bass (finger)"
    midiMinimumVolume = #0.26 midiMaximumVolume = #0.62
  } \bajo
>>

\score {
  \new StaffGroup \partes
  \layout {
    ragged-last = ##f
    \context {
      \Score
      \override BarNumber.break-visibility = ##(#f #f #t)
    }
  }
}
\markup \small \column {
  \line { \bold "Lectura de oído." "La voz recoge las alturas principales. La guitarra resume la armonía y el ritmo." }
  \line { "El reparto entre el violín y la segunda línea es provisional. Ambas partes están escritas a altura real." }
  \line { "La guitarra solista y el bajo se leen a altura real. El final representa la resonancia del acorde." }
}
\score { \removeWithTag #'papel \partes \midi { } }
