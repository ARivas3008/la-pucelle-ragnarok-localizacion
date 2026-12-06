"""Audit the actual P29R output, not simulated render. Requires original FontB.
Run after compilar.py, using its local QA + journal. Exit nonzero if font lacks glyphs.
No game binaries are written or distributed.
"""
import argparse
import collections
import hashlib
import json
import struct
from pathlib import Path

def index(pair):
    a,b=pair
    if not ((0x81<=a<=0x9f) or (0xe0<=a<=0xfc)) or not 0x40<=b<=0xfc or b==0x7f:
        raise ValueError("not a CP932 font pair")
    return 96+(a-0x81 if a<=0x9f else 31+a-0xe0)*192+b-0x40

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("output",type=Path,help="output dir from compilar.py")
    p.add_argument("font",type=Path,help="fontB.fnt from the actual target container")
    a=p.parse_args()
    qa=json.loads((a.output/"qa.json").read_text(encoding="utf8"))
    journal=json.loads((a.output/"local_delta.json").read_text(encoding="utf8"))
    talk=(a.output/"talk_p29r.dat").read_bytes()
    if hashlib.sha256(talk).hexdigest()!=qa["target_sha256"]:
        raise ValueError("target hash mismatch")
    fnt=struct.unpack("<11616H",a.font.read_bytes())
    if fnt[0]!=11615:
        raise ValueError("FNT header mismatch")
    coverage=collections.Counter()
    rows=0
    for j in journal:
        raw=bytes.fromhex(j["despues_hex"])
        off=j["offset_nuevo"]
        if talk[off:off+len(raw)]!=raw:
            raise ValueError("journal mismatch")
        pos=0
        page_rows=0
        while pos<len(raw):
            if raw[pos]==2:
                if not 1<=page_rows<=3:raise ValueError("page row count")
                page_rows=0
                pos+=1
                continue
            if raw[pos]!=1:raise ValueError("unexpected opcode")
            end=raw.index(b"\0",pos+1)
            line=raw[pos+1:end]
            if not 0<len(line)<=64 or len(line)%2 or line[:2]==b"\x81\x40" or line[-2:]==b"\x81\x40":
                raise ValueError("row capacity or spaces")
            coverage.update(line[i:i+2] for i in range(0,len(line),2))
            pos=end+1
            rows+=1
            page_rows+=1
        if not 1<=page_rows<=3:raise ValueError("page row count")
    missing={k.hex():v for k,v in coverage.items() if not fnt[index(k)]}
    print(json.dumps(dict(rows=rows,distinct_pairs=len(coverage),occurrences=sum(coverage.values()),missing=missing,missing_occurrences=sum(missing.values()),runtime_verified=False),indent=2))
    return int(bool(missing))

if __name__=="__main__":
    raise SystemExit(main())
