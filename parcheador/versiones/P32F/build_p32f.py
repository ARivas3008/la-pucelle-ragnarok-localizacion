"""P32F: localize shop free slots counter and confirmation labels on P32E."""
import argparse, hashlib, json, shutil, struct, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'P32E'))
import build_p32e as prev
BASE='e2384e034914e619745c0f5c445c9ec3c4519b6c756d62688d38a9cc289b68c1'
ELF='98efd3dd274379b2fe2fc36354adc1add04e8cc387f68fce4015e3553a5a6f7c'
NEW_CALLERS=(0x08858c68,0x08858c90,0x08858f24,0x08858f4c)
BANK=(785040,785084)
ROWS=[(785040,b' - Compra','Confirmar compra',(0x08858c58,)),(785072,b' - Venta','Confirmar venta',(0x08858f14,)),(785052,b'\x81\x9bAceptar/\x81\x7eSalir','○Sí/×No',(0x08858c80,0x08858f3c))]
WORDS={0x08859858:(0x240401ab,0x240401bc),0x08858c48:(0x240400bd,0x240400b8),0x08858f04:(0x240400bd,0x240400bb),0x08858c70:(0x240400ae,0x240400c5),0x08858f2c:(0x240400ae,0x240400c5)}
def patch(e,m):
    assert prev.sha(e)==ELF
    n=bytearray(e);allowed=set()
    def write(o,b):
        assert not allowed.intersection(range(o,o+len(b)))
        n[o:o+len(b)]=b;allowed.update(range(o,o+len(b)))
    def word(a,old,new):
        o=prev.off(a);assert struct.unpack_from('<I',e,o)[0]==old
        write(o,struct.pack('<I',new))
    bank=bytearray();journal=[]
    for old,oldstr,s,refs in ROWS:
        assert e[old:old+len(oldstr)+1]==oldstr+b'\0'
        dst=BANK[0]+len(bank);v=b''.join(m.CODES[c] if c in m.CODES else c.encode('cp932') for c in s)
        bank.extend(v+b'\0')
        oldword=0x25080000|((prev.VMA+old)&65535)
        found=tuple(prev.VMA+i for i in range(84,len(e)-3,4) if struct.unpack_from('<I',e,i)[0]==oldword)
        assert found==refs and struct.pack('<I',prev.VMA+old) not in e
        for ref in refs:word(ref,oldword,0x25080000|((prev.VMA+dst)&65535))
        journal.append({'old':old,'new':dst,'text':s,'bytes':len(v),'refs':[hex(a) for a in refs]})
    assert len(bank)==BANK[1]-BANK[0]==44
    write(BANK[0],bank)
    # Remove only the Japanese counter classifier, including terminator/padding.
    assert e[785104:785108]==b'\x8c\xc2\0\0';write(785104,b'\0'*4)
    for a,(old,new) in WORDS.items():word(a,old,new)
    o=prev.off(prev.CAVE);old=prev.assemble()
    assert e[o:o+len(old)]==old and not any(e[o+len(old):o+prev.CAPACITY])
    for a in NEW_CALLERS:assert struct.unpack_from('<I',e,prev.off(a-8))[0]==0x0e209806
    prev.CALLERS=prev.CALLERS+NEW_CALLERS
    new=prev.assemble();assert len(new)<=prev.CAPACITY;write(o,new)
    assert all(a==b or i in allowed for i,(a,b) in enumerate(zip(e,n)))
    return bytes(n),dict(journal=journal,changed_bytes=sum(a!=b for a,b in zip(e,n)),stub_bytes=len(new),stub_sha256=prev.sha(new),counter_unit_removed=True)
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('base',type=Path);p.add_argument('output',type=Path);p.add_argument('--helpers',type=Path,required=True);a=p.parse_args()
    sys.path.insert(0,str(a.helpers));import fontb_p11 as m
    assert m.filehash(a.base)==BASE and not a.output.exists()
    name='PSP_GAME/SYSDIR/EBOOT.BIN';e=m.member(a.base,name);n,q=patch(e,m);l,s=prev.locate(a.base,name);assert s==len(n)==len(e)
    shutil.copyfile(a.base,a.output)
    with a.output.open('r+b') as f:f.seek(l*2048);f.write(n)
    assert m.member(a.output,name)==n
    with a.base.open('rb') as f,a.output.open('rb') as g:
        for start,length in [(0,l*2048),(l*2048+s,a.base.stat().st_size-l*2048-s)]:
            f.seek(start);g.seek(start)
            while length:
                k=min(length,1048576);assert f.read(k)==g.read(k);length-=k
    q.update(base_sha256=BASE,output_sha256=m.filehash(a.output),eboot_sha256=prev.sha(n),other_iso_bytes_identical=True)
    print(json.dumps(q,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
