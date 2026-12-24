#!/usr/bin/env python3
"""Genera o actualiza estudio/segments.json. Solo importa con --importar-local."""
import argparse
import json
from pathlib import Path
import re
import subprocess as sp
import sys
import tempfile
from renderizar import ROOT, timing, eventos, require, probe, original_suffix, boundaries, bar_index, pulsos, interpolate

SCRIPTS = ROOT/"sites/entre-cuerdas/scripts"
sys.path.insert(0,str(SCRIPTS))
from catalog_scope import score_key, public_sources
from local_reading import read_marks, reading_index
from render_lectura import sidecar


def versions(owner, work, cfg, base, part, descriptions):
    """Mantener identificadores y sufijos previos. Añadir solo variantes comprobadas."""
    options = owner.setdefault("videoVersions", [])
    if not any(v["suffix"] == "" for v in options+descriptions) and (work/f"out/{base}.mp4").is_file():
        options.append(dict(id="anterior",label="Versión anterior",suffix=""))
    managed = []
    for spec in descriptions:
        suffix = spec["suffix"]
        path = work/f"out/{base}{suffix}.mp4"
        marks = read_marks(path)
        key = score_key(Path(cfg["general"]+".ly"))
        require(marks and marks.get("key")==key and marks.get("part")==part and
                marks.get("mode")==spec["label"] and len(marks["times"])==cfg["compases"]
                and marks.get("section")==cfg.get("pasaje","Obra completa"),
                f"Falta el mapa de lectura o pertenece a otra edición: {path.name}")
        v = next((v for v in options if v["suffix"]==suffix),None)
        if not v:
            require(not any(o["id"]==spec["id"] for o in options),f"Revisar el identificador de {path.name}")
            v = spec
        managed.append(v)
    owner["videoVersions"] = managed+[o for o in options if o not in managed]
    owner.setdefault("videoVersionsLegend", "Audio del vídeo")
    return managed


def add_part(manifest, cfg, p, work):
    base = p["base"]
    part = manifest["editions"].setdefault(base+".ly",{})
    part.update(category="Estudios",downloadBase="local")
    descriptions = [dict(id="solo",label="Parte sola",suffix="_estudio")]
    for key,label in (("conjunto","Conjunto completo"),("sin","Sin mi instrumento")):
        if sidecar(work/f"out/{base}_{key}.mp4").is_file():
            descriptions.append(dict(id=key,label=label,suffix="_"+key))
    descriptions.append(dict(id="original",label="Grabación original",suffix=original_suffix(cfg)))
    managed = versions(part,work,cfg,base,p["nombre"],descriptions)
    files = {"source":base+".ly","pdf":base+".pdf","midi":base+".midi","wav":f"out/{base}.wav"}
    dotted = cfg["denominador"] == 8 and cfg["numerador"] in (6,9,12)
    tempo = dict(unit="Negra con puntillo" if dotted else "Negra",
                 bpm=round(cfg["bpm"]/1.5) if dotted else cfg["bpm"])
    prefix = "Partichela"
    videos = [dict(ratio=1,label=f'{prefix} · {v["label"]}',path=f'out/{base}{v["suffix"]}.mp4')
              for v in managed]
    for f in [*files.values(),*(v["path"] for v in videos)]:
        path = work/f
        require(path.is_file() and path.stat().st_size and path.resolve()==path,f"Archivo inválido {f}")
        if path.suffix in (".mp4",".wav"):
            require(abs(float(probe(path)["format"]["duration"])-cfg["duracion"])<.04,
                    f"Duración incorrecta de {f}")
    times,_ = timing(cfg)
    total = cfg["compases"]
    notes = eventos(work/files["midi"],2 if p.get("izquierda") else 1)
    first = min(t for v,t,h,d in notes)/4
    k = int(bar_index(boundaries(cfg),first))
    second = round(float(interpolate(first,*pulsos(cfg,times))),1)
    stamp = f"{int(second//60)}:{second%60:04.1f}".replace(".",",")
    cue = f"Primera entrada en el compás {k+1} (≈ {stamp})."
    extra = p.get("nota",cfg.get("nota",""))
    part.setdefault("videoNote",f"{cue} Puedes alternar la parte sintetizada y la grabación. {extra}".strip())
    sid = f'c001-c{total:03d}-{base.replace("_","-")}-completa'
    segments = manifest["segments"]
    item = next((s for s in segments if s["id"]==sid or
                 (s.get("files")==files and s.get("folder")==".." and
                  s.get("startBar")==1 and s.get("endBarExclusive")==total+1)),None)
    if item is None:
        item = {"id":sid}
        segments.append(item)
    else:
        require(item.get("files")==files and item.get("folder")==".." and
                all(v.get("path") for v in item["videos"]),
                f"El ejercicio {sid} contiene otros materiales")
        previous = {v["path"]:v for v in item["videos"]}
        videos = [previous.pop(v["path"],v) for v in videos] + list(previous.values())
    item.update(folder="..",part=p["nombre"],startBar=1,endBarExclusive=total+1,
                meter=" · ".join(f'{n}/{cfg["denominador"]}' for n in dict.fromkeys(cfg.get("numeradores",[cfg["numerador"]]))),
                tempo=tempo,countIn=False,preparation=f"Sin claqueta. {cue}",
                dependencies=[cfg["incluir"]],files=files,videos=videos,downloadBase="local")
    item.setdefault("notes",[t for t in (cfg.get("subtitulo"),extra) if t])


