"""P31E experimental builder: explicit opt-in, P31B exact only."""
import argparse, hashlib, json, shutil, struct, sys, tempfile
from pathlib import Path
import hook
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE.parent/p) for p in ("P31B","P30E","P29A/p27/dependencias")]
import build_p31b as b
import build_p30e as e
import fontb_p11 as font

def require(ok,msg):
    if not ok:raise ValueError(msg)
def sha(x):return hashlib.sha256(x).hexdigest()
def patch(elf,metrics):
    require(sha(elf)==b.TARGET_EBOOT,"P31B exact EBOOT required")
    o=e.off(hook.STUB)
    old=elf[o:o+248]
    require(sha(old)=="b4035e37ca5c953baa6e0f4a59b4ed642e906f62ba5f14f47ff60a795b3908d3","P30E stub mismatch")
    require(old==e.stub(metrics),"P30E metrics mismatch")
    require(elf[e.off(e.HOOK):e.off(e.HOOK)+8]==struct.pack("<II",hook.jump(hook.STUB),0),"hook mismatch")
    rows=json.loads((HERE.parent/"P31D/MAPA_OPCIONES.json").read_text(encoding="utf8"))["registros"]
    require(tuple(r["ra"] for r in rows)==hook.OPTIONS,"options whitelist mismatch")
    for ra in hook.CALLERS:
        require(struct.unpack_from("<I",elf,e.off(ra-8))[0]==0x0e209806,"JAL signature mismatch")
    new=hook.stub(metrics)
    require(len(new)<=len(old),"new stub exceeds old")
    out=elf[:o]+new+elf[o+len(new):]
    require(len(out)==len(elf),"ELF length changed")
    return out,len(new)
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("base",type=Path)
    ap.add_argument("output",type=Path)
    ap.add_argument("--experimental",action="store_true")
    a=ap.parse_args()
    require(a.experimental,"explicit --experimental required; not a stable release")
    require(not a.output.exists() and font.filehash(a.base)==b.TARGET,"exact P31B and new output required")
    metrics=e.native_metrics(font,a.base)
    elf=font.member(a.base,"PSP_GAME/SYSDIR/EBOOT.BIN")
    new,n=patch(elf,metrics)
    ds=b.members(a.base)
    l,size=ds["PSP_GAME/SYSDIR/EBOOT.BIN"]
    require(size==len(new),"member size mismatch")
    with tempfile.TemporaryDirectory(prefix=".p31e-",dir=a.output.parent) as t:
        dst=Path(t)/"candidate.iso"
        shutil.copyfile(a.base,dst)
        with dst.open("r+b") as f:f.seek(l*2048);f.write(new)
        require(font.member(dst,"PSP_GAME/SYSDIR/EBOOT.BIN")==new,"readback mismatch")
        for k in ds:
            if k!="PSP_GAME/SYSDIR/EBOOT.BIN":
                require(font.member(dst,k)==font.member(a.base,k),"unrelated member changed: "+k)
        report=dict(base_sha256=b.TARGET,output_sha256=font.filehash(dst),eboot_sha256=sha(new),stub_bytes=n,changed_bytes=sum(x!=y for x,y in zip(elf,new)),runtime_verified=False,experimental=True)
        require(not a.output.exists(),"output appeared")
        dst.rename(a.output)
    print(json.dumps(report,indent=2))
if __name__=="__main__":main()
