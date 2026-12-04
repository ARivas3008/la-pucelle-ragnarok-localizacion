#!/usr/bin/env python3
"""Private extraction of the four authenticated JP DLC; never modifies sources."""
import argparse, csv, hashlib, json, re, struct, sys, unicodedata
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "parcheador/app/scripts"))
from dlc_originales import verificar_dlc_originales
from nis_formats import nispack, lzs_decompress
from formato_talk import inspect
from construir_parche import dat_entries, DATA

EXPECTED_TALK = (1748, 1818, 1886, 1952)
EXPECTED_ANCHORS = (3264, 90, 99, 84)
ISO_SHA = "304b5dc4c51b06abed312c2215215a55ec20326dea4adfd960f913790fd1dfc1"
TOKEN = rb"(?:[\x20-\x7e\xa1-\xdf]|[\x81-\x9f\xe0-\xfc][\x40-\x7e\x80-\xfc])"
RUN = re.compile(TOKEN + rb"+\x00")
JP = re.compile(r"[\u3040-\u30ff\u3400-\u9fff]")
TABLES = {"char.dat","com.dat","kis.dat","magic.dat","mapinfo.dat","name.dat",
          "ritem.dat","skill.dat","attach.dat","takara.dat"}

def sha(b): return hashlib.sha256(b).hexdigest()
def norm(s): return unicodedata.normalize("NFKC", s).strip(" \u3000")
def loadcsv(p):
    with p.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))
def writecsv(p, rows, fields):
    with p.open("x", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)
def check(condition, message):
    if not condition: raise ValueError(message)

def script_candidates(d):
    for m in re.finditer(rb"\x32", d):
        off = m.start() + 2
        if off > len(d): continue
        n = d[off-1]
        end = off+n
        if n < 2 or end > len(d) or d[end-1] != 0: continue
        b = d[off:end-1]
        if not re.fullmatch(TOKEN+b"+", b): continue
        try: s = b.decode("cp932")
        except UnicodeDecodeError: continue
        if JP.search(s): yield off, b

def table_candidates(d):
    for m in RUN.finditer(d):
        b = m[0][:-1]
        try: s = b.decode("cp932")
        except UnicodeDecodeError: continue
        if JP.search(s) and len(s) <= 500 and not re.search(r"[\ue000-\uf8ff]", s):
            yield m.start(), b

