"""P32D: fix active kis.dat names overflowing effective 19-byte runtime slots.
Usage: python build_p32d.py P32C.iso P32D.iso --helpers path/to/P29A/p27/dependencias
Requires local legitimate ISO and helper sources; no game resources distributed.
"""
import argparse, hashlib, json, shutil, struct, subprocess, sys, tempfile
from pathlib import Path
HERE=Path(__file__).resolve().parent
Q=json.loads((HERE/"QA_STATIC.json").read_text(encoding="utf-8"))
CHANGES=json.loads((HERE/"cambios.json").read_text(encoding="utf-8"))
KEY="PSP_GAME/USRDIR/START_JP.LZS"
def sha(b):return hashlib.sha256(b).hexdigest()
def iso_records(p):
    with p.open("rb") as f:
        f.seek(16*2048);d=f.read(2048);assert d[:7]==b"\x01CD001\x01"
        def walk(lba,size,prefix):
            f.seek(lba*2048);b=f.read(size);i=0
            while i<len(b):
                n=b[i]
                if not n:i=(i//2048+1)*2048;continue
                at=i;r=b[i:i+n];i+=n;name=r[33:33+r[32]]
                if name in (b"\0",b"\1"):continue
                name=prefix+name.decode().split(";")[0]
                l,s=struct.unpack_from("<I",r,2)[0],struct.unpack_from("<I",r,10)[0]
                if r[25]&2:yield from walk(l,s,name+"/")
                else:yield name,(l,s,lba*2048+at)
        return dict(walk(struct.unpack_from("<I",d,158)[0],struct.unpack_from("<I",d,166)[0],""))
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("base",type=Path);p.add_argument("output",type=Path);p.add_argument("--helpers",type=Path,required=True);a=p.parse_args()
    sys.path.insert(0,str(a.helpers));import fontb_p11 as m;import talk_p15 as t
    assert m.filehash(a.base)==Q["base_sha256"] and not a.output.exists()
    oldlz=m.member(a.base,KEY);assert len(oldlz)==Q["old_start_size"] and sha(oldlz)==Q["old_start_sha256"]
    raw=m.decompress(oldlz);members=t.start_members(raw);old=members["kis.dat"]
    assert sha(old)==Q["base_kis_sha256"] and struct.unpack_from("<II",old)==(154,154)
    ff,ft,_,_,_=m.prepare(members)
    def encode(s):
        return b"".join(m.CODES[c] if c in m.CODES else c.encode("cp932") for c in s)
    def name_len(buf,i):
        return len(buf[8+i*148:8+i*148+21].split(b"\0",1)[0])
    assert sum(name_len(old,i)>=19 for i in range(154))==19
    n=bytearray(old);counts={}
    for field,delta,cap,limit in [("names",0,21,18),("descriptions",21,63,62)]:
        counts[field]=0
        for key,s in CHANGES[field].items():
            i=int(key);assert 0<=i<154
            v=encode(s);assert b"\0" not in v and len(v)<=limit
            assert all(c==" " or ff[m.idx(encode(c))] for c in s)
            o=8+i*148+delta;v=v.ljust(cap,b"\0")
            counts[field]+=int(n[o:o+cap]!=v);n[o:o+cap]=v
    assert counts=={"names":27,"descriptions":22}
    assert all(name_len(n,i)<=18 for i in range(154))
    assert n[:8]==old[:8] and n[8+154*148:]==old[8+154*148:]
    for i in range(154):
        o=8+i*148;assert n[o+84:o+148]==old[o+84:o+148]
    assert sha(n)==Q["new_kis_sha256"] and sum(x!=y for x,y in zip(old,n))==818
    newraw=t.start_repack(raw,members,{"kis.dat":bytes(n)})
    assert t.start_members(newraw)=={**members,"kis.dat":bytes(n)}
    with tempfile.TemporaryDirectory() as td:
        w=Path(td);subprocess.run(["g++","-O3","-std=c++17",str(a.helpers/"pack.cpp"),"-o",str(w/"pack")],check=True)
        (w/"start.raw").write_bytes(newraw)
        subprocess.run([str(w/"pack"),str(w/"start.raw"),str(w/"start.lzs"),str(oldlz[12])],check=True)
        newlz=(w/"start.lzs").read_bytes()
    assert m.decompress(newlz)==newraw and len(newlz)==Q["new_start_size"] and sha(newlz)==Q["new_start_sha256"]
    records=iso_records(a.base);lba,sz,rec=records[KEY]
    assert len(newlz)<=sz==len(oldlz)
    shutil.copyfile(a.base,a.output)
    with a.output.open("r+b") as f:
        f.seek(lba*2048);f.write(newlz);f.write(b"\0"*(sz-len(newlz)))
        f.seek(rec+10);f.write(struct.pack("<I",len(newlz))+struct.pack(">I",len(newlz)))
    assert a.output.stat().st_size==Q["iso_size"]==a.base.stat().st_size
    assert m.extract(a.output)=={**members,"kis.dat":bytes(n)}
    assert set(iso_records(a.output))==set(records)
    for key in records:
        if key!=KEY:assert m.member(a.output,key)==m.member(a.base,key)
    assert m.filehash(a.output)==Q["output_sha256"]
    print(json.dumps(Q,ensure_ascii=False,indent=2))
if __name__=="__main__":main()
