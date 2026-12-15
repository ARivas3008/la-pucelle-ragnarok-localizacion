"""P32Z recovery/build tool. Produces a direct patch only after authenticated reconstruction.
Current scope is EXPERIMENTAL and incomplete; no historical payloads are bundled.
Python 3.11+, Linux/g++ for assembly, standard library for end-user installation.
"""
import argparse, gzip, hashlib, json, os, shutil, struct, subprocess, sys, tempfile, zlib
from pathlib import Path

EXE_SHA="39b8ebfb424ffd594b7a0b41b78c32c24464ab827aeec2eb785d711cd18918e8"
JP_SHA="304b5dc4c51b06abed312c2215215a55ec20326dea4adfd960f913790fd1dfc1"
PBP_SHA="25f4966d083bd683cc92f845863ff5f77a1c744349709579db82b2f73dc2a9e1"
STAGES={
"E":"e2384e034914e619745c0f5c445c9ec3c4519b6c756d62688d38a9cc289b68c1",
"F":"863321fa9ca44f0912e9fe014785403e3d9daf6a58a78e5042f447c456601969",
"G":"928c8385e6c74268fc4752275556c1237ecba3375308f6033c5add585bdcde09"}
KEYS=("ISO","DLC0","DLC1","DLC2","DLC3")
BLOCKED=("sys3 ampliada: UV/quad", "deltas históricos de aperturas/cierres/mapa/prólogo/epílogo/cueva/indicadores pequeños no recuperados o verificados", "QA visual integral de campaña y DLC")
def need(ok,msg):
    if not ok: raise ValueError(msg)
def sha(b): return hashlib.sha256(b).hexdigest()
def filehash(p):
    with p.open("rb") as f: return hashlib.file_digest(f,"sha256").hexdigest()
def verify(p,h,size=None):
    need(p.is_file() and (size is None or p.stat().st_size==size) and filehash(p)==h,"SHA/tamaño incorrecto: "+str(p))
def exact(f,n):
    b=f.read(n);need(len(b)==n,"delta truncado");return b
def extract_payloads(exe,entries):
    wanted={e["patch_sha256"]:e["key"] for e in entries}
    need(len(wanted)==len(entries),"hashes de payload duplicados")
    found={};i=0
    while wanted:
        i=exe.find(b"\x1f\x8b\x08",i)
        if i<0:break
        try:
            d=zlib.decompressobj(31)
            if d.decompress(exe[i:i+65536],8)==b"LPCOPY03":
                d=zlib.decompressobj(31)
                d.decompress(exe[i:],32*1024*1024)
                if d.eof:
                    blob=exe[i:len(exe)-len(d.unused_data)]
                    key=wanted.pop(sha(blob),None)
                    if key:found[key]=blob
        except zlib.error:pass
        i+=1
    need(not wanted,"payloads no encontrados: "+str(list(wanted.values())))
    return found
def replay(src,dst,patch,e):
    """Authenticated LPCOPY03 replay; opcode 3 may copy only already-written nonoverlapping bytes."""
    verify(src,e["source_sha256"],e["source_size"])
    verify(patch,e["patch_sha256"])
    need(not dst.exists(),"destino ya existe")
    dst.parent.mkdir(parents=True,exist_ok=True)
    fd,tmp=tempfile.mkstemp(prefix=".replay-",dir=dst.parent);os.close(fd);tmp=Path(tmp)
    pos=0
    try:
        with gzip.open(patch,"rb") as r,src.open("rb") as f,tmp.open("w+b") as o:
            need(exact(r,8)==b"LPCOPY03","cabecera")
            while True:
                op=exact(r,1)[0]
                if op==0:
                    need(pos==e["target_size"] and not r.read(1),"longitud/cola inválida")
                    break
                if op in (1,3):
                    off,n=struct.unpack("<QQ",exact(r,16))
                    need(off+n<=(e["source_size"] if op==1 else pos),"copia fuera de rango o solapada")
                    source=f if op==1 else o
                elif op==2:
                    n=struct.unpack("<Q",exact(r,8))[0];off=None;source=r
                else:raise ValueError("opcode inválido")
                need(0<n<=e["target_size"]-pos,"longitud inválida")
                done=0
                while done<n:
                    count=min(n-done,1048576)
                    if off is not None:source.seek(off+done)
                    b=exact(source,count);o.seek(pos+done);o.write(b);done+=count
                pos+=n
        verify(tmp,e["target_sha256"],e["target_size"])
        need(not dst.exists(),"destino apareció durante ejecución")
        tmp.rename(dst)
    finally:
        if tmp.exists():tmp.unlink()
def names(key):
    need(key in KEYS,"clave inválida")
    return "La Pucelle Ragnarok - ES.iso" if key=="ISO" else f"DL_JP_{int(key[-1]):02}.EDAT"
def source_for(key,iso,dlc):return iso if key=="ISO" else dlc/names(key)
def target_for(key,iso,dlc):return iso if key=="ISO" else dlc/names(key)
def manifest_entries(entries):
    need(len(entries)==5 and set(e["key"] for e in entries)==set(KEYS),"se requieren cinco deltas")
    return {e["key"]:e for e in entries}
def install(package,original,dlc,output,experimental=False):
    m=json.loads((package/"manifest.json").read_text(encoding="utf8"))
    need(m["format"]=="LPCOPY03" and m["version"]=="P32AI","manifiesto")
    need(m.get("complete") is True or experimental,"paquete experimental: no es un parche integral")
    entries=manifest_entries(m["entries"])
    verify(original,JP_SHA);verify(dlc/"PARAM.PBP",PBP_SHA)
    need(not output.exists(),"destino existente")
    output.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".p32z-",dir=output.parent) as t:
        stage=Path(t)/"result";stage.mkdir();dd=stage/"ULJS00244";dd.mkdir()
        for k in KEYS:
            replay(source_for(k,original,dlc),target_for(k,stage/names("ISO"),dd),package/"payload"/(k+".gz"),entries[k])
        shutil.copyfile(dlc/"PARAM.PBP",dd/"PARAM.PBP")
        verify(dd/"PARAM.PBP",PBP_SHA)
        (stage/"QA.json").write_text(json.dumps(m,ensure_ascii=False,indent=2),encoding="utf8")
        need(not output.exists(),"destino apareció durante ejecución")
        stage.rename(output)

if __name__=="__main__":
    p=argparse.ArgumentParser(description="P32AI acumulativa experimental: ISO JP original + cuatro DLC originales")
    p.add_argument("original",type=Path)
    p.add_argument("dlc",type=Path)
    p.add_argument("output",type=Path)
    p.add_argument("--experimental",action="store_true",help="Reconozco que falta QA integral y algunos gráficos")
    a=p.parse_args()
    install(Path(__file__).resolve().parent,a.original,a.dlc,a.output,a.experimental)
    print("Cinco destinos SHA-256 verificados.")
