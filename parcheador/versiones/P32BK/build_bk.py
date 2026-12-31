#!/usr/bin/env python3
"""P32BK reconstructed, from authenticated JP ISO and P32BJ xdelta only."""
import sys,struct,hashlib,json,re,csv
from pathlib import Path
from collections import Counter
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'P32BJ'))
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'bj'))
from build_bj import *
BJ='39a1915adf39ccc62c43f0bd9094b20f96a99808394b4f67b690beae934f6a1d'
ELF_BJ='fbf581fa98b40cfa0f542eafa0d80c3e8d991e033ce51b90647c2de65a3a9479'
EX='áéíóúÁÉÍÓÚñÑüÜ¿¡«»'
SYMBOLS='!()%&*+/:;=?<>]'
MAP={ord(c):chr(ord(c)+0xfee0).encode('cp932')[1] for c in SYMBOLS}
def enc_es(s):return b''.join(bytes((240,64+EX.index(c))) if c in EX else c.encode('ascii') for c in s)
def dec_es(b):
 return re.sub(b'\xf0[\x40-\x51]',lambda m:EX[m[0][1]-64].encode('utf8'),b).decode('utf8','replace')
def I(op,rs,rt,n):return (op<<26)|(rs<<21)|(rt<<16)|(n&65535)
def R(rs,rt,rd,f):return (rs<<21)|(rt<<16)|(rd<<11)|f
def J(p):return 0x08000000|((BASE+p)>>2&0x3ffffff)
def branch(op,rs,rt,pc,to):
 assert (to-pc-4)%4==0
 n=(to-pc-4)//4;assert -32768<=n<32768;return I(op,rs,rt,n)
