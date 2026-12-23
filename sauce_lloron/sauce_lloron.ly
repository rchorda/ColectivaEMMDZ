\version "2.24.0"
\language "espanol"

\header {
  title = "Weeping Willows"
  subtitle = "Sauce llorón · Partitura general"
  composer = "Charlie Chaplin · 1957 · Un rey en Nueva York"
  arranger = "Noelia Gracia Gimeno"
  tagline = ##f
}

#(set-global-staff-size 16)
\paper {
  #(set-paper-size "a4")
  page-count = 2
  ragged-last-bottom = ##f
}

global = { \key si \minor \numericTimeSignature \time 4/4 \set Timing.beatStructure = 1,1,1,1 }

% Ramón confirma tres pasadas desde el c. 3: c. 26 en las dos primeras y c. 27 en la tercera.
violinUno = \absolute {
  \global \tempo 4 = 120
  fas''8. si'16 re''8. fa''!16 fas''8. si''16 si''8. dos'''16 | % 1
  las''4 sol'' fas''4\fermata ~ fas''8 fa''!\upbow | % 2
  \repeat volta 3 {
    fas''8. si'16 re''8. fa''!16 fas''8. si'16 re''8. mi''16 | \break % 3
    % Trazo angular sobre el si–la sostenido: articulación pendiente de identificar.
    fas''8. si''16 las''8. si''16 fas''8. si'16 re''8. mi''16 | % 4
    <las fas' fas''>8 q4 q8 ~ q2 | % 5
    % La línea de 8va llega hasta el borde de la página en el c. 11.
    \ottava #1
    si''8\downbow si''4 si''8 ~ si''8. la''16 sol''8. fas''16 | \break % 6
    si''8. la''16 sol''8. fas''16 sol''2 | % 7
    fas''8. fas''16 fas''8 fas''8 ~ fas''8.\upbow mi''16 re''8. dos''16 | % 8
    fas''8. mi''16 re''8. dos''16 re''4 si'8.(\upbow dos''16) | \break % 9
    re''8. mi''16 fa''!8. fas''16 si''8. fas''16 mi''8. re''16 | % 10
    fas''2. si'8.(\upbow dos''16) \ottava #0 | \pageBreak % 11
    % Los signos sobre el inicio del c. 12 y el final del 13 parecen 0 y 1;
    % su función como digitaciones no está confirmada.
    re'8. mi'16 fa'!8. fas'16 si'8. fas'16 mi'8. re'16 | % 12
    la'2 ~ la'4. fa''!8 | % 13
    fas''4 re'' la'' re'' | % 14
    fas''4 las'' fas'' re'' | \break % 15
    res''2 ~ res''8. do''!16 si'8. la'16 | % 16
    % Lápiz en el original: dos ataques de blanca, en los pulsos 1 y 3.
    sol'2 sol'2 | % 17
    fas''8\downbow fas''4 fas''8 ~ fas''8. mi''16 re''8. dos''16 | \break % 18
    re''2\downbow re''2 | % 19
    si'8.\downbow si'16 dos''8. re''16 si'8. si'16 dos''8. re''16 | % 20
    r8. dos''16\upbow re''8. mi''16 dos''8. dos''16 re''8. mi''16 | % 21
    fas''8. fas''16 fas''8 fas''8 ~ fas''4. fas''8\upbow | \break % 22
    si''8. si''16 si''8 si''8 ~ si''4 si''4\upbow | % 23
    sol''2\downbow ~ sol''4. fa''!8 | % 24
    fas''8. si'16 re''8. fa''!16 fas''8. si''16 si''8. las''16 | % 25
    \alternative {
      \volta 1,2 { si''2 r4. fa''!8\upbow | } % 26
      \volta 3 { <fas'' si''>1 \bar "|." } % 27
    }
  }
}

