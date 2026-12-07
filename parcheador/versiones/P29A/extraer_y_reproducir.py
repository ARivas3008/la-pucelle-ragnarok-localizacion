"""Extract exact P29A payloads from the privately retained original ZIP.
No ROM, DLC or commercial payload is bundled. Python 3.9+ standard library.
"""
import argparse, gzip, hashlib, json, shutil, struct, tempfile, zipfile, zlib
from pathlib import Path

ZIP_SHA = "e76fd963cf89c85c935c6c0bba17b0a18c693485a73435945cadf536c3cda7d8"
EXE_SHA = "3b5f490612f1e9945884b86c3a5305e290d386b38844dcc51be51e7cafc3088d"
EXE = "LaPucelle_Parcheador_P29A_Windows_x64.exe"
MANIFEST = Path(__file__).parent / "patcher" / "manifest.json"
def require(ok, msg):
    if not ok:
        raise ValueError(msg)
def digest(b):
    return hashlib.sha256(b).hexdigest()
def filehash(p):
    h=hashlib.sha256()
    with p.open("rb") as f:
        for b in iter(lambda:f.read(1048576),b""):
            h.update(b)
    return h.hexdigest()
def extract(zip_path, entries):
    require(filehash(zip_path)==ZIP_SHA, "ZIP SHA-256 incorrecto")
    with zipfile.ZipFile(zip_path) as z:
        exe=z.read(EXE)
        require(json.loads(z.read("patcher/manifest.json"))==entries,"Manifiesto no coincide")
    require(digest(exe)==EXE_SHA,"EXE SHA-256 incorrecto")
    wanted={e["patch_sha256"]:e["key"] for e in entries}
    found={}
    i=0
    while wanted:
        i=exe.find(b"\x1f\x8b\x08",i)
        if i<0: break
        try:
            d=zlib.decompressobj(31)
            if d.decompress(exe[i:i+65536],8)==b"LPCOPY02":
                d=zlib.decompressobj(31)
                d.decompress(exe[i:])
                if d.eof:
                    blob=exe[i:len(exe)-len(d.unused_data)]
                    key=wanted.pop(digest(blob),None)
                    if key: found[key]=blob
        except zlib.error:
            pass
        i+=1
    require(not wanted,"Deltas faltantes")
    return found
def exact(f,n):
    b=f.read(n)
    require(len(b)==n,"Delta truncado")
    return b
def replay(src, dst, blob, e):
    require(src.stat().st_size==e["source_size"] and filehash(src)==e["source_sha256"],"Origen incorrecto: "+str(src))
    require(digest(blob)==e["patch_sha256"],"Delta incorrecto")
    pos=0
    import io
    with gzip.GzipFile(fileobj=io.BytesIO(blob)) as r,src.open("rb") as f,dst.open("xb") as o:
        require(exact(r,8)==b"LPCOPY02","Cabecera delta")
        while True:
            op=exact(r,1)
            if op==b"\0":
                require(pos==e["target_size"] and r.read(1)==b"","Longitud final o cola incorrecta")
                break
            if op==b"\1":
                off,n=struct.unpack("<QQ",exact(r,16))
                require(off+n<=e["source_size"],"Copia fuera de rango")
                f.seek(off); source=f
            elif op==b"\2":
                n=struct.unpack("<Q",exact(r,8))[0];source=r
            else:
                raise ValueError("Opcode invalido")
            require(0<n<=e["target_size"]-pos,"Longitud invalida")
            pos+=n
            while n:
                b=exact(source,min(n,1048576));o.write(b);n-=len(b)
    require(dst.stat().st_size==e["target_size"] and filehash(dst)==e["target_sha256"],"Destino incorrecto")
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("zip",type=Path)
    p.add_argument("--payload-dir",type=Path,help="Nueva carpeta para cinco deltas privados")
    p.add_argument("--original",type=Path)
    p.add_argument("--dlc",type=Path,help="Carpeta DLC original, opcional")
    p.add_argument("--output",type=Path,help="Nueva carpeta destino ISO y DLC")
    a=p.parse_args()
    require(a.payload_dir or a.output,"Indique --payload-dir o --output")
    require(not a.output or a.original,"--output requiere --original")
    require(not a.dlc or a.output,"--dlc requiere --output")
    entries=json.loads(MANIFEST.read_text(encoding="utf-8"))
    blobs=extract(a.zip,entries)
    for e in entries:
        print(e["key"],digest(blobs[e["key"]]),"OK")
    if a.payload_dir:
        a.payload_dir.mkdir(parents=True,exist_ok=False)
        for key,b in blobs.items(): (a.payload_dir/(key+".gz")).write_bytes(b)
    if a.output:
        require(not a.output.exists(),"La carpeta de salida debe ser nueva")
        with tempfile.TemporaryDirectory(prefix=".p29a-",dir=a.output.parent) as td:
            stage=Path(td)/"result";stage.mkdir()
            for e in entries:
                if e["key"]=="ISO":
                    src=a.original;dest=stage/e["target"]
                elif a.dlc:
                    src=a.dlc/e["source"];dest=stage/"ULJS00244"/e["target"]
                    dest.parent.mkdir(exist_ok=True)
                else: continue
                replay(src,dest,blobs[e["key"]],e)
                print(e["key"],filehash(dest),"RECONSTRUIDO")
            if a.dlc:
                param=a.dlc/"PARAM.PBP"
                require(filehash(param)=="25f4966d083bd683cc92f845863ff5f77a1c744349709579db82b2f73dc2a9e1","PARAM.PBP incorrecto")
                shutil.copyfile(param,stage/"ULJS00244"/"PARAM.PBP")
            require(not a.output.exists(),"Destino aparecio durante la ejecucion")
            stage.rename(a.output)
if __name__=="__main__":
    main()
