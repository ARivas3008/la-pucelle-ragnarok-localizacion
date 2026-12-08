"""P31F: isolated mixed Spanish glyph dispatch; experimental MIPS model."""
import string, struct, hashlib, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/"P31E"))
from hook import STUB, OLD, RETURN, MAIN, OPTIONS, CALLERS, ins, reg, jump
ACCENTS='áéíóúÁÉÍÓÚñÑüÜ'
LETTERS=string.ascii_letters+ACCENTS

# P30C documents s1=first byte, s0=second byte for the multibyte path.
# Verify on real P31B before approving this hypothesis.
def stub(metrics):
    if set(metrics)!=set(LETTERS): raise ValueError('66 letters required')
    def packed(c):
        if c not in metrics:return 0
        l,w=metrics[c]
        if not (0<=l<14 and 1<=w<=14 and l+w<=14):raise ValueError('invalid ink metrics')
        return l<<4|(w+1)
    table=bytes(packed(chr(c)) for c in range(65,123))+bytes(packed(c) for c in ACCENTS)
    # Exact membership: high 17 bits uniquely identify each group; the low 16
    # bits are disjoint (bit 15 differs). No alias from another high segment.
    keys=tuple(x&0xffff for x in CALLERS)
    if len(set(keys))!=21 or not all(x>>15==0x1108 for x in MAIN) or not all(x>>15==0x1113 for x in OPTIONS):raise ValueError('caller compression invariant')
    code=[];labels={};fix=[]
    def emit(w):code.append(w)
    def mark(k):labels[k]=len(code)
    def branch(op,rs,rt,k,delay=0):fix.append((len(code),op,rs,rt,k));emit(0);emit(delay)
    emit(ins(0x23,29,8,0x4c));emit(reg(0,8,9,2,15));emit(ins(9,9,9,-0x1108))
    # A jump to the ANDI is legal: it is a delay slot only when dynamically
    # preceded by the BNE. The main branch executes it as an ordinary instruction.
    branch(4,9,0,'mask',ins(0xf,0,11,STUB>>16))
    emit(ins(9,9,9,-11));branch(5,9,0,'fallback',ins(0xc,8,8,0xffff))
    labels['mask']=len(code)-1
    lo=len(code);emit(0)
    emit(ins(9,9,10,2*(len(keys)-1)))
    mark('loop');emit(ins(0x25,9,11,0))
    # BEQL executes the index setup only if the exact caller matches.
    branch(0x14,8,11,'menu',ins(9,17,9,-65));branch(5,9,10,'loop',ins(9,9,9,2))
    mark('fallback');emit(jump(OLD));emit(0)
    mark('menu');emit(ins(0xb,9,8,58))
    branch(5,8,0,'lookup',ins(9,17,11,-0xf0))
    branch(5,11,0,'fallback',ins(9,16,9,-0x40))
    emit(ins(0xb,9,8,len(ACCENTS)));branch(4,8,0,'fallback',ins(9,9,9,58))
    mark('lookup');emit(reg(10,9,9,0x21));emit(ins(0x24,9,10,2));emit(ins(0xc,10,8,15))
    branch(4,8,0,'fallback',reg(0,10,10,2,4))
    emit(reg(21,10,10,0x23));emit(ins(0x2b,29,10,0x6c));emit(reg(8,0,22,0x21));emit(jump(RETURN));emit(ins(0x2b,29,20,0x70))
    for i,op,rs,rt,k in fix:code[i]=ins(op,rs,rt,labels[k]-i-1)
    code[lo]=ins(0xd,11,9,(STUB+4*len(code))&65535)
    blob=struct.pack('<%dI'%len(code),*code)+struct.pack('<%dH'%len(keys),*keys)+table
    if len(blob)>256:raise ValueError('cave overflow')
    return blob

