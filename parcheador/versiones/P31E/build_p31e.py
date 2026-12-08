"""P31E: reducir espacio ASCII solo en las etiquetas de Opciones.
Uso: python build_p31e.py P31D.iso P31E.iso --helpers ruta/dependencias
"""
import argparse,json,shutil,struct,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/"P31D"))
from build_p31d import off,sha,ins,reg,jump,branch,locate
BASE='a3e6cf88abda92854a88a95418aec6adb035dc0fe40e13ecaa4b1835f684aa2e'
ELF='2e2d6498a5c289cecaed1412eae1f73bbe443c8dc85289e7153b71d6050b87eb'
CAVE=0x08bbc400; HOOK=0x0885c124; RESUME=0x0885c12c; NEXT=0x0885c10c
START=0x08898b3c; END=0x0889902c; ADV=4
MTC=0x44950000; CVT=0x46800020
# Original: mtc1 $21,$f0; cvt.s.w $f0,$f0
# Delay slot at hook replays MTC. Fallback jump replays CVT.
def patch(e):
    assert sha(e)==ELF
    assert struct.unpack_from('<II',e,off(HOOK))==(MTC,CVT)
    assert not any(e[off(CAVE):off(CAVE)+128])
    words=[ins(0x23,29,2,0x4c),ins(0xf,0,3,START>>16),ins(0xd,3,3,START&65535),reg(2,3,2,0x23),ins(0xb,2,2,END-START+1),branch(5,2,0,CAVE+20,CAVE+36),0,jump(RESUME),CVT,jump(NEXT),ins(9,21,21,ADV)]
    code=struct.pack('<%dI'%len(words),*words);n=bytearray(e);n[off(CAVE):off(CAVE)+len(code)]=code
    struct.pack_into('<II',n,off(HOOK),jump(CAVE),MTC)
    return bytes(n),code

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('base',type=Path);p.add_argument('output',type=Path);p.add_argument('--helpers',type=Path,required=True);a=p.parse_args();sys.path.insert(0,str(a.helpers));import fontb_p11 as m
    assert m.filehash(a.base)==BASE and not a.output.exists()
    name='PSP_GAME/SYSDIR/EBOOT.BIN';e=m.member(a.base,name);n,code=patch(e);l,s=locate(a.base,name);assert s==len(e)
    shutil.copyfile(a.base,a.output)
    with a.output.open('r+b') as f:f.seek(l*2048);f.write(n)
    assert m.member(a.output,name)==n
    with a.base.open('rb') as f,a.output.open('rb') as g:
        for start,length in [(0,l*2048),(l*2048+s,a.base.stat().st_size-l*2048-s)]:
            f.seek(start);g.seek(start)
            while length:
                k=min(length,1048576);assert f.read(k)==g.read(k);length-=k
    print(json.dumps(dict(base_sha256=BASE,output_sha256=m.filehash(a.output),eboot_sha256=sha(n),stub_sha256=sha(code),stub_bytes=len(code),changed_bytes=sum(x!=y for x,y in zip(e,n)),space_advance=ADV,other_iso_bytes_identical=True,runtime_verified=False),indent=2))
if __name__=='__main__':main()
