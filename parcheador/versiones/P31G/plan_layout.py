"""P31G: read-only layout planning. Historical estimates or P31B exact atlas.
Does not produce a patched ISO; coordinates and fallback metrics need visual approval.
"""
import argparse,json,sys,hashlib,struct
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"P29A/p27/dependencias"))
import fontb_p11 as font
ISO_SHA="644145be514505c888ede0311af645d794ae69e59365c4a859520070a800ade1"
ELF_SHA="9c91a32d7aa4aff1720ec74ea47fdc08344caa4c0d61072cdedb726fb694051b"
BASE=0x08804000
def require(ok,msg):
    if not ok:raise ValueError(msg)
def width(text,metrics):
    total=0
    for c in text:
        a=metrics.get(c)
        require(type(a) is int and 1<=a<=32,"missing/invalid advance: "+repr(c))
        total+=a
    return total
def calculate(rows,metrics,left,right):
    require(type(left) is int and type(right) is int and 0<=left<right<=480,"invalid panel bounds")
    require(len(rows)==18 and len({r["offset"] for r in rows})==18,"options map mismatch")
    require(all(r["x"]==318 for r in rows),"unexpected original origin")
    widths=[width(r["editorial"],metrics) for r in rows]
    x=min(318,right-max(widths))
    fit=x>=left
    journal=[]
    for r,w in zip(rows,widths):
        journal.append(dict(offset=r["offset"],y=r["y"],text=r["editorial"],advance=w,
                            old_advance=width(r["p31b"],metrics),old_x=318,new_x=x,
                            end_exclusive=x+w,fits_original_screen=318+w<=480,
                            patch_address=r["lui"]+4,before_word=0x2404013e,
                            after_word=(0x24040000|x) if fit else None))
    return dict(x=x,fit=fit,rows=journal)
def measured(iso,rows,fallback):
    require(font.filehash(iso)==ISO_SHA,"exact P31B required")
    elf=font.member(iso,"PSP_GAME/SYSDIR/EBOOT.BIN")
    require(hashlib.sha256(elf).hexdigest()==ELF_SHA,"EBOOT mismatch")
    f,_,_,pix,clut=font.prepare(font.extract(iso))
    metrics={}
    chars=set("".join(r["editorial"]+r["p31b"] for r in rows))
    for c in sorted(chars):
        if c in " :.":
            require(c in fallback,"runtime advance for punctuation/space required")
            metrics[c]=fallback[c]
            continue
        code=font.CODES[c] if c in font.CODES else c.encode("cp932")
        gid=f[font.idx(code)]
        require(gid!=0,"missing glyph "+c)
        glyph=font.glyph(pix,clut,gid)
        ink=[i%14 for i,v in enumerate(glyph) if v]
        require(bool(ink),"blank glyph "+c)
        metrics[c]=max(ink)-min(ink)+2
    for r in rows:
        o=r["lui"]+4-BASE+84
        require(0<=o<=len(elf)-4 and struct.unpack_from("<I",elf,o)[0]==0x2404013e,"x instruction mismatch")
        j=r["jal"]-BASE+84
        require(0<=j<=len(elf)-4 and struct.unpack_from("<I",elf,j)[0]==0x0e209806,"JAL mismatch")
    return metrics
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--iso",type=Path)
    ap.add_argument("--fallback",type=Path,help="JSON measured space, colon, period advances")
    ap.add_argument("--left",type=int,required=True)
    ap.add_argument("--right",type=int,required=True,help="exclusive right edge")
    ap.add_argument("--output",type=Path,required=True)
    a=ap.parse_args()
    rows=json.loads((HERE.parent/"P31D/MAPA_OPCIONES.json").read_text(encoding="utf8"))["registros"]
    if a.iso:
        require(a.fallback is not None,"measured fallback advances required")
        m=measured(a.iso,rows,json.loads(a.fallback.read_text(encoding="utf8")))
    else:
        m=json.loads((HERE/"MODELO_HISTORICO.json").read_text(encoding="utf8"))["metrics"]
    p=calculate(rows,m,a.left,a.right)
    p.update(source="P31B atlas + supplied fallback advances" if a.iso else "historical model",metrics=m,
             modified=False,visual_verified=False,requires_panel_clearance=True)
    with a.output.open("x",encoding="utf8") as f:json.dump(p,f,ensure_ascii=False,indent=2)
    print("common x:",p["x"],"fits assumed boundaries:",p["fit"])
if __name__=="__main__":main()
