"""P32B: recuperar dos textos y normalizar punto/dos puntos en Opciones.
Uso: python build_p32b.py P32A.iso P32B.iso --helpers ruta/dependencias
"""
import argparse,hashlib,json,shutil,struct,sys
from pathlib import Path
BASE="c22ab1d21fff786bf201bba26cee222d5c00e4dc9421aaf166a68a3dc711f575"
ELF="c9e7c58bf237c2d35ffce5fae61ebc808d7bb08b87487c0fd7ffc9489cfa8728"
TARGET="98d7073b5580bd41419c8790406c148bec730aa869ee98b40328cf9c7863c7c3"
TARGET_ELF="38ecc50cf4d6c40dc0ca63d455ba9bcbffc53f249df96efa99199fa52c0c6ffe"
VMA=0x08804000-84
BANK_START,BANK_END=792632,793044
REFS=(0x08898b2c,0x08898b64,0x08898b90,0x08898bc8,0x08898c40,0x08898cb8,0x08898d30,0x08898db8,0x08898de4,0x08898e1c,0x08898e48,0x08898e80,0x08898eac,0x08898ee4,0x08898f1c,0x08898f48,0x08898f80,0x08898fb8,0x08898ff0,0x0889901c)
CHANGES={11:("Anim. sist.: normal","Animación del sistema: normal"),12:("Anim. sist.: rápida","Animación del sistema: rápida")}
def off(a):return a-VMA
def sha(b):return hashlib.sha256(b).hexdigest()
def ins(op,rs,rt,imm):return op<<26|rs<<21|rt<<16|(imm&65535)
def jump(a):return 0x08000000|((a>>2)&0x3ffffff)
def branch(op,rs,rt,pc,dest):
    d=(dest-pc-4)//4
    assert -32768<=d<=32767 and dest%4==0
    return ins(op,rs,rt,d)
def encode(m,s):return b"".join(m.CODES[c] if c in m.CODES else c.encode("cp932") for c in s)
def patch(e,m,iso):
    assert sha(e)==ELF
    n=bytearray(e)
    ff,ft,raw,pix,clut=m.prepare(m.extract(iso))
    def bounds(b):
        g=m.glyph(pix,clut,ff[m.idx(b)])
        xs=[i%14 for i,v in enumerate(g) if v];assert xs
        return min(xs),max(xs)-min(xs)+1
    assert bounds(b".")==bounds(bytes.fromhex("8144"))==(3,3)
    assert bounds(b":")== (6,2)
    cave=0x08bbc430;hook=0x08bbc540;common=0x08bbc578;fallback=0x08bbc534
    assert not any(e[off(cave):off(cave)+80])
    assert struct.unpack_from("<I",e,off(hook))[0]==branch(5,8,0,hook,fallback)
    w=[ins(9,0,8,46),branch(4,17,8,cave+4,cave+32),ins(9,0,11,3),ins(9,0,8,58),branch(5,17,8,cave+16,fallback),ins(9,0,11,6),jump(common),ins(9,0,10,3),jump(common),ins(9,0,10,4)]
    c2=0x08bbc458;ac=0x08bbc484
    assert struct.unpack_from("<I",e,off(ac))[0]==branch(5,17,8,ac,fallback)
    w2=[ins(9,0,8,0x81),branch(5,17,8,c2+4,fallback),ins(9,0,8,0x44),branch(5,16,8,c2+12,fallback),ins(9,0,11,3),jump(common),ins(9,0,10,4)]
    code=struct.pack("<17I",*(w+w2))
    assert c2==cave+40 and cave+len(code)<=0x08bbc480
    n[off(cave):off(cave)+len(code)]=code
    struct.pack_into("<I",n,off(hook),branch(5,8,0,hook,cave))
    struct.pack_into("<I",n,off(ac),branch(5,17,8,ac,c2))
    allowed=set(range(off(cave),off(cave)+len(code)))|set(range(off(hook),off(hook)+4))|set(range(off(ac),off(ac)+4))|set(range(BANK_START,BANK_END))
    bank=bytearray();journal=[]
    for i,ref in enumerate(REFS):
        word=struct.unpack_from("<I",e,off(ref))[0]
        assert word>>16==0x2508
        orig=0x088c0000+(word&65535)-VMA
        assert BANK_START<=orig<BANK_END
        end=e.index(0,orig,BANK_END);v=e[orig:end]
        if i in CHANGES:
            old,new=CHANGES[i]
            assert v==encode(m,old)
            v=encode(m,new)
            assert all(c==" " or ff[m.idx(encode(m,c))] for c in new)
        dst=BANK_START+len(bank);bank.extend(v+b"\0")
        assert (VMA+dst)>>16==0x088c
        struct.pack_into("<I",n,off(ref),0x25080000|((VMA+dst)&65535))
        allowed.update(range(off(ref),off(ref)+4))
        journal.append((orig,dst,ref,v))
    assert len(bank)==410
    n[BANK_START:BANK_END]=bank.ljust(412,b"\0")
    assert all(n[d:d+len(v)+1]==v+b"\0" for _,d,_,v in journal)
    assert all(a==b or i in allowed for i,(a,b) in enumerate(zip(e,n)))
    assert sha(n)==TARGET_ELF and sum(a!=b for a,b in zip(e,n))==469
    return bytes(n)
def locate(p,target):
    with p.open("rb") as f:
        f.seek(16*2048);d=f.read(2048);assert d[:7]==b"\x01CD001\x01"
        def walk(lba,size,prefix):
            f.seek(lba*2048);b=f.read(size);i=0
            while i<len(b):
                n=b[i]
                if not n:i=(i//2048+1)*2048;continue
                r=b[i:i+n];i+=n;name=r[33:33+r[32]]
                if name in (b"\0",b"\1"):continue
                name=prefix+name.decode().split(";")[0];l,s=struct.unpack_from("<I",r,2)[0],struct.unpack_from("<I",r,10)[0]
                if r[25]&2:yield from walk(l,s,name+"/")
                else:yield name,(l,s)
        return dict(walk(struct.unpack_from("<I",d,158)[0],struct.unpack_from("<I",d,166)[0],""))[target]
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("base",type=Path);p.add_argument("output",type=Path);p.add_argument("--helpers",type=Path,required=True);a=p.parse_args()
    sys.path.insert(0,str(a.helpers));import fontb_p11 as m
    assert m.filehash(a.base)==BASE and not a.output.exists()
    name="PSP_GAME/SYSDIR/EBOOT.BIN";e=m.member(a.base,name);n=patch(e,m,a.base);l,s=locate(a.base,name);assert s==len(n)==len(e)
    shutil.copyfile(a.base,a.output)
    with a.output.open("r+b") as f:f.seek(l*2048);f.write(n)
    assert m.member(a.output,name)==n and m.filehash(a.output)==TARGET
    with a.base.open("rb") as f,a.output.open("rb") as g:
        for start,length in [(0,l*2048),(l*2048+s,a.base.stat().st_size-l*2048-s)]:
            f.seek(start);g.seek(start)
            while length:
                k=min(length,1048576);assert f.read(k)==g.read(k);length-=k
    print(json.dumps(dict(base_sha256=BASE,output_sha256=TARGET,eboot_sha256=TARGET_ELF,bank_bytes=410,bank_capacity=412,changed_bytes=469,other_iso_bytes_identical=True),indent=2))
if __name__=="__main__":main()
