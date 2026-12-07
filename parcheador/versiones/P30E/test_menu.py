"""Pruebas de instrucciones MIPS emitidas y geometría de tinta; no son PPSSPP."""
import struct, string, unittest
import build_p30e as p
METRICS={c:(0,7) for c in string.ascii_letters}
METRICS.update({"i":(2,2),"j":(1,5),"r":(1,5),"l":(2,3),"I":(2,3),"w":(0,11)})
def run(ra,ch,pen,metrics=METRICS):
    blob=p.stub(metrics); r=[0]*32
    r[17]=ch;r[20]=170;r[21]=pen;r[22]=7;r[29]=0x1000
    mem={0x104c:ra}
    def load(addr):return blob[addr-p.STUB] if p.STUB<=addr<p.STUB+len(blob) else mem[addr]
    def step(w):
        op=w>>26;rs=(w>>21)&31;rt=(w>>16)&31;rd=(w>>11)&31;sh=(w>>6)&31;imm=w&65535;s=imm if imm<32768 else imm-65536
        if w==0:return
        if op==0x23:r[rt]=mem[r[rs]+s]
        elif op==0xf:r[rt]=imm<<16
        elif op==0xd:r[rt]=r[rs]|imm
        elif op==9:r[rt]=(r[rs]+s)&0xffffffff
        elif op==0xb:r[rt]=int(r[rs]<(s&0xffffffff))
        elif op==0x24:r[rt]=load(r[rs]+s)
        elif op==0x2b:mem[r[rs]+s]=r[rt]
        elif op==0:
            fn=w&63
            if fn==0:r[rd]=(r[rt]<<sh)&0xffffffff
            elif fn==0x21:r[rd]=(r[rs]+r[rt])&0xffffffff
            elif fn==0x23:r[rd]=(r[rs]-r[rt])&0xffffffff
            else:raise AssertionError(hex(w))
        else:raise AssertionError(hex(w))
        r[0]=0
    pc=0
    for _ in range(64):
        w=struct.unpack_from("<I",blob,pc)[0];op=w>>26
        if op in (4,5):
            rs=(w>>21)&31;rt=(w>>16)&31;im=w&65535;s=im if im<32768 else im-65536
            taken=(r[rs]==r[rt])==(op==4)
            step(struct.unpack_from("<I",blob,pc+4)[0])
            pc=pc+4+4*s if taken else pc+8
        elif op==2:
            step(struct.unpack_from("<I",blob,pc+4)[0])
            dest=(w&0x3ffffff)<<2
            return dest,r[17],r[22],mem.get(0x106c),mem.get(0x1070)
        else:step(w);pc+=4
    raise AssertionError("loop")
class TestMenu(unittest.TestCase):
    def test_routes(self):
        for ra in (*p.CALLERS,0x08850000,0x08846e40):
            for ch in range(256):
                c=chr(ch);x=240
                expected=(p.RETURN,ch,METRICS[c][1]+1,x-METRICS[c][0],170) if ra in p.CALLERS and c in METRICS else (p.OLD,ch,7,None,None)
                self.assertEqual(run(ra,ch,x),expected,(ra,ch))
    def test_geometry(self):
        for word,ra in zip(("Jugar","Seguir","Opciones"),p.CALLERS):
            pen=240-(2 if word=="Opciones" else 0); ends=[]
            for c in word:
                dest,ch,adv,x,y=run(ra,ord(c),pen)
                left,width=METRICS[c]
                start=x+left;end=start+width-1
                if ends:self.assertEqual(start-ends[-1]-1,1)
                if c=="c":self.assertEqual(start,240+2*7)
                ends.append(end);pen+=adv
    def test_size(self):self.assertEqual(len(p.stub(METRICS)),248)
if __name__=="__main__":unittest.main(verbosity=2)
