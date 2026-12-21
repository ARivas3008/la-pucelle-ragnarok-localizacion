#!/usr/bin/env python3
"""P32AR: proportional narration centering, selector borders and bounded audits."""
import sys,struct,json,collections,re,hashlib,shutil
from pathlib import Path
V=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(V/'P32AN_SELECTOR'))
import selector as s
b=s.b;t=b.load(V/'P29A/p27/dependencias/talk_p15.py')
aq=b.load(V/'P32AQ_FULLWIDTH/build.py')
prior=b.load(V/'P32AL_PILOTO/qa_regresion/audit_readonly.py')
PIN='99283c002d5a4fcc664f5a49e506b58d7e9240f71d85c38465aed2113b36388d'
START=3911444
BASE=s.BASE
I=s.I;R=s.R;J=s.J
def S(rd,rt,n,fn=0):return s.REG[rt]<<16|s.REG[rd]<<11|n<<6|fn
def routine():
 w=[];labels={};fix=[]
 def e(*x):w.extend(x)
 def l(n):labels[n]=len(w)
 def br(op,rs,rt,n,delay=0):fix.append((len(w),op,rs,rt,n));e(0,delay)
 def go(n,delay=0):br(4,'zero','zero',n,delay)
 def li(r,v):return I(9,r,'zero',v)
 def adr(r,off):
  v=BASE+off;e(I(15,r,'zero',v>>16),I(13,r,r,v&65535))
 # two entry points: centered narration (signed kerning), and selector
 # (nonnegative expansion only). A0 pointer, no callee-saved clobbers.
 l('center');go('init',li('a1',0))
 l('selector');e(li('a1',1))
 l('init');e(R(33,'t0','a0','zero'),li('v0',0),li('v1',0))
 adr('a2',3901344);adr('a3',3902756+768)
 # Skip selector's leading 1b display mode marker only.
 e(I(36,'t1','t0',0),li('t5',27));br(5,'t1','t5','loop')
 e(I(9,'t0','t0',1))
 l('loop');e(I(36,'t1','t0',0));br(4,'t1','zero','done',I(9,'t0','t0',1))
 e(li('t4',0),li('t3',15),li('t5',32));br(4,'t1','t5','space',li('t6',4))
 e(I(11,'t5','t1',128));br(4,'t5','zero','wide_read')
 e(I(9,'t5','t1',-48),I(11,'t5','t5',10));br(5,'t5','zero','digit')
 e(li('t5',46));br(4,'t1','t5','add',li('t3',4))
 e(li('t5',58));br(4,'t1','t5','add',li('t3',3))
 e(li('t5',45));br(4,'t1','t5','dash',li('t3',15))
 e(li('t5',76));br(4,'t1','t5','icon_test',li('t6',49))
 e(li('t5',82));br(5,'t1','t5','ascii',li('t6',49))
 l('icon_test');e(I(36,'t5','t0',0));br(5,'t5','t6','ascii')
 go('icon',I(9,'t0','t0',1))
 l('icon');go('add',li('t3',18))
 l('ascii');e(I(9,'t5','t1',-65),I(11,'t6','t5',58))
 br(4,'t6','zero','add',li('t3',15))
 e(S('t5','t5',1),I(9,'t6','a2',3900896-3901344),R(33,'t6','t6','t5'),R(33,'t5','a3','t1'),I(36,'t4','t5',0))
 go('loadadv')
 l('digit');e(I(9,'t2','t1',31));go('wide',li('t1',130))
 l('dash');e(li('t2',124));go('wide',li('t1',129))
 l('wide_read');e(I(36,'t2','t0',0));br(4,'t2','zero','done',I(9,'t0','t0',1))
 l('wide');e(li('t5',129));br(4,'t1','t5','p81',li('t5',130))
 br(4,'t1','t5','p82',li('t5',240))
 br(4,'t1','t5','pf0',li('t5',132))
 br(5,'t1','t5','other_wide',li('t5',159))
 br(4,'t2','t5','add',li('t3',14));go('add',li('t3',15))
 l('other_wide');e(li('t5',135));br(5,'t1','t5','add',li('t3',15))
 e(I(9,'t5','t2',-64),I(11,'t5','t5',3));br(5,'t5','zero','add',li('t3',16));go('add',li('t3',15))
 l('p81');e(li('t5',64));br(4,'t2','t5','space',li('t6',6))
 e(li('t5',68));br(4,'t2','t5','add',li('t3',4))
 for q in (155,126,162,160):
  e(li('t5',q));br(4,'t2','t5','add',li('t3',18))
 go('wide_adv',R(33,'t6','a2','zero'))
 l('p82');e(I(9,'t5','t2',256));go('wide_id',I(9,'t6','a2',512))
 l('pf0');e(I(9,'t5','t2',512),I(9,'t6','a2',1024))
 l('wide_id');e(R(33,'t5','a3','t5'),I(36,'t4','t5',0))
 l('wide_adv');e(I(9,'t5','t2',-64),I(11,'t7','t5',189));br(4,'t7','zero','add',li('t3',15))
 e(S('t5','t5',1),R(33,'t6','t6','t5'))
 l('loadadv');e(I(36,'t3','t6',1),I(9,'t5','t3',-1),I(11,'t5','t5',16));br(5,'t5','zero','kern')
 e(li('t4',0));go('add',li('t3',15))
 # same pair matrix used by renderer. Raw next ASCII digit ID is not
 # transformed; wide next ID selects same map as the drawing hook.
 l('kern');br(4,'t4','zero','add',I(36,'t5','t0',0))
 e(I(11,'t6','t5',128));br(5,'t6','zero','nextascii',li('t6',130))
 br(4,'t5','t6','next82',li('t6',240))
 br(5,'t5','t6','add')
 e(I(36,'t5','t0',1));go('nextid',I(9,'t5','t5',512))
 l('next82');e(I(36,'t5','t0',1));go('nextid',I(9,'t5','t5',256))
 l('nextascii') # L1/R1 are composite icons, not pair members.
 e(li('t6',76));br(4,'t5','t6','next_icon',li('t6',82))
 br(5,'t5','t6','nextid',li('t6',49))
 l('next_icon');e(li('t6',49),I(36,'t7','t0',1));br(4,'t7','t6','add')
 l('nextid');e(R(33,'t5','a3','t5'),I(36,'t5','t5',0));br(4,'t5','zero','add')
 e(S('t6','t4',6),S('t7','t4',2),R(35,'t6','t6','t7'),S('t7','t5',1,2),R(33,'t6','t6','t7'),R(33,'t6','a3','t6'),I(36,'t6','t6',768),I(12,'t7','t5',1),S('t7','t7',2),R(6,'t6','t7','t6'),I(12,'t6','t6',15),I(9,'t6','t6',-3))
 br(4,'a1','zero','apply');br(7,'t6','zero','add')
 l('apply');e(R(35,'t7','t3','t6'),I(11,'t8','t7',2));br(5,'t8','zero','add')
 e(R(33,'t3','t7','zero'))
 l('add');e(R(33,'v0','v0','t3'));go('loop',R(33,'v1','v0','zero'))
 l('space');go('loop',R(33,'v0','v0','t6'))
 l('done');e(s.REG['ra']<<21|8,R(33,'v0','v1','zero'))
 # Keep the ISO extent unchanged: two previously reserved, zero-filled
 # code gaps contain the tail of the routine. Main entry is appended to
 # the loaded segment; next82 has an unconditional branch so no fallthrough.
 a=labels['nextascii'];z=labels['nextid'];c1=3899876;c2=3901216
 def loc(i):
  return START+4*i if i<a else c1+4*(i-a) if i<z else c2+4*(i-z)
 for i,op,rs,rt,n in fix:w[i]=I(op,rt,rs,(loc(labels[n])-loc(i)-4)//4)
 parts={START:s.words(w[:a]),c1:s.words(w[a:z]+[J(c2),0]),c2:s.words(w[z:])}
 wrap=c1+len(parts[c1])
 # Generic auto popup: measure max of both optional lines; preserve RA
 # and all saved registers used by original caller.
 wrapper=[I(9,'sp','sp',-16),I(43,'ra','sp',12),J(loc(labels['selector']),True),0,
          I(4,'zero','s1',6),I(43,'v0','sp',8),J(loc(labels['selector']),True),R(33,'a0','s1','zero'),
          I(35,'t1','sp',8),R(43,'t0','v0','t1'),R(11,'v0','t1','t0'),
          I(35,'ra','sp',12),s.REG['ra']<<21|8,I(9,'sp','sp',16)]
 parts[wrap]=s.words(wrapper)
 b.require(len(parts[START])<=624 and wrap+len(parts[wrap])<=3899988 and len(parts[c2])<=128,'cave bounds')
 return parts,{**{k:loc(v) for k,v in labels.items()},'auto_popup':wrap}
def units(x):
 i=0
 while i<len(x):
  k=x[i]; i+=1
  if k>=128:
   if i>=len(x):raise ValueError('incomplete wide')
   yield bytes([k,x[i]]);i+=1
  elif k in (76,82) and i<len(x) and x[i]==49:yield bytes([k,49]);i+=1
  else:yield bytes([k])
def props(e,q):
 k=q[0];v=q[-1];maps=3902756+768
 if q in (b'L1',b'R1'):return 18,0,k
 if k==32:return 4,0,k
 if len(q)==1 and 48<=k<=57:k=0x82;v=q[0]+31
 if q==b'.':return 4,0,0x81
 if q==b':':return 3,0,58
 if q==b'-':k=0x81;v=0x7c
 if q==b'\x84\x9f':return 14,0,k
 if k==0x81 and v in (0x9b,0x7e,0xa2,0xa0):return 18,0,k
 if k==0x87 and 64<=v<=66:return 16,0,k
 if k==0x81 and v==0x44:return 4,0,k
 if k in (0x81,0x82,0xf0):
  a=e[3901344+512*{0x81:0,0x82:1,0xf0:2}[k]+2*(v-64)+1]
  id=e[maps+256*{0x82:1,0xf0:2}.get(k,0)+v] if k!=0x81 else 0
  if k==0xf0 and not 64<=v<=77:
   # outside private table but general wide route handles defined glyphs.
   pass
  return (a,id,k) if 1<=a<=16 else (15,0,k)
 if 65<=k<=122 and len(q)==1:
  a=e[3900896+2*(k-65)+1];return (a,e[maps+k],k) if 1<=a<=16 else (15,0,k)
 return 15,0,k
def measure(e,x,upper=False):
 us=list(units(x.lstrip(b'\x1b')));z=[props(e,q) for q in us];w=0;visible=0
 # current glyph identity and raw-next mapping from renderer; ASCII digits
 # converted to 82 but raw next digit uses ASCII ID.
 for i,(a,k,lead) in enumerate(z):
  n=0
  if i+1<len(z):
   q=us[i+1]
   if len(q)==1:
    n=e[3902756+768+q[0]]
   else:n=z[i+1][1]
  if k and n:
   v=e[3902756+1536+k*60+n//2];red=((v>>(4*(n%2)))&15)-3
   a=a if a-red<2 else a-(min(0,red) if upper else red)
  w+=a
  if us[i] not in (b' ',b'\x81\x40'):visible=w
 return visible

def simulate(parts,elf,raw,entry,second=None):
    """Independent integer CPU simulation of actual new code and delay slots."""
    r=[0]*32;ptr=0x10000000;r[4]=ptr;r[31]=0x12345678;raw+=b'\0';pc=BASE+entry
    ptr2=0x20000000;stack={};r[29]=0x30001000
    if second is not None:r[17]=ptr2;second+=b'\0'
    def byte(a):
        if ptr<=a<ptr+len(raw):return raw[a-ptr]
        if second is not None and ptr2<=a<ptr2+len(second):return second[a-ptr2]
        if BASE<=a<BASE+len(elf):return elf[a-BASE]
        raise ValueError('read outside input and ELF '+hex(a))
    def fetch(a):
        off=a-BASE
        for p,x in parts.items():
            if p<=off<p+len(x):return struct.unpack_from('<I',x,off-p)[0]
        raise ValueError('PC outside code '+hex(a))
    def decode(w):
        op=w>>26;rs=w>>21&31;rt=w>>16&31;rd=w>>11&31;sa=w>>6&31;fn=w&63;im=w&65535;si=im if im<32768 else im-65536
        return op,rs,rt,rd,sa,fn,im,si
    def simple(w):
        op,rs,rt,rd,sa,fn,im,si=decode(w)
        if op==0:
            a,z=r[rs],r[rt]
            if fn==33:v=a+z
            elif fn==35:v=a-z
            elif fn==0:v=z<<sa
            elif fn==2:v=z>>sa
            elif fn==6:v=z>>(a&31)
            elif fn==43:v=int(a<z)
            elif fn==11:v=a if z else r[rd]
            else:raise ValueError('R '+hex(w))
            r[rd]=v&0xffffffff
        elif op==9:r[rt]=(r[rs]+si)&0xffffffff
        elif op==11:r[rt]=int(r[rs]<(si&0xffffffff))
        elif op==12:r[rt]=r[rs]&im
        elif op==13:r[rt]=r[rs]|im
        elif op==15:r[rt]=im<<16
        elif op==36:r[rt]=byte((r[rs]+si)&0xffffffff)
        elif op==43:stack[(r[rs]+si)&0xffffffff]=r[rt]
        elif op==35:r[rt]=stack[(r[rs]+si)&0xffffffff]
        else:raise ValueError('simple '+hex(w))
        r[0]=0
    for _ in range(30000):
        w=fetch(pc);op,rs,rt,rd,sa,fn,im,si=decode(w)
        if op in (4,5,7):
            v=r[rs]
            take=r[rs]==r[rt] if op==4 else r[rs]!=r[rt] if op==5 else 0<v<0x80000000
            simple(fetch(pc+4));pc=(pc+4+si*4) if take else pc+8
        elif op in (2,3):
            dest=(pc&0xf0000000)|((w&0x3ffffff)<<2)
            if op==3:r[31]=pc+8
            simple(fetch(pc+4));pc=dest
        elif op==0 and fn==8:
            dest=r[rs];simple(fetch(pc+4))
            if dest==0x12345678:return r[2]
            pc=dest
        else:simple(w);pc+=4
    raise ValueError('instruction budget')

def install(elf):
    parts,l=routine();out=bytearray(elf);pa=[]
    for c,data in parts.items():
        if c==START:continue
        b.require(not any(elf[c:c+len(data)]),'reserved cave preimage');out[c:c+len(data)]=data
    # Synchronize 3 legacy private extension advances with ink-derived table.
    for i in range(14):
        src=3902368+2*i;dst=3900700+2*i
        if elf[dst:dst+2]!=elf[src:src+2]:
            pa.append(dict(offset=dst,old=elf[dst:dst+2].hex(),new=elf[src:src+2].hex()))
            out[dst:dst+2]=elf[src:src+2]
    # New center computes (480-actual width)/2, original y and font remain.
    for off,old,new in [(261308,0x0e2034fe,J(l['center'],True)),
                        (261316,0x00021900,R(33,'v1','v0','zero')),
                        (261320,0x00621023,0),(261324,0x00021842,0),
                        (265544,J(s.CAVE,True),J(l['selector'],True))]:
        actual=struct.unpack_from('<I',elf,off)[0]
        b.require(actual==old,'call/instruction preimage '+str(off)+' '+hex(actual)+' != '+hex(old))
        struct.pack_into('<I',out,off,new);pa.append(dict(offset=off,old=hex(old),new=hex(new)))
    # Append 608 bytes inside the original ISO sector allocation. Move only
    # ELF section table and nonloaded section offsets; preserve loaded VAs.
    ins=parts[START];ins=ins.ljust((len(ins)+15)//16*16,b'\0');n=len(ins)
    shoff=struct.unpack_from('<I',elf,32)[0];phoff=struct.unpack_from('<I',elf,28)[0];shn=struct.unpack_from('<H',elf,48)[0]
    b.require(shoff==START and phoff==52 and struct.unpack_from('<II',elf,phoff+16)==(START-84,START-84),'ELF segment end')
    out=out[:START]+ins+out[START:]
    struct.pack_into('<I',out,32,shoff+n);struct.pack_into('<II',out,phoff+16,START-84+n,START-84+n)
    for i in range(shn):
        at=shoff+n+40*i;typ,flags,addr,off=struct.unpack_from('<IIII',out,at+4)
        if off>=START:
            b.require(not flags&2,'loaded section moved')
            struct.pack_into('<I',out,at+16,off+n)
    b.require(len(out)<=((len(elf)+2047)//2048)*2048,'EBOOT sector capacity')
    return bytes(out),parts,l,pa

def menu_routes(new,old,parts,l,st):
    """Only proven font-8, scale-1 measurement families. All calls in a
    width/position family use the same source; select longest visible row.
    Dynamic formatted consumers and other renderer paths remain untouched.
    """
    e=bytearray(new);journal=[]
    def src(at,n=160):return bytes(e[at:at+n]).split(b'\0')[0]
    def write(at,value,kind):
        orig=struct.unpack_from('<I',e,at)[0]
        struct.pack_into('<I',e,at,value)
        journal.append(dict(offset=at,old=hex(orig),new=hex(value),kind=kind))
    def route(sites,fields,kind,center=False,prior_measured=False):
        widths=[measure(e,src(at),not center) for at in fields]
        entry=l['center' if center else 'selector']
        for at,w in zip(fields,widths):
            b.require(simulate(parts,e,src(at),entry)==w,'menu MIPS/model '+kind)
        for at in sites:
            pre=J(s.CAVE,True) if prior_measured else 0x0e208b1e
            b.require(struct.unpack_from('<I',e,at)[0]==pre,'menu call '+str(at))
            write(at,J(entry,True),kind)
        return widths
    # Two frames measured the first label, even when a later row is wider.
    for site,fields,ptr,expected,kind in [
        (278196,[769976,769996,769960,769968],278200,-156,'no guardar/confirmar'),
        (308208,[770608,770624,770640],308212,476,'orden de habilidades')]:
        widths=route([site],fields,kind);longest=fields[widths.index(max(widths))]
        baseaddr=0x88c0000-BASE
        imm=longest-baseaddr
        b.require(struct.unpack_from('<I',e,ptr)[0]==I(9,'a0','a0',expected),'literal pointer')
        write(ptr,I(9,'a0','a0',imm),kind+' longest row')
        journal.append(dict(kind=kind+' geometry',field_offsets=fields,widths=widths,old_width= len(src(fields[0]))//2*15,new_frame=max(widths)+16))
    for sites,fields,kind in [
        ([312140,312156,312168,312192,312208,312220,312296,312348],[770740,770744,770728,770064],'botones L/R y modo de lista'),
        ([550928,550944,550956,550980,550996,551008,551084,551136],[790164,790168,790140,790152],'botones L/R y modo de lista (segunda ruta)'),
        ([312688,312712,312748],[770748],'ordenar lista'),
        ([551476,551500,551536],[790020],'ordenar lista (segunda ruta)'),
        ([331256,331280,331324],[784252],'cuadro de efectos'),
        ([350272],[785096],'espacios libres'),
        ([346188,346208,346240],[785008,785024],'nivel/estado de combate'),
        ([546040],[790028,790040],'alcance/cambiar rumbo'),
        ([570768,570788],[791828],'ordenar personajes')]:
        widths=route(sites,fields,kind);journal.append(dict(kind=kind+' widths',field_offsets=fields,widths=widths))
    # Previously converted callers: share exactly the common new renderer
    # measurement. Title uses a static frame immediate as well.
    for site,at,kind in [(260644,769504,'omitir escena'),(277544,769936,'guardar partida'),(548956,790028,'sin alcance'),(614556,793360,'seleccionar historia')]:
        widths=route([site],[at],kind,prior_measured=True)
        journal.append(dict(kind=kind+' geometry',field_offsets=[at],widths=widths,new_frame=widths[0]+16))
    widths=route([273908],[769856,769868,769880],'pantalla de título',prior_measured=True)
    b.require(widths[-1]==max(widths) and struct.unpack_from('<I',e,274076)[0]==0x24070053,'title prior frame')
    write(274076,I(9,'a3','zero',max(widths)+16),'pantalla de título frame')
    journal.append(dict(kind='title geometry',field_offsets=[769856,769868,769880],widths=widths,new_frame=max(widths)+16,left_offsets=[8,8,8]))
    widths=route([629104],[794052+24*i for i in range(5)],'centrado finales',center=True)
    journal.append(dict(kind='ending geometry',widths=widths,budget=302))
    # Music player title table (32 native 64-byte slots).
    music=route([619264],[709808+i*64 for i in range(32)],'centrado reproductor musical',center=True)
    b.require(max(music)<464,'music bounds')
    journal.append(dict(kind='music geometry',records=32,max_width=max(music),budget=464))
    # Runtime lookups stride by 256/128 from the eight-byte table header;
    # pointers are +220/+94 respectively = +212/+86 after header 16.
    def fields(name,stride,off,span):
        data=st[name];count=struct.unpack_from('<I',data)[0]
        vals=[]
        for j in range(count):
            v=data[16+j*stride+off:16+j*stride+off+span]
            b.require(len(v)==span and b'\0' in v,'native table field')
            vals.append(v.split(b'\0')[0])
        return vals
    magic=fields('magic.dat',256,212,36);skill=fields('skill.dat',128,86,42)
    b.require(len(magic)==297 and len(skill)==78,'data table count')
    for name,sites,vals,prefix,origin in [
        ('título técnica/magia',[139228,530916,531696],magic,b'',0),
        ('aviso técnica',[198188],magic,src(769116).replace(b'%s',b''),180),
        ('aviso habilidad',[198320],skill,src(769132).replace(b'%s',b''),192),
        ('aviso magia',[198432],magic,src(769152).replace(b'%s',b''),192)]:
        widths=[measure(e,prefix+x,True) for x in vals]
        b.require(all(simulate(parts,e,prefix+x,l['selector'])==w for x,w in zip(vals,widths)),'dynamic field simulation')
        b.require(max(widths)+16+origin<=480,'dynamic geometry')
        for at in sites:
            b.require(struct.unpack_from('<I',e,at)[0]==0x0e208b1e,'dynamic width preimage')
            write(at,J(l['selector'],True),name)
        if origin==180:
            b.require(struct.unpack_from('<I',e,198200)[0]==I(9,'a0','zero',192),'tech popup x')
            write(198200,I(9,'a0','zero',180),'aviso técnica: 12px extra room')
        journal.append(dict(kind=name+' geometry',records=len(vals),max_width=max(widths),max_frame=max(widths)+16,origin=origin,budget=480-origin))
    # Map-exit labels: actual text is drawn separately at x=52, and the
    # preceding sprite's right edge is computed as 52 + measured width.
    maps=fields('mapinfo.dat',128,88,40);b.require(len(maps)==116,'map count')
    suffixes=[src(793832),src(793840)]
    candidates=[x+y for x in maps for y in suffixes]
    widths=[measure(e,x,True) for x in candidates]
    b.require(max(widths)+52<=480 and all(simulate(parts,e,x,l['selector'])==w for x,w in zip(candidates,widths)),'map dynamic bounds')
    for site in (626232,626572):
        b.require(struct.unpack_from('<I',e,site)[0]==0x0e208b1e,'map width preimage')
        write(site,J(l['selector'],True),'rutas de salida del mapa')
    route([625908],[793776],'superar mapa',prior_measured=True)
    extra=[src(at) for at in (793800,793848,793860,793876,793896,793920,793944)]
    b.require(all(measure(e,x,True)+52<=480 and simulate(parts,e,x,l['selector'])==measure(e,x,True) for x in extra),'map literals')
    journal.append(dict(kind='map labels geometry',map_records=len(maps),suffix_combinations=len(candidates),max_width=max(widths),left=52,budget=428))
    # Auto popup draws two 64-byte fields, with the second potentially
    # longer. Preserve explicit fixed-width variants, only automatic path.
    test=[(src(769976),None),(b'No',bytes.fromhex('819b')+b'Ordenar'),(b'Aceptar',b'No'),(b'No',b''),(b'',b'Continuar')]
    for first,second in test:
        expected=max(measure(e,first,True),measure(e,second,True) if second is not None else 0)
        b.require(simulate(parts,e,first,l['auto_popup'],second)==expected,'auto popup two-row model')
    b.require(struct.unpack_from('<I',e,195008)[0]==0x0e208b1e,'auto popup preimage')
    write(195008,J(l['auto_popup'],True),'anchura automática: máximo de ambas filas')
    journal.append(dict(kind='auto popup geometry',scope='only automatic width; valid NUL terminated native strings; fixed width unchanged',simulated_cases=len(test)))
    # All fields fit these verified screen-level budgets; combined L/R frame
    # uses 24 px fixed margins and both possible status labels.
    b.require(max(measure(e,src(a),True) for a in (769976,769996,770608,770624,770640,784252,791828))<200,'menu bounds')
    return bytes(e),journal

def all_anchors(raw):
    custom={v:k for k,v in b.font.CODES.items()}
    for f in re.finditer(rb'\x00\x32',raw):
        a=f.end()+1
        if a>len(raw):continue
        n=raw[a-1]
        if n<3 or a+n>len(raw) or raw[a+n-1]!=0 or b'\0' in raw[a:a+n-1]:continue
        x=raw[a:a+n-1];txt,codes,errors=prior.decode_units(x,custom,single=True)
        if errors or prior.classify(txt)=='other':continue
        yield a,x

def special_bound(elf,wm,row):
    """Known two-byte renderer icons and fixed advances, not arbitrary +3.
    Variable A1 is conditional on native 32-byte slot NUL termination and
    two-byte glyph encoding (the interpreter divides byte length by two).
    """
    us=[row[i:i+2] for i in range(0,len(row),2)]
    adv=[];ids=[];variable=False
    for u in us:
        if u==b'A1':
            adv.append(15*18);ids.append(0);variable=True
        elif u in wm.adv:adv.append(wm.adv[u]);ids.append(wm.id(u))
        else:
            a,k,_=props(elf,u);adv.append(a);ids.append(k)
    w=sum(adv)
    for k,z in zip(ids,ids[1:]):
        if k and z:
            v=wm.matrix[k*60+z//2];w+=max(0,3-((v>>(4*(z%2)))&15))
    if variable:w+=6 # possible expansion at both boundaries of replacement
    # up to one pixel ink overhang for ordinary native icon. Native renderer
    # special icons consume their full 16/18 advance, no additional scale.
    return w,variable

def build(base,out,report):
    b.require(b.file_sha(base)==PIN,'AQ source')
    elf=b.font.member(base,'PSP_GAME/SYSDIR/EBOOT.BIN');st=b.font.extract(base);sp=t.nis_members(b.font.member(base,'PSP_GAME/USRDIR/SCRIPTPACK.DAT'))
    new,parts,l,changes=install(elf);new,menus=menu_routes(new,elf,parts,l,st);wm=b.Metrics(new,st)
    script={};sel=[];unknown=[];ordinary=collections.Counter();intro=[];other_calls=[]
    for name,raw in (st|sp).items():
        if name.startswith('script'):
            hits=[]
            for a,x in all_anchors(raw):
                w=measure(new,x);u=measure(new,x,True);before=len(x)*15//2
                actual=simulate(parts,new,x,l['center']);b.require(actual==w,f'narration model disagreement {name} {a} {actual} != {w}')
                item=dict(offset=a,bytes=len(x),old_estimate=before,center_width=w,upper=u,origin=(480-w)//2,upper_overflow=u>464)
                hits.append(item)
                if name=='script01.dat' and 3246<=a<=3443:intro.append(item)
            script[name]=hits
        if not name.startswith('talk'):continue
        m=b.talk.inspect(raw)
        for a,z,op in m['tokens']:
            if op!=0x14:continue
            rows=[r for r in m['strings'] if r.get('choice') and a<=r['offset']<z]
            b.require(len(rows)==raw[a+1],'selector row count')
            widths=[];before=[];exact=[]
            for r in rows:
                x=r['raw'];old,fb=s.model(elf,x);b.require(not fb,'selector fallback')
                w=measure(new,x,True);v=measure(new,x)
                actual=simulate(parts,new,x,l['selector']);b.require(actual==w,f'selector mismatch {name} {r["offset"]} {actual} {w}')
                widths.append(w);before.append(old);exact.append(v)
            W=max(widths)+16;X=448-W
            b.require(X>=0 and X+6+max(widths)<=448-10,'selector frame')
            sel.append(dict(resource=name,offset=a,count=len(rows),old_frame=max(before)+16,new_frame=W,new_x=X,upper_widths=widths,exact_widths=exact))
        for g,ctx in aq.groups(raw,m):
            caps=aq.budgets(ctx,len(g))
            for i,r in enumerate(g):
                x=r['raw'];ordinary['rows']+=1
                try:w=wm.width(x);ordinary['plain_measured']+=1
                except ValueError:
                    w,var=special_bound(new,wm,x);ordinary['variable' if var else 'native_special']+=1
                    unknown.append(dict(resource=name,offset=r['offset'],width=w,budget=caps[i],variable_conditional=var,overflow=w>caps[i]))
                if w>caps[i]:ordinary['overflows']+=1
    # Inventory all remaining old measurement calls for next route-specific pass.
    for a in range(84,695000,4):
        if struct.unpack_from('<I',new,a)[0]==0x0e208b1e:other_calls.append(a)
    b.require(len(script)==17 and sum(x['count'] for x in sel)==145,'inventory counts')
    shutil.copyfile(base,out);at,size,rec=b.members_iso(base)['PSP_GAME/SYSDIR/EBOOT.BIN']
    with out.open('r+b') as f:
        f.seek(at);f.write(new);f.seek(rec+10);f.write(struct.pack('<I',len(new))+struct.pack('>I',len(new)))
    members=b.members_iso(out)
    b.require(b.font.member(out,'PSP_GAME/SYSDIR/EBOOT.BIN')==new,'EBOOT reread')
    b.require(all(b.font.member(out,n)==b.font.member(base,n) for n in members if n!='PSP_GAME/SYSDIR/EBOOT.BIN'),'other member changed')
    b.require(all(members[n][0]==b.members_iso(base)[n][0] for n in members),'LBA regression')
    records=[x for r in script.values() for x in r]
    q=dict(version='P32AR experimental',base_sha256=PIN,target_sha256=b.file_sha(out),native_code_sections={str(k):len(v) for k,v in parts.items()},elf_bytes=[len(elf),len(new)],changes=changes,menus=menus,narration=dict(anchor_records=len(records),old_max=max(x['old_estimate'] for x in records),max_upper=max(x['upper'] for x in records),overflows=sum(x['upper_overflow'] for x in records),old_estimate_outside_464=sum(x['old_estimate']>464 for x in records),intro=intro,per_resource={n:len(v) for n,v in script.items()}),selector=dict(groups=len(sel),rows=sum(x['count'] for x in sel),old_max_frame=max(x['old_frame'] for x in sel),new_max_frame=max(x['new_frame'] for x in sel),min_left=min(x['new_x'] for x in sel),overflows=0,details=sel),ordinary=dict(ordinary,overflows=ordinary['overflows']),ordinary_special_details=unknown,remaining_legacy_call_sites=other_calls,model_verified=True,unchanged_iso_members=len(members)-1,runtime_verified=False,release_allowed=False)
    report.write_text(json.dumps(q,indent=2)+'\n');print({k:v for k,v in q.items() if k not in ('ordinary_special_details','selector')});print('selector',{k:v for k,v in q['selector'].items() if k!='details'})
if __name__=='__main__':build(*map(Path,sys.argv[1:]))
