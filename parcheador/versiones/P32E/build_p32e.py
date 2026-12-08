"""P32E: scoped proportional item names, descriptions and shop controls.
Usage: python build_p32e.py P32D.iso P32E.iso --helpers PATH
"""
import argparse, hashlib, json, shutil, struct, sys
from pathlib import Path
BASE="9784afe4eeb34bb7057173795b4be08b0f4f7e210eb646d83ec777f4b24e36fa"
EBOOT="57614748444a2a760b7a3e15b7c67d2f1f76adc028350df480821c711300bde9"
VMA=0x08804000-84
CAVE=0x08bbc000
CAPACITY=512
CALLERS=(0x08850af0,0x08850b18,0x0885528c,0x088552b4,0x08855334,0x08857300,0x088573b8,0x0885785c,0x08857c50,0x08857ca0,0x08857d04,0x08857d68,0x088583a8,0x08859840)
HOOKS=(0x0885c3dc,0x0885c124)
OLD=(0x08bbc200,0x08bbc280)
SUCCESS=(0x08bbc53c,0x08bbc424)
WIDE_METRICS=0x08bbc98c
COMMON=0x08bbc578
def off(a):return a-VMA
def sha(b):return hashlib.sha256(b).hexdigest()
def ins(op,rs,rt,imm):return op<<26|rs<<21|rt<<16|(imm&65535)
def reg(rs,rt,rd,fn,sh=0):return rs<<21|rt<<16|rd<<11|sh<<6|fn
def jump(a):return 0x08000000|((a>>2)&0x3ffffff)
def assemble():
    w=[];labels={};fix=[]
    def emit(x):w.append(x)
    def mark(s):labels[s]=len(w)
    def jlabel(s,delay=0):fix.append((len(w),"j",s,0,0));emit(0);emit(delay)
    def br(op,rs,rt,s,delay=0):fix.append((len(w),op,s,rs,rt));emit(0);emit(delay)
    # Flag 0=glyph, 1=ASCII space. t0-t3 are caller-saved and
    # neither route requires these registers on entry to old code.
    mark("glyph");jlabel("guard",ins(9,0,11,0))
    mark("space");jlabel("guard",ins(9,0,11,1))
    mark("guard")
    emit(ins(9,0,8,8));br(5,23,8,"fallback",ins(9,0,8,14))
    br(5,30,8,"fallback",ins(15,0,8,0x0885))
    emit(ins(0x23,29,9,0x4c));emit(reg(9,8,9,0x23))
    # full subtraction and full comparison reject other high halves.
    emit(ins(13,0,8,CALLERS[0]&65535))
    for i,ra in enumerate(CALLERS):
        br(4,9,8,"matched",ins(13,0,8,CALLERS[i+1]&65535) if i+1<len(CALLERS) else 0)
    mark("fallback")
    br(5,11,0,"oldspace");emit(jump(OLD[0]));emit(0)
    mark("oldspace");emit(jump(OLD[1]));emit(0)
    mark("matched")
    br(5,11,0,"newspace",ins(9,0,8,0x82))
    # Latin full-width only. The original glyph code stays untouched.
    br(5,17,8,"newglyph",ins(9,16,9,-0x60))
    emit(ins(11,9,8,26));br(5,8,0,"wide",ins(9,16,10,-0x81))
    emit(ins(11,10,8,26));br(4,8,0,"newglyph")
    mark("wide")
    emit(reg(0,9,9,0,1));emit(ins(15,0,8,WIDE_METRICS>>16));emit(ins(13,8,8,WIDE_METRICS&65535))
    emit(reg(8,9,8,0x21));emit(ins(0x24,8,11,0));emit(ins(0x24,8,10,1))
    emit(jump(COMMON));emit(0)
    mark("newglyph");emit(jump(SUCCESS[0]));emit(0)
    mark("newspace");emit(jump(SUCCESS[1]));emit(0)
    for i,op,s,rs,rt in fix:
        if op=="j":w[i]=jump(CAVE+labels[s]*4)
        else:w[i]=ins(op,rs,rt,labels[s]-i-1)
    b=struct.pack("<%dI"%len(w),*w)
    assert len(b)<=CAPACITY
    return b
def patch(e,m,iso):
    assert sha(e)==EBOOT and not any(e[off(CAVE):off(CAVE)+CAPACITY])
    for a in CALLERS:
        assert struct.unpack_from("<I",e,off(a-8))[0]==0x0e209806
    ff,ft,raw,pix,clut=m.prepare(m.extract(iso))
    metrics={}
    for c in "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz":
        v=m.wide(c);g=m.glyph(pix,clut,ff[m.idx(v)])
        xs=[i%14 for i,z in enumerate(g) if z];assert xs
        left,width=min(xs),max(xs)-min(xs)+1
        o=off(WIDE_METRICS)+2*(v[1]-0x60)
        assert e[o:o+2]==bytes((left,width+1))
        metrics[c]=[left,width+1]
    code=assemble();n=bytearray(e);n[off(CAVE):off(CAVE)+len(code)]=code
    for i,a in enumerate(HOOKS):
        assert struct.unpack_from("<I",e,off(a))[0]==jump(OLD[i])
        struct.pack_into("<I",n,off(a),jump(CAVE+8*i))
    allowed=set(range(off(CAVE),off(CAVE)+len(code)))|{off(a)+i for a in HOOKS for i in range(4)}
    assert all(x==y or i in allowed for i,(x,y) in enumerate(zip(e,n)))
    return bytes(n),dict(stub_bytes=len(code),stub_sha256=sha(code),changed_bytes=sum(x!=y for x,y in zip(e,n)),wide_metrics=metrics,callers=[hex(x) for x in CALLERS])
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
    name="PSP_GAME/SYSDIR/EBOOT.BIN";e=m.member(a.base,name);n,q=patch(e,m,a.base);l,s=locate(a.base,name);assert s==len(n)==len(e)
    shutil.copyfile(a.base,a.output)
    with a.output.open("r+b") as f:f.seek(l*2048);f.write(n)
    assert m.member(a.output,name)==n
    with a.base.open("rb") as f,a.output.open("rb") as g:
        for start,length in [(0,l*2048),(l*2048+s,a.base.stat().st_size-l*2048-s)]:
            f.seek(start);g.seek(start)
            while length:
                k=min(length,1048576);assert f.read(k)==g.read(k);length-=k
    q.update(base_sha256=BASE,output_sha256=m.filehash(a.output),eboot_sha256=sha(n),other_iso_bytes_identical=True)
    print(json.dumps(q,ensure_ascii=False,indent=2))
if __name__=="__main__":main()
