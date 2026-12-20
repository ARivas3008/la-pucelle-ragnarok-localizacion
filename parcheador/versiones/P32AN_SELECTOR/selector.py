#!/usr/bin/env python3
"""P32AN: native selector width measurement candidate. No runtime certification."""
import argparse, hashlib, json, struct, sys, tempfile
from pathlib import Path
AM=Path(__file__).resolve().parent.parent/'P32AM_LAYOUT'
sys.path.insert(0,str(AM))
import build as b
import direct as d
CAVE=3900220; END=3900500; SITE=265544; SCALE=3901032
BASE=0x08804000-84
REG={k:v for v,k in enumerate('zero at v0 v1 a0 a1 a2 a3 t0 t1 t2 t3 t4 t5 t6 t7 s0 s1 s2 s3 s4 s5 s6 s7 t8 t9 k0 k1 gp sp fp ra'.split())}
def I(op,rt,rs,imm):return op<<26|REG[rs]<<21|REG[rt]<<16|(imm&65535)
def R(fn,rd,rs,rt):return REG[rs]<<21|REG[rt]<<16|REG[rd]<<11|fn
def J(off,link=False):return (3 if link else 2)<<26|((BASE+off)>>2&0x3ffffff)
def words(w):return struct.pack('<'+'I'*len(w),*w)
def routine():
    w=[];labels={};fix=[]
    def e(*v):w.extend(v)
    def label(n):labels[n]=len(w)
    def br(op,rs,rt,n,delay=0):fix.append((len(w),op,rs,rt,n));e(0,delay)
    def addr(reg,off):va=BASE+off;e(I(15,reg,'zero',va>>16),I(13,reg,reg,va&65535))
    # t0 scans, a0 stays original for fallback. Leading 1B is a marker.
    e(R(33,'t0','a0','zero'),R(33,'v0','zero','zero'),I(36,'t1','t0',0),I(9,'t2','zero',0x1b))
    br(5,'t1','t2','loop');e(I(9,'t0','t0',1))
    label('loop');e(I(36,'t1','t0',0))
    br(4,'t1','zero','done',I(9,'t0','t0',1))
    e(I(9,'t2','zero',0x20));br(4,'t1','t2','add',I(9,'t3','zero',4))
    e(I(9,'t2','t1',-48),I(11,'t3','t2',10));br(5,'t3','zero','digit')
    # ASCII letters, using existing bearing/advance table.
    e(I(9,'t2','t1',-65),I(11,'t3','t2',58));br(5,'t3','zero','ascii')
    # Wide punctuation/Latin or private extensions; all other bytes fallback.
    e(I(9,'t2','zero',0x81));br(4,'t1','t2','wide81',I(9,'t2','zero',0x82))
    br(4,'t1','t2','wide82',I(9,'t2','zero',0xf0))
    br(5,'t1','t2','fallback')
    addr('t4',3902368);br(4,'zero','zero','wide')
    label('wide81');addr('t4',3901344);br(4,'zero','zero','wide')
    label('wide82');addr('t4',3901856)
    label('wide');e(I(36,'t1','t0',0),I(9,'t0','t0',1))
    br(4,'t1','zero','fallback',I(9,'t2','t1',-64));br(4,'zero','zero','lookup_wide')
    label('digit');addr('t4',3901856);e(I(9,'t2','t1',-33))
    label('lookup_wide');e(I(11,'t3','t2',189));br(4,'t3','zero','fallback')
    br(4,'zero','zero','lookup')
    label('ascii');addr('t4',3900896)
    label('lookup');e((REG['t2']<<16)|(REG['t2']<<11)|(1<<6),R(33,'t4','t4','t2'),I(36,'t3','t4',1))
    br(20,'t3','zero','add',I(9,'t3','zero',15));e(I(11,'t2','t3',17));br(4,'t2','zero','fallback')
    label('add');e(R(33,'v0','v0','t3'));br(4,'zero','zero','loop',I(9,'v0','v0',1))
    label('done');e(REG['ra']<<21|8,0)
    label('fallback');e(J(126156),0)
    for i,op,rs,rt,n in fix:w[i]=I(op,rt,rs,labels[n]-i-1)
    return words(w)

