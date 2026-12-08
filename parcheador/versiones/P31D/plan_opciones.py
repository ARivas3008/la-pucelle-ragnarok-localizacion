"""P31D: plan de reubicacion de Opciones; no escribe ISO, ELF ni memoria.
Requiere P31B exacta, direccion de reserva previamente autorizada.
python plan_opciones.py P31B.iso --pool-address 0x... --capacity N --output plan.json
python plan_opciones.py --self-test
"""
import argparse, hashlib, json, struct, sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"P29A/p27/dependencias"))
import fontb_p11 as font
BASE=0x08804000
ISO_SHA="644145be514505c888ede0311af645d794ae69e59365c4a859520070a800ade1"
ELF_SHA="9c91a32d7aa4aff1720ec74ea47fdc08344caa4c0d61072cdedb726fb694051b"
def require(ok,msg):
    if not ok: raise ValueError(msg)
def pair(a):
    require(0<=a<=0xffffffff,"address outside u32")
    return 0x3c080000|(((a+0x8000)>>16)&0xffff),0x25080000|(a&0xffff)
def decode_pair(a,b):
    require(a>>16==0x3c08 and b>>16==0x2508,"wrong register/opcode")
    low=b&0xffff
    return (((a&0xffff)<<16)+(low if low<0x8000 else low-65536))&0xffffffff
def off(a): return a-BASE+84
def word(elf,a):
    o=off(a)
    require(0<=o<=len(elf)-4,"address out of range")
    return struct.unpack_from("<I",elf,o)[0]
def encode(s):
    return b"".join(font.CODES[c] if c in font.CODES else c.encode("cp932") for c in s)
def mapped(elf,o,n):
    require(elf[:6]==b"\x7fELF\x01\x01","ELF32 LE required")
    ph=struct.unpack_from("<I",elf,28)[0]
    es,num=struct.unpack_from("<HH",elf,42)
    require(es>=32 and ph+es*num<=len(elf),"invalid headers")
    for i in range(num):
        t,p,v,pa,fs,ms,flags,align=struct.unpack_from("<8I",elf,ph+i*es)
        # Expected PRX load mapping: relative vaddr or absolute PSP vaddr.
        va=v if v>=BASE else BASE+v
        if t==1 and p<=o and o+n<=p+fs and va+o-p==BASE+o-84:
            return True
    return False
def plan(elf,rows,address,capacity):
    require(len(rows)==18 and len({r["offset"] for r in rows})==18,"wrong options map")
    require(capacity>0 and address%4==0,"invalid pool")
    p=off(address)
    require(0<=p<=len(elf)-capacity and mapped(elf,p,capacity),"pool not mapped")
    require(not any(elf[p:p+capacity]),"pool not zero")
    payload=bytearray()
    entries=[]
    for r in rows:
        o=r["offset"];a=r["lui"];b=r["addiu"];j=r["jal"]
        require((b,j,r["ra"])==(a+20,a+28,a+36),"unexpected option signature layout")
        require(decode_pair(word(elf,a),word(elf,b))==r["direccion"]==BASE+o-84,"source pointer mismatch")
        require(word(elf,j)==0x0e209806 and word(elf,a+4)==0x2404013e
                and word(elf,a+8)==(0x24050000|r["y"]) and word(elf,a+24)==0x24090008,
                "renderer/position signature mismatch")
        old=encode(r["p31b"])
        require(elf[o:o+len(old)+1]==old+b"\0","P31B text mismatch")
        require(not (p<o+len(old)+1 and o<p+capacity),"pool overlaps text")
        for k in (a,b,j):
            require(not (p<off(k)+4 and off(k)<p+capacity),"pool overlaps code")
        new=encode(r["editorial"])+b"\0"
        dst=address+len(payload)
        nw=pair(dst)
        require(decode_pair(*nw)==dst,"pointer encoding failed")
        payload.extend(new)
        entries.append(dict(offset=o,old_address=r["direccion"],new_address=dst,
                            return_address=r["ra"],editorial=r["editorial"],
                            writes=[dict(offset=off(a),before=word(elf,a),after=nw[0]),
                                    dict(offset=off(b),before=word(elf,b),after=nw[1])]))
    require(len(payload)<=capacity,"pool too small")
    require(len({w["offset"] for e in entries for w in e["writes"]})==36,"duplicate writes")
    return dict(pool_offset=p,pool_address=address,pool_capacity=capacity,payload_bytes=len(payload),
                payload_hex=payload.hex(),entries=entries,modified=False,
                warnings=["Zero/mapped does not prove unused; pool must be independently authorized.",
                          "No global pointer replacement: other references keep old text.",
                          "Visual fit and all 18 reachability tests pending; not a playable patch."])
def self_test():
    for a in (0x08bb7fff,0x08bb8000,0x08bbffff,0x08bc0000,0x088c57f0):
        require(decode_pair(*pair(a))==a,"signed low roundtrip")
    print("5 signed-low roundtrip tests OK")
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("iso",nargs="?",type=Path)
    ap.add_argument("--pool-address",type=lambda x:int(x,0))
    ap.add_argument("--capacity",type=int)
    ap.add_argument("--output",type=Path)
    ap.add_argument("--self-test",action="store_true")
    a=ap.parse_args()
    if a.self_test: self_test();return
    if None in (a.iso,a.pool_address,a.capacity,a.output):ap.error("ISO, pool, capacity, output required")
    require(font.filehash(a.iso)==ISO_SHA,"P31B ISO hash mismatch")
    elf=font.member(a.iso,"PSP_GAME/SYSDIR/EBOOT.BIN")
    require(hashlib.sha256(elf).hexdigest()==ELF_SHA,"P31B ELF hash mismatch")
    rows=json.loads((HERE/"MAPA_OPCIONES.json").read_text(encoding="utf8"))["registros"]
    ff,_,_,pix,clut=font.prepare(font.extract(a.iso))
    for r in rows:
        for c in r["editorial"]:
            if c!=" ":
                require(ff[font.idx(encode(c))]!=0,"missing glyph: "+c)
    result=plan(elf,rows,a.pool_address,a.capacity)
    with a.output.open("x",encoding="utf8") as f:json.dump(result,f,ensure_ascii=False,indent=2)
if __name__=="__main__":main()
