"""Test synthetic dispatch routes using emitted MIPS bytes of actual P32C ELF.
Usage: python test_dispatch.py P32C.iso --helpers ...
"""
import argparse,hashlib,struct,sys
from pathlib import Path
from build_p32c import BANKS,VMA
def run(ne,cave,ptr,mode,height,success,fallback):
    regs=[0]*32;regs[18]=ptr;regs[23]=mode;regs[30]=height;pc=cave
    for i in range(50):
        if pc in [success,fallback]:return pc
        v=struct.unpack_from('<I',ne,pc-VMA)[0];op=v>>26;rs=(v>>21)&31;rt=(v>>16)&31;rd=(v>>11)&31;imm=v&65535;si=imm if imm<32768 else imm-65536
        if op==9:regs[rt]=(regs[rs]+si)&0xffffffff
        elif op==15:regs[rt]=imm<<16
        elif op==13:regs[rt]=regs[rs]|imm
        elif op==11:regs[rt]=int(regs[rs]<(si&0xffffffff))
        elif op==0 and v&63==0x23:regs[rd]=(regs[rs]-regs[rt])&0xffffffff
        elif op in (4,5):
            assert struct.unpack_from('<I',ne,pc-VMA+4)[0]==0
            pc=pc+4+si*4 if ((regs[rs]==regs[rt])==(op==4)) else pc+8;continue
        elif op==2:
            assert struct.unpack_from('<I',ne,pc-VMA+4)[0]==0
            pc=((pc+4)&0xf0000000)|((v&0x3ffffff)<<2);continue
        else:raise ValueError(hex(v))
        pc+=4
    raise ValueError('loop')
def main():
    p=argparse.ArgumentParser();p.add_argument('iso',type=Path);p.add_argument('--helpers',type=Path,required=True);a=p.parse_args()
    sys.path.insert(0,str(a.helpers));import fontb_p11 as m
    ne=m.member(a.iso,'PSP_GAME/SYSDIR/EBOOT.BIN')
    assert hashlib.sha256(ne).hexdigest()=='57614748444a2a760b7a3e15b7c67d2f1f76adc028350df480821c711300bde9'
    testptr=sorted({p for st,en,_ in BANKS for p in range(VMA+st-2,VMA+en+3)}|{0,0x08804000,0xffffffff})
    count=0
    for cave,suc,fb in [(0x08bbc200,0x08bbc53c,0x08bbc500),(0x08bbc280,0x08bbc424,0x08bbc400)]:
        for ptr in testptr:
            for mode,height in [(8,14),(14,14),(8,13),(0,0)]:
                expected=suc if mode==8 and height==14 and any(VMA+st<ptr<=VMA+en for st,en,_ in BANKS) else fb
                assert run(ne,cave,ptr,mode,height,suc,fb)==expected
                count+=1
    assert count==5616
    print(f'{count}/{count} synthetic dispatch cases passed')
if __name__=='__main__':main()
