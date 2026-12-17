#!/usr/bin/env python3
"""Reúne los cuatro PDF y MIDI de estudio ya compilados. Requiere Ghostscript."""
from pathlib import Path
from struct import pack
from tempfile import TemporaryDirectory
import runpy
import subprocess

HERE = Path(__file__).resolve().parent
MIDI_EVENTS = runpy.run_path(str(HERE.parent / "celtic_carol/estudio/render_tempos.py"))["midi_events"]
STEM = "el_poder_del_arte_"
# Nombre, primer compás, negras, canales del MIDI local en la mezcla.
PARTS = (
    ("conjunto", 1, 108, (1, 2, 3, 5)),
    ("estrofas", 29, 116, (0, 1, 2, 3)),
    ("c058_c117", 58, 240, (0, 1, 2, 6, 3, 4)),
    ("c118_c272", 118, 618, (0, 1, 2, 6, 3, 4)),
)
NAMES = ("Voz", "Violin", "Clarinete / respuesta", "Guitarra", "Bajo", "Guitarra II", "Guitarra solista")
PPQ = 384


def vlq(number):
    data = [number & 127]
    while number > 127:
        number >>= 7
        data.insert(0, 128 | (number & 127))
    return bytes(data)


def meta(kind, data):
    return bytes((255, kind)) + vlq(len(data)) + data


def track(name, events, end):
    data = bytearray(b"\x00" + meta(3, name.encode("ascii")))
    last = 0
    for beat, message in sorted(events, key=lambda event: event[0]):
        tick = beat * PPQ
        if int(tick) != tick:
            raise ValueError(f"Pulso fuera de resolución en {name}")
        data.extend(vlq(int(tick) - last) + message)
        last = int(tick)
    data.extend(vlq(end * PPQ - last) + meta(47, b""))
    return b"MTrk" + pack(">I", len(data)) + data


def combine_midi(output):
    # Dos compases cortos en la introducción y otro antes de la parte libre.
    conductor = [(beat, meta(88, bytes((count, 2, 24, 8))))
                 for beat, count in [(0, 4), (20, 2), (22, 4), (94, 2),
                                     (96, 4), (684, 2), (686, 4)]]
    channels = [[] for _ in NAMES]
    offset = 0
    for stem, measure, span, mapping in PARTS:
        events, tempos = MIDI_EVENTS(HERE / (STEM + stem + ".midi"))
        if max(b for b, _, _ in events) != span:
            raise ValueError(f"Revisar la duración de {stem}")
        conductor.append((offset, meta(6, f"Compas {measure}".encode())))
        for beat, tempo in tempos:
            conductor.append((offset + beat, meta(81, tempo.to_bytes(3, "big"))))
        for beat, status, payload in events:
            channel = mapping[status & 15]
            channels[channel].append((offset + beat, bytes([(status & 240) | channel, *payload])))
        offset += span
    chunks = [track("El poder del arte", conductor, offset)]
    for name, events in zip(NAMES, channels):
        chunks.append(track(name, events, offset))
    output.write_bytes(b"MThd" + pack(">IHHH", 6, 1, len(chunks), PPQ) + b"".join(chunks))
    actual, _ = MIDI_EVENTS(output)
    if len(actual) != sum(map(len, channels)) or max(e[0] for e in actual) != offset:
        raise ValueError("Revisar los eventos MIDI")


def combined_source():
    """Exporta un .ly autónomo para descargar y editar desde el catálogo."""
    result = [r'''\version "2.24.4"
\language "espanol"
% El poder del arte · Robe. Transcripción de oído para ensayo.
% Generado por ensamblar.py a partir de las cuatro secciones del proyecto.
% Las asignaciones instrumentales señaladas son provisionales.''']
    for (stem, _, _, _), label in zip(PARTS, ("Inicio", "Estrofas", "Centro", "Final")):
        source = (HERE / (STEM + stem + ".ly")).read_text()
        comments, header = source.split(r"\header {", 1)
        header, style = header.split("#(set-global-staff-size ", 1)
        size, rest = style.split(")", 1)
        paper, music = rest.strip().split("\n}", 1)
        paper = paper.replace(r"\paper {", "\\paper {\n  #(layout-set-staff-size " + size + ")")
        if stem == "conjunto":
            music, layout = music.split(r"\book {", 1)
            layout = layout.split("\n  \\score {", 2)
            layout = "\\score {" + layout[1]
            parts = r"vozInicio = { s1*27 }" + "\n" + r"""
violinInicio = \violin
otraInicio = \clarinete
guitarraInicio = << \guitarra \pedal >>
guiaInicio = << \compases \sistemas >>
"""
        else:
            music, layout = music.split("\n\\score {", 1)
            layout = "\\score {" + layout.split("\n\\score {", 1)[0]
            parts = "\n".join(f"{key}{label} = \\{var}" for key, var in (
                ("voz", "canto"), ("violin", "violin"), ("otra", "respuesta"),
                ("guitarra", "guitarra"), ("guia", "guia")))
            if label != "Estrofas":
                parts += f"\nbajo{label} = \\bajo\nsolista{label} = \\solista"
        result.extend(("\n".join(comments.splitlines()[2:]), music.strip(), parts,
                       "\\bookpart {\n\\header {" + header + paper + "\n}\n" + layout.strip() + "\n}"))
    result.append(r'''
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
}''')
    return "\n\n".join(result) + "\n"



def main():
    with TemporaryDirectory() as temp:
        base = Path(temp) / (STEM + "completo")
        base.with_suffix(".ly").write_text(combined_source())
        combine_midi(base.with_suffix(".midi"))
        marks = Path(temp) / "index.ps"
        page = 1
        lines = []
        pdfs = []
        for stem, measure, _, _ in PARTS:
            pdf = HERE / (STEM + stem + ".pdf")
            pdfs.append(str(pdf))
            info = subprocess.check_output(["pdfinfo", str(pdf)], text=True)
            count = int(next(s.split()[1] for s in info.splitlines() if s.startswith("Pages:")))
            lines.append(f"[ /Title (Compas {measure}) /Page {page} /OUT pdfmark")
            page += count
        marks.write_text("\n".join(lines) + "\n")
        subprocess.run(["gs", "-q", "-dBATCH", "-dNOPAUSE", "-sDEVICE=pdfwrite",
                        "-sOutputFile=" + str(base.with_suffix(".pdf")), *pdfs, str(marks)], check=True)
        for suffix in (".pdf", ".midi", ".ly"):
            path = base.with_suffix(suffix)
            (HERE / path.name).write_bytes(path.read_bytes())


if __name__ == "__main__":
    main()
