\version "2.24.4"
\language "espanol"
% El poder del arte · Robe. Transcripción de oído para ensayo.
% Generado por ensamblar.py a partir de las cuatro secciones del proyecto.
% Las asignaciones instrumentales señaladas son provisionales.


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

vozInicio = { s1*27 }

violinInicio = \violin
otraInicio = \clarinete
guitarraInicio = << \guitarra \pedal >>
guiaInicio = << \compases \sistemas >>


\bookpart {
\header {
  title = "El poder del arte"
  subtitle = "Introducción · Arreglo para violín, clarinete y guitarras"
  composer = "Robe · Se nos lleva el aire (2023)"
  tagline = ##f
}
\paper {
  #(layout-set-staff-size 16.5)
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
}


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

vozEstrofas = \canto
violinEstrofas = \violin
otraEstrofas = \respuesta
guitarraEstrofas = \guitarra
guiaEstrofas = \guia

\bookpart {
\header {
  title = "El poder del arte"
  subtitle = "Primeras estrofas e interludio · Compases 29–57"
  composer = "Robe · Se nos lleva el aire (2023)"
  tagline = ##f
}
\paper {
  #(layout-set-staff-size 15.5)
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
}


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

vozCentro = \canto
violinCentro = \violin
otraCentro = \respuesta
guitarraCentro = \guitarra
guiaCentro = \guia
bajoCentro = \bajo
solistaCentro = \solista

\bookpart {
\header {
  title = "El poder del arte"
  subtitle = "Voz y conjunto · Compases 58–117"
  composer = "Robe · Se nos lleva el aire (2023)"
  tagline = ##f
}
\paper {
  #(layout-set-staff-size 15)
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
}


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

vozFinal = \canto
violinFinal = \violin
otraFinal = \respuesta
guitarraFinal = \guitarra
guiaFinal = \guia
bajoFinal = \bajo
solistaFinal = \solista

\bookpart {
\header {
  title = "El poder del arte"
  subtitle = "Voz y conjunto · Compases 118–272"
  composer = "Robe · Se nos lleva el aire (2023)"
  tagline = ##f
}
\paper {
  #(layout-set-staff-size 15)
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
}


\bookpart {
  \score {
    <<
      \new Staff = "Voz" \with { midiInstrument = "voice oohs" }
        << { \guiaInicio \guiaEstrofas \guiaCentro \guiaFinal }
           { \vozInicio \vozEstrofas \vozCentro \vozFinal } >>
      \new Staff = "Violin" \with { midiInstrument = "violin" }
        { \violinInicio \violinEstrofas \violinCentro \violinFinal }
      \new Staff = "Respuesta" \with { midiInstrument = "clarinet" }
        { \otraInicio \otraEstrofas \otraCentro \otraFinal }
      \new Staff = "Guitarra" \with { midiInstrument = "electric guitar (clean)" }
        { \guitarraInicio \guitarraEstrofas \guitarraCentro \guitarraFinal }
      \new Staff = "Bajo" \with { midiInstrument = "electric bass (finger)" }
        { s1*56 \bajoCentro \bajoFinal }
      \new Staff = "Guitarra II" \with { midiInstrument = "electric guitar (jazz)" }
        { \guitarraDos }
      \new Staff = "Solista" \with { midiInstrument = "overdriven guitar" }
        { s1*56 \solistaCentro \solistaFinal }
    >>
    \midi { }
  }
}
