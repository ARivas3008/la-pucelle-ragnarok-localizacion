"""Menu principal P30C: conversion ASCII -> SJIS proporcional, solo 3 llamadas.
Uso: python build_p30c.py P30B.iso P30C.iso --helpers /ruta/p27/dependencias
No modifica atlas, scripts, textos ni la ruta de diálogo.
"""
import argparse, hashlib, json, shutil, struct, sys
from pathlib import Path
BASE='00b7d5f9f42facde25efb9889363a43c3d681d9cd1df9674bc0d78645d1b539f'
VMA=0x08804000; FILE_OFF=84; HOOK=0x0885c3dc; STUB=0x08bbc500; OLD=0x08bbc630; METRIC=0x08bbc684
CALLERS=(0x08846dec,0x08846e14,0x08846e3c)
def off(a):return a-VMA+FILE_OFF
def jump(a):return 0x08000000|((a>>2)&0x3ffffff)
def ins(op,rs,rt,imm):return op<<26|rs<<21|rt<<16|(imm&65535)
def sha(b):return hashlib.sha256(b).hexdigest()
def build_stub():
    a=[]; labels={};fix=[]
    def emit(w):a.append(w)
    def mark(k):labels[k]=len(a)
    def branch(op,rs,rt,label):fix.append((len(a),op,rs,rt,label));emit(0);emit(0)
    # Check caller saved by 885c074. Tail call wrapper retains caller RA.
    emit(ins(0x23,29,8,0x4c));emit(ins(0x0f,0,9,0x0884))
    for ra in CALLERS:
        emit(ins(0x0d,9,10,ra&0xffff));branch(4,8,10,'menu')
    mark('fallback');emit(jump(OLD));emit(0)
    mark('menu')
    # only A-Z and a-z, otherwise use unmodified renderer
    emit(ins(0x0b,17,8,0x41));branch(5,8,0,'fallback')
    emit(ins(0x0b,17,8,0x5b));branch(5,8,0,'upper')
    emit(ins(0x0b,17,8,0x61));branch(5,8,0,'fallback')
    emit(ins(0x0b,17,8,0x7b));branch(4,8,0,'fallback')
    emit(ins(9,17,16,0x20));branch(4,0,0,'converted')
    mark('upper');emit(ins(9,17,16,0x1f))
    mark('converted');emit(ins(9,0,17,0x82));emit(ins(0x28,29,17,0x68));emit(ins(0x28,29,16,0x69))
    emit(jump(METRIC));emit(0)
    for i,op,rs,rt,label in fix:a[i]=ins(op,rs,rt,labels[label]-i-1)
    return struct.pack('<%dI'%len(a),*a)
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('base',type=Path);p.add_argument('output',type=Path);p.add_argument('--helpers',type=Path,required=True);a=p.parse_args()
    sys.path.insert(0,str(a.helpers));import fontb_p11 as m
    assert m.filehash(a.base)==BASE and not a.output.exists()
    elf=m.member(a.base,'PSP_GAME/SYSDIR/EBOOT.BIN');new=bytearray(elf);stub=build_stub()
    assert elf[off(HOOK):off(HOOK)+8]==struct.pack('<II',jump(OLD),0)
    assert not any(elf[off(STUB):off(STUB)+len(stub)]) and off(STUB)+len(stub)<off(0x08bbc600)
    for ra in CALLERS:assert struct.unpack_from('<I',elf,off(ra-8))[0]==0x0e209806
    assert elf[769856:769861]==b'Jugar' and elf[769868:769874]==b'Seguir' and elf[769880:769888]==b'Opciones'
    struct.pack_into('<I',new,off(HOOK),jump(STUB));new[off(STUB):off(STUB)+len(stub)]=stub
    # find exact ISO9660 file extent by its existing EBOOT hash and file location
    import types
    import talk_p15 as t
    b=types.ModuleType('iso_helpers');b.__dict__.update(m=m,r=t,struct=struct,shutil=shutil,hashlib=hashlib)
    code=(a.helpers/'reconstruir_p15.py').read_text();exec(code[code.index('def iso_records('):code.index('if __name__==')],b.__dict__)
    d=b.iso_records(a.base);l,n,_=d['PSP_GAME/SYSDIR/EBOOT.BIN'];assert n==len(elf)
    shutil.copyfile(a.base,a.output)
    with a.output.open('r+b') as f:f.seek(l*2048);f.write(new)
    assert m.member(a.output,'PSP_GAME/SYSDIR/EBOOT.BIN')==new
    for k in d:
        if k!='PSP_GAME/SYSDIR/EBOOT.BIN':assert m.member(a.base,k)==m.member(a.output,k),k
    rep={'base_sha256':BASE,'output_sha256':m.filehash(a.output),'eboot_before':sha(elf),'eboot_after':sha(new),'menu_callers':[hex(x) for x in CALLERS],'hook':hex(HOOK),'stub':hex(STUB),'stub_bytes':len(stub),'changed_eboot_bytes':sum(x!=y for x,y in zip(elf,new)),'other_iso_members_identical':True,'runtime_verified':False}
    (a.output.parent/'QA_P30C.json').write_text(json.dumps(rep,indent=2));print(rep,flush=True)
if __name__=='__main__':main()