def simulate(code,elf,text):
    """Execute the emitted integer MIPS routine with branch-delay semantics.
    Memory consists of the real pinned executable and an isolated input row.
    A jump to native measurement is reported as fallback, never emulated.
    """
    regs=[0]*32;ptr=0x10000000;regs[4]=ptr;regs[31]=0x12345678;txt=text+b'\0';pc=BASE+CAVE
    def getbyte(a):
        if ptr<=a<ptr+len(txt):return txt[a-ptr]
        if BASE<=a<BASE+len(elf):return elf[a-BASE]
        raise ValueError('invalid memory access: '+hex(a))
    def simple(w):
        op=w>>26;rs=w>>21&31;rt=w>>16&31;rd=w>>11&31;imm=w&65535;s=imm-(65536 if imm>=32768 else 0)
        if op==0:
            fn=w&63
            if fn==33:regs[rd]=(regs[rs]+regs[rt])&0xffffffff
            elif fn==0:regs[rd]=(regs[rt]<<(w>>6&31))&0xffffffff
            else:raise ValueError('unsupported R')
        elif op==9:regs[rt]=(regs[rs]+s)&0xffffffff
        elif op==11:regs[rt]=int(regs[rs]<(s&0xffffffff))
        elif op==13:regs[rt]=regs[rs]|imm
        elif op==15:regs[rt]=imm<<16
        elif op==36:regs[rt]=getbyte((regs[rs]+s)&0xffffffff)
        else:raise ValueError('unsupported simple op')
        regs[0]=0
    def fetch(a):
        off=a-(BASE+CAVE);b.require(0<=off<=len(code)-4 and off%4==0,'PC outside emitted routine');return struct.unpack_from('<I',code,off)[0]
    for _ in range(20000):
        w=fetch(pc);op=w>>26;rs=w>>21&31;rt=w>>16&31
        if op in (4,5,20):
            taken=(regs[rs]==regs[rt])==(op in (4,20));i=w&65535;i-=65536 if i>=32768 else 0
            nxt=pc+4+4*i if taken else pc+8
            if op!=20 or taken:simple(fetch(pc+4))
            pc=nxt
        elif op==2:
            dest=(pc&0xf0000000)|((w&0x3ffffff)<<2);simple(fetch(pc+4))
            b.require(dest==BASE+126156,'wrong fallback');return len(text)//2*15,True
        elif op==0 and w&63==8:
            target=regs[rs];simple(fetch(pc+4));b.require(target==regs[31],'bad return');return regs[2],False
        else:simple(w);pc+=4
    raise ValueError('instruction budget exceeded')
def model(elf,text):
    x=text[1:] if text.startswith(b'\x1b') else text;i=0;width=0
    while i<len(x):
        c=x[i];i+=1
        if c==32:v=4
        elif 48<=c<=57:v=elf[3901856+2*(c-33)+1]
        elif 65<=c<=122:v=elf[3900896+2*(c-65)+1]
        elif c in (0x81,0x82,0xf0) and i<len(x) and 64<=x[i]<=252:
            v=elf[3901344+512*{0x81:0,0x82:1,0xf0:2}[c]+2*(x[i]-64)+1];i+=1
        else:return len(text)//2*15,True
        if v==0:v=15
        if not 1<=v<=16:return len(text)//2*15,True
        width+=v+1
    return width,False