def iso_lookup(extraction, canonical):
    summary = json.loads((extraction/"resumen.json").read_text(encoding="utf-8-sig"))
    check(summary.get("iso_sha256") == ISO_SHA, "ISO japonesa no reconocida")
    lines = {}
    for row in loadcsv(canonical):
        for item in row["linea_canonica:offset_hex"].split(","):
            if not item: continue
            line, off = item.split(":")
            key = (row["recurso"], int(off,16))
            check(key not in lines, "Clave repetida en indice canonico")
            lines[key] = int(line)
    check(len(lines) == 47002 and len(set(lines.values())) == len(lines), "Indice canonico inesperado")
    by = defaultdict(list)
    found = set()
    for row in loadcsv(extraction/"textos_jp.csv"):
        key = (row["recurso"], int(row["offset"]))
        if key not in lines: continue
        check(key not in found, "Clave ISO duplicada")
        b = bytes.fromhex(row["raw_hex"])
        check(sha(b) == row["sha256"] and b.decode("cp932") == row["jp"], "Fila ISO inconsistente")
        found.add(key)
        by[row["jp"]].append((key[0], key[1], lines[key]))
    check(found == set(lines), "Extraccion ISO no corresponde al indice")
    return by

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--dlc-directorio", required=True, type=Path)
    p.add_argument("--output", required=True, type=Path)
    p.add_argument("--manifiesto", type=Path, default=DATA)
    p.add_argument("--iso-extraction", type=Path)
    p.add_argument("--indice-canonico", type=Path)
    a = p.parse_args()
    check(bool(a.iso_extraction) == bool(a.indice_canonico), "Proporcionar ambos insumos ISO o ninguno")
    check(not a.output.exists(), "Salida debe ser nueva")
    # Refuse repository output to avoid accidentally publishing commercial text.
    check(not a.output.resolve().is_relative_to(ROOT.resolve()), "Salida privada fuera del repositorio")
    originals = verificar_dlc_originales(a.dlc_directorio)
    manifest = loadcsv(a.manifiesto)
    check(len(manifest) == 26258, "Manifiesto historico inesperado")
    lookup = iso_lookup(a.iso_extraction,a.indice_canonico) if a.iso_extraction else None
    rows, inventory, excluded, matches, summaries = [], [], [], [], {}
    for n in range(4):
        dlc = f"DLC_{n:02d}"
        name = f"DL_JP_{n:02d}.EDAT"
        part = nispack((a.dlc_directorio/name).read_bytes())
        check(len(part)==1 and part[0]["name"]=="start_jp.lzs", "Contenedor no reconocido")
        raw = lzs_decompress(part[0]["content"], allow_overlap=False)
        entries = dat_entries(raw)
        check(len(entries)==36 and len({x[0] for x in entries})==36, "Directorio DAT inesperado")
        members = {k:raw[s:e] for k,s,e in entries}
        selected = [r for r in manifest if r["recurso"].startswith(dlc+"/")]
        check(len(selected)==EXPECTED_ANCHORS[n], "Censo de anclas distinto: "+dlc)
        anchors = defaultdict(dict)
        for r in selected:
            member = r["recurso"].split("/")[-1]
            off = int(r["offset"])
            d = members[member]
            check(0 <= off < len(d), "Offset de ancla fuera de rango")
            end = d.find(b"\x00", off)
            check(end >= off, "Ancla sin terminador")
            b = d[off:end]
            check(norm(b.decode("cp932"))==norm(r["original"]), "Ancla distinta: "+r["unit_id"])
            if r["unit_id"]=="1630":
                check(dlc=="DLC_00" and member=="ritem.dat" and off==7552
                      and struct.unpack_from("<I",d,off)[0]==4500000, "Exclusion 1630 no autenticada")
                excluded.append(dict(recurso=r["recurso"],offset=off,unit_id="1630",
                                     motivo="encabezado numerico, no texto"))
                continue
            check(off not in anchors[member], "Ancla duplicada")
            anchors[member][off]=(b,r)
        talk_count = 0
        for member,d in sorted(members.items()):
            resource = dlc+"/"+member
            seen = {}
            method = "sin_parser_textual"
            def add(off,b,kind,event="",entry="",choice=False,conditions=""):
                check(d[off:off+len(b)]==b and d[off+len(b):off+len(b)+1]==b"\x00",
                      "Cadena no reproducible")
                check(off not in seen, "Offset duplicado")
                s = b.decode("cp932")
                anchor = anchors[member].get(off)
                if anchor: check(anchor[0]==b, "Longitud de ancla distinta")
                r = anchor[1] if anchor else {}
                seen[off]=dict(id=f"{resource}@{off:08X}",recurso=resource,offset=off,
                    event_id=event,registro=entry,opcion=int(choice),condiciones_hex=conditions,
                    tipo=kind,jp=s,raw_hex=b.hex(),sha256=sha(b),
                    unit_id=r.get("unit_id",""),grupo_id=r.get("grupo_id",""))
            if re.fullmatch(r"talk\d+(?:_jp)?\.dat",member):
                method="talk_opcode"
                meta=inspect(d)
                check(not meta["unknown"], "Opcode desconocido: "+resource)
                for t in meta["strings"]:
                    i=t["entry"]
                    check(0<=i<meta["n"], "Entrada TALK invalida")
                    event=struct.unpack_from("<I",d,12+32*i)[0]
                    add(t["offset"],t["raw"],"talk_opcode",event,i,t.get("choice",False),
                        d[16+32*i:40+32*i].hex())
                check(set(anchors[member])<=set(seen), "Ancla TALK fuera del interprete")
                talk_count += len(seen)
            else:
                for off,(b,r) in sorted(anchors[member].items()):
                    add(off,b,"ancla_historica_verificada")
                if re.fullmatch(r"script\d+\.dat",member):
                    method="script_opcode32_candidato"
                    gen=script_candidates(d)
                elif member in TABLES:
                    method="tabla_cp932_candidato"
                    gen=table_candidates(d)
                else:
                    gen=()
                    if member.lower().endswith((".txp",".km2",".km3")):
                        method="grafico_no_transcrito"
                for off,b in gen:
                    # Ignore the explicitly excluded numeric field; preserve all
                    # other non-anchored candidates separately for structural QA.
                    if (dlc,member,off)==("DLC_00","ritem.dat",7552): continue
                    if off not in seen: add(off,b,method)
            inventory.append(dict(recurso=resource,bytes=len(d),sha256=sha(d),
                metodo=method,registros=len(seen),
                candidatos=sum(x["tipo"].endswith("_candidato") for x in seen.values())))
            for row in sorted(seen.values(),key=lambda x:x["offset"]):
                rows.append(row)
                if lookup is not None:
                    hits=lookup.get(row["jp"],[])
                    matches.append(dict(id=row["id"],estado=("exacta_unica_no_contextual" if len(hits)==1
                       else "exacta_ambigua" if hits else "sin_coincidencia_exacta"),
                       coincidencias=len(hits),referencias_iso=json.dumps(hits,ensure_ascii=False)))
        check(talk_count==EXPECTED_TALK[n], "Censo fisico TALK distinto: "+dlc)
        summaries[dlc]={"miembros":len(members),"talk":talk_count,"anclas_historicas":len(selected)}
    check(len(excluded)==1, "Exclusion historica no reconciliada")
    check(len({r["id"] for r in rows})==len(rows), "ID global duplicado")
    check(sum(bool(r["unit_id"]) for r in rows)==3536, "Anclas validas no reconciliadas")
    a.output.mkdir(parents=True)
    writecsv(a.output/"DLC_TEXTOS_JP.csv",rows,list(rows[0]))
    writecsv(a.output/"DLC_INVENTARIO.csv",inventory,list(inventory[0]))
    writecsv(a.output/"DLC_EXCLUSIONES.csv",excluded,list(excluded[0]))
    if lookup is not None: writecsv(a.output/"DLC_ALINEACION_ISO.csv",matches,list(matches[0]))
    with (a.output/"GAME_SCRIPT_DLC_JP.txt").open("x",encoding="utf-8") as f:
        prev=None
        for row in rows:
            key=(row["recurso"],row["event_id"],row["registro"])
            if key!=prev:
                f.write("\n"+"="*70+"\n"+row["recurso"]+"\n")
                if row["event_id"]!="": f.write(f'【イベント {row["event_id"]} / {row["registro"]}】\n')
                prev=key
            f.write(f'[{row["offset"]:08X}] [{row["tipo"]}] {row["jp"]}\n')
    report=dict(originales=originals,dlc=summaries,recursos=len(inventory),
        registros=len(rows),por_tipo=dict(Counter(r["tipo"] for r in rows)),
        anclas_validas=3536,talk_fisico=7404,alineacion_iso_ejecutada=lookup is not None,
        alineacion=dict(Counter(r["estado"] for r in matches)),
        recursos_sin_parser=[i["recurso"] for i in inventory if i["metodo"]=="sin_parser_textual"],
        graficos_pendientes=[i["recurso"] for i in inventory if i["metodo"]=="grafico_no_transcrito"],
        cierre_integral=False,nota="Candidatos, graficos, recursos sin parser y visibilidad requieren QA; no aprobar equivalencia contextual por coincidencia exacta.")
    (a.output/"DLC_RESUMEN.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps(report,ensure_ascii=False,indent=2))
if __name__=="__main__": main()
