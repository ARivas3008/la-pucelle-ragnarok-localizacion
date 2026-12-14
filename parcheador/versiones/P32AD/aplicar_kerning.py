"""Reapply authenticated P32AD pilot delta to P32AC.
Uses a fresh destination; never edits the original. Python 3.11+.
"""
import argparse, hashlib, json, shutil, tempfile, os
from pathlib import Path
def sha(b): return hashlib.sha256(b).hexdigest()
def filehash(p):
    with p.open("rb") as f: return hashlib.file_digest(f,"sha256").hexdigest()
def need(ok,msg):
    if not ok: raise ValueError(msg)
def build(base,out,manifest):
    q=json.loads(manifest.read_text(encoding="utf8"))
    need(q["version"]=="P32AD-experimental","delta version")
    need(not out.exists(),"destination exists")
    need(filehash(base)==q["base_iso_sha256"],"exact P32AC required")
    at,n=q["eboot_offset"],q["eboot_size"]
    need(0<=at<=base.stat().st_size-n,"EBOOT bounds")
    with base.open("rb") as f:
        f.seek(at);old=f.read(n)
    need(len(old)==n and sha(old)==q["source_elf_sha256"],"EBOOT source")
    new=bytearray(old);seen=set()
    for k,b,v in q["edits"]:
        need(0<=k<n and k not in seen and 0<=v<=255 and old[k]==b and b!=v,"edit preimage")
        new[k]=v;seen.add(k)
    need(len(seen)==151 and sha(new)==q["target_elf_sha256"],"EBOOT target")
    out.parent.mkdir(parents=True,exist_ok=True)
    fd,name=tempfile.mkstemp(prefix=".p32ad-",dir=out.parent);os.close(fd)
    tmp=Path(name)
    try:
        shutil.copyfile(base,tmp)
        with tmp.open("r+b") as f:f.seek(at);f.write(new)
        need(filehash(tmp)==q["target_iso_sha256"],"ISO target")
        need(not out.exists(),"destination appeared")
        tmp.rename(out)
    finally:
        if tmp.exists():tmp.unlink()
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("base",type=Path);p.add_argument("output",type=Path)
    p.add_argument("--delta",type=Path,default=Path(__file__).with_name("kerning_delta.json"))
    a=p.parse_args();build(a.base,a.output,a.delta)
