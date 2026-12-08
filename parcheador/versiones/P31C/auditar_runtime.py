"""P31C: diagnostico reproducible de P31B; no modifica ISO ni EBOOT.
python auditar_runtime.py /ruta/P31B.iso --output /ruta/informe.json
python auditar_runtime.py --self-test
"""
import argparse
import hashlib
import json
import re
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "P29A/p27/dependencias"))
import fontb_p11 as font

ISO_SHA = "644145be514505c888ede0311af645d794ae69e59365c4a859520070a800ade1"
ELF_SHA = "9c91a32d7aa4aff1720ec74ea47fdc08344caa4c0d61072cdedb726fb694051b"
VMA = 0x08804000
CALL_WORD = 0x0e209806
OLD_CALLERS = (0x08846dec, 0x08846e14, 0x08846e3c)
LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyzáéíóúÁÉÍÓÚñÑüÜ"

def require(condition, message):
    if not condition:
        raise ValueError(message)

def encode(s):
    return b"".join(font.CODES[c] if c in font.CODES else c.encode("cp932") for c in s)

def slot(elf, o, expected, limit):
    """Reserva contigua; no implica ausencia de punteros interiores."""
    require(0 <= o < limit <= len(elf), "offset/limite invalido")
    require(elf[o:o+len(expected)+1] == expected+b"\0", "cadena P31B inesperada")
    end = o+len(expected)
    require(end < limit, "cadena cruza el siguiente offset")
    while end < limit and elf[end] == 0:
        end += 1
    return end-o-1

def bounds(glyph):
    xs = [i % 14 for i, v in enumerate(glyph) if v]
    return None if not xs else (min(xs), max(xs)-min(xs)+1)

def markers(s):
    return (re.findall(r"%\d*[sd]", s), re.findall(r"[○△□×]", s))

def psp_off(address):
    return address-VMA+84

def static_callers(elf):
    # Scan only executable PT_LOAD file ranges. Direct JAL signatures
    # are candidates; indirect calls and runtime reachability are unknown.
    require(elf[:6] == b"\x7fELF\x01\x01", "ELF32 little endian required")
    phoff = struct.unpack_from("<I", elf, 28)[0]
    entsize, count = struct.unpack_from("<HH", elf, 42)
    require(entsize >= 32 and phoff+entsize*count <= len(elf), "ELF headers invalid")
    found = set()
    for i in range(count):
        typ, start, va, pa, size, memsize, flags, align = struct.unpack_from("<8I", elf, phoff+i*entsize)
        if typ != 1 or not flags & 1:
            continue
        require(start+size <= len(elf), "executable range invalid")
        for o in range((start+3)&~3, start+size-3, 4):
            if struct.unpack_from("<I", elf, o)[0] == CALL_WORD:
                found.add(VMA+o-84+8)
    require(set(OLD_CALLERS) <= found, "mapping/call signature not confirmed")
    return sorted(found)

def audit(iso):
    require(font.filehash(iso) == ISO_SHA, "Se exige P31B exacta")
    elf = font.member(iso, "PSP_GAME/SYSDIR/EBOOT.BIN")
    require(hashlib.sha256(elf).hexdigest() == ELF_SHA, "EBOOT inesperado")
    ff, _, _, pix, clut = font.prepare(font.extract(iso))
    def glyph_info(c):
        try:
            gid = ff[font.idx(encode(c))]
            if not gid:
                return None
            b = bounds(font.glyph(pix, clut, gid))
            return {"gid": gid, "ink": b}
        except (ValueError, UnicodeError, IndexError):
            return None
    plan = json.loads((HERE/"AUDITORIA_130.json").read_text(encoding="utf8"))
    rows = plan["registros"]
    require(len(rows)==130 and len({r["offset"] for r in rows})==130, "plan invalido")
    journal = []
    for i, r in enumerate(rows):
        o = r["offset"]
        limit = rows[i+1]["offset"] if i+1<len(rows) else len(elf)
        old = encode(r["p31b"])
        cap = slot(elf,o,old,limit)
        s = r["editorial"]
        issues = []
        try:
            new = encode(s)
        except UnicodeError:
            new = None
            issues.append("codificacion")
        if new is not None and len(new)>cap:
            issues.append("sin_reserva")
        missing = sorted({c for c in s if c!=" " and glyph_info(c) is None})
        if missing:
            issues.append("glifos")
        if markers(s)!=markers(r["p31b"]):
            issues.append("marcadores")
        journal.append(dict(offset=o,capacidad_contigua=cap,
                            bytes_editorial=len(new) if new is not None else None,
                            glifos_ausentes=missing,alertas=issues,
                            coincide=s==r["p31b"],
                            candidato_en_sitio=s!=r["p31b"] and not issues))
    # A one-pixel policy can be modelled only for letters with visible ink.
    # Actual menu boxes, spaces, digits, punctuation and format expansions
    # must be measured in PPSSPP before changing dispatch.
    metrics = {}
    for c in LETTERS:
        g = glyph_info(c)
        if g and g["ink"]:
            left, width = g["ink"]
            metrics[c] = dict(margen=left, ancho_tinta=width, avance_propuesto=width+1)
    calls = static_callers(elf)
    return dict(iso_sha256=ISO_SHA,eboot_sha256=ELF_SHA,
                runtime_verified=False,iso_modified=False,
                candidatos_en_sitio=sum(r["candidato_en_sitio"] for r in journal),
                llamadas_jal_candidatas=[hex(x) for x in calls],
                llamadas_p30e=[hex(x) for x in OLD_CALLERS],
                otras_llamadas_no_clasificadas=[hex(x) for x in calls if x not in OLD_CALLERS],
                raya_horizontal_candidata=glyph_info("―"),
                metricas_modelo=metrics,registros=journal)

def self_test():
    require(slot(b"A\0\0B\0",0,b"A",3)==2,"slot test")
    require(slot(b"A\0B\0",0,b"A",2)==1,"adjacent test")
    require(bounds(bytes([0,255,255]+[0]*193))==(1,2),"ink test")
    require(markers("△%3d")==(["%3d"],["△"]),"marker test")
    require(encode("ñ")==font.CODES["ñ"],"accent test")
    try:
        encode("—")
    except UnicodeError:
        pass
    else:
        raise ValueError("unexpected em dash")
    print("6 pruebas unitarias de diagnostico correctas")

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("iso",nargs="?",type=Path)
    ap.add_argument("--output",type=Path)
    ap.add_argument("--self-test",action="store_true")
    a=ap.parse_args()
    if a.self_test:
        self_test()
        return
    if a.iso is None or a.output is None:
        ap.error("ISO y --output requeridos")
    result = audit(a.iso)
    with a.output.open("x",encoding="utf8") as f:
        json.dump(result,f,ensure_ascii=False,indent=2)

if __name__=="__main__":
    main()
