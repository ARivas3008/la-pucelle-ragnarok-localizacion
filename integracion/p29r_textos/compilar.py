"""P29R pilot: JP literary text + modeled P29A metrics, NOT runtime-certified.
Run from repository root on extracted, locally owned original TALK. Never overwrite source.
"""
import argparse
import hashlib
import json
import math
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "parcheador/app/scripts"))
from formato_talk import inspect, replace
from dialogos_p01 import layout
from dialogos_p02_piloto import encode, decode, load_rows

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def metric_profile(history):
    """Conservative experimental model: left + right + 1. Not measured MIPS advance."""
    result = {}
    for item in history["p29a"]["journal"]:
        code = bytes.fromhex(item["code"])
        if len(code) != 2:
            continue
        advance = sum(item["after"]) + 1
        if code in result and result[code] != advance:
            raise ValueError("conflicting metric for " + code.hex())
        result[code] = advance
    return result

def compile_text(raw, rows, advances):
    meta = inspect(raw)
    if meta["unknown"]:
        raise ValueError("unknown opcodes")
    groups = []
    for t in meta["strings"]:
        if (groups and not t.get("choice") and not groups[-1][-1].get("choice")
                and t["entry"] == groups[-1][-1]["entry"]
                and t["offset"] - 1 == groups[-1][-1]["end"] + 1):
            groups[-1].append(t)
        else:
            groups.append([t])
    edits, accepted, blocked, seen = [], [], [], set()
    for g in groups:
        hits = [t for t in g if t["offset"] in rows]
        if not hits:
            continue
        offsets = [t["offset"] for t in hits]
        seen.update(offsets)
        for t in hits:
            if struct.unpack_from("<I", raw, 12 + 32*t["entry"])[0] != rows[t["offset"]][1]:
                raise ValueError("event anchor mismatch")
        def skip(reason):
            blocked.append({"offsets": [hex(x) for x in offsets], "reason": reason})
        if g[0].get("choice") or len(hits) != len(g):
            skip("selector" if g[0].get("choice") else "partial group")
            continue
        a, b = g[0]["offset"] - 1, g[-1]["end"] + 1
        if any(len(t["raw"]) % 2 or any(t["raw"][i] < 0x80 for i in range(0,len(t["raw"]),2)) for t in g):
            skip("control")
            continue
        if any(t["entry"] == g[0]["entry"] and t["end"] < a for t in meta["strings"]) and raw[a-1] != 2:
            skip("previous state")
            continue
        text = " ".join(rows[t["offset"]][2] for t in g)
        try:
            encoded = encode(text)
            if decode(encoded) != text:
                raise ValueError("codec not reversible")
            pages = layout(encoded, advances, 320, 3, 64)
            fixed = layout(encoded, {encoded[i:i+2]:15 for i in range(0,len(encoded),2)}, 320, 3, 64)
            markers = "￥□△○×♪†"
            old = "".join(t["raw"].decode("cp932") for t in g)
            if [c for c in old if c in markers] != [c for c in text if c in markers]:
                raise ValueError("marker mismatch")
            if len(pages) > 1 and (b >= len(raw) or raw[b] not in (2,3)):
                raise ValueError("terminal")
        except (ValueError, UnicodeError) as exc:
            skip(str(exc))
            continue
        new = b"\x02".join(b"".join(b"\x01"+line+b"\0" for line in p) for p in pages)
        edits.append((a,b,new))
        accepted.append(dict(event=rows[g[0]["offset"]][1],source_lines=[rows[o][0] for o in offsets],
                             count=len(g),fixed_rows=sum(map(len,fixed)),proportional_rows=sum(map(len,pages)),
                             fixed_pages=len(fixed),proportional_pages=len(pages)))
    for off in rows.keys()-seen:
        blocked.append({"offsets":[hex(off)],"reason":"offset not found"})
    out, journal = replace(raw, edits)
    after = inspect(out)
    def controls(buf, info):
        return [buf[a:b] for a,b,op in info["tokens"] if op not in (1,2)]
    if controls(raw,meta)!=controls(out,after):
        raise ValueError("control bytes changed")
    if [t["raw"] for t in meta["strings"] if t.get("choice")] != [t["raw"] for t in after["strings"] if t.get("choice")]:
        raise ValueError("selectors changed")
    inverse=[(j["offset_nuevo"],j["offset_nuevo"]+len(bytes.fromhex(j["despues_hex"])),bytes.fromhex(j["antes_hex"])) for j in journal]
    if replace(out,inverse)[0]!=raw:
        raise ValueError("inverse mismatch")
    return out, {"source_sha256":sha(raw),"target_sha256":sha(out),"records_examined":len(rows),
                 "records_inserted":sum(x["count"] for x in accepted),"groups":accepted,"blocked":blocked,
                 "event_count":meta["n"],"reverse_exact":True,"runtime_verified":False,
                 "font_applied":False,"width_model":"left+right+1; 320px model, 64 bytes, three rows"}, journal

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("talk",type=Path)
    p.add_argument("editorial",type=Path,nargs="+")
    p.add_argument("--resource",required=True)
    p.add_argument("--source-sha256",required=True)
    p.add_argument("--first",type=int,default=7)
    p.add_argument("--last",type=int,default=57)
    p.add_argument("--output",type=Path,required=True)
    p.add_argument("--experimental",action="store_true",required=True)
    a=p.parse_args()
    raw=a.talk.read_bytes()
    if sha(raw)!=a.source_sha256:
        raise ValueError("original hash mismatch")
    rows={}
    for source in a.editorial:
        for off,value in load_rows(source,a.resource,a.first,a.last).items():
            if off in rows and rows[off]!=value:
                raise ValueError("conflicting editorial offsets")
            rows[off]=value
    if not rows:
        raise ValueError("no reviewed records")
    history=json.loads((ROOT/"qa/p29a-preflight/recuperacion_historica_p25_p27g_p29a.json").read_text(encoding="utf-8"))
    out,qa,journal=compile_text(raw,rows,metric_profile(history))
    a.output.mkdir(parents=True,exist_ok=False)
    (a.output/"talk_p29r.dat").write_bytes(out)
    (a.output/"qa.json").write_text(json.dumps(qa,ensure_ascii=False,indent=2),encoding="utf-8")
    (a.output/"local_delta.json").write_text(json.dumps(journal,indent=2),encoding="utf-8")

if __name__=="__main__":
    main()
