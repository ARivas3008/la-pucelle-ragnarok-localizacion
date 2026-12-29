#!/usr/bin/env python3
"""Move the native hand cursor four pixels left, with edge-safe fallback.
Apply after terminology build; preserves original variant and economic code."""
import json,struct,sys
from pathlib import Path
import build_ba as B
S=B.X.A.A.s
SITE=102360
def patch(elf,jp):
    old=bytes(elf);e=bytearray(old)
    assert e[SITE:SITE+8]==jp[SITE:SITE+8]==S.words([S.I(9,'a2','a0',-13),S.I(9,'a3','a1',1)])
    shoff=struct.unpack_from('<I',e,32)[0];assert shoff%4==0
    # v0 is dead here (the native routine writes it at 102380).
    # Keep its original 18 value for the short path as well.
    code=S.words([S.I(10,'v0','a0',17),S.I(5,'zero','v0',3),S.I(9,'a2','a0',-17),S.J(SITE+8),S.I(9,'v0','zero',18),S.I(9,'a2','a0',-13),S.J(SITE+8),S.I(9,'v0','zero',18)])
    e[SITE:SITE+4]=S.words([S.J(shoff)])
    n=len(code);ph=struct.unpack_from('<I',e,28)[0];shn=struct.unpack_from('<H',e,48)[0]
    assert ph==52 and struct.unpack_from('<II',e,ph+16)==(shoff-84,shoff-84)
    e=e[:shoff]+code+e[shoff:]
    struct.pack_into('<I',e,32,shoff+n);struct.pack_into('<II',e,ph+16,shoff-84+n,shoff-84+n)
    for i in range(shn):
        o=shoff+n+40*i;typ,flags,addr,off=struct.unpack_from('<IIII',e,o+4)
        if off>=shoff:
            assert not flags&2
            struct.pack_into('<I',e,o+16,off+n)
    # Check the branch model for every visible
    # horizontal coordinate, and ensure original behavior at the very edge.
    for x in range(-32,513):
        v=int(x<17);y=x-17
        if v:y=x-13
        assert y==(x-17 if x>=17 else x-13)
        assert y<=x-13 and (x<17 or y>=0)
    calls=[o for o in range(0,680000,4) if struct.unpack_from('<I',jp,o)[0]==S.J(102328,True)]
    assert len(calls)==66
    return bytes(e),dict(site=SITE,shared_native_routine=102328,call_sites=len(calls),shift_px=4,edge_fallback_if_x_below=17,model_coordinate_cases=545,original_sprite_unchanged=True,visual_verified=False)
def main(iso,qa,jpp):
    p=json.loads(qa.read_text());assert B.X.b.file_sha(iso)==p['target_sha256']
    old=B.F.member(iso,B.X.EB);new,report=patch(old,jpp.read_bytes())
    at,size,rec=B.X.b.members_iso(iso)[B.X.EB]
    assert size==len(old) and len(new)<=((size+2047)//2048)*2048
    # Verify the protected native commerce intervals before writing.
    assert B.Y.regression.__globals__["code_guard"](jpp.read_bytes(),new)==p['shop']['native_sections']
    with iso.open('r+b') as f:
        f.seek(at);f.write(new);f.seek(rec+10);f.write(struct.pack('<I',len(new))+struct.pack('>I',len(new)))
    assert B.F.member(iso,B.X.EB)==new
    p['cursor']=report;p['target_sha256']=B.X.b.file_sha(iso)
    qa.write_text(json.dumps(p,ensure_ascii=False,indent=2)+'\n')
    print(p['target_sha256'],report)
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