def install(elf,choices):
    code=routine();b.require(len(code)<=END-CAVE and not any(elf[CAVE:END]),'cave preimage')
    b.require(elf[SITE:SITE+4]==words([0x0e208b1e]) and elf[SCALE:SCALE+4]==words([0x3c023f00]),'instruction preimage')
    # Static data/model agreement for each actual selector record and unknown/control cases.
    widths=[];unknown=[]
    for n,r in choices:
        txt=r['raw'];width,fallback=simulate(code,elf,txt)
        b.require((width,fallback)==model(elf,txt),'MIPS simulation/model mismatch')
        item=dict(resource=n,offset=r['offset'],bytes=len(txt),old_width=len(txt)//2*15,new_width=width,fallback=fallback,marker_1b=txt.startswith(b'\x1b'))
        if fallback:unknown.append(item)
        widths.append(item)
    specials=[x for x in widths if x['marker_1b']]
    b.require(len(specials)==10 and all(not x['fallback'] and x['new_width']<=430 for x in specials),'unfit marked choice')
    for x in (b'Hello world',b'\x1bHi',b'\x87\x40',b'\x81',b'',b'a\x01b'):
        b.require(simulate(code,elf,x)==model(elf,x),'selftest')
    out=bytearray(elf);out[CAVE:CAVE+len(code)]=code;out[SITE:SITE+4]=words([J(CAVE,True)])
    # Existing marker skip remains; only scale 0.5 -> 1.0.
    out[SCALE:SCALE+4]=words([0x3c023f80])
    allowed=set(range(CAVE,CAVE+len(code)))|set(range(SITE,SITE+4))|set(range(SCALE,SCALE+4))
    b.require(len(out)==len(elf) and all(x==y or i in allowed for i,(x,y) in enumerate(zip(elf,out))),'unexpected ELF changes')
    return bytes(out),dict(code_bytes=len(code),choice_records=len(widths),fallback_records=len(unknown),marker_1b_records=specials,old_max=max(x['old_width'] for x in widths),new_max=max(x['new_width'] for x in widths),widths=widths,model_agreement=True,scope='TALK selector opcode 0x14 only',runtime_verified=False)
def build(original,patch,report):
    b.require(b.file_sha(original)==d.JP and not patch.exists() and not report.exists(),'source/output pin')
    v=b.ROOT/'parcheador/versiones';fix=b.load(v/'P32AJ/fix.py');installer=b.load(v/'P32AI/instalar.py');conv=b.load(v/'P32AI/xdelta/convertir_xdelta.py')
    entry=dict(json.loads((v/'P32AI/manifest.json').read_text())['entries'][0])
    with tempfile.TemporaryDirectory(dir=patch.parent) as tmp:
        p=Path(tmp);delta=p/'aj.gz';aj=p/'aj.iso';am=p/'am.iso';q=p/'qa.json'
        fix.fix(v/'P32AI/payload/ISO.gz',delta);entry.update(target_sha256=b.AJ,patch_sha256=b.file_sha(delta));installer.replay(original,aj,delta,entry)
        b.build(aj,am,q,None)
        b.require(b.file_sha(am)=='f5951451a5f09a098e8bf1aed7f5d4fc007216f603c20a9b60b8dcfcd78cfb2b','AM pin')
        elf=b.font.member(am,'PSP_GAME/SYSDIR/EBOOT.BIN');start=b.font.extract(am);t=b.load(v/'P29A/p27/dependencias/talk_p15.py')
        pack=t.nis_members(b.font.member(am,'PSP_GAME/USRDIR/SCRIPTPACK.DAT'))
        choices=[(name,r) for name,raw in (start|pack).items() if name.startswith('talk') for r in b.talk.inspect(raw)['strings'] if r.get('choice')]
        new,qa=install(elf,choices);off,size,_=b.members_iso(am)['PSP_GAME/SYSDIR/EBOOT.BIN']
        b.require(size==len(new),'ELF length')
        with am.open('r+b') as f:f.seek(off);f.write(new)
        b.require(b.font.member(am,'PSP_GAME/SYSDIR/EBOOT.BIN')==new,'ELF reread')
        changes=d.changed_bytes(aj,am);d.overlay(delta,p/'an.gz',changes);conv.convert(p/'an.gz',p/'an.xdelta')
        windows=d.decode_vcdiff(original,p/'an.xdelta',p/'decoded.iso');target=b.file_sha(am)
        b.require(b.file_sha(p/'decoded.iso')==target,'independent VCDIFF mismatch')
        qa.update(version='P32AN experimental',source_sha256=d.JP,target_sha256=target,patch_sha256=b.file_sha(p/'an.xdelta'),patch_bytes=(p/'an.xdelta').stat().st_size,changed_iso_bytes=len(changes),eboot_sha256=b.sha(new),independent_vcdiff_windows=windows,release_allowed=False)
        (p/'an.xdelta').rename(patch);report.write_text(json.dumps(qa,ensure_ascii=False,indent=2)+'\n')
        print(json.dumps({k:v for k,v in qa.items() if k not in ('widths','marker_1b_records')},indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('original',type=Path);p.add_argument('patch',type=Path);p.add_argument('report',type=Path);a=p.parse_args();build(a.original,a.patch,a.report)