violinDosSuperior = \absolute {
  \global
  fas'8. si16 re'8. fa'!16 fas'8. si'16 si'8. dos''16 | % 1
  las'4 sol' fas'4\fermata ~ fas'8 r8 | % 2
  \repeat volta 3 {
    r4 fas'4\downbow r4 fas'4\upbow | % 3
    fas'2 ~ fas'4 r4 | % 4
    <las fas'>8\downbow q4 q8 ~ q2 | % 5
    res'8\downbow res'4 res'8 ~ res'8. r4 r16 | % 6
    res'8. do'!16 si8. la16 si2 | % 7
    las8.\downbow las16 las8 las8 ~ las4 r4 | % 8
    fas'8.\downbow mi'16 re'8. dos'16 re'4 si8.(\upbow dos'16) | % 9
    re'8. mi'16 fa'!8. fas'16 si'8. fas'16 mi'16 re'8. | % 10
    fas'2. si8.(\upbow dos'16) | % 11
    re'8. mi'16 fa'!8. fas'16 si'8. fas'16 mi'8. re'16 | % 12
    la'2 ~ la'4. r8 | % 13
    r4 fas'4\downbow r4 fas'4\upbow | % 14
    fas'2\downbow ~ fas'4 r4 | % 15
    si'2\downbow ~ si'8. la'16 sol'8. fas'16 | % 16
    mi'2 mi' | % 17
    % El silencio breve tras el primer ataque se lee como semicorchea.
    <las fas'>8\downbow r16 q4 q8 ~ q4 r8. | % 18
    << { \voiceOne si'2\downbow si'2 } \\ { \voiceTwo si1 } >> \oneVoice | % 19
    si8.\downbow si16 dos'8. re'16 si8. si16 dos'8. re'16 | % 20
    r8. dos'16\upbow re'8. mi'16 dos'8. dos'16 re'8. mi'16 | % 21
    <las fas'>8. q16 q8 <las fas'~>8 <las fas'>4. fas'8 | % 22
    <res' si'>8. q16 q8 <res' si'~>8 <res' si'>4 q4\upbow | % 23
    sol'2 ~ sol'4. fa'!8 | % 24
    fas'8. si16 re'8. fa'!16 fas'8. si'16 si'8. las'16 | % 25
    \alternative {
      \volta 1,2 { si'2 r4. fa'!8\upbow | } % 26
      \volta 3 { <si fas' re''>1 } % 27
    }
  }
}

violinDosInferior = \absolute {
  \global
  re'2 ~ re'4 re' | % 1
  mi'4 mi' re'4\fermata mi'8\upbow\fermata r8 | % 2
  \repeat volta 3 {
    r4 re'\downbow r re'\upbow | % 3
    re'2 ~ re'4 r4 | % 4
    mi'8\downbow mi'4 mi'8 ~ mi'2 | % 5
    la'8\downbow la'4 la'8 ~ la'8. r4 r16 | % 6
    si'4 sol' mi' mi' | % 7
    mi'8.\downbow mi'16 mi'8 mi' ~ mi'4 r4 | % 8
    fas'4 fas' re' r | % 9
    re'2\downbow ~ re'4 si | % 10
    <las fas'>2. r4 | % 11
    fas'2 fas' | % 12
    re'4 si dos' r | % 13
    r4 re'\downbow r re'\upbow | % 14
    si2\downbow ~ si4 r | % 15
    res'2\downbow ~ res'8 r4. | % 16
    si2 si | % 17
    mi'8\downbow mi'4 mi'8 ~ mi'4 r4 | % 18
    << { \voiceOne fas'2 fas'2 } \\ { \voiceTwo re'1 } >> \oneVoice | % 19
    <si fas'>4 r q r | % 20
    r4 re'\downbow r re'\upbow | % 21
    fas'2 fas'4. r8 | % 22
    si4. si4. r4 | % 23
    mi'2\downbow ~ mi'4. r8 | % 24
    fas'2 mi'4--\upbow( mi'--\upbow) | % 25
    \alternative {
      \volta 1,2 { fas'4 r4 fas'4 ~ fas'8 r8 | } % 26
      \volta 3 { s1^\markup { \small \italic "No visible" } } % 27
    }
  }
}

cifrado = \chordmode {
  s1 s1
  \repeat volta 3 {
    si2:m la2 | s1 | fas1:7 | si1:7 |
    s2 mi2:m | fas1:7 | s2 si2:m | s2. sol4:7 | fas1:7 |
    si1:m | la1:7 | si1:m | s1 | si1:7 | mi1:m | fas1:7 |
    si1:m | s2 sol2 | mi1:m | fas1:7 | si1:7 | mi1:m |
    si2.:m fas4:7 |
    \alternative { \volta 1,2 { si1:m } \volta 3 { si1:m } }
  }
}

parteUno = \new Staff \with {
  instrumentName = "Violín 1" shortInstrumentName = "Vl. 1" midiInstrument = "violin"
} \violinUno
parteDos = \new GrandStaff \with {
  instrumentName = "Violín 2" shortInstrumentName = "Vl. 2"
} <<
  \new Staff \with { midiInstrument = "violin" } \violinDosSuperior
  \new Staff \with { midiInstrument = "violin" } \violinDosInferior
>>

% Con la música ya leída en español, imprimir los acordes como en la fuente (Bm, F♯7…).
\language "english"
\score {
  << \new ChordNames \cifrado \parteUno \parteDos >>
  \layout { \context { \Score voltaSpannerDuration = #(ly:make-moment 1) } }
}
\score { \unfoldRepeats << \parteUno \parteDos >> \midi { } }
