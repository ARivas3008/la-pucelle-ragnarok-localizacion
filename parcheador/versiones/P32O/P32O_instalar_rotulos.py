"""P32O: install P32N location signs. Python 3.9+; standard library only."""
import argparse, hashlib, json, mmap, os, shutil, struct, tempfile
from pathlib import Path
JP="304b5dc4c51b06abed312c2215215a55ec20326dea4adfd960f913790fd1dfc1"
P32G="928c8385e6c74268fc4752275556c1237ecba3375308f6033c5add585bdcde09"
DELTA="85e4a701442249d0c1739653dcd83a316f033990915b190dc79352262ee21144"
ANM="PSP_GAME/USRDIR/ANMPACK.DAT"
def need(ok,msg):
    if not ok: raise ValueError(msg)
def sha(b): return hashlib.sha256(b).hexdigest()
def filehash(p):
    h=hashlib.sha256()
    with p.open("rb") as f:
        for b in iter(lambda:f.read(1048576),b""):h.update(b)
    return h.hexdigest()
def records(p):
    with p.open("rb") as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as m:
        v=m[32768:34816];need(v[:7]==b"\x01CD001\x01","ISO9660 required")
        def walk(lba,size,prefix=""):
            data=m[lba*2048:lba*2048+size];i=0
            while i<len(data):
                n=data[i]
                if not n:i=(i//2048+1)*2048;continue
                r=data[i:i+n];i+=n;nm=r[33:33+r[32]]
                if nm in (b"\0",b"\1"):continue
                name=prefix+nm.decode().split(";")[0]
                o=struct.unpack_from("<I",r,2)[0];z=struct.unpack_from("<I",r,10)[0]
                if r[25]&2:yield from walk(o,z,name+"/")
                else:yield name,(o*2048,z)
        return dict(walk(struct.unpack_from("<I",v,158)[0],struct.unpack_from("<I",v,166)[0]))
def read(p,r):
    with p.open("rb") as f:f.seek(r[0]);return f.read(r[1])
def index(b):
    need(b[:8]==b"NISPACK\0","Invalid ANMPACK")
    e=">" if struct.unpack_from("<I",b,8)[0] else "<"
    out={}
    for i in range(struct.unpack_from(e+"I",b,12)[0]):
        nm,o,z,_=struct.unpack_from(e+"32sIII",b,16+44*i)
        n=nm.split(b"\0")[0].decode("cp932")
        need(n not in out and o+z<=len(b),"Invalid member")
        out[n]=(o,z)
    return out
def install(base,dest,delta,lab=False):
    h=filehash(base)
    need(h==(JP if lab else P32G),"ISO base no compatible; no se modifica")
    need(not dest.exists() and base.resolve()!=dest.resolve(),"Destino existe")
    need(filehash(delta)==DELTA,"Delta P32N no autentico")
    m=json.loads(delta.read_text(encoding="utf8"))
    rr=records(base);raw=read(base,rr[ANM]);idx=index(raw)
    out=bytearray(raw);ranges=[]
    for gid,g in m["groups"].items():
        for loc in g["locations"]:
            o,n=idx[loc["member"]];a=o+loc["offset"];z=a+loc["size"]
            need(o<=a<z<=o+n,"Limites")
            b=raw[a:z]
            need(sha(b)==g["source_sha256"] and struct.unpack_from("<H",b,4)[0]==int(gid),"Bloque incompatible: "+gid)
            po,w,h=struct.unpack_from("<IHH",b,struct.unpack_from("<I",b,40)[0])
            need(po==g["pixel_offset"] and po+w*h//2==len(b),"Limites textura")
            v=bytearray(b);seen=set()
            for i,c in g["delta"]:
                need(po<=i<len(v) and i not in seen and 0<=c<=255 and c!=v[i],"Delta invalido")
                v[i]=c;seen.add(i)
            need(sha(v)==g["target_sha256"],"Hash destino")
            out[a:z]=v;ranges.append((a,z))
    need(len(ranges)==19 and len(m["groups"])==17,"Cobertura")
    last=0
    for a,z in sorted(ranges):
        need(last<=a and raw[last:a]==out[last:a],"Cambios fuera de bloques")
        last=z
    need(raw[last:]==out[last:] and index(out)==idx,"Integridad ANMPACK")
    if lab:need(sha(raw)==m["ANMPACK_source_sha256"] and sha(out)==m["ANMPACK_target_sha256"],"Hash ANMPACK")
    fd,name=tempfile.mkstemp(dir=dest.parent,prefix=dest.name+".");os.close(fd);tmp=Path(name)
    try:
        shutil.copyfile(base,tmp)
        o,n=rr[ANM]
        with tmp.open("r+b") as f:f.seek(o);f.write(out)
        need(records(tmp)==rr and read(tmp,rr[ANM])==out,"Relectura ISO")
        with base.open("rb") as f,tmp.open("rb") as g:
            for start,length in [(0,o),(o+n,base.stat().st_size-o-n)]:
                f.seek(start);g.seek(start)
                while length:
                    k=min(1048576,length);need(f.read(k)==g.read(k),"Cambio ajeno");length-=k
        target=filehash(tmp)
        if lab:need(target==m["laboratory_iso_sha256"],"Hash laboratorio")
        tmp.rename(dest)
        return dict(base_sha256=filehash(base),output_sha256=target,output_size=dest.stat().st_size,lab=lab,groups=17,occurrences=19,unchanged_outside_anmpack=True)
    finally:
        if tmp.exists():tmp.unlink()
if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("base",type=Path);ap.add_argument("salida",type=Path)
    ap.add_argument("--delta",type=Path,default=Path(__file__).with_name("P32N_rotulos_delta.json"))
    ap.add_argument("--laboratorio",action="store_true",help="JP original; no version acumulativa")
    a=ap.parse_args()
    print(json.dumps(install(a.base,a.salida,a.delta,a.laboratorio),indent=2))
