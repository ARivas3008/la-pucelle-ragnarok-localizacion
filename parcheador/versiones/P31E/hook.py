"""P31E: experimental ASCII menu dispatch; no ISO writes by default."""
import struct
import string
import hashlib

STUB=0x08bbc500
OLD=0x08bbc630
RETURN=0x0885c3e4
MAIN=(0x08846dec,0x08846e14,0x08846e3c)
OPTIONS=(0x08898b74,0x08898ba0,0x08898c50,0x08898cc8,0x08898d40,0x08898dc8,0x08898df4,0x08898e2c,0x08898e58,0x08898e90,0x08898ebc,0x08898ef4,0x08898f2c,0x08898f58,0x08898f90,0x08898fc8,0x08899000,0x0889902c)
CALLERS=MAIN+OPTIONS

def ins(op,rs,rt,imm):return op<<26|rs<<21|rt<<16|(imm&65535)
def reg(rs,rt,rd,fn,sh=0):return rs<<21|rt<<16|rd<<11|sh<<6|fn
def jump(a):return 0x08000000|((a>>2)&0x3ffffff)
def stub(metrics):
    if set(metrics)!=set(string.ascii_letters):raise ValueError('52 ASCII letters required')
    table=bytearray()
    for k in range(65,123):
        if chr(k) not in metrics:table.append(0);continue
        l,w=metrics[chr(k)]
        if not (0<=l<14 and 1<=w<=14 and l+w<=14):raise ValueError('bad ink metrics')
        table.append(l<<4|(w+1))
    # Uses exactly the same scratch registers t0-t3 as P30E.
    # Table of full RA words avoids matching unrelated addresses.
    code=[];labels={};fix=[]
    def emit(w):code.append(w)
    def mark(k):labels[k]=len(code)
    def branch(op,rs,rt,k,delay=0):
        fix.append((len(code),op,rs,rt,k));emit(0);emit(delay)
    emit(ins(0x23,29,8,0x4c));emit(ins(0xf,0,9,STUB>>16));lo=len(code);emit(0)
    emit(ins(9,9,10,4*len(CALLERS)))
    mark('loop');emit(ins(0x23,9,11,0))
    branch(4,8,11,'menu',ins(9,9,9,4))
    branch(5,9,10,'loop')
    mark('fallback');emit(jump(OLD));emit(0)
    mark('menu');emit(ins(9,17,9,-65));emit(ins(0xb,9,8,58))
    branch(4,8,0,'fallback',reg(10,9,9,0x21))
    emit(ins(0x24,9,10,0));emit(ins(0xc,10,8,15))
    branch(4,8,0,'fallback',reg(0,10,10,2,4))
    emit(reg(21,10,10,0x23));emit(ins(0x2b,29,10,0x6c))
    emit(reg(8,0,22,0x21));emit(jump(RETURN));emit(ins(0x2b,29,20,0x70))
    for i,op,rs,rt,k in fix:code[i]=ins(op,rs,rt,labels[k]-i-1)
    code[lo]=ins(0xd,9,9,(STUB+4*len(code))&65535)
    blob=struct.pack('<%dI'%len(code),*code)+struct.pack('<%dI'%len(CALLERS),*CALLERS)+table
    if len(blob)>256:raise ValueError('cave overflow')
    return blob

def simulate(blob,ra,ch,pen=318):
    r=[0]*32;r[17]=ch;r[20]=170;r[21]=pen;r[22]=7;r[29]=0x1000
    mem={0x104c:ra}
    def load(a,n):
        if STUB<=a and a+n<=STUB+len(blob):return int.from_bytes(blob[a-STUB:a-STUB+n],'little')
        if n==4 and a in mem:return mem[a]
        raise ValueError('bad read')
    def step(w):
        op=w>>26;rs=(w>>21)&31;rt=(w>>16)&31;rd=(w>>11)&31;sh=(w>>6)&31;im=w&65535;s=im if im<32768 else im-65536
        if w==0:return
        if op==0x23:r[rt]=load(r[rs]+s,4)
        elif op==0xf:r[rt]=im<<16
        elif op==0xd:r[rt]=r[rs]|im
        elif op==0xc:r[rt]=r[rs]&im
        elif op==9:r[rt]=(r[rs]+s)&0xffffffff
        elif op==0xb:r[rt]=int(r[rs]<(s&0xffffffff))
        elif op==0x24:r[rt]=load(r[rs]+s,1)
        elif op==0x2b:mem[r[rs]+s]=r[rt]
        elif op==0 and w&63==2:r[rd]=r[rt]>>sh
        elif op==0 and w&63==0x21:r[rd]=(r[rs]+r[rt])&0xffffffff
        elif op==0 and w&63==0x23:r[rd]=(r[rs]-r[rt])&0xffffffff
        else:raise ValueError(hex(w))
        r[0]=0
    pc=STUB
    for _ in range(160):
        w=load(pc,4);op=w>>26
        if op in (4,5):
            rs=(w>>21)&31;rt=(w>>16)&31;im=w&65535;s=im if im<32768 else im-65536
            taken=(r[rs]==r[rt])==(op==4);step(load(pc+4,4));pc=pc+4+4*s if taken else pc+8
        elif op==2:
            step(load(pc+4,4));return ((w&0x3ffffff)<<2,r[17],r[22],mem.get(0x106c),mem.get(0x1070))
        else:step(w);pc+=4
    raise ValueError('loop timeout')

def self_test():
    metrics={c:(0,7) for c in string.ascii_letters};metrics.update({'i':(2,2),'j':(1,5),'r':(1,5),'l':(2,3),'I':(2,3),'w':(0,11)})
    blob=stub(metrics);cases=0
    addresses=set(CALLERS)|set(range(0x08898b70,0x08899030,4))|{0,0x08850000,0x08846e40,0x08888b74}
    for ra in sorted(addresses):
        for ch in range(256):
            c=chr(ch);expected=(RETURN,ch,metrics[c][1]+1,318-metrics[c][0],170) if ra in CALLERS and c in metrics else (OLD,ch,7,None,None)
            assert simulate(blob,ra,ch)==expected,(hex(ra),ch)
            cases+=1
        for ch in (0x8140,0xf040,0xffff,0xffffffff):
            assert simulate(blob,ra,ch)==(OLD,ch,7,None,None);cases+=1
    for ra in CALLERS:
        for w in ('Jugar','Seguir','Opciones','Movimiento','Normal','rapida'):
            x=318;last=None
            for c in w:
                _,_,a,d,_=simulate(blob,ra,ord(c),x);l,ink=metrics[c];start=d+l
                assert last is None or start-last==2
                last=start+ink-1;x+=a
    print({'bytes':len(blob),'cases':cases,'ascii_words':len(CALLERS)*6,'sha256_test':hashlib.sha256(blob).hexdigest()})
if __name__=='__main__':self_test()
