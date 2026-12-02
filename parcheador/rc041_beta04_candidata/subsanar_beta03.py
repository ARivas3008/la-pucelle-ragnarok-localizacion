#!/usr/bin/env python3
"""Candidata local RC041 BETA04-B; no distribuye ISO ni datos comerciales.
Aplica únicamente anclas autenticadas, con copia nueva y diario. No certifica PPSSPP.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import struct
import tempfile
from medidas_beta04 import metadata_patch, glyph_metrics, shift_closing_quote

BASE_SHA = "4360707b251a0f7776a222512926f1f58fb47bda0060b667168de8a1e122e9f5"
BETA03_SHA = "7f10a641fe29cb40816d8aa4040d82b4adad3e74715dcbe62fae1e3a8059e691"
BASE_EBOOT_SHA = "2b9a1a9864f3b236e83a2848f839023e92dcb7a5272bcb430cef527eafb563f6"
BASE_KIS_SHA = "4bfbd0175f7d8a8feb7bbe8b94379b3cbe10c893c0768430ef9fd80731a135d3"
EBOOT = "/PSP_GAME/SYSDIR/EBOOT.BIN"
START = "/PSP_GAME/USRDIR/START_JP.LZS"
SECTOR = 2048

# Offsets y cadenas de menus_fuera_corpus.json, cotejados en el checkout.
# Cada reserva incluye el NUL y únicamente ceros adicionales comprobados
# en AMBAS versiones. La ampliación de Buy exige siete bytes libres.
MENU = (
    ("B03-011", 784224, "427579", "436f6d", b"Compra", 7),
    ("B03-012", 784256, "53656c6c8146", "56656e64653a", b"Venta:", 7),
    ("B03-013a", 784280, "4c6566748146", "52657374613a", b"Libres:", 8),
    ("B03-013b", 783680, "53746f72652052616e6b814081402573", "52616e676f207469656e646120257320", b"Rango: %s", 17),
)
def require(ok, message):
    if not ok:
        raise ValueError(message)

def sha(data):
    return hashlib.sha256(data).hexdigest()

def sha_file(path):
    with Path(path).open("rb") as f:
        h = hashlib.sha256()
        for chunk in iter(lambda: f.read(8 * 1024 * 1024), b""):
            h.update(chunk)
        return h.hexdigest()

def journal(ident, resource, offset, before, after):
    return dict(id=ident, resource=resource, offset=offset, size=len(before),
                before_hex=before.hex(), after_hex=after.hex())

def menu_patch(original, current, verify_identity=True):
    if verify_identity:
        require(sha(original) == BASE_EBOOT_SHA, "EBOOT original desconocido")
    require(len(original) == len(current), "EBOOT ha cambiado de tamaño")
    out = bytearray(current)
    changes, blocked, allowed = [], [], set()
    for ident, off, oh, ch, target, cap in MENU:
        old, cur = bytes.fromhex(oh), bytes.fromhex(ch)
        # El original y BETA03 deben contener la cadena íntegra y NUL.
        if (off + cap > len(current) or max(len(old), len(cur), len(target)) >= cap
                or original[off:off+cap] != old.ljust(cap, b"\0")
                or current[off:off+cap] != cur.ljust(cap, b"\0")
                or allowed.intersection(range(off, off+cap))
                or old.count(b"%s") != target.count(b"%s")):
            blocked.append(dict(id=ident, reason="Ancla o reserva no coincide; no se escribe",
                                offset=off, original_hex=original[off:off+cap].hex(),
                                beta03_hex=current[off:off+cap].hex()))
            continue
        new = target.ljust(cap, b"\0")
        out[off:off+cap] = new
        allowed.update(range(off, off+cap))
        changes.append(journal(ident, EBOOT, off, current[off:off+cap], new))
    require(len(out) == len(current), "Cambió tamaño EBOOT")
    require(all(i in allowed for i,(a,b) in enumerate(zip(current,out)) if a!=b),
            "Cambio fuera de anclas EBOOT")
    return bytes(out), changes, blocked

# B03-009: los dos renglones forman un único aviso. Anclas documentadas en
# ROM-030_eboot_cotejo.json y menus_fuera_corpus.json. No se amplía ninguna
# reserva ni se modifica la pregunta posterior (791780).
EXIT_WARNING = (
    (791688,b"Resetting will result in",b"Reiniciar provocar\xf0\x40",b"Al reiniciar perder\xf0\x40s"),
    (791720,b"lost data\x81\x49",b"\xf0\x4fP\xf0\x41rdida!",b"los datos."),
)

def exit_warning_patch(original,current,verify_identity=True):
    if verify_identity:
        require(sha(original)==BASE_EBOOT_SHA,"EBOOT original desconocido")
    require(len(original)==len(current),"EBOOT ha cambiado de tamaño")
    planned=[]
    for off,old,prev,target in EXIT_WARNING:
        cap=len(old)+1
        old_slot=old+b"\0"
        prior_slot=current[off:off+cap]
        variants=(prev.ljust(cap,b"\0"),prev.ljust(cap-1,b" ")+b"\0")
        if (len(target)>=cap or len(prev)>=cap or original[off:off+cap]!=old_slot
                or prior_slot not in variants):
            return current,[],[dict(id="B03-009",offset=off,
                reason="No coinciden ambos renglones del aviso; no se modifica ninguno")]
        planned.append((off,prior_slot,target.ljust(cap-1,b" ")+b"\0"))
    out=bytearray(current)
    changes=[]
    for off,before,after in planned:
        out[off:off+len(before)]=after
        changes.append(journal("B03-009",EBOOT,off,before,after))
    allowed={i for off,before,_ in planned for i in range(off,off+len(before))}
    require(len(out)==len(current) and all(i in allowed for i,(a,b) in enumerate(zip(current,out)) if a!=b),
            "Cambio fuera del aviso")
    return bytes(out),changes,[]

def dat_entries(raw):
    require(len(raw)>=16, "DAT corto")
    n = struct.unpack_from("<I",raw)[0]
    base = 16+32*n
    require(0<n<=2000 and base<=len(raw),"DAT índice inválido")
    out, pos = {}, base
    for i in range(n):
        h=16+32*i
        end=base+struct.unpack_from("<I",raw,h)[0]
        name=raw[h+4:h+32].split(b"\0",1)[0].decode("cp932")
        require(pos<=end<=len(raw) and name not in out,"DAT intervalos inválidos")
        out[name]=(pos,end)
        pos=end
    require(pos==len(raw),"DAT no cubre archivo")
    return out

def kis_patch(original, current, verify_identity=True):
    """Sólo repara el caso de nombre de 21 bytes sin terminador, no adivina filas."""
    if verify_identity:
        require(sha(original)==BASE_KIS_SHA,"kis.dat original desconocido")
    require(len(original)==len(current) and len(original)>=8,"kis.dat tamaño inválido")
    n=struct.unpack_from("<I",original)[0]
    require(0<n and 8+148*n<=len(original) and current[:8]==original[:8],
            "kis.dat cabecera/layout no coincide")
    variants=(b"cough drop", b"coughdrop", b"cough candy", b"cough tablet",
              b"cough medicine", b"throat lozenge", b"throat candy", b"throat drop", b"lozenge")
    wanted=b"Pastilla para la tos"
    compact=b"Pastilla para tos"
    matches, suspects=[],[]
    for i in range(n):
        off=8+148*i
        orig=original[off:off+21]
        cur=current[off:off+21]
        desc=current[off+21:off+78].split(b"\0",1)[0]
        if b"Pastilla para" not in cur:
            continue
        suspects.append(dict(row=i,offset=off,original_hex=orig.hex(),
                             current_hex=cur.hex(),description_hex=desc.hex()))
        if b"\0" in cur:
            continue # No atribuir un defecto del dibujador a un terminador correcto.
        for prefix_len in (0,2):
            prefix=orig[:prefix_len]
            old_name=orig[prefix_len:].split(b"\0",1)[0]
            if (old_name.lower().strip() not in variants
                    or orig != (prefix+old_name).ljust(21,b"\0")
                    or cur != (prefix+wanted)[:21]
                    or desc not in (b"Recupera HP.",b"Recupera PV.")
                    or len(prefix+compact)>=21):
                continue
            if prefix_len:
                try:
                    glyph=prefix.decode("cp932")
                except UnicodeError:
                    continue
                if len(glyph)!=1 or glyph.isascii():
                    continue
            matches.append((i,off,(prefix+compact).ljust(21,b"\0")))
    if len(matches)!=1:
        return current,[],[dict(id="B03-001",reason="No existe ancla única de campo sin NUL",
                               candidates=suspects)]
    i,off,new=matches[0]
    out=current[:off]+new+current[off+21:]
    require(len(out)==len(current) and out[off+21:]==current[off+21:],
            "Se modificó descripción o registro vecino")
    require(out[off:off+21].split(b"\0",1)[0]==new.rstrip(b"\0"),
            "No hay terminador válido")
    row=journal("B03-001","ISO_START/kis.dat",off,current[off:off+21],new)
    row["row"]=i
    return out,[row],[]

def lzs_decode(blob, tokens=False):
    require(len(blob)>=16,"LZS corto")
    ext,n,z,m=struct.unpack_from("<4sIIB",blob)
    require(z+4==len(blob) and n<=256*1024*1024,"LZS longitud inválida")
    raw=bytearray()
    i=16
    # Guardamos intervalos sólo si se solicitan; la recompresión reutiliza tokens.
    spans=[]
    while len(raw)<n:
        require(i<len(blob),"LZS truncado")
        s=i; p=len(raw); op=blob[i]; i+=1; distance=0
        if op!=m:
            raw.append(op)
        else:
            require(i<len(blob),"LZS escape truncado")
            d=blob[i];i+=1
            if d==m:
                raw.append(m)
            else:
                require(i<len(blob),"LZS longitud truncada")
                distance=d-(d>m); count=blob[i];i+=1
                require(0<count<=n-p and 0<distance<=p,"LZS referencia inválida")
                for _ in range(count):
                    raw.append(raw[-distance])
        if tokens:
            spans.append((s,i,p,len(raw),distance))
    require(i==len(blob),"LZS datos sobrantes")
    return bytes(raw),spans

def lzs_recode(blob, old, new):
    # Recorrer los tokens una segunda vez, sin acumular millones de tuplas.
    require(len(old)==len(new),"Recompresión cambia longitud DAT")
    m=blob[12]; encoded=bytearray(); i=16; p=0
    while i<len(blob):
        s=i;op=blob[i];i+=1;distance=0;n=1
        if op==m:
            d=blob[i];i+=1
            if d!=m:
                distance=d-(d>m);n=blob[i];i+=1
        wanted=new[p:p+n]
        if distance:
            if distance>=n:
                predicted=new[p-distance:p-distance+n]
            else:
                pattern=new[p-distance:p]
                predicted=(pattern*((n+distance-1)//distance))[:n]
            keep=predicted==wanted
        else:
            keep=old[p:p+n]==wanted
        if keep:
            encoded.extend(blob[s:i])
        else:
            for value in wanted:
                encoded.append(value)
                if value==m:
                    encoded.append(m)
        p+=n
    require(p==len(new),"LZS tokens no cubren DAT")
    hdr=bytearray(blob[:16]);struct.pack_into("<I",hdr,8,len(encoded)+12)
    result=bytes(hdr)+bytes(encoded)
    require(lzs_decode(result)[0]==new,"LZS no reversible")
    return result

class ISO:
    def __init__(self,path):
        self.path=Path(path);self.size=self.path.stat().st_size
        self.entries={};self.descriptors=[]
        with self.path.open("rb") as f:
            primary=None
            for sector in range(16,64):
                f.seek(sector*SECTOR);d=f.read(SECTOR)
                require(len(d)==SECTOR and d[1:6]==b"CD001","Descriptor ISO inválido")
                if d[0]==255: break
                if d[0]==1:
                    require(primary is None,"Múltiples PVD")
                    primary=d;self.descriptors.append(sector)
                if d[0]==2:
                    raise ValueError("ISO suplementaria: no reubicar sin auditoría")
            else: raise ValueError("Falta fin de descriptores ISO")
            require(primary is not None,"Falta PVD")
            def extent(r):
                off=struct.unpack_from("<I",r,2)[0]*SECTOR
                size=struct.unpack_from("<I",r,10)[0]
                require(struct.unpack_from(">I",r,6)[0]*SECTOR==off and
                        struct.unpack_from(">I",r,14)[0]==size and off+size<=self.size,
                        "Extensión ISO inconsistente")
                return off,size
            visited=set()
            def walk(rec,prefix):
                off,size=extent(rec)
                require(off not in visited,"Ciclo/directorio alias")
                visited.add(off)
                f.seek(off);raw=f.read(size);p=0
                while p<len(raw):
                    z=raw[p]
                    if not z:
                        p=(p//SECTOR+1)*SECTOR;continue
                    require(z>=34 and p+z<=len(raw),"Registro ISO inválido")
                    ent=raw[p:p+z];name=ent[33:33+ent[32]];record=off+p;p+=z
                    if name in (b"\0",b"\1"):continue
                    name=prefix+"/"+name.decode("ascii").split(";")[0]
                    a,n=extent(ent)
                    require(name not in self.entries and not ent[25]&128,
                            "Entrada múltiple o duplicada")
                    if ent[25]&2:
                        walk(ent,name)
                    else:
                        self.entries[name]=(a,n,record)
            walk(primary[156:190],"")
    def read(self,key):
        a,n,_=self.entries[key]
        with self.path.open("rb") as f:
            f.seek(a);r=f.read(n)
        require(len(r)==n,"Lectura incompleta")
        return r

def append_member(stream, iso, key, blob):
    # No se sobrescribe ningún extent anterior; actualiza ambos endianness.
    _,_,record=iso.entries[key]
    stream.seek(0,2);pos=stream.tell()
    require(pos%SECTOR==0,"ISO sin alineación sectorial")
    stream.write(blob);stream.write(b"\0"*((-len(blob))%SECTOR))
    total=stream.tell()
    for sec in iso.descriptors:
        stream.seek(sec*SECTOR+80)
        stream.write(struct.pack("<I",total//SECTOR)+struct.pack(">I",total//SECTOR))
    stream.seek(record+2)
    stream.write(struct.pack("<I",pos//SECTOR)+struct.pack(">I",pos//SECTOR))
    stream.seek(record+10)
    stream.write(struct.pack("<I",len(blob))+struct.pack(">I",len(blob)))

def metadata_hits(raw):
    results={}
    for text in ("Chapter 1 - On the Job Training","On the Job Training","Chapter %d",
                 "Clear Number","Play Time","Level"):
        for encoding in ("ascii","utf-16le"):
            needle=text.encode(encoding); found=[];start=0
            while True:
                p=raw.find(needle,start)
                if p<0:break
                found.append(p);start=p+len(needle)
            if found:
                results[text+" / "+encoding]={"count":len(found),"offsets":found[:100]}
    return results

def font_metrics(raw, members):
    """Lectura de fnt/ftd, sin inferir unidades de avance ni cambiar glifos."""
    f0,f1=members["fontB.fnt"];t0,t1=members["fontB.ftd"]
    fnt,ftd=raw[f0:f1],raw[t0:t1]
    require(len(fnt)==len(ftd)==23232,"FontB metadatos distintos")
    require(struct.unpack_from("<H",fnt)[0]==struct.unpack_from("<H",ftd)[0]==11615,
            "FontB cabecera distinta")
    candidates={"«":"f050","»":"f051","¿":"f04e","¡":"f04f","? ASCII":"3f",
                "? ancho":"8148","( ancho":"8169",") ancho":"816a","a ASCII":"61"}
    report={}
    for label,code in candidates.items():
        pair=bytes.fromhex(code)
        if len(pair)==1:
            i=pair[0]-31
        else:
            a,b=pair
            lead=a-0x81 if a<=0x9f else 31+a-0xe0
            i=96+lead*192+b-0x40
        gid=struct.unpack_from("<H",fnt,i*2)[0]
        metric=struct.unpack_from("<H",ftd,i*2)[0]
        report[label]=dict(code=code,index=i,gid=gid,ftd_hex=f"{metric:04x}")
    return report

def apply_quote_sprite(raw, members, dx):
    """Patch actual DAT member; keep all offsets and non-target bytes identical."""
    font={k:raw[a:b] for k,(a,b) in members.items() if "fontb" in k.lower()}
    try:
        name,texture,info=shift_closing_quote(font,dx)
    except (ValueError,KeyError,struct.error) as exc:
        return raw,[],[dict(id="B03-014",reason=str(exc))]
    a,b=members[name]
    require(len(texture)==b-a,"TXP tamaño distinto")
    out=raw[:a]+texture+raw[b:]
    require(dat_entries(out)==members,"Cambió índice DAT")
    row=dict(id="B03-014",resource="ISO_START/"+name,offset=a,size=b-a,**info)
    return out,[row],[]

def incidence_status(changes, blocked):
    """Cuenta inserciones, no cierres visuales. Agrupa los dos campos B03-013."""
    expected = {"B03-001":1,"B03-006":16,"B03-007":1,"B03-011":1,
                "B03-012":1,"B03-013":2,"B03-009":2,"B03-014":1}
    result = {}
    for i in range(1,15):
        ident=f"B03-{i:03d}"
        def belongs(row):
            return row["id"] == ident or (ident=="B03-013" and row["id"] in ("B03-013a","B03-013b"))
        n=sum(belongs(row) for row in changes)
        rejected=sum(belongs(row) for row in blocked)
        total=expected.get(ident,0)
        state=("all_anchors_accepted" if total and n==total and not rejected else
               "partial" if n else "blocked" if rejected else
               "environment_pending" if i in (8,10) else
               "measurement_only" if i in (2,3,4,14) else "not_implemented")
        result[ident]={"state":state,"accepted":n,"expected":total,"blocked":rejected,
                       "runtime_verified":False}
    return result

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--original",type=Path,required=True)
    ap.add_argument("--beta03",type=Path,required=True)
    ap.add_argument("--output",type=Path,required=True,help="Directorio de salida nuevo")
    ap.add_argument("--apply",action="store_true",help="Construir ISO candidata; sin esto sólo audita")
    ap.add_argument("--quote-shift",type=int,choices=(-2,-1,1,2),help="Experimental: desplazar sprite nativo de cierre de comillas; requiere QA visual")
    args=ap.parse_args()
    require(sha_file(args.original)==BASE_SHA,"ISO base desconocida")
    require(sha_file(args.beta03)==BETA03_SHA,"ISO BETA03 desconocida")
    require(not args.output.exists(),"La salida debe ser nueva")
    base,beta=ISO(args.original),ISO(args.beta03)
    e0,e1=base.read(EBOOT),beta.read(EBOOT)
    new_e,changes,blocked=menu_patch(e0,e1)
    new_e,exit_ok,exit_bad=exit_warning_patch(e0,new_e)
    changes+=exit_ok;blocked+=exit_bad
    # BETA04-B: no se cambia ningún bloque de guardado sin ancla íntegra.
    before_metadata=new_e
    new_e,meta_ok,meta_bad=metadata_patch(e0,new_e)
    for row in meta_ok:
        off,cap=row["offset"],row["capacity"]
        j=journal(row["id"],EBOOT,off,before_metadata[off:off+cap],new_e[off:off+cap])
        j["text"]=row["text"]
        changes.append(j)
    blocked+=meta_bad
    replacements={}
    if new_e!=e1:replacements[EBOOT]=new_e
    l0,l1=base.read(START),beta.read(START)
    d0,d1=lzs_decode(l0)[0],lzs_decode(l1)[0]
    m0,m1=dat_entries(d0),dat_entries(d1)
    a,b=m0["kis.dat"];c,d=m1["kis.dat"]
    k,ok,bad=kis_patch(d0[a:b],d1[c:d])
    changes+=ok;blocked+=bad
    new_d=d1[:c]+k+d1[d:] if ok else d1
    if args.quote_shift is not None:
        new_d,gfx_ok,gfx_bad=apply_quote_sprite(new_d,m1,args.quote_shift)
        changes+=gfx_ok;blocked+=gfx_bad
    if new_d!=d1:
        require(dat_entries(new_d)==m1,"Cambió índice DAT")
        replacements[START]=lzs_recode(l1,d1,new_d)
        require(lzs_decode(replacements[START])[0]==new_d,"START no reversible")
    report=dict(version="RC041-BETA04-B-candidata",input_sha256=BETA03_SHA,
                changes=changes,blocked=blocked,
                metadata_eboot=metadata_hits(e1),
                metadata_start=metadata_hits(d1),
                metadata_scriptpack=metadata_hits(beta.read("/PSP_GAME/USRDIR/SCRIPTPACK.DAT")),
                ink_original=glyph_metrics({k:d0[a:b] for k,(a,b) in m0.items() if "fontb" in k.lower()}),
                ink_beta03=glyph_metrics({k:d1[a:b] for k,(a,b) in m1.items() if "fontb" in k.lower()}),
                fontB_original=font_metrics(d0,m0),
                fontB_beta03=font_metrics(d1,m1),
                incidences=incidence_status(changes, blocked),
                dlc_modified=False,
                runtime_verified=False,applied=False)
    print(json.dumps(report,ensure_ascii=False,indent=2))
    if not args.apply:
        return
    require(bool(replacements),"Sin correcciones aplicables")
    require(args.output.parent.is_dir(),"Falta directorio padre")
    # No se publica salida parcial; temporal en mismo filesystem.
    with tempfile.TemporaryDirectory(prefix=".beta04-",dir=args.output.parent) as td:
        out=Path(td)/"RC041_BETA04_B_CANDIDATA.iso"
        shutil.copyfile(args.beta03,out)
        with out.open("r+b") as f:
            if EBOOT in replacements:
                off,n,_=beta.entries[EBOOT]
                require(len(new_e)==n,"EBOOT tamaño distinto")
                f.seek(off);f.write(new_e)
            if START in replacements:
                append_member(f,beta,START,replacements[START])
        check=ISO(out)
        require(check.entries.keys()==beta.entries.keys(),"Cambió inventario ISO")
        for key in beta.entries:
            if key in replacements:
                require(check.read(key)==replacements[key],"No se relee "+key)
            else:
                require(check.entries[key]==beta.entries[key] and
                        check.read(key)==beta.read(key),"Recurso no autorizado cambió: "+key)
        require(sha_file(args.beta03)==BETA03_SHA,"BETA03 fue alterada")
        report.update(applied=True,output_sha256=sha_file(out),output_size=out.stat().st_size)
        (Path(td)/"QA_BETA04_B.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
        # Mover directorio mediante rename; TemporaryDirectory sólo limpia ruta antigua.
        os.rename(td,args.output)
    print("Candidata construida; pendiente de verificación visual en PPSSPP.")

if __name__=="__main__":
    main()
