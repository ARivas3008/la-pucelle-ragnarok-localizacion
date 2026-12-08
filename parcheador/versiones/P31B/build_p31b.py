"""P31B: 130 traducciones de interfaz sobre P30E exacta, sin reubicar.
python build_p31b.py P30E.iso P31B.iso
"""
import argparse,csv,hashlib,re,shutil,struct,sys,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
BASE="3b369763560606cf787b7c183f3cd869b779531a49d50ae2dd583c68f106ad02"
EBOOT="8313592b53c6f49a12ff8da1bfd544de8f5ec8c136deb2721271c194edb915c7"
TARGET="644145be514505c888ede0311af645d794ae69e59365c4a859520070a800ade1"
TARGET_EBOOT="9c91a32d7aa4aff1720ec74ea47fdc08344caa4c0d61072cdedb726fb694051b"
sys.path.insert(0,str(HERE.parent/"P29A/p27/dependencias"))
import fontb_p11 as m
def encode(s):
    return b"".join(m.CODES[c] if c in m.CODES else c.encode("cp932") for c in s)
def sha(b):return hashlib.sha256(b).hexdigest()
def members(p):
    with p.open("rb") as f:
        f.seek(16*2048);pvd=f.read(2048)
        assert pvd[:7]==b"\x01CD001\x01"
        def walk(lba,size,prefix):
            f.seek(lba*2048);d=f.read(size);i=0
            while i<len(d):
                n=d[i]
                if not n:i=(i//2048+1)*2048;continue
                r=d[i:i+n];i+=n
                name=r[33:33+r[32]]
                if name in (b"\0",b"\1"):continue
                name=prefix+name.decode().split(";")[0]
                l,s=struct.unpack_from("<I",r,2)[0],struct.unpack_from("<I",r,10)[0]
                if r[25]&2:yield from walk(l,s,name+"/")
                else:yield name,(l,s)
        return dict(walk(struct.unpack_from("<I",pvd,158)[0],struct.unpack_from("<I",pvd,166)[0],""))
def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument("base",type=Path);a.add_argument("output",type=Path);a=a.parse_args()
    assert m.filehash(a.base)==BASE and not a.output.exists()
    e=m.member(a.base,"PSP_GAME/SYSDIR/EBOOT.BIN");assert sha(e)==EBOOT
    rows={}
    editorial=HERE.parent/"P30E/auditoria_menus/traduccion"
    for file in ("residuos_jp_es.csv","revision_prioritaria.csv"):
        with (editorial/file).open(encoding="utf-8-sig",newline="") as f:
            for row in csv.DictReader(f):
                o=int(row["offset_elf"]);assert o not in rows;rows[o]=row
    pairs=[line.split("|",1) for line in (HERE/"variantes.txt").read_text(encoding="utf-8").splitlines() if line]
    mp={int(o):s for o,s in pairs};assert len(mp)==len(pairs)==len(rows)==130 and set(mp)==set(rows)
    ff,ft,raw,pix,clut=m.prepare(m.extract(a.base))
    n=bytearray(e);journal=[];allowed=set()
    for o,s in sorted(mp.items()):
        end=e.index(0,o);old=e[o:end]
        while end<len(e) and e[end]==0:end+=1
        cap=end-o-1;v=encode(s)
        assert len(v)<=cap and not any(e[o+len(old):o+cap+1])
        jp=rows[o]["japones_original_runtime"]
        assert re.findall(r"%\d*[sd]",jp)==re.findall(r"%\d*[sd]",s)
        assert re.findall(r"[○△□×]",jp)==re.findall(r"[○△□×]",s)
        assert all(c==" " or ff[m.idx(encode(c))] for c in s)
        interval=set(range(o,o+cap+1));assert not allowed&interval;allowed.update(interval)
        n[o:o+cap+1]=v.ljust(cap+1,b"\0")
        journal.append(dict(offset=o,capacity=cap,bytes=len(v),es=s,editorial=rows[o]["es_editorial"],exact_editorial=s==rows[o]["es_editorial"]))
    assert sha(n)==TARGET_EBOOT and all(x==y or i in allowed for i,(x,y) in enumerate(zip(e,n)))
    assert all(n[o:o+len(encode(s))+1]==encode(s)+b"\0" for o,s in mp.items())
    ds=members(a.base);l,size=ds["PSP_GAME/SYSDIR/EBOOT.BIN"];assert size==len(n)
    shutil.copyfile(a.base,a.output)
    with a.output.open("r+b") as f:f.seek(l*2048);f.write(n)
    assert m.filehash(a.output)==TARGET
    assert m.member(a.output,"PSP_GAME/SYSDIR/EBOOT.BIN")==n
    for k in ds:
        if k!="PSP_GAME/SYSDIR/EBOOT.BIN":assert m.member(a.base,k)==m.member(a.output,k)
    print(json.dumps(dict(output_sha256=TARGET,eboot_sha256=TARGET_EBOOT,count=len(journal),changed_bytes=sum(x!=y for x,y in zip(e,n)),journal=journal),ensure_ascii=False,indent=2))
if __name__=="__main__":main()
