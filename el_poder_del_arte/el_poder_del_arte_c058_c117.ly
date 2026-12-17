\version "2.24.4"
\language "espanol"

% 15-12-2026 · Transcripción de oído a partir de la mezcla de estudio
% https://www.youtube.com/watch?v=HFIwMQkDR4I&t=121s
% Sigue a el_poder_del_arte_estrofas.ly (c. 29–57). No se repite el enlace.
% C. 58 2:01.0, 66 2:16.6, 70 2:24.4, 78 2:40.0, 86 2:55.6,
% 94 3:11.2, 102 3:26.8, 106 3:34.6, 114 3:50.3, 118 3:58.1.
% Pulso regularizado con los ataques de bajo y batería. Se han aproximado
% las inflexiones vocales y reducido guitarras superpuestas a una parte.
% Revisión de la mezcla, 17-12-2026. El clarinete representa la respuesta.
% 64–65 y 111–113 son esbozos. La voz aguda de los coros no se dobla en el violín.
% El solo eléctrico de 106–113 se muestra a altura real como guía reducida.
% Audio de ensayo: ./render_wav.sh con GeneralUser-GS.sf2, como en la introducción.

\header {
  title = "El poder del arte"
  subtitle = "Voz y conjunto · Compases 58–117"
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
  \set Score.currentBarNumber = #58
  \bar ""
  \tempo "Con pulso" 4 = 123
  s1*4 \break s1*4 \bar "||" \break
  s1*4 \break s1*4 \pageBreak
  s1*4 \bar "||" \break
  \mark \markup \small \bold "Vuelve la voz"
  s1*4 \break s1*4 \bar "||" \break
  \mark \markup \small \bold "Con más fuerza"
  s1*4 \pageBreak
  s1*4 \break s1*4 \break s1*4 \bar "||" \break
  s1*4 \pageBreak
  \mark \markup \small \bold "Instrumental"
  s1*4 \break s1*4 \bar "||" \break
  s1*4 \bar "||"
}

canto = \absolute {
  \comun \clef "treble_8"
  % 58
  r8 la16(\mf sib) sib8 sib~ sib4 r4 |
  r8 sib r8 sib sib do'( re'4) |
  r8 sib r8 sib sib8. sib16 sib8 r |
  r8 sib sib sib~ sib do'( re'4) |
  r8 sib sib8. do'16( re'8 sib sol4) |
  r4 sib8. re'16~ re'8( do' sib) r |
  r8 sib sib do'( re' do' sib sol) |
  r8 sib sib8. re'16~ re'8 sib do'4 |
  % 66
  do'4( sib2.) | re'1~ | re'8 r8 r2. | R1 |
  R1*8 |
  % 78
  r4 sib8 sib sib8. la16 sib4 |
  sib8 r8 r8 sib sib do'( re'4) |
  r8 sib sib sib r8 sib r8 sib |
  sib8 sib r8 sib sib do'( re'4) |
  r8 sib sib4 re'8( do' sib) r |
  sib8 sib sib4 do'8( re' do' sib) |
  r8 sib sib sib re'8( do' sib) r |
  sib8 re' sib sib re'8 sib do'4 |
  % 86
  sib4\f sib8 sib do'4 sib8 r |
  r8 mib' mib' re' re' do' do'4~ |
  do'8( re'4) r8 r4 r8 do'8 |
  do'8 re' r8 re' mib'4 mib'8( fa'~ |
  fa'4) re'4 do'4 sib8 fa'~ |
  fa'8 mib' re' re' r8 do'4 do'8( |
  re'4.) r8 r2 |
  mib'8 re' re'4 do'8 do' do'4 |
  % 94
  sib4 sib8 sib do'4 r8 sib |
  do'4 re'8 mib' mib'4 mib'8( fa'~ |
  fa'4) r4 r2 |
  do'8 re' re'4 mib'8 mib'4 fa'8~ |
  fa'4 re'4 do'4 sib4 |
  fa'8 mib' re'4 r8 do'4 do'8( |
  re'4.) r8 r2 |
  mib'8 mib' re'4 do'8 do' do'4 |
  % 102
  re'1~ | re'1~ | re'4 r4 r2 | R1 |
  R1*7 |
  r2 r8 sib8 sib4 |
  % 114
  re'2.\mf r4 |
  re'8 mib' re'4 do'4 r8 sib~ |
  sib4 r2 r8 do'8 |
  re'8 mib' re'4 do'4 do'4 |
}

violin = \absolute {
  \comun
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
  do''2) r2 | R1 |
  R1*4 |
}

solista = \absolute {
  \comun
  R1*48 |
  \barNumberCheck #106
  fa''1\mf^\markup \small \italic "guitarra eléctrica" ( |
  sol''1 | fa''2 sol''2) |
  la''4( sol''2 la''4) |
  re'''4( do'''4 sib''4. la''8 |
  la''4 sol''4 fa''2) |
  re''4( do''4 sib'2~ | sib'2) r2 |
  R1*4 | \barNumberCheck #118
}

respuesta = \absolute {
  \comun
  R1*8 | fa'1\p | R1*3 |
  sib1\mp | re'2. do'4 | sib2. r4 | do'8 re'8 r4 r2 |
  sib2. r4 | r8 re'4. re'4 do'4 | sib2. r4 | do'4 sib2. |
  R1*28 |
  re''1\mp( | mib''1 | re''2 mib''2) |
  do''2( mib''2) | fa''1 | mib''4( re''4 do''2) |
  sib'1~ | sib'2 r2 |
  R1*4 |
}

