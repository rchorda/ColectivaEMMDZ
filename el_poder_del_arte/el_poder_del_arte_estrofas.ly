\version "2.24.4"
\language "espanol"

% Transcripción de oído · 15-12-2026
% https://www.youtube.com/watch?v=HFIwMQkDR4I&t=58s
% Lectura de la mezcla de estudio. Sigue a el_poder_del_arte_conjunto.ly.
% Los números continúan la edición local. Tiempos aproximados de la grabación:
% c. 29 0:58.5 / 33 1:08.0 / 37 1:18.1 / 41 1:26.7 / 45 1:35.4
% c. 46 1:37.5 / 50 1:45.4 / 54 1:53.2 / siguiente entrada 2:01.2
% Se regularizan rubato, portamentos, finales de sílaba y ataques de guitarra.
% Puntos que revisar con pistas aisladas: reparto de las dos líneas en
% 32–34, 40–42 y 50–57, en particular las octavas en 32 y el cruce en 55.
% Las pausas indican que no se ha distinguido una línea independiente.
% Cifrado y guitarra son una reducción armónica. Timbres y dinámica de ensayo.
% Generar con ./render_wav.sh y GeneralUser-GS.sf2 como en la introducción.

\header {
  title = "El poder del arte"
  subtitle = "Primeras estrofas e interludio · Compases 29–57"
  composer = "Robe · Se nos lleva el aire (2023)"
  tagline = ##f
}
#(set-global-staff-size 15.5)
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
  \set Score.currentBarNumber = #29
  \bar ""
  \tempo "Estrofa I" 4 = 101
  s1*4 \break
  \tempo "Más libre" 4 = 95
  s1*4 \bar "||" \break
  \tempo "Estrofa II" 4 = 111
  s1*4 \break
  s1*5 \bar "||" \pageBreak
  \tempo "Interludio" 4 = 122
  s1*4 \break
  s1*4 \break
  s1*4 \bar "||"
}

canto = \absolute {
  \comun \clef "treble_8"
  r8. fa16\mp fa8 fa sib sib fa8 r8 |
  r8 sol16 sol sol8 re'4. r4 |
  sib8. sib16 sib8 sol sol8. fa16 re4 |
  R1 |
  r8 fa16 fa r8 fa sib sib fa4 |
  r8 sol16 sol sol8 re'8 re'4 r4 |
  la16( sib8.) la16( sib8.) la8 sib sol16( la sib8) |
  sol16( sib8.) sol16( la sib8~) sib8 r8 r4 |
  % 37
  r8. fa16\mf fa8 fa sib sib fa4 |
  r8 sol16 sol sol8 re'4 r8 r16 sib16 sib8 |
  r8 sib16 sib la8 sol sol fa re4 |
  R1 |
  r8 fa16 fa r8 fa sib sib fa4 |
  r8 sol16 sol sol8 re'8 re'4 r8 la8( |
  sib8) la16 la sib8 la sib16 sol la sib~ sib8 la |
  sib8 sol16( la) sib4 r2 |
  R1 |
  R1*12 |
}

violin = \absolute {
  \comun
  R1*3 |
  r4 sib'4.\mp^\markup \small \italic "¿violín?" ( la'4. |
  re''4.) fa''8~ fa''2~ |
  fa''2. r4 |
  R1*5 |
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

% Segunda línea a altura real. El programa MIDI solo sirve de referencia.
respuesta = \absolute {
  \comun
  R1*3 |
  r4 sib4.^\p( la4. |
  re'1)~ | re'2( do'4.) r8 |
  R1*5 |
  r4. re''4.( mib'4) |
  re'1~ | re'4 r4 r2 |
  R1*3 |
  R1*4 |
  re''1\mp~ |
  re''8 mib''8( re''8 do''4. sib'4~ |
  sib'1~ |
  sib'8 do''8 sib'8 la'4 sol'8 fa'4~) |
  fa'4.( re'8~ re'2) |
  % 55. Cruce con el violín. Registro de la respuesta pendiente de confirmar.
  r8 la'4^\markup \small \italic "octava aprox." ( sol'8) r2 |
  re'4.( sib4. la4) |
  sib2 r2 |
}

arpegioRe = \absolute { re8 fa do' re' sib fa do' sib | }
arpegioSib = \absolute { sib,8 re fa do' re' sib fa re | }
arpegioMib = \absolute { mib8 sol sib re' mib' sib sol do' | }
arpegioMi = \absolute { mi,8 mi sol sib re' sib sol mi | }
ritmoSib = \absolute {
  <sib, fa sib>8. <fa sib re'>16 r8 <sib, fa sib>8~
  <sib, fa sib>8 <sib re' fa'>8 <fa sib re'>4 |
}
ritmoMib = \absolute {
  <sib, mib sol>8. <sol sib mib'>16 r8 <sib, mib sol>8~
  <sib, mib sol>8 <sib mib' sol'>8 <sol sib mib'>4 |
}
guitarra = \absolute {
  \comun \clef "treble_8"
  \arpegioRe \arpegioMib \arpegioMi
  do8 sol sib mib' fa, do mib la |
  \arpegioRe \arpegioMib \arpegioMi
  do8 mib sol sib do' mib' <fa, mib la>4 |
  \arpegioSib \arpegioMib \arpegioMi
  do8 mib sol do' sol, mib la, sol |
  \arpegioSib \arpegioMib \arpegioMi
  do8 sol sib re' sol' mib' do' sib |
  <do sol sib mib'>1\arpeggio |
  % 46–49
  \ritmoSib \ritmoMib \ritmoSib
  <sib, mib sol>4 <sol sib mib'>8 <sib, mib sol>8~ <sib, mib sol>4 r4 |
  % 50–57
  \repeat unfold 3 { \ritmoSib \ritmoMib }
  \ritmoSib
  <sib, mib sol>4 <sol sib mib'>4 <do sol do' mib'>2 |
}

armonia = \chordmode {
  sib1/re mib:maj7 mi:m7.5- do2:m7 fa:7 |
  sib1/re mib:maj7 mi:m7.5- do2.:m7 fa4:7 |
  sib1 mib:maj7 mi:m7.5- do2:m7 do4:m/sol fa:7/la |
  sib1 mib:maj7 mi:m7.5- do:m9 do:m7 |
  \repeat unfold 5 { sib1 mib/sib }
  sib1 mib2/sib do:m |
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
    instrumentName = "2.ª línea" shortInstrumentName = "2.ª"
    midiInstrument = "clarinet" midiPanPosition = #-0.27
    midiMinimumVolume = #0.25 midiMaximumVolume = #0.67
  } \respuesta
  \tag #'papel \new ChordNames \with {
    \override ChordName.font-size = #-0.6
    \override VerticalAxisGroup.nonstaff-unrelatedstaff-spacing.padding = #1.5
  } { \armonia }
  \new Staff = "Guitarra" \with {
    instrumentName = "Guitarra" shortInstrumentName = "Guit."
    midiInstrument = "electric guitar (clean)" midiPanPosition = #0.3
    midiMinimumVolume = #0.32 midiMaximumVolume = #0.73
  } \guitarra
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
  \line { "En el audio de ensayo, el clarinete identifica la segunda línea. La voz vuelve en el compás 58." }
}
\score { \removeWithTag #'papel \partes \midi { } }
