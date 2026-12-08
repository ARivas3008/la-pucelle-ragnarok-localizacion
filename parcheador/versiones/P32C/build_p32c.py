"""P32C: restore 9 full combat texts and local proportional metrics.
Requires authentic P32B ISO and fontb_p11.py helpers. No commercial files distributed.
"""
import argparse,hashlib,json,shutil,struct,sys
from pathlib import Path
BASE="98d7073b5580bd41419c8790406c148bec730aa869ee98b40328cf9c7863c7c3"
ELF="38ecc50cf4d6c40dc0ca63d455ba9bcbffc53f249df96efa99199fa52c0c6ffe"
VMA=0x08804000-84
BANKS=[(791228, 791744, [(791228, [143183344, 143183388]), (791240, [143183436, 143183480]), (791252, [143183520]), (791264, [143183560]), (791276, [143183692]), (791324, [143183708]), (791372, [143183724]), (791392, [143183740]), (791448, [143185360]), (791472, [143185380]), (791508, [143185400]), (791528, [143185420]), (791560, [143185440]), (791608, [143185460]), (791628, [143185480]), (791656, [143185500]), (791680, [143185640, 143185692]), (791688, [143185772, 143185820]), (791696, [143185884, 143185932]), (791708, [143186104]), (791720, [143186184]), (791732, [143186280, 143186324])]), (789388, 789500, [(789388, [143150544]), (789412, [143150572]), (789440, [143150604]), (789468, [143150620])]), (791936, 791992, [(791936, [143194792]), (791948, [143194832]), (791960, [143194936])])]
UPDATES={791240: 'Iniciar combate', 791324: 'Las unidades con ataques registrados atacarán a la vez.', 791472: 'Registrar un ataque contra una unidad enemiga.', 791508: 'Usar técnicas especiales.', 791628: 'Cambiar la orientación de la unidad.', 791720: 'Orientación', 789440: '¿Entrar por la Puerta al Mundo Oscuro?', 791936: 'Ataque físico', 791948: 'Ataque mágico'}

def sha(b):return hashlib.sha256(b).hexdigest()
def ins(op,rs,rt,imm):return op<<26|rs<<21|rt<<16|(imm&65535)
def reg(rs,rt,rd,fn):return rs<<21|rt<<16|rd<<11|fn
def jump(a):return 0x08000000|((a>>2)&0x3ffffff)
def branch(op,rs,rt,pc,dst):
    assert (dst-pc-4)%4==0
    q=(dst-pc-4)//4;assert -32768<=q<=32767
    return ins(op,rs,rt,q)
def off(a):return a-VMA
def encode(m,s):return b"".join(m.CODES[c] if c in m.CODES else c.encode("cp932") for c in s)
def dispatcher(cave,success,fallback,regs):
    # $18 already points one past the character; use strict lower bound
    # and inclusive upper bound. Require native FontB mode 8 and height 14.
    r,t=regs;w=[];fix=[]
    def emit(x):w.append(x)
    def br(op,rs,rt,dst):emit(branch(op,rs,rt,cave+len(w)*4,dst));emit(0)
    emit(ins(9,0,r,8));br(5,23,r,fallback)
    emit(ins(9,0,r,14));br(5,30,r,fallback)
    for start,end,_ in BANKS:
        first=VMA+start+1
        emit(ins(15,0,r,first>>16));emit(ins(13,r,r,first&65535))
        emit(reg(18,r,t,0x23));emit(ins(11,t,t,end-start))
        br(5,t,0,success)
    emit(jump(fallback));emit(0)
    return struct.pack("<%dI"%len(w),*w)
def patch(e,m,iso):
    assert sha(e)==ELF
    ff,ft,raw,pix,clut=m.prepare(m.extract(iso))
    n=bytearray(e);journal=[];allowed=set()
    def replace(o,b):
        assert not allowed.intersection(range(o,o+len(b)))
        n[o:o+len(b)]=b;allowed.update(range(o,o+len(b)))
    for start,end,rows in BANKS:
        bank=bytearray()
        for i,(o,refs) in enumerate(rows):
            lim=rows[i+1][0] if i+1<len(rows) else end
            orig=e[o:lim];assert b"\0" in orig and not any(orig[orig.index(0):])
            v=orig.split(b"\0",1)[0]
            if o in UPDATES:
                s=UPDATES[o];v=encode(m,s)
                assert all(c==" " or ff[m.idx(encode(m,c))] for c in s)
            dest=start+len(bank);bank.extend(v+b"\0");bank.extend(b"\0"*(-len(bank)%4))
            assert (VMA+o)>>16==(VMA+dest)>>16==0x088c
            assert all(e[k:k+4]!=struct.pack("<I",VMA+o) for k in range(0,len(e),4))
            for ref in refs:
                word=struct.unpack_from("<I",e,off(ref))[0]
                assert word>>26==9 and word&65535==(VMA+o)&65535
                replace(off(ref),struct.pack("<I",(word&0xffff0000)|((VMA+dest)&65535)))
            journal.append(dict(old_offset=o,new_offset=dest,refs=[hex(x) for x in refs],restored=UPDATES.get(o),bytes=len(v)))
        assert len(bank)<=end-start
        replace(start,bank.ljust(end-start,b"\0"))
    # dispatch prior to P32B hooks, preserve fallback for all other strings
    # scratch regs match prior hook conventions
    for cave,hook,old,success,regs in [(0x08bbc200,0x0885c3dc,0x08bbc500,0x08bbc53c,(8,9)),(0x08bbc280,0x0885c124,0x08bbc400,0x08bbc424,(2,3))]:
        blob=dispatcher(cave,success,old,regs)
        assert len(blob)<=128 and not any(e[off(cave):off(cave)+128])
        assert struct.unpack_from("<I",e,off(hook))[0]==jump(old)
        replace(off(cave),blob);replace(off(hook),struct.pack("<I",jump(cave)))
    assert all(x==y or i in allowed for i,(x,y) in enumerate(zip(e,n)))
    for row in journal:
        o=row["new_offset"]
        if row["restored"] is not None:
            v=encode(m,row["restored"]);assert n[o:o+len(v)+1]==v+b"\0"
    return bytes(n),dict(restored=len(UPDATES),repacked=len(journal),refs=sum(len(x["refs"]) for x in journal),changed_bytes=sum(x!=y for x,y in zip(e,n)),journal=journal)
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
    q.update(base_sha256=BASE,output_sha256=m.filehash(a.output),eboot_sha256=sha(n),other_iso_bytes_identical=True,runtime_verified=False)
    print(json.dumps(q,ensure_ascii=False,indent=2))
if __name__=="__main__":main()
