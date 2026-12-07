"""P30E: menú ASCII nativo, separación de tinta 1 px.
Base exacta P30B; conservar c de Opciones mediante anclaje.
"""
import argparse, hashlib, json, shutil, struct, sys, string
from pathlib import Path
BASE="00b7d5f9f42facde25efb9889363a43c3d681d9cd1df9674bc0d78645d1b539f"
EBOOT="46feee10685331ffa8fe8a0a7f1d4b42a00bf1859f42548c6b81c9f67b0115bc"
NATIVE="01d2d9df181d2aed746bf7b16afeb60793d6a5d8a78a0abfe6a2d027d44fff58"
VMA=0x08804000; HOOK=0x0885c3dc; STUB=0x08bbc500; OLD=0x08bbc630
RETURN=0x0885c3e4; ANCHOR=0x08846e1c
CALLERS=(0x08846dec,0x08846e14,0x08846e3c)
def off(a): return a-VMA+84
def sha(b): return hashlib.sha256(b).hexdigest()
def ins(op,rs,rt,imm): return op<<26|rs<<21|rt<<16|(imm&65535)
def reg(rs,rt,rd,fn,sh=0): return rs<<21|rt<<16|rd<<11|sh<<6|fn
def jump(a): return 0x08000000|((a>>2)&0x3ffffff)
def bounds(g):
    xs=[i%14 for i,v in enumerate(g) if v]
    if not xs: raise ValueError("blank glyph")
    return min(xs),max(xs)-min(xs)+1
def native_metrics(m,iso):
    f,_,_,pix,clut=m.prepare(m.extract(iso))
    gs={c:m.glyph(pix,clut,f[m.idx(c.encode())]) for c in string.ascii_letters}
    if sha(b"".join(gs.values()))!=NATIVE: raise ValueError("native atlas mismatch")
    return {c:bounds(g) for c,g in gs.items()}
def stub(metrics):
    words=[]; labels={}; fix=[]
    def emit(w): words.append(w)
    def mark(k): labels[k]=len(words)
    def branch(op,rs,rt,k):
        fix.append((len(words),op,rs,rt,k));emit(0);emit(0)
    emit(ins(0x23,29,8,0x4c));emit(ins(0xf,0,9,0x0884))
    for ra in CALLERS:
        emit(ins(0xd,9,10,ra&65535));branch(4,8,10,"menu")
    mark("fallback");emit(jump(OLD));emit(0)
    mark("menu")
    emit(ins(0xb,17,8,65));branch(5,8,0,"fallback")
    emit(ins(0xb,17,8,123));branch(4,8,0,"fallback")
    emit(ins(9,17,9,-65));emit(reg(0,9,9,0,1))
    emit(ins(0xf,0,8,STUB>>16));table_lo=len(words);emit(0)
    emit(reg(8,9,8,0x21))
    emit(ins(0x24,8,10,1));branch(4,10,0,"fallback")
    emit(ins(0x24,8,11,0))
    emit(reg(21,11,11,0x23));emit(ins(0x2b,29,11,0x6c))
    emit(reg(10,0,22,0x21));emit(jump(RETURN));emit(ins(0x2b,29,20,0x70))
    for i,op,rs,rt,k in fix: words[i]=ins(op,rs,rt,labels[k]-i-1)
    words[table_lo]=ins(0xd,8,8,(STUB+4*len(words))&65535)
    table=bytearray()
    for k in range(65,123):
        l,w=metrics.get(chr(k),(0,-1));table+=bytes((l,w+1))
    out=struct.pack("<%dI"%len(words),*words)+table
    if len(out)>0x100: raise ValueError("code cave overflow")
    return out
def patch(elf,metrics):
    if sha(elf)!=EBOOT: raise ValueError("P30B EBOOT hash mismatch")
    code=stub(metrics);new=bytearray(elf)
    assert elf[off(HOOK):off(HOOK)+8]==struct.pack("<II",jump(OLD),0)
    assert not any(elf[off(STUB):off(STUB)+len(code)])
    for ra in CALLERS:
        assert struct.unpack_from("<I",elf,off(ra-8))[0]==0x0e209806
    for o,s in [(769856,b"Jugar"),(769868,b"Seguir"),(769880,b"Opciones")]:
        assert elf[o:o+len(s)]==s
    assert struct.unpack_from("<I",elf,off(ANCHOR))[0]==ins(9,16,4,8)
    # Original ASCII pen step was 7. Keep c at the original absolute x:
    # start shift = 2*7 - (advance O + advance p).
    delta=14-sum(metrics[c][1]+1 for c in "Op")
    struct.pack_into("<I",new,off(ANCHOR),ins(9,16,4,8+delta))
    struct.pack_into("<I",new,off(HOOK),jump(STUB))
    new[off(STUB):off(STUB)+len(code)]=code
    allowed=set(range(off(STUB),off(STUB)+len(code)))|set(range(off(HOOK),off(HOOK)+4))|set(range(off(ANCHOR),off(ANCHOR)+4))
    assert all(a==b or i in allowed for i,(a,b) in enumerate(zip(elf,new)))
    return bytes(new),delta
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("base",type=Path);p.add_argument("output",type=Path)
    p.add_argument("--helpers",type=Path,required=True)
    a=p.parse_args();sys.path.insert(0,str(a.helpers))
    import fontb_p11 as m
    if m.filehash(a.base)!=BASE or a.output.exists(): raise ValueError("exact P30B/new output required")
    metrics=native_metrics(m,a.base)
    old=m.member(a.base,"PSP_GAME/SYSDIR/EBOOT.BIN");new,delta=patch(old,metrics)
    import types, talk_p15 as t
    b=types.ModuleType("iso_helpers");b.__dict__.update(m=m,r=t,struct=struct,shutil=shutil,hashlib=hashlib)
    s=(a.helpers/"reconstruir_p15.py").read_text();exec(s[s.index("def iso_records("):s.index("if __name__==")],b.__dict__)
    d=b.iso_records(a.base);l,n,_=d["PSP_GAME/SYSDIR/EBOOT.BIN"];assert n==len(old)
    shutil.copyfile(a.base,a.output)
    with a.output.open("r+b") as f:f.seek(l*2048);f.write(new)
    assert m.member(a.output,"PSP_GAME/SYSDIR/EBOOT.BIN")==new
    for k in d:
        if k!="PSP_GAME/SYSDIR/EBOOT.BIN":assert m.member(a.base,k)==m.member(a.output,k)
    report=dict(base_sha256=BASE,output_sha256=m.filehash(a.output),eboot_sha256=sha(new),anchor_delta=delta,atlas_unchanged=True,runtime_verified=False)
    print(json.dumps(report,indent=2))
if __name__=="__main__":main()
