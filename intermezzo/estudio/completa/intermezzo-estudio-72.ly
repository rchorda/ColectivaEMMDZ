\version "2.24.0"
\language "espanol"
\include "esquema-digitacion.ily"
\include "miniatura-digitacion.ily"
% Copia de ../../intermezzo.ly para el estudio con esquema de mano izquierda.

#(set-global-staff-size 17)
\paper {
  page-count = 1
  score-markup-spacing.basic-distance = #8
}

\header {
  title = "Intermezzo"
  subtitle = "Violín I — edición de estudio de la transcripción provisional"
  piece = "N.º 6"
  tagline = ##f
}

% Escala de interpretación MIDI: amplía el contraste sin cambiar la notación.
#(define (intermezzo-dynamic-volume name)
  (or (assoc-ref '(("ppp" . 0.20) ("pp" . 0.30) ("p" . 0.42)
                   ("mp" . 0.54) ("mf" . 0.68) ("f" . 0.92)) name)
      (default-dynamic-absolute-volume name)))

#(define azulCruce (rgb-color 0.08 0.33 0.64))
#(define rojoAlteracion (rgb-color 0.70 0.13 0.17))
subir = ^\markup \with-color #rojoAlteracion \tiny "↑"

violin = \absolute {
  \clef treble
  \key fa \major
  \time 3/4
  % Velocidad orientativa: el original no incluye una cifra metronómica.
  \tempo "Andante sostenuto" 4 = 72

  % Introducción: compases 43–46 de la transcripción, una octava más grave.
  fa'4.\pp\miniaturaDigitacionMarcaI_\markup { \italic "espress." } mi'8( fa' sol') |
  la'4.( fa'8 la' re'') |
  re''4. sib'8( re'' fa'') |
  la''2. | \break

  % Los comentarios siguientes conservan la numeración de la transcripción.
  fa''4\pp\upbow-3\miniaturaDigitacionMarcaIII_\markup { \italic "espress." }( la'' do''') | % 1
  do'''4.\downbow\(( sib''8) la''( sol'')\) | % 2
  re'''8\upbow-4( fa'') la''2\downbow | % 3
  sol''4\upbow\< la''2\downbow->\> ~ | \break % 4
  la''8\! fa''\(( mi'' re'') re'''8.( si''!16)\) | % 5
  do'''2 sib''!8.\upbow( re''16) | % 6
  la''4\downbow-3\miniaturaDigitacionMarcaV( sol''4-2) \tuplet 5/4 { sib''16\upbow->-\tweak color #azulCruce -2\miniaturaDigitacionMarcaIII( do''' sib'' re'' fa'') } | % 7
  la''4.\downbow( sol''8) fa''8\upbow re'''8\downbow-4 ~ | \break % 8
  re'''8 do'''8\f\>-- si''!8-- la''8-- sol''8-- fa''8--\! | % 9
  fa''16\pp\>-3( mi''-2 sol''-4 la'-\tweak color #azulCruce -2) mi''4.\upbow-\tweak color #azulCruce -2( re''8-1)\! | % 10
  do''2-4 ~ do''8 r8 | % 11
  re''4\upbow-1_\markup { \italic "dolciss." }( mi'' \acciaccatura { sol''8 } fa''4->) | % 12
  % Compases 17 y 19 desde la introducción: una voz y si natural, según el original anotado.
  \mark \markup { \box "49" }
  mi''8 r8 do'''8-\tweak color #azulCruce -3( si''!-\tweak color #rojoAlteracion -2\subir la'' mi''-\tweak color #azulCruce -2) | \break % 13
  re''4\upbow( mi'' \acciaccatura { sol''8 } fa''4->) | % 14
  mi''8 r8 do'''8-\tweak color #azulCruce -3( si''!-\tweak color #rojoAlteracion -2\subir la'' mi''-\tweak color #azulCruce -2) | % 15
  mi''4\<( do''' mi'')\! | % 16
  mi''8\downbow( re'') si''!8\upbow la'' sol''( re'') | % 17
  fa''8\pp\downbow( la') mi''4.( re''8) | % 18
  do''2 ~ do''8 r8 | \break % 19
  \mark \markup { \box "50" }
  la''2\pp\downbow\> do'''4\!_\markup { \italic "sentito" } | % 20
  fa''2 \once \omit Hairpin la''4\<_\markup { \italic "cresc." } | % 21
  re''4 re'''8 do''' sib''\upbow( fa'') | % 22
  la''2 sol''4 | % 23
  sib''2 re''4 | % 24
  la''4( do''') fa'' | % 25
  la''2( sol''4) | \break % 26
  fa''2. | % 27
  \once \omit DynamicText
  re'''4\mf\downbow re'''8\upbow do'''\downbow sib''\upbow( fa'')_\markup { \italic "espress." } | % 28
  la''2 sol''4-\tweak color #azulCruce -2\miniaturaDigitacionMarcaV | % 29
  sib''4\downbow-4 sib''8\upbow la''\downbow sol''\upbow( re''-1\miniaturaDigitacionMarcaIII) | % 30
  fa''2-3 mi''4\upbow | \break % 31
  fa''4\p\downbow\< sol''8\upbow la''\downbow-1 sib''16\upbow( do'''-1\miniaturaDigitacionMarcaV) re''' mi''' | % 32
  fa'''4.\f fa'''8\>( mi''' re''') | % 33
  la''4\downbow-1\miniaturaDigitacionMarcaIII do'''\upbow-3( mi''\!) | % 34
  fa''4.\p-1\miniaturaDigitacionMarcaV fa'''8\<-\tweak color #azulCruce -4-> fa'''-> fa'''-> | % 35
  fa'''4.\f-> \once \override BreathingSign.extra-offset = #'(0 . 4) \breathe fa'''8-> fa'''-> fa'''-> | % 36
  fa'''4.\f-> \once \override BreathingSign.extra-offset = #'(0 . 4) \breathe fa'''8\>( mi''' re''') | \break % 37
  la''4\downbow-1\miniaturaDigitacionMarcaIII do'''\upbow-3( mi''\!) | % 38
  fa''4.\p-1\miniaturaDigitacionMarcaV fa'''8\<-\tweak color #azulCruce -4-> fa'''-> fa'''-> | % 39
  fa'''4.\f-> \once \override BreathingSign.extra-offset = #'(0 . 4) \breathe fa'''8-> fa'''-> fa'''-> | % 40
  fa'''4.\f \once \override BreathingSign.extra-offset = #'(0 . 4) \breathe fa'''8( mi''' re''') | % 41
  la''4\downbow-1\miniaturaDigitacionMarcaIII do'''\upbow-3( mi'') | \break % 42
  fa''4. mi''8\p\upbow( fa'' sol'') | % 43
  la''4.\>_\markup { \italic "dim." }( fa''8 la'' re''') | % 44
  % C. 49 de la edición: respiración a lápiz tras el re, confirmada por Ramón.
  re'''4.-2\miniaturaDigitacionMarcaV_\markup { \italic "sempre" } \once \override BreathingSign.extra-offset = #'(0 . 3) \breathe sib''8-4( re''' fa'''-2\miniaturaDigitacionMarcaVII) | % 45
  la'''2.-4^\markup { \small "LA" }\! ~ | % 46
  la'''2.\ppp ~ | % 47
  la'''8 r8 r4\fermata r4 \bar "|." % 48
}

\score {
  \new Staff \with {
    instrumentName = "Violín I"
    midiInstrument = "violin"
  } { \violin }
  \layout { }
  \midi {
    \context {
      \Score
      dynamicAbsoluteVolumeFunction = #intermezzo-dynamic-volume
    }
  }
}

\markup \scale #'(0.75 . 0.75) \esquemaDigitacion