def create(path,import_local):
    work = path.resolve().parent
    c = json.loads(path.read_text())
    general = c["general"]
    names = [p["base"] for p in c["partes"]]+[general]
    require(len(names)>1 and all(re.fullmatch(r"[a-z0-9][a-z0-9_-]*",n) for n in names),
            "Revisar nombres de archivos")
    ids = [score_key(Path(n+".ly")) for n in names]
    require(len(set(ids))==len(ids),"Identificadores duplicados")
    require((work/f"{general}.ly").is_file() and (work/c["incluir"]).is_file(),"Faltan fuentes")
    if import_local:
        require(work.parent==ROOT/"privadas" and not set(ids)&public_sources().keys(),
                "La importación directa necesita una obra en privadas/ sin colisiones con Sites")
        current = ROOT/".entre-cuerdas-local/www/catalog.json"
        existing = json.loads(current.read_text())
        require(existing.get("local"),"Se requiere un catálogo local inicializado")
        known = {s["id"]:s["originalPath"] for s in existing["scores"]}
        for key,stem in zip(ids,names):
            require(key not in known or known[key]==str((work/(stem+".ly")).relative_to(ROOT)),
                    f"Ya hay otra edición con el identificador {key}")
    folder = work/"estudio"
    folder.mkdir(exist_ok=True)
    file = folder/"segments.json"
    manifest = json.loads(file.read_text()) if file.exists() else dict(
        schemaVersion=1,workSource=f"../{general}.ly",segments=[])
    require(manifest.get("schemaVersion")==1 and manifest["workSource"]==f"../{general}.ly",
            "El manifiesto pertenece a otra edición")
    manifest.setdefault("editions",{})
    manifest["downloadBase"]="local"
    if c.get("officialUrl"):
        require(re.fullmatch(r"https://www\.youtube\.com/watch\?v=[\w-]{11}",c["officialUrl"]),
                "El enlace verificado debe ser directo")
        manifest.setdefault("officialUrl",c["officialUrl"])
    full = [dict(id="conjunto",label="Conjunto completo",suffix="_estudio"),
            dict(id="original",label="Grabación original",suffix=original_suffix(c))]
    available = [v for v in full if sidecar(work/f'out/{general}{v["suffix"]}.mp4').is_file()]
    if available:
        versions(manifest,work,c,general,"Partitura general",available)
    for part in c["partes"]:
        add_part(manifest,c,part,work)
    with tempfile.NamedTemporaryFile("w",dir=folder,delete=False,encoding="utf-8") as tmp:
        tmp.write(json.dumps(manifest,ensure_ascii=False,indent=2)+"\n")
    Path(tmp.name).replace(file)
    print(file)
    if import_local:
        for key in [ids[-1],*ids[:-1]]:
            sp.run([sys.executable,"-B",SCRIPTS/"sync-library.py","--local","--work",key],
                   cwd=ROOT,check=True)
        items = json.loads(current.read_text())
        scores = {s["id"]:s for s in items["scores"]}
        index = reading_index(current.parent, items)
        for key in ids:
            for url in scores[key].get("localReading", {}):
                require(index.get(url,{}).get("key")==ids[-1],f"Falta la lectura en la general: {url}")
        for key in ids[:-1]:
            row = scores[key]
            require(row.get("localOnly") and row["category"]=="Estudios" and len(row["videoVersions"])>=2,
                    f"Revisar la ficha {key}")
        require(len(scores[ids[-1]]["studyIds"])==len(manifest["segments"]),"Revisar el índice")
        print(f'http://127.0.0.1:8765/#partitura/{ids[-1]}/estudio')


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    parser.add_argument("config",type=Path)
    parser.add_argument("--importar-local",action="store_true")
    args=parser.parse_args()
    create(args.config,args.importar_local)