def ptrpair(addr,r):return I(15,0,r,(addr+0x8000)>>16),I(9,r,r,addr)
# Measured bounds are from the corresponding native caller, not a universal
# byte count: source labels, their consuming lui/addiu, and right limit.
LABELS=[
 ('Purif. máxima','Purificación máxima',786092,389864,389884,200),
 ('Bajas enem.','Bajas enemigas',786136,390084,390104,200),
 ('Nivel máx.','Nivel máximo',786152,390180,390200,200),
 ('Obj. obtenidos%','Objetos obtenidos (%)',786164,390276,390296,200),
 ('Visitas M. osc.','Visitas al Mundo Oscuro',786188,390372,390392,200),
 ('Estrato M. osc. max','Estrato máximo del Mundo Oscuro',786204,390468,390488,200),
 ('Efecto elem.','Efecto elemental',784296,335328,335352,102),
 ('Prier Señora Dem.','Prier Señora Demonio',793392,614680,614700,165),
 ('Obj. de recompensa','Objetos de recompensa',795228,629552,629568,206),
 ('Purif.','Purificación',794016,627156,627200,159),
 ('Puerta M. osc.','Puerta del Mundo Oscuro',794024,627416,627440,159),
 ('Índ. osc.','Índice oscuro',794040,627456,627476,159),
 ('Ir: Prueba div.','Ir: Prueba divina',793944,626496,626508,214),
]
def cpu(e,start,rr,ram,stop,limit=100000):
 """Execute actual integer MIPS instructions and delay slots, no host width shortcut."""
 mask=0xffffffff;r=[0]*32
 for k,v in rr.items():r[k]=v&mask
 def load(a,n):
  if BASE<=a and a+n<=BASE+len(e):return int.from_bytes(e[a-BASE:a-BASE+n],'little')
  return sum(ram.get(a+i,0)<<(8*i) for i in range(n))
 def write(a,n,v):
  for i in range(n):ram[a+i]=(v>>(8*i))&255
 def signed(v):return v if v<0x80000000 else v-0x100000000
 def simple(w):
  op=w>>26;s=w>>21&31;t=w>>16&31;d=w>>11&31;sa=w>>6&31;f=w&63;imm=w&65535;si=imm if imm<32768 else imm-65536
  if not w:return
  if op==0:
   if f==0:r[d]=r[t]<<sa
   elif f==2:r[d]=r[t]>>sa
   elif f==3:r[d]=signed(r[t])>>sa
   elif f==6:r[d]=r[t]>>(r[s]&31)
   elif f in (32,33):r[d]=r[s]+r[t]
   elif f in (34,35):r[d]=r[s]-r[t]
   elif f==36:r[d]=r[s]&r[t]
   elif f==37:r[d]=r[s]|r[t]
   elif f==38:r[d]=r[s]^r[t]
   elif f==42:r[d]=int(signed(r[s])<signed(r[t]))
   elif f==43:r[d]=int(r[s]<r[t])
   elif f==10:
    if not r[t]:r[d]=r[s]
   elif f==11:
    if r[t]:r[d]=r[s]
   else:raise ValueError(('special',hex(w)))
  elif op in (8,9):r[t]=r[s]+si
  elif op==10:r[t]=int(signed(r[s])<si)
  elif op==11:r[t]=int(r[s]<(si&mask))
  elif op==12:r[t]=r[s]&imm
  elif op==13:r[t]=r[s]|imm
  elif op==14:r[t]=r[s]^imm
  elif op==15:r[t]=imm<<16
  elif op in (32,33,35,36,37):
   n={32:1,33:2,35:4,36:1,37:2}[op];v=load((r[s]+si)&mask,n)
   if op in (32,33) and v&(1<<(n*8-1)):v-=1<<(n*8)
   r[t]=v
  elif op in (40,41,43):write((r[s]+si)&mask,{40:1,41:2,43:4}[op],r[t])
  else:raise ValueError(('instruction',hex(w)))
  r[:]=[v&mask for v in r];r[0]=0
 pc=start
 for _ in range(limit):
  if pc in stop:return pc,r,ram
  w=read32(e,pc);op=w>>26;s=w>>21&31;t=w>>16&31;imm=w&65535;si=imm if imm<32768 else imm-65536
  if op in (2,3) or op==0 and w&63==8:
   dest=(w&0x3ffffff)*4-BASE if op in (2,3) else r[s]-BASE
   if op==3:r[31]=BASE+pc+8
   simple(read32(e,pc+4));pc=dest
  elif op in (4,5,6,7,20,21,22,23):
   x=op if op<20 else op-16
   take={4:r[s]==r[t],5:r[s]!=r[t],6:signed(r[s])<=0,7:signed(r[s])>0}[x]
   if op<20 or take:simple(read32(e,pc+4))
   pc=pc+4+4*si if take else pc+8
  else:simple(w);pc+=4
 raise ValueError(('instruction timeout',pc))
def measured(e,b,entry=3911444):
 p=0x09a00000;ram={p+i:v for i,v in enumerate(b+b'\0')}
 _,r,_=cpu(e,entry,{4:p,31:BASE+0x500000},ram,{0x500000})
 return r[2]
