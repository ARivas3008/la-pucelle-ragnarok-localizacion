#!/usr/bin/env python3
"""Reread the built ISO. CPU-level unit checks model native draw/width calls;
they are not a PPSSPP session. Never treat regex absence as language proof."""
import collections, json, re, struct, sys
from pathlib import Path
import build_as as B
a=B.a;b=B.b;t=B.t;aq=B.aq
def audit(iso):
    elf=b.font.member(iso,'PSP_GAME/SYSDIR/EBOOT.BIN')
    st=b.font.extract(iso);sp=t.nis_members(b.font.member(iso,'PSP_GAME/USRDIR/SCRIPTPACK.DAT'))
    wm=b.Metrics(elf,st);counts=collections.Counter();examples=[];over=[]
    jp=re.compile(r'[\u3040-\u30ff\u3400-\u9fff\uff66-\uff9f]')
    en=re.compile(r'\b(?:shut up|yes|no way|thank you|hello|you|the|level up|now loading|game over|enemy turn)\b',re.I)
    def scan(x,report):
        counts['language_decoded']+=1
        if jp.search(x):counts['cjk_matches']+=1;examples.append((report,'CJK'))
        if en.search(x):counts['specific_english_matches']+=1;examples.append((report,'EN'))
    for name,raw in (st|sp).items():
        if name.startswith('script'):
            for off,x in a.all_anchors(raw):
                tx,_,errors=a.prior.decode_units(x,{v:k for k,v in b.font.CODES.items()},single=True)
                if not errors:scan(tx,(name,off))
                counts['script_anchors']+=1
        if not name.startswith('talk'):continue
        meta=b.talk.inspect(raw);counts['talk_resources']+=1
        for row in meta['strings']:
            try:scan(B.txt(row['raw']),(name,row['offset']))
            except (ValueError,UnicodeError):counts['language_undecodable']+=1
        for g,ctx in aq.groups(raw,meta):
            for row,cap in zip(g,aq.budgets(ctx,len(g))):
                x=row['raw']
                try:w=wm.width(x);counts['plain_rows']+=1
                except ValueError:
                    w,var=a.special_bound(elf,wm,x)
                    counts['conditional_variable_rows' if var else 'native_special_rows']+=1
                if w>cap:over.append((name,row['offset'],w,cap))
    # Independent inspection of the relocated strings and actual CPU
    # instructions, plus upper-bound geometry. Full runtime still required.
    def read(o):return struct.unpack_from('<I',elf,o)[0]
    def off(o):
        hi=read(o-28)&65535;lo=struct.unpack_from('<h',elf,o-8)[0]
        return (hi<<16)+lo-a.BASE
    def cstr(p):return elf[p:].split(b'\0',1)[0]
    def dest(o):return ((read(o)&0x3ffffff)<<2)-a.BASE
    def cpu(entry,regs,buf=None,tail=None):
        memory={};r=[0]*32;sp0=0x10010000;stop=0x10020000
        for key,n in regs.items():r[B.s.REG[key]]=n
        r[29]=sp0;r[31]=stop
        if buf is not None:
            memory.update({0x10000000+i:c for i,c in enumerate(buf)})
            r[8]=0x10000000
        def byte(addr):
            if a.BASE<=addr<a.BASE+len(elf):return elf[addr-a.BASE]
            return memory.get(addr,0)
        def string(addr):
            x=bytearray()
            for k in range(512):
                v=byte(addr+k)
                if not v:return bytes(x)
                x.append(v)
            raise ValueError('unterminated')
        def word(addr):return sum(byte(addr+j)<<(8*j) for j in range(4))
        def put(addr,v,n):
            for j in range(n):memory[addr+j]=(v>>(8*j))&255
        def step(pc):
            op=read(pc);o=op>>26;rs=(op>>21)&31;rt=(op>>16)&31;rd=(op>>11)&31;im=op&65535;si=im if im<32768 else im-65536
            target=None
            if o in (4,5):
                if (r[rs]==r[rt])==(o==4):target=pc+4+si*4
                else:target=pc+8
            elif o in (2,3):
                if o==3:r[31]=a.BASE+pc+8
                target=((op&0x3ffffff)<<2)-a.BASE
            elif o==9:r[rt]=(r[rs]+si)&0xffffffff
            elif o==11:r[rt]=int(r[rs]<(si&0xffffffff))
            elif o==15:r[rt]=im<<16
            elif o==35:r[rt]=word(r[rs]+si)
            elif o==36:r[rt]=byte(r[rs]+si)
            elif o in (40,43):put(r[rs]+si,r[rt],1 if o==40 else 4)
            elif o==0:
                f=op&63
                if f==8:target=r[rs]-a.BASE
                elif f==33:r[rd]=(r[rs]+r[rt])&0xffffffff
                elif f==35:r[rd]=(r[rs]-r[rt])&0xffffffff
                elif op!=0:raise ValueError(hex(op))
            else:raise ValueError(hex(op))
            r[0]=0;return target
        pc=entry;draws=[]
        for _ in range(2000):
            if pc==stop-a.BASE:break
            if pc==139372:
                draws.append((r[4],r[5],string(r[8])))
                ret=r[31]-a.BASE
                for z in [2,3,4,5,6,7,8,9,10,11,12,13,14,15,24,25]:r[z]=0xdead0000+z
                pc=ret;continue
            if pc==3911444:
                x=string(r[4]);ret=r[31]-a.BASE
                for z in [2,3,4,5,6,7,8,9,10,11,12,13,14,15,24,25]:r[z]=0xdead0000+z
                r[2]=a.measure(elf,x);pc=ret;continue
            if pc==482148:return word(r[4]+8)
            target=step(pc)
            if target is not None:
                assert step(pc+4) is None
                pc=target
            else:pc+=4
        else:raise ValueError('CPU timeout')
        assert r[29]==sp0
        if buf is not None:assert bytes(byte(0x10000000+i) for i in range(len(buf)))==buf
        return draws
    opts=[609216,609260,609812,609856,609912,609956,610012,610056,610112,610168,610212,610268,610324,610380,610424]
    for call in opts:
        p=off(call);label=cstr(p);value=cstr(p+len(label)+1)
        assert 258+a.measure(elf,label,True)<=404 and 412+a.measure(elf,value,True)<=467
        assert cpu(dest(call),{'a0':258,'a1':40,'t0':a.BASE+p})==[(258,40,label),(412,40,value)]
    for call,high,low in [(588192,588144,588152),(588288,588208,588232),(588372,588320,588328),(588680,588636,588648)]:
        p=((read(high)&65535)<<16)+struct.unpack_from('<h',elf,low)[0]-a.BASE
        fmt=cstr(p);label=fmt.split(b'|')[0]
        for n in (0,36,336,999999999):
            x=str(n).encode()
            assert cpu(dest(call),{'a0':108,'a1':40},fmt%n+b'\0')==[(108,40,label),(350-a.measure(elf,x),40,x)]
    counts.update(options_cpu_cases=15,reward_cpu_cases=16)
    return dict(counts=dict(counts),overflow=over,language_matches=examples,scope='static reread of TALK, recognized SCRIPT anchors; bounded special/variable widths; MIPS wrapper unit model, not runtime')
if __name__=='__main__':
    q=audit(Path(sys.argv[1]));Path(sys.argv[2]).write_text(json.dumps(q,indent=2)+'\n');print(q)
