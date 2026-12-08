"""P31D: ruta proporcional localizada para 14 letras españolas de dos bytes.
Uso: python build_p31d.py P31C.iso P31D.iso --helpers ruta/dependencias
"""
import argparse,hashlib,json,shutil,struct,sys
from pathlib import Path
BASE='5ab93d1f5feaa70e2a8666586d08719339d0f14d41153bf8dbe101e92c7ded5e'
ELF='5c4528c0f208b53068209f643358d2ea512ee460d2f4eeb4f26e52d26aadf435'
CAVE=0x08bbc480; BRANCH=0x08bbc54c; FALLBACK=0x08bbc534; RET=0x0885c3e4
LETTERS='áéíóúÁÉÍÓÚñÑüÜ'
def off(a):return a-0x08804000+84
def sha(b):return hashlib.sha256(b).hexdigest()
def ins(op,rs,rt,imm):return op<<26|rs<<21|rt<<16|(imm&65535)
def reg(rs,rt,rd,fn,sh=0):return rs<<21|rt<<16|rd<<11|sh<<6|fn
def jump(a):return 0x08000000|((a>>2)&0x3ffffff)
def branch(op,rs,rt,pc,dest):
    d=(dest-pc-4)//4;assert -32768<=d<=32767 and dest%4==0
    return ins(op,rs,rt,d)
def assemble(metrics):
    # Called only by P31C's menu-range dispatch for lead >=123.
    # Reject all except F0 40..4D; preserve the original code in the stack.
    w=[]
    def emit(x):w.append(x)
    def br(op,rs,rt,dest):emit(branch(op,rs,rt,CAVE+4*len(w),dest));emit(0)
    emit(ins(9,0,8,0xf0));br(5,17,8,FALLBACK)
    emit(ins(9,16,9,-0x40));emit(ins(0xb,9,8,len(LETTERS)));br(4,8,0,FALLBACK)
    emit(reg(0,9,9,0,1));emit(ins(0xf,0,8,CAVE>>16));tl=len(w);emit(0)
    emit(reg(8,9,8,0x21));emit(ins(0x24,8,10,1));emit(ins(0x24,8,11,0))
    emit(reg(21,11,11,0x23));emit(ins(0x2b,29,11,0x6c));emit(reg(10,0,22,0x21));emit(jump(RET));emit(ins(0x2b,29,20,0x70))
    w[tl]=ins(0xd,8,8,(CAVE+4*len(w))&65535)
    out=struct.pack('<%dI'%len(w),*w)+b''.join(bytes((l,width+1)) for l,width in (metrics[c] for c in LETTERS))
    assert len(out)<=128
    return out
def get_metrics(m,iso):
    ff,ft,raw,pix,clut=m.prepare(m.extract(iso));d={}
    for c in LETTERS:
        g=m.glyph(pix,clut,ff[m.idx(m.CODES[c])]);xs=[i%14 for i,v in enumerate(g) if v];assert xs;d[c]=(min(xs),max(xs)-min(xs)+1)
    return d
def patch(e,metrics):
    assert sha(e)==ELF
    assert struct.unpack_from('<I',e,off(BRANCH))[0]==branch(4,8,0,BRANCH,FALLBACK)
    code=assemble(metrics);assert not any(e[off(CAVE):off(CAVE)+128])
    n=bytearray(e);n[off(CAVE):off(CAVE)+len(code)]=code
    struct.pack_into('<I',n,off(BRANCH),branch(4,8,0,BRANCH,CAVE))
    return bytes(n),code
def locate(p,target):
    with p.open('rb') as f:
        f.seek(16*2048);d=f.read(2048);assert d[:7]==b'\x01CD001\x01'
        def walk(lba,size,prefix):
            f.seek(lba*2048);b=f.read(size);i=0
            while i<len(b):
                n=b[i]
                if not n:i=(i//2048+1)*2048;continue
                r=b[i:i+n];i+=n;name=r[33:33+r[32]]
                if name in (b'\0',b'\1'):continue
                name=prefix+name.decode().split(';')[0];l,s=struct.unpack_from('<I',r,2)[0],struct.unpack_from('<I',r,10)[0]
                if r[25]&2:yield from walk(l,s,name+'/')
                else:yield name,(l,s)
        return dict(walk(struct.unpack_from('<I',d,158)[0],struct.unpack_from('<I',d,166)[0],''))[target]
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('base',type=Path);p.add_argument('output',type=Path);p.add_argument('--helpers',type=Path,required=True);a=p.parse_args();sys.path.insert(0,str(a.helpers));import fontb_p11 as m
    assert m.filehash(a.base)==BASE and not a.output.exists()
    target='PSP_GAME/SYSDIR/EBOOT.BIN';e=m.member(a.base,target);met=get_metrics(m,a.base);n,code=patch(e,met)
    l,s=locate(a.base,target);assert s==len(e);shutil.copyfile(a.base,a.output)
    with a.output.open('r+b') as f:f.seek(l*2048);f.write(n)
    assert m.member(a.output,target)==n
    # Compare every byte outside EBOOT, not just file members.
    with a.base.open('rb') as f,a.output.open('rb') as g:
        for start,length in [(0,l*2048),(l*2048+s,a.base.stat().st_size-l*2048-s)]:
            f.seek(start);g.seek(start)
            while length:
                k=min(length,1048576);assert f.read(k)==g.read(k);length-=k
    report=dict(base_sha256=BASE,output_sha256=m.filehash(a.output),eboot_sha256=sha(n),stub_sha256=sha(code),stub_bytes=len(code),changed_bytes=sum(x!=y for x,y in zip(e,n)),metrics=met,other_iso_bytes_identical=True,runtime_verified=False)
    print(json.dumps(report,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
