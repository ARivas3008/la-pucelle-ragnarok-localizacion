"""Synthetic control-flow test of emitted MIPS; not a PPSSPP test."""
import struct
import unittest
from build_p30d import build_stub, CALLERS, OLD, METRIC

def simulate(caller,ch,second=0xAB):
    data=build_stub()
    words=struct.unpack('<%dI'%(len(data)//4),data)
    r=[0]*32;r[17]=ch;r[16]=second;r[29]=0x1000
    mem={0x104c:caller,0x1068:ch,0x1069:second}
    pc=0
    for _ in range(64):
        w=words[pc];op=w>>26;rs=(w>>21)&31;rt=(w>>16)&31;im=w&65535;s=im if im<32768 else im-65536
        if w==0:pass
        elif op==0x23:r[rt]=mem[r[rs]+s]
        elif op==0xf:r[rt]=im<<16
        elif op==0xd:r[rt]=r[rs]|im
        elif op==9:r[rt]=(r[rs]+s)&0xffffffff
        elif op==0x28:mem[r[rs]+s]=r[rt]&255
        elif op in (4,5):
            assert words[pc+1]==0
            if (r[rs]==r[rt])==(op==4):pc+=1+s;continue
        elif op==2:
            assert words[pc+1]==0
            return (w&0x3ffffff)<<2,r[17],r[16],mem[0x1068],mem[0x1069]
        else:raise AssertionError(hex(w))
        pc+=1
    raise AssertionError("loop")

class MenuTest(unittest.TestCase):
    def test_all_bytes(self):
        for ra in (*CALLERS,0x08846dec+4,0x08850000):
            for ch in range(256):
                expected=(METRIC,0x82,0x89,0x82,0x89) if ra in CALLERS and ch==0x69 else (OLD,ch,0xAB,ch,0xAB)
                self.assertEqual(simulate(ra,ch),expected,(ra,ch))
    def test_stub_size(self):
        self.assertEqual(len(build_stub()),88)

if __name__=='__main__':unittest.main()