def patch_elf(e):
 assert sha(e)==ELF_BJ
 x=bytearray(e);ed=[]
 # Add exactly 4096 file-backed bytes at the end of the sole PT_LOAD.
 shoff=read32(x,32);assert shoff==3912996 and read32(x,68)==read32(x,72)==shoff-84
 x[shoff:shoff]=bytes(4096);w32(x,32,shoff+4096);w32(x,68,read32(x,68)+4096);w32(x,72,read32(x,72)+4096)
 for i in range(struct.unpack_from('<H',x,48)[0]):
  p=shoff+4096+i*40;off=read32(x,p+16)
  if off>=shoff:w32(x,p+16,off+4096)
 pos=shoff
 def alloc(b):
  nonlocal pos
  pos=(pos+3)&~3;p=pos;pos+=len(b);assert pos<=shoff+4096;x[p:p+len(b)]=b;return p
 def code(ws):return alloc(struct.pack('<%dI'%len(ws),*ws))
 def word(p,v,tag):
  old=read32(x,p);w32(x,p,v);ed.append(dict(offset=p,old=f'{old:08x}',new=f'{v:08x}',type=tag))
 table=alloc(bytes(MAP.get(c,0) for c in range(33,94)))
 # draw hook before original fallback; only font 8 / size14.
 draw=(pos+3)&~3
 # t0 = 8/14 guard, t1 = symbol lookup; original fallback preserves v0.
 a=[I(9,0,8,8),0,I(9,0,8,14),0,I(9,17,9,-33),I(11,9,8,61),0,0,
    I(15,0,8,(BASE+table+0x8000)>>16),I(9,8,8,BASE+table),R(8,9,8,33),I(36,8,9,0),0,0,
    I(9,0,17,129),R(9,0,16,33),J(361472),0,J(3899200),0]
 for i,op,rs,rt in [(1,5,23,8),(3,5,30,8),(6,4,8,0),(12,4,9,0)]:a[i]=branch(op,rs,rt,draw+4*i,draw+18*4)
 assert code(a)==draw;word(361452,J(draw),'native_ascii_draw')
 # width hook after digits and before old colon/period handling. All mapped
 # symbols use the exact same CP932 path as their existing 2-byte form.
 wid=(pos+3)&~3
 a=[I(9,9,13,-33),I(11,13,14,61),0,0,I(15,0,14,(BASE+table+0x8000)>>16),I(9,14,14,BASE+table),R(14,13,14,33),I(36,14,10,0),0,0,I(9,0,9,129),J(3911732),0,J(3911568),I(9,0,13,46)]
 for i,rs in [(2,14),(8,10)]:a[i]=branch(4,rs,0,wid+4*i,wid+13*4)
 assert code(a)==wid;word(3911564,J(wid),'native_ascii_width')
 # original next word was a branch, must replace the delay slot; the
 # trampoline resumes at a copied branch block for '.' and other symbols.
 word(3911568,0,'native_ascii_width')
 # Replace fallback destination above with equivalent original period branch.
 fallback=(pos+3)&~3
 a=[I(9,0,13,46),branch(4,9,13,fallback+4,3901316),I(9,0,11,3),J(3911576),0]
 assert code(a)==fallback;word(wid+13*4,J(fallback),'width_original_fallback')
 # vertical adjustment: earlier common draw route had -2 px for uppercase
 # accents and Ñ/Ü. Change only five acute capitals to -1, preserving Ñ/Ü.
 vert=code([I(11,8,9,5),I(35,4,8,8),R(8,9,8,33),I(9,8,8,-2),I(43,4,8,8),J(3912120),0])
 word(3912108,J(vert),'acute_y_plus_one');word(3912112,0,'acute_y_plus_one')
 # 3912116 is skipped, and retained unchanged.
 # Relocate each expanded label; verify original pointer pair (no table overwrite).
 labs=[]
 for old,new,p,h,l,budget in LABELS:
  ob=enc_es(old)+b'\0';nb=enc_es(new)+b'\0';assert e[p:p+len(ob)]==ob,(old,p)
  hi,lo=read32(e,h),read32(e,l);r=(hi>>16)&31;assert (hi,lo)==ptrpair(BASE+p,r),(old,h,l,hex(hi),hex(lo))
  dest=alloc(nb);a,b=ptrpair(BASE+dest,r);word(h,a,'label_pointer');word(l,b,'label_pointer')
  w=measured(x,nb[:-1]);assert w<=budget,(old,new,w,budget)
  labs.append(dict(old=old,new=new,source=p,destination=dest,high=h,low=l,width=w,budget=budget,bytes_needed=len(nb),status='ampliada'))
 return bytes(x),ed,labs,dict(draw=draw,width=wid,vertical=vert,table=table,added_load_bytes=4096)