% Reducción rítmica. Cada grupo de acordes corresponde a un compás.
sincopa =
#(define-music-function (acorde) (ly:music?)
  #{ \fixed do { $acorde q16 r8 q8~ q4 q8 r8 } #})
% La primera duración de cada patrón sincopado es una corchea con puntillo.
baseSib = \absolute { \sincopa <fa sib re'>8. | }
baseMib = \absolute { \sincopa <mib sol sib>8. | }
baseMi = \absolute { \sincopa <mi sol sib re'>8. | }
entrada = {
  \baseSib \baseMib \baseSib \baseMib
  \baseMi \baseMi \baseMib
  \absolute { <mib sol sib>4 <fa sib re'>8 <sol do' mib'>8~ q4 <fa sib re'>4 | }
}
abierto = \absolute {
  <fa sib re'>4 q8 <fa sib do'>8~ q4 <fa sib re'>8 q |
  <sol do' mib'>4 q8 q8~ q8 <sol sib mib'>8 <sol do' mib'>4 |
  <sol sib re'>4 q8 q8~ q4 <sol la re'>8 <sol sib re'> |
  <mi la do'>4 <mi la re'>8 <mi la do'>8~ q4 <fa la do'>4 |
}
guitarra = \absolute {
  \comun \clef "treble_8"
  \entrada
  % 66
  \baseSib \baseMib \baseSib
  <mib sol sib>8 q r4 q8 q <fa la do'>4 |
  \repeat unfold 3 { \baseSib \baseMib }
  \baseSib <mib sol sib>2 <sol do' mib'>4 <fa sib re'>4 |
  % 78
  \entrada
  % 86
  \repeat unfold 4 { \abierto }
  % 102
  \baseSib \baseMib \baseSib
  <mib sol sib>4 q8 q~ q4 <mib sol do'>4 |
  % 106
  \repeat unfold 2 {
    <fa sib re'>4 q8 q~ q4 q8 q |
    <sol sib mib'>4 q8 q~ q4 q8 q |
    <re fa sib>4 q8 q~ q4 <fa sib re'>4 |
    <mib sol sib>4 q8 q~ q4 <sol sib mib'>4 |
  }
  % 114
  \baseSib \baseMib
  <re fa sib>4 q8 q~ q4 q4 |
  <mib sol sib>4 q8 q~ q4 <sol sib mib'>4 |
}
bajoSib = \absolute { sib,,8. sib,,16 r8 sib,8~ sib,4 sib,,8 fa, | }
bajoMib = \absolute { mib,8. mib,16 re8 do8~ do8 sib,8 sib, fa, | }
bajoEntrada = \absolute {
  \repeat unfold 2 { \bajoSib \bajoMib }
  mi,8. mi,16 r8 mi,8~ mi,4 mi,8 mi, |
  mi,8. mi,16 mi,8 mi,~ mi,4 sib,8 mi, |
  mib,8. mib,16 r8 mib,8~ mib,4 mib,8 mib, |
  mib,4 re8 do8~ do4 do8 sib, |
}
bajoAbierto = \absolute {
  sib,4 sib,8 sib,~ sib,4 sib,8 sib, |
  do4 do8 do~ do4 do8 re, |
  sol,4 sol,8 sol,~ sol,4 sol,8 sol, |
  la,4 la,8 la,~ la,4 la,8 la, |
}
bajo = \absolute {
  \comun \clef bass
  \bajoEntrada
  % 66
  \bajoSib mib,8. mib,16 r8 mib,8~ mib,2 |
  \bajoSib mib,4 mib,8 mib,~ mib,4 mib,8 fa, |
  \repeat unfold 3 { sib,,8. sib,,16 r8 sib,8~ sib,4 sib,,4 | }
  mib,4 sol,8 lab,8 sib,8 do re sib, |
  \repeat unfold 4 { sib,,8. sib,,16 r8 sib,8~ sib,4 sib,,4 | }
  % 78
  \bajoEntrada
  \repeat unfold 4 { \bajoAbierto }
  % 102
  \repeat unfold 2 {
    \bajoSib mib,4 mib,8 mib,~ mib,4 mib,8 mib, |
  }
  % 106
  \repeat unfold 2 {
    \bajoSib mib,4 mib,8 mib,~ mib,4 mib,8 mib, |
    re,4 re,8 re,~ re,4 re,8 re, |
    mib,4 mib,8 mib,~ mib,4 mib,8 fa, |
  }
  \bajoSib mib,4 mib,8 mib,~ mib,4 mib,8 mib, |
  re,4 re,8 re,~ re,4 re,8 re, |
  mib,4 mib,8 mib,~ mib,4 mib,4 |
}

cifradoEntrada = \chordmode {
  sib1 mib sib mib mi:m7.5- mi:m7.5- mib mib4 sib8/re do4.:m7 sib4 |
}
armonia = \chordmode {
  \cifradoEntrada
  sib1 mib sib mib2. fa4 |
  sib1 mib/sib sib mib |
  sib1 mib/sib sib mib2/sib do4:m sib |
  \cifradoEntrada
  \repeat unfold 4 { sib1 do:m sol:m la2.:m fa4/la }
  sib1 mib sib mib |
  \repeat unfold 3 { sib1 mib sib/re mib }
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
  \line { "La guitarra solista y el bajo se leen a altura real. El clarinete identifica la segunda línea en el audio." }
}
\score { \removeWithTag #'papel \partes \midi { } }