def simulate(blob,ra,lead,trail=0,pen=318):
    r=[0]*32;r[16]=trail;r[17]=lead;r[20]=170;r[21]=pen;r[22]=7;r[29]=0x1000
    mem={0x104c:ra}
    def load(a,n):
        if STUB<=a and a+n<=STUB+len(blob):return int.from_bytes(blob[a-STUB:a-STUB+n],'little')
        if n==4 and a in mem:return mem[a]
        raise ValueError('bad read '+hex(a))
    def step(w):
        op=w>>26;rs=(w>>21)&31;rt=(w>>16)&31;rd=(w>>11)&31;sh=(w>>6)&31;im=w&65535;s=im if im<32768 else im-65536
        if w==0:return
        if op==0x23:r[rt]=load(r[rs]+s,4)
        elif op==0xf:r[rt]=im<<16
        elif op==0xd:r[rt]=r[rs]|im
        elif op==0xc:r[rt]=r[rs]&im
        elif op==9:r[rt]=(r[rs]+s)&0xffffffff
        elif op==0xb:r[rt]=int(r[rs]<(s&0xffffffff))
        elif op in (0x24,0x25):r[rt]=load(r[rs]+s,1 if op==0x24 else 2)
        elif op==0x2b:mem[r[rs]+s]=r[rt]
        elif op==0 and w&63==2:r[rd]=r[rt]>>sh
        elif op==0 and w&63==0x21:r[rd]=(r[rs]+r[rt])&0xffffffff
        elif op==0 and w&63==0x23:r[rd]=(r[rs]-r[rt])&0xffffffff
        else:raise ValueError(hex(w))
        r[0]=0
    pc=STUB
    for _ in range(180):
        w=load(pc,4);op=w>>26
        if op in (4,5,0x14):
            rs=(w>>21)&31;rt=(w>>16)&31;im=w&65535;s=im if im<32768 else im-65536
            taken=(r[rs]==r[rt])==(op!=5)
            if op!=0x14 or taken:step(load(pc+4,4))
            pc=pc+4+4*s if taken else pc+8
        elif op==2:
            step(load(pc+4,4));return ((w&0x3ffffff)<<2,r[16],r[17],r[22],mem.get(0x106c),mem.get(0x1070))
        else:step(w);pc+=4
    raise ValueError('loop timeout')

def self_test():
    metrics={c:(0,7) for c in LETTERS};metrics.update({'i':(2,2),'j':(1,5),'r':(1,5),'l':(2,3),'I':(2,3),'w':(0,11),'í':(2,3),'Í':(2,4),'ü':(0,9),'Ü':(1,8)})
    blob=stub(metrics);cases=0
    addresses=set(CALLERS)|set(range(0x08898b70,0x08899030,4))|{0,0x08850000,0x08846e40,0x08888b74}
    # All exact caller low halves with 16 other high groups: collision regression.
    aliases={(hi<<16)|(a&0xffff) for a in CALLERS for hi in range(0x0880,0x0890)}
    def check(ra,lead,trail):
        nonlocal cases
        c=chr(lead) if 0<=lead<128 and chr(lead) in string.ascii_letters else ACCENTS[trail-0x40] if lead==0xf0 and 0x40<=trail<0x40+len(ACCENTS) else None
        expected=(RETURN,trail,lead,metrics[c][1]+1,318-metrics[c][0],170) if ra in CALLERS and c is not None else (OLD,trail,lead,7,None,None)
        assert simulate(blob,ra,lead,trail)==expected,(hex(ra),lead,trail)
        cases+=1
    for ra in sorted(addresses):
        for lead in range(256):check(ra,lead,0x42)
        for trail in range(256):check(ra,0xf0,trail)
    for ra in sorted(aliases):
        for lead,trail in [(ord('A'),0),(0xf0,0x40),(0xf0,0x4d),(0xf1,0x40)]:check(ra,lead,trail)
    # Model word geometry, including real two-byte encoding convention.
    pairs=0
    for ra in CALLERS:
        for word in ('Jugar','Seguir','Opciones','Animación','Sí','rápida','máxima','pingüino','Ñandú','ÁÉÍÓÚÜ'):
            x=318;last=None
            for c in word:
                lead,trail=(0xf0,0x40+ACCENTS.index(c)) if c in ACCENTS else (ord(c),0)
                dest,_,_,a,d,_=simulate(blob,ra,lead,trail,x);l,ink=metrics[c];start=d+l
                assert dest==RETURN and (last is None or start-last==2)
                if last is not None:pairs+=1
                last=start+ink-1;x+=a
    print({'bytes':len(blob),'cases':cases,'pairs_1px':pairs,'sha256_test':hashlib.sha256(blob).hexdigest(),'metrics_artificial':True})

if __name__=='__main__':self_test()
