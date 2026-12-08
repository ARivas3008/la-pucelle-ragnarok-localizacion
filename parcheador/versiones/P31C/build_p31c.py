"""P31C: extender espaciado ASCII nativo a las etiquetas de Opciones.
Uso: python build_p31c.py P31B.iso P31C.iso
No cambia textos, atlas, tablas ni los otros recursos ISO.
"""
import argparse, hashlib, json, shutil, string, struct, sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"P29A/p27/dependencias"))
import fontb_p11 as m
BASE="644145be514505c888ede0311af645d794ae69e59365c4a859520070a800ade1"
EBOOT="9c91a32d7aa4aff1720ec74ea47fdc08344caa4c0d61072cdedb726fb694051b"
TARGET="5ab93d1f5feaa70e2a8666586d08719339d0f14d41153bf8dbe101e92c7ded5e"
TARGET_EBOOT="5c4528c0f208b53068209f643358d2ea512ee460d2f4eeb4f26e52d26aadf435"
STUB_SHA="d4ce1ec060f08b137e92562d65350f083e5dbdff7a63b0d87ad1b3f35d553a00"
VMA=0x08804000; STUB=0x08bbc500; OLD=0x08bbc630; RETURN=0x0885c3e4
RANGES=((0x08846dec,0x08846e3c),(0x08898b3c,0x0889902c))
CALLERS=(0x08846dec,0x08846e14,0x08846e3c,0x08898b3c,0x08898b74,0x08898ba0,0x08898bd8,0x08898c50,0x08898cc8,0x08898d40,0x08898dc8,0x08898df4,0x08898e2c,0x08898e58,0x08898e90,0x08898ebc,0x08898ef4,0x08898f2c,0x08898f58,0x08898f90,0x08898fc8,0x08899000,0x0889902c)
def off(a):return a-VMA+84
def sha(b):return hashlib.sha256(b).hexdigest()
def ins(op,rs,rt,imm):return op<<26|rs<<21|rt<<16|(imm&65535)
def reg(rs,rt,rd,fn,sh=0):return rs<<21|rt<<16|rd<<11|sh<<6|fn
def jump(a):return 0x08000000|((a>>2)&0x3ffffff)
def native_metrics(iso):
    ff,ft,raw,pix,clut=m.prepare(m.extract(iso))
    glyphs={c:m.glyph(pix,clut,ff[m.idx(c.encode())]) for c in string.ascii_letters}
    assert sha(b"".join(glyphs.values()))=="01d2d9df181d2aed746bf7b16afeb60793d6a5d8a78a0abfe6a2d027d44fff58"
    metrics={}
    for c,g in glyphs.items():
        xs=[i%14 for i,v in enumerate(g) if v]
        metrics[c]=(min(xs),max(xs)-min(xs)+1)
    return metrics
def new_stub(metrics):
    words=[];labels={};fix=[]
    def emit(w):words.append(w)
    def mark(k):labels[k]=len(words)
    def branch(op,rs,rt,k):fix.append((len(words),op,rs,rt,k));emit(0);emit(0)
    emit(ins(0x23,29,8,0x4c))
    for start,end in RANGES:
        emit(ins(0xf,0,9,start>>16));emit(ins(0xd,9,9,start&65535))
        emit(reg(8,9,10,0x23));emit(ins(0xb,10,10,end-start+1));branch(5,10,0,"menu")
    mark("fallback");emit(jump(OLD));emit(0)
    mark("menu");emit(ins(0xb,17,8,65));branch(5,8,0,"fallback")
    emit(ins(0xb,17,8,123));branch(4,8,0,"fallback")
    emit(ins(9,17,9,-65));emit(reg(0,9,9,0,1));emit(ins(0xf,0,8,STUB>>16));table_lo=len(words);emit(0)
    emit(reg(8,9,8,0x21));emit(ins(0x24,8,10,1));branch(4,10,0,"fallback");emit(ins(0x24,8,11,0))
    emit(reg(21,11,11,0x23));emit(ins(0x2b,29,11,0x6c));emit(reg(10,0,22,0x21));emit(jump(RETURN));emit(ins(0x2b,29,20,0x70))
    for i,op,rs,rt,k in fix:words[i]=ins(op,rs,rt,labels[k]-i-1)
    words[table_lo]=ins(0xd,8,8,(STUB+4*len(words))&65535)
    return struct.pack("<%dI"%len(words),*words)+b"".join(bytes((metrics.get(chr(k),(0,-1))[0],metrics.get(chr(k),(0,-1))[1]+1)) for k in range(65,123))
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
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("base",type=Path);p.add_argument("output",type=Path);a=p.parse_args()
    assert m.filehash(a.base)==BASE and not a.output.exists()
    e=m.member(a.base,"PSP_GAME/SYSDIR/EBOOT.BIN");assert sha(e)==EBOOT
    actual=tuple(ra for lo,hi in RANGES for ra in range(lo,hi+1,4) if struct.unpack_from("<I",e,off(ra-8))[0]==0x0e209806)
    assert actual==CALLERS
    code=new_stub(native_metrics(a.base))
    assert len(code)==256 and sha(code)==STUB_SHA
    assert not any(e[off(STUB)+248:off(STUB)+256])
    n=bytearray(e);n[off(STUB):off(STUB)+256]=code
    assert sha(n)==TARGET_EBOOT and sum(x!=y for x,y in zip(e,n))==146
    ds=members(a.base);l,size=ds["PSP_GAME/SYSDIR/EBOOT.BIN"];assert size==len(n)
    shutil.copyfile(a.base,a.output)
    with a.output.open("r+b") as f:f.seek(l*2048);f.write(n)
    assert m.filehash(a.output)==TARGET
    assert m.member(a.output,"PSP_GAME/SYSDIR/EBOOT.BIN")==n
    for k in ds:
        if k!="PSP_GAME/SYSDIR/EBOOT.BIN":assert m.member(a.base,k)==m.member(a.output,k)
    print(json.dumps(dict(output_sha256=TARGET,eboot_sha256=TARGET_EBOOT,changed_bytes=146,static_callers=23),indent=2))
if __name__=="__main__":main()
