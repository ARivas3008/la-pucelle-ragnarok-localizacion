#!/usr/bin/env python3
"""Reconstruct P32AF direct payloads from published P32AC and regional deltas.
Linux build host, Python 3.11 and g++; no intermediate ISO needed by end user."""
import argparse, base64, gzip, hashlib, importlib.util, json, shutil, struct, subprocess, tempfile
from pathlib import Path
HERE=Path(__file__).resolve().parent
VERS=HERE.parent.parent
def sha(b): return hashlib.sha256(b).hexdigest()
def fh(p):
    with p.open("rb") as f: return hashlib.file_digest(f,"sha256").hexdigest()
def need(ok,msg):
    if not ok: raise ValueError(msg)
def load(p):return json.loads(p.read_text(encoding="utf8"))
def unpack(path,out,want):
    q=load(path);b=base64.b64decode(q["payload"],validate=True)
    need(sha(b)==want==q["sha256"],"delta "+str(path))
    out.write_bytes(b)
def patch_ad(base,out,d):
    need(fh(base)==d["base_iso_sha256"],"P32AC hash")
    o=d["eboot_offset"];n=d["eboot_size"]
    with base.open("rb") as f:f.seek(o);elf=bytearray(f.read(n))
    need(len(elf)==n and sha(elf)==d["source_elf_sha256"],"AC EBOOT")
    seen=set()
    for i,a,b in d["edits"]:
        need(0<=i<n and i not in seen and elf[i]==a,"AD edit")
        elf[i]=b;seen.add(i)
    need(sha(elf)==d["target_elf_sha256"],"AD EBOOT")
    shutil.copyfile(base,out)
    with out.open("r+b") as f:f.seek(o);f.write(elf)
    need(fh(out)==d["target_iso_sha256"],"P32AD hash")
def patch_af(base,out,d):
    need(fh(base)==d["base_iso_sha256"] and base.stat().st_size==d["base_iso_size"],"P32AD hash")
    p=gzip.decompress(base64.b64decode(d["payload_gzip_base64"],validate=True))
    need(len(p)==d["payload_size"] and sha(p)==d["payload_sha256"],"AF payload")
    with base.open("rb") as f:f.seek(d["old_eboot_lba"]*2048);e=f.read(d["base_elf_size"])
    need(sha(e)==d["base_elf_sha256"],"AD EBOOT")
    ph=struct.unpack_from("<I",e,28)[0];fs=d["old_segment_size"];o=d["insert_offset"]
    need(struct.unpack_from("<HH",e,42)==(32,1) and struct.unpack_from("<II",e,ph+16)==(fs,fs) and struct.unpack_from("<I",e,32)[0]==o,"ELF structure")
    b=bytearray(e[:o]+p+e[o:])
    struct.pack_into("<I",b,32,o+len(p))
    struct.pack_into("<II",b,ph+16,fs+len(p),fs+len(p))
    for i in range(d["section_count"]):
        at=o+len(p)+40*i+16
        so=struct.unpack_from("<I",b,at)[0]
        if so>=o:struct.pack_into("<I",b,at,so+len(p))
    for h in d["hooks"]:
        at=h["offset"];old=bytes.fromhex(h["old"]);new=bytes.fromhex(h["new"])
        need(e[at:at+8]==old and len(old)==len(new)==8,"AF hook")
        b[at:at+8]=new
    need(len(b)==d["target_elf_size"] and sha(b)==d["target_elf_sha256"],"AF EBOOT")
    lba=d["new_eboot_lba"];nvol=d["new_iso_volume_sectors"]
    need(lba*2048==base.stat().st_size and nvol*2048==d["target_iso_size"] and 0<=nvol*2048-lba*2048-len(b)<2048,"extent")
    shutil.copyfile(base,out)
    with out.open("r+b") as f:
        f.seek(lba*2048);f.write(b);f.write(b"\0"*(nvol*2048-lba*2048-len(b)))
        f.seek(16*2048+80);f.write(struct.pack("<I",nvol)+struct.pack(">I",nvol))
        f.seek(d["iso_directory_record"]+2);f.write(struct.pack("<I",lba)+struct.pack(">I",lba)+struct.pack("<I",len(b))+struct.pack(">I",len(b)))
    need(fh(out)==d["target_iso_sha256"],"P32AF hash")
def main():
    a=argparse.ArgumentParser(description=__doc__);a.add_argument("original_iso",type=Path);a.add_argument("--go-dir",type=Path,default=HERE);p=a.parse_args()
    go=p.go_dir;go.mkdir(parents=True,exist_ok=True)
    ac=VERS/"P32AC";ad=VERS/"P32AD";af=VERS/"P32AF"
    m=load(af/"manifest.json");prior=load(ac/"manifest.json");ae=next(e for e in prior["entries"] if e["key"]=="ISO");te=next(e for e in m["entries"] if e["key"]=="ISO")
    need(fh(p.original_iso)==te["source_sha256"],"ISO JP original")
    spec=importlib.util.spec_from_file_location("ac_installer",ac/"instalar.py");mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
    with tempfile.TemporaryDirectory() as td:
        t=Path(td);gz=t/"ISO_AC.gz";unpack(ac/"deltas/ISO.json",gz,ae["patch_sha256"])
        aiso=t/"AC.iso";diso=t/"AD.iso";fiso=t/"AF.iso"
        mod.replay(p.original_iso,aiso,gz,ae)
        patch_ad(aiso,diso,load(ad/"kerning_delta.json"));aiso.unlink()
        patch_af(diso,fiso,load(af/"kerning_delta.json"));diso.unlink()
        compiler=t/"make_unaligned"
        subprocess.run(["g++","-O3","-std=c++17",str(VERS/"P32D/gui/ultraligero/make_unaligned.cpp"),"-o",str(compiler)],check=True)
        raw=t/"ISO.raw";direct=t/"ISO.gz"
        subprocess.run([str(compiler),str(p.original_iso),str(fiso),str(raw),"64"],check=True)
        with raw.open("rb") as f,direct.open("wb") as o,gzip.GzipFile(filename="",fileobj=o,mode="wb",mtime=0,compresslevel=9) as z:shutil.copyfileobj(f,z)
        need(fh(direct)==te["patch_sha256"] and direct.stat().st_size==te["patch_size"],"direct delta exact; check compiler/zlib versions")
        check=t/"verify.iso";mod.replay(p.original_iso,check,direct,te);need(fh(check)==te["target_sha256"],"direct replay")
        for e in m["entries"]:
            k=e["key"]
            if k=="ISO":continue
            unpack(ac/"deltas"/(k+".json"),t/(k+".gz"),e["patch_sha256"])
            need((t/(k+".gz")).stat().st_size==e["patch_size"],"DLC size")
        dest=go/"payload";need(not dest.exists(),"payload directory already exists");dest.mkdir()
        for e in m["entries"]:shutil.copyfile(t/(e["key"]+".gz"),dest/(e["key"]+".gz"))
    shutil.copyfile(af/"manifest.json",go/"manifest.json")
    print("Five P32AF payload hashes verified.")
if __name__=="__main__":main()