# deterministic editorial decisions by event/run identifier, with literal
# prefix assertions against P32BJ. Context continuations and nonverbal
# reactions remain untouched.
def decisions(k,i,j):
 if k in {'talk15_jp.dat','talk16_jp.dat','talk17_jp.dat','talk18_jp.dat'}:
  if (i,j)==(242,3):return [('Así que','¡Así que')]
  if (i,j) in [(395,4),(396,3)]:return [('¿Y si','¡¿Y si')]
 return {
 ('talk05_jp.dat',1017,100):[('Gracias a él','¡Gracias a él')],
 ('talk04_jp.dat',1019,286):[('40!','¡40!'),('50!','¡50!'),('60!','¡60!')],
 ('talk12_jp.dat',1015,31):[('Comunícate','¡Comunícate')],
 ('talk12_jp.dat',1015,79):[('Lo que vi','¡Lo que vi')],
 ('talk12_jp.dat',1015,89):[('Y odié','¡Y odié')],
 ('talk12_jp.dat',1017,360):[('Si usted','¡Si usted')],
 ('talk12_jp.dat',1009,215):[('¡¡Miaaaau','¡¿Miaaaau')],
 ('talk01_jp.dat',1026,27):[('¡El «Gran','¿El «Gran')],
 }.get((k,i,j),[])
def patched_pages(r,ds,w):
 pp=[[q for q in pg] for pg in r['pages']]
 for old,new in ds:
  # Retain encoded glyphs and row boundaries; modify solely the new opening
  # sign, or replace an opening sign of the wrong class.
  found=[]
  for a,pg in enumerate(pp):
   for b,row in enumerate(pg):
    # codepoint positions are mapped against original 2-byte units.
    for c in range(0,len(row),2):
     if text(row[c:]).startswith(old):found.append((a,b,c))
  assert len(found)==1,(old,found)
  a,b,c=found[0];row=pp[a][b]
  if new[1:]==old:row=row[:c]+enc_es(new[0])+row[c:]
  elif new[1:]==old[1:]:row=row[:c]+enc_es(new[0])+row[c+2:]
  elif new[0]==old[0] and new[2:]==old[2:]:row=row[:c+2]+enc_es(new[1])+row[c+4:]
  else:raise ValueError((old,new))
  pp[a][b]=row
 for a,(pg,ctx) in enumerate(zip(pp,r['ctx'])):
  if any(len(q)>256 or w(q)>b for q,b in zip(pg,cap(ctx,len(pg)))):
   planrows=plan(split(SPACE.join(pg)),w,cap(ctx,len(pg)),len(pg),len(pg))
   assert planrows is not None;pp[a]=list(planrows)
 return pp
def patch_talk(name,raw,w):
 m,ev=events(raw);ed=[];journal=[]
 for i,one in enumerate(ev):
  for j,r in enumerate(event_runs(raw,one)):
   ds=decisions(name,i,j)
   if not ds:continue
   assert r['kind']=='r';pp=patched_pages(r,ds,w)
   ed.append((r['a'],r['z'],payload(pp)));journal.append(dict(resource=name,event=i,run=j,sign_groups=len(ds)))
 if not ed:return raw,[]
 o,_=replace(raw,ed);nm,ne=events(o);assert m['n']==nm['n'];assert len(ev)==len(ne)
 assert all(raw[12+32*i:40+32*i]==o[12+32*i:40+32*i] for i in range(m['n']))
 assert [r['raw'] for r in m['strings'] if r.get('choice')]==[r['raw'] for r in nm['strings'] if r.get('choice')]
 for a,b in zip(ev,ne):assert sig(event_runs(raw,a))==sig(event_runs(o,b))
 return o,journal
def main(jp,bj,packer,out):
 out.mkdir(parents=True,exist_ok=True);src=jp.read_bytes();d=bj.read_bytes();assert sha(src)==JP and sha(d)==BJ
 ww=list(windows(d));sp=[r for *_,rs in ww for r in rs];f=get_iso_records(d,sp)
 def req(a,n):
  z,h=exact(d,sp,a,n);z=bytearray(z)
  for p,q,s in h:z[p-a:q-a]=src[s:s+q-p]
  return bytes(z)
 e=req(*f[EB][:2]);ne,elog,labs,hooks=patch_elf(e)
 a,n,rec=f[EB];edits=[(a,ne),(rec+10,struct.pack('<I',len(ne))+struct.pack('>I',len(ne)))]
 assert a+len(ne)<=min(v[0] for v in f.values() if v[0]>a)
 oldstart=req(*f[ST][:2]);st=start_members(oldstart);wid=Width(ne,st);mods={};journal=[];aud={}
 def process(k,r):
  z,j=patch_talk(k,r,wid);before=reverify(r,wid);after=reverify(z,wid)
  assert after['overflow']<=before['overflow'] and before['unmeasured']==after['unmeasured'];journal.extend(j);aud[k]=dict(before=before,after=after)
  return z
 for k,r in st.items():
  if k.startswith('talk'):
   z=process(k,r)
   if z!=r:mods[k]=z
 if mods:
  nz=pack_start(oldstart,mods,packer,out,'start');p,z,rec=f[ST];assert len(nz)<=ww[-1][2]+ww[-1][3]-p
  edits.extend([(p,nz.ljust(max(z,len(nz)),b'\0')),(rec+10,struct.pack('<I',len(nz))+struct.pack('>I',len(nz)))])
 a,n,_=f[SP];head=req(a,16+44*read32(req(a,16),12));N=read32(head,12)
 for i in range(N):
  nm,o,z,u=struct.unpack_from('<32sIII',head,16+44*i);k=nm.split(b'\0')[0].decode()
  if not k.startswith('talk'):continue
  r=req(a+o,z);new=process(k,r)
  if new!=r:
   following=read32(head,16+44*(i+1)+32) if i+1<N else n;assert o+len(new)<=following
   edits.extend([(a+o,new),(a+16+44*i+36,struct.pack('<I',len(new)))])
 edits.sort();assert all(p+len(v)<=q for (p,v),(q,_) in zip(edits,edits[1:]))
 nd,changed=overlay(d,ww,edits)
 oldpath=out/'base.tmp';newpath=out/'target.tmp'
 for data,path in ((d,oldpath),(nd,newpath)):
  with path.open('wb') as h:
   for z in decode_delta(data,src):h.write(z)
 del src
 with oldpath.open('rb') as old,newpath.open('rb') as new:
  p=0
  for a,v in edits:
   while p<a:
    l=min(a-p,1024*1024);assert old.read(l)==new.read(l);p+=l
   old.read(len(v));assert new.read(len(v))==v;p+=len(v)
  while z:=old.read(1024*1024):assert z==new.read(len(z));p+=len(z)
  assert not new.read(1)
 with newpath.open('rb') as h:target=hashlib.file_digest(h,'sha256').hexdigest()
 assert oldpath.stat().st_size==newpath.stat().st_size==p
 oldpath.unlink();newpath.unlink()
 patch=out/'LaPucelle_P32BK_JP_ES_Experimental.xdelta';patch.write_bytes(nd)
 result=dict(version='P32BK reconstruida experimental',source_sha256=JP,base_patch_sha256=BJ,patch_sha256=sha(nd),target_sha256=target,verified_full_iso_bytes=p,modified_windows=changed,iso_only=True,byte_identical_outside_overlays=True,labels=labs,mips_edits=elog,hooks=hooks,punctuation=journal,width_audit=aud,runtime_verified=False)
 (out/'QA_P32BK.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
 print('OK',result['patch_sha256'],len(journal),sum(x['sign_groups'] for x in journal),labs,flush=True)
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
