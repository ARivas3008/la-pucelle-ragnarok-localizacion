#!/usr/bin/env python3
"""P32BH. Compose verified P32BG with A09AT accent rendering and Spanish metadata.
No ISO or game resources are bundled; requires user-provided BG, A09AT and PARAM.SFO.
"""
from pathlib import Path
import hashlib,struct,json,collections,sys,zipfile,zlib,ctypes,ctypes.util
from vcdiff import windows,exact,enc
BG='39aa8cce656537a39d38da1fe81bffa03489ed9520e04f042d55ac1e3b4ba26e'
DONOR='8328ffc85ba52788fe8d388cf1f2b42f67a6317ccb86549f746b18d2dfc1580c'
JP='304b5dc4c51b06abed312c2215215a55ec20326dea4adfd960f913790fd1dfc1'
SFO='cf6afa67916e96850cb88b00211316b04e826186d2e7666ac7231dcbcacc8bf6'
ELF='4d17ca6180091eff686c522fe9c2aabc4600c0bce126d5389465bb551ecb43c8'
RAR='4d754226e1b10468454161171b13ad2b7f3c91ea9ffa504c8e0d837237be229c'
TITLE='La Pucelle: Ragnarok (Español)'
BASE=0x08804000-84
ACCENTS='áéíóúÁÉÍÓÚñÑüÜ'
EXTRAS=ACCENTS+'¿¡«»'
CHAPTERS=['El oficio de exorcista','La promesa de antaño','Prier y Alouette','Aparece un monstruo gigante','¡Oh, cabello!','La partida','Danza en el cielo','Rumbo a la tierra legendaria','Los recuerdos de Fátima','El Príncipe de las Tinieblas','La Santa de la Luz','Y así, hacia la leyenda']
DARK=['El nacimiento del Rey Demonio','Fragmentos del corazón','Lo que surge de la desesperación','La Santa Madre de las Tinieblas']
def sha(x):return hashlib.sha256(x).hexdigest()
def read32(x,p):return struct.unpack_from('<I',x,p)[0]
def w32(x,p,v):struct.pack_into('<I',x,p,v)
def fixed(x,p,n,s):
 z=s.encode('utf8')+b'\0';assert len(z)<=n
 x[p:p+n]=z.ljust(n,b'\0')
def parse_sfo(s):
 assert s[:8]==b'\0PSF\1\1\0\0';ks,ds,n=struct.unpack_from('<III',s,8);assert 20+16*n<=ks<=ds<=len(s)
 out={}
 for i in range(n):
  a=20+16*i;k,fmt,l,m,o=struct.unpack_from('<HHIII',s,a)
  key=s[ks+k:s.index(0,ks+k)].decode('ascii');assert key not in out and 0<l<=m and ds+o+m<=len(s)
  out[key]=(a,fmt,l,m,ds+o,s[ds+o:ds+o+l])
 return out
def title_sfo(s,title,disc):
 info=parse_sfo(s);assert info['DISC_ID'][-1]==disc.encode()+b'\0'
 a,fmt,l,m,p,old=info['TITLE'];assert fmt==0x204 and old.endswith(b'\0')
 q=bytearray(s);v=title.encode('utf8')+b'\0';assert len(v)<=m
 w32(q,a+4,len(v));q[p:p+m]=v.ljust(m,b'\0')
 new=parse_sfo(q);assert new['TITLE'][-1]==v and {k:v for k,v in info.items() if k!='TITLE'}=={k:v for k,v in new.items() if k!='TITLE'}
 assert all(x==y or a+4<=i<a+8 or p<=i<p+m for i,(x,y) in enumerate(zip(s,q)))
 return bytes(q)
def get_members(d,sp):
 def req(a,n):
  v,h=exact(d,sp,a,n);assert not h
  return v
 p=req(16*2048,2048);assert p[:7]==b'\x01CD001\x01'
 def walk(lba,n,prefix):
  data=req(lba*2048,n);i=0
  while i<len(data):
   a=data[i]
   if not a:i=(i//2048+1)*2048;continue
   r=data[i:i+a];i+=a;k=r[33:33+r[32]]
   if k in (b'\0',b'\1'):continue
   k=prefix+k.decode().split(';')[0];o=read32(r,2)*2048;z=read32(r,10)
   if r[25]&2:yield from walk(o//2048,z,k+'/')
   else:yield k,(o,z)
 return dict(walk(read32(p,158),read32(p,166),''))
def donor_info(d):
 assert sha(d)==DONOR
 sp=[s for *_,p in windows(d) for s in p]
 elf,h=exact(d,sp,0x33341800,0x392800+16733*128);assert not h and sha(elf)=='9038ea84cc5d1a99ee2f5d7eb5efe703f3cfd38fbb825afabac3596501fa8c66'
 def adv(c):
  k=0x40+ACCENTS.index(c)+64
  return (elf[0x10e3a4+k//2]>>(4*(k%2)))&15
 return elf,{c:adv(c) for c in ACCENTS}
def patch_elf(e,adv):
 assert sha(e)==ELF
 a=bytearray(e);allowed=set()
 def setb(p,v):
  a[p:p+len(v)]=v;allowed.update(range(p,p+len(v)))
 def word(p,old,new):
  assert read32(e,p)==old,(hex(p),hex(read32(e,p)))
  setb(p,struct.pack('<I',new))
 # The early F0 glyph path used a second RC-era table. Point it at the
 # same native two-byte bearing/advance used by the F0 width routine.
 # For the 14px proportional path, zero the extra origin pixel on wide
 # glyphs: both ASCII and F0 use x = pen - left bearing, as donor.
 for c,expected in adv.items():
  i=ACCENTS.index(c);assert e[3902368+2*i:3902370+2*i]==bytes([0,expected])
 word(3900664,0x3508c4c8,0x3508cb4c)
 word(3901184,0x256b0001,0)
 # Old table is kept for binary compatibility; it is no longer selected.
 # Preserve caller guard, kerning matrix, non-native sizes, and F0 mapping.
 # Save metadata is UTF-8, not the internal game F0 encoding.
 assert e[0xd1c44:e.index(0,0xd1c44)].decode()=='ラ・ピュセル†ラグナロック'
 assert e[0xd1c6c:0xd1c70]==struct.pack('<I',BASE+0xd1c44)
 assert e[0xd1c70:0xd1c80]==b'=== No Data ===\0'
 z=bytearray(40);fixed(z,0,40,TITLE);setb(0xd1c44,z)
 z=bytearray(16);fixed(z,0,16,'== Sin datos ==');setb(0xd1c70,z)
 # The 19 pointers are the chapter names, completion, blank, and end
 # state. Use the established graphic titles from P32H exactly; repack
 # aligned strings into the same 664-byte bounded region, no size shifts.
 oldpos=[read32(e,0xd1f1c+4*i)-BASE for i in range(19)]
 assert oldpos==[0xd1c84,0xd1cb8,0xd1ce0,0xd1d10,0xd1d34,0xd1d5c,0xd1d78,0xd1da0,0xd1dd0,0xd1dfc,0xd1e1c,0xd1e3c,0xd1e64,0xd1e80,0xd1e84,0xd1ea4,0xd1ecc,0xd1efc,0xd1e64]
 refs={}
 for x in set(oldpos):
  ptr=struct.pack('<I',BASE+x);loc=[];p=0
  while (i:=e.find(ptr,p))>=0:loc.append(i);p=i+4
  assert loc==[0xd1f1c+4*i for i,v in enumerate(oldpos) if v==x]
  refs[x]=loc
 # Verify no direct immediate construction to an old title from original code.
 lows={((x+BASE)&65535) for x in oldpos}
 for p in range(84,0xb0000,4):
  w=read32(e,p)
  if w>>26 not in (9,13) or w&65535 not in lows:continue
  rs=w>>21&31
  for at in range(max(84,p-64),p,4):
   v=read32(e,at)
   assert not (v>>26==15 and v>>16&31==rs and v&65535==0x88d),'direct chapter pointer'
 vals=[f'Capítulo {i+1}: {s}' for i,s in enumerate(CHAPTERS[:-1])]+['Capítulo final: '+CHAPTERS[-1],'Partida completada','']+[f'Capítulo {i+1}: {s}' for i,s in enumerate(DARK)]
 buf=bytearray();newpos=[]
 for s in vals:
  newpos.append(0xd1c84+len(buf));v=s.encode('utf8')+b'\0';buf+=v.ljust((len(v)+3)//4*4,b'\0')
 assert len(buf)<=0xd1f1c-0xd1c84
 setb(0xd1c84,buf.ljust(0xd1f1c-0xd1c84,b'\0'))
 ptrs=newpos+[newpos[12]];setb(0xd1f1c,struct.pack('<19I',*(BASE+x for x in ptrs)))
 for i,s in enumerate(vals+['Partida completada']):
  p=read32(a,0xd1f1c+4*i)-BASE;assert a[p:a.index(0,p)].decode()==s
 assert a[0xd1f68:0xd1fc8]==e[0xd1f68:0xd1fc8],'guardar formato de nivel/tiempo'
 assert len(a)==len(e) and all(x==y or i in allowed for i,(x,y) in enumerate(zip(e,a)))
 return bytes(a),{'save_titles':vals[:12]+vals[14:],'save_clear':'Partida completada','save_title':TITLE,'savedata_buffer_used':len(buf),'savedata_buffer_capacity':664,'old_accent_advance_I':e[3900700+2*7+1],'new_accent_advance_I':adv['Í'],'changed_elf_bytes':sum(x!=y for x,y in zip(e,a))}
# Compose independent source windows; preserve every span outside exact
# intervals, including COPY source addresses (no reconstruction of JP audio).
def seg(d,t,n,o,s,a,z):
 assert t<=a<z<=t+n
 if o is None:return (19,z-a,s+a-t)
 if o<0:return (0,z-a,d[-o-1:-o])
 return (1,z-a,d[o+a-t:o+z-t])
def encode_window(segs):
 src=[(v,n) for op,n,v in segs if op==19];base=min((v for v,n in src),default=0);end=max((v+n for v,n in src),default=0)
 ds=bytearray();ins=bytearray();ads=bytearray();target=0
 for op,n,v in segs:
  assert n>0;target+=n;ins+=bytes([op])+enc(n)
  if op==19:ads+=enc(v-base)
  elif op==1:assert len(v)==n;ds+=v
  else:assert len(v)==1;ds+=v
 delta=enc(target)+b'\0'+enc(len(ds))+enc(len(ins))+enc(len(ads))+ds+ins+ads
 return (b'\1'+enc(end-base)+enc(base) if src else b'\0')+enc(len(delta))+delta
def overlay(d,ww,edits):
 ed=sorted(edits);assert all(a+len(v)<=b for (a,v),(b,_) in zip(ed,ed[1:]))
 out=bytearray(d[:5]);changed=0;seen=0
 for beg,end,t,n,sp in ww:
  mods=[(a,v) for a,v in ed if a<t+n and a+len(v)>t]
  if not mods:out+=d[beg:end];continue
  changed+=1;segs=[]
  for p,l,o,s in sp:
   pos=p
   for a,v in mods:
    lo=max(p,a);hi=min(p+l,a+len(v))
    if lo>=hi:continue
    if pos<lo:segs.append(seg(d,p,l,o,s,pos,lo))
    segs.append((1,hi-lo,v[lo-a:hi-a]));seen+=hi-lo;pos=hi
   if pos<p+l:segs.append(seg(d,p,l,o,s,pos,p+l))
  out+=encode_window(segs)
 assert seen==sum(len(v) for _,v in ed)
 return bytes(out),changed
def compare_symbolic(d,new,w1,w2,edits):
 # Independent reparse: same target extent and all non-overlay bytes
 # or original-source addresses remain identical. RUNs and ADDs can differ
 # in representation, but not decoded literal values.
 assert len(w1)==len(w2)
 ncopy=nlit=nedit=0
 for x,y in zip(w1,w2):
  assert x[2:4]==y[2:4]
  if d[x[0]:x[1]]==new[y[0]:y[1]]:
   ncopy+=x[3];continue
  aa=x[-1];bb=y[-1];i=j=0
  while i<len(aa) and j<len(bb):
   a=aa[i];b=bb[j];p=max(a[0],b[0]);z=min(a[0]+a[1],b[0]+b[1]);assert p<z
   breaks={p,z}
   for o,v in edits:
    if p<o<z:breaks.add(o)
    if p<o+len(v)<z:breaks.add(o+len(v))
   bk=sorted(breaks)
   for l,r in zip(bk,bk[1:]):
    match=[(o,v) for o,v in edits if o<=l and r<=o+len(v)]
    v2=seg(new,*b,l,r)
    if match:
     o,v=match[0];assert v2[0]==1 and v2[2]==v[l-o:r-o];nedit+=r-l
    else:
     v1=seg(d,*a,l,r)
     if v1[0]==19 or v2[0]==19:assert v1==v2
     else:assert (v1[2]*v1[1] if v1[0]==0 else v1[2])==(v2[2]*v2[1] if v2[0]==0 else v2[2])
     nlit+=r-l
   if z==a[0]+a[1]:i+=1
   if z==b[0]+b[1]:j+=1
  assert i==len(aa) and j==len(bb)
 assert nedit==sum(len(v) for _,v in edits) and ncopy+nlit+nedit==w1[-1][2]+w1[-1][3]
 return dict(unchanged_window_bytes=ncopy,unchanged_split_window_bytes=nlit,verified_overlay_bytes=nedit)
def read_rar_store(r):
 assert r[:7]==b'Rar!\x1a\x07\x00';pos=7;files={}
 while pos<len(r):
  crc,typ,flags,sz=struct.unpack_from('<HBHH',r,pos);head=r[pos+2:pos+sz];assert zlib.crc32(head)&65535==crc
  if typ==0x74:
   n,u,os,crc,tm,ver,method,nm,attr=struct.unpack_from('<IIBIIBBHI',r,pos+7)
   assert n==u and method==0x30
   k=r[pos+32:pos+32+nm].decode();v=r[pos+sz:pos+sz+n];assert zlib.crc32(v)==crc and k not in files
   files[k]=v;pos+=sz+n
  else:pos+=sz
 assert pos==len(r)
 return files
def rar_store(files):
 def head(t,f,body):
  h=struct.pack('<BHH',t,f,7+len(body))+body;return struct.pack('<H',zlib.crc32(h)&65535)+h
 out=bytearray(b'Rar!\x1a\x07\x00'+head(0x73,0,struct.pack('<HI',0,0)))
 for k,v in sorted(files.items()):
  n=k.encode();r=struct.pack('<IIBIIBBHI',len(v),len(v),3,zlib.crc32(v),0x5d9c0000,20,0x30,len(n),0o100644)+n
  out+=head(0x74,0x8000,r)+v
 out+=head(0x7b,0,b'');return bytes(out)
def main(bg,donor,sf,rar,output):
 output.mkdir(exist_ok=True,parents=True);d=bg.read_bytes();assert sha(d)==BG
 w=list(windows(d));sp=[s for *_,p in w for s in p];fs=get_members(d,sp)
 ep,en=fs['PSP_GAME/SYSDIR/EBOOT.BIN'];pp,pn=fs['PSP_GAME/PARAM.SFO']
 assert (ep,en,pp,pn)==(0x2ab8e800,3914656,0x6ba0000,560)
 elf,h=exact(d,sp,ep,en);assert not h
 sfo,h=exact(d,sp,pp,pn);assert h==[(pp,pp+pn,pp)],'untouched JP source SFO'
 sfo=sf.read_bytes();assert len(sfo)==pn and sha(sfo)==SFO and parse_sfo(sfo)['TITLE'][-1].decode('utf8').rstrip('\0')=='ラ・ピュセル†ラグナロック'
 de,adv=donor_info(donor.read_bytes());newelf,q=patch_elf(elf,adv);newsfo=title_sfo(sfo,TITLE,'NPJH50201')
 # Overlay only actual changed byte ranges, except SFO which is exactly
 # the user-provided 560-byte source member. No other game file replaced.
 edits=[(ep,newelf),(pp,newsfo)]
 out,c=overlay(d,w,edits);nw=list(windows(out));nsp=[s for *_,p in nw for s in p]
 assert get_members(out,nsp)==fs and exact(out,nsp,ep,en)==(newelf,[]) and exact(out,nsp,pp,pn)==(newsfo,[])
 sym=compare_symbolic(d,out,w,nw,edits)
 patch=output/'LaPucelle_P32BH_JP_ES_Experimental.xdelta';patch.write_bytes(out)
 r=rar.read_bytes();assert sha(r)==RAR;files=read_rar_store(r);k='ULJS00244/PARAM.PBP';v=files[k]
 assert v[:4]==b'\0PBP';a,b=struct.unpack_from('<II',v,8)
 newp=v[:a]+title_sfo(v[a:b],'La Pucelle: Ragnarok - Contenido adicional (ES)','ULJS00244')+v[b:]
 target=files|{k:newp};assert len([x for x in target if x.endswith('.EDAT')])==4
 rr=rar_store(target);assert read_rar_store(rr)==target;dr=output/'LaPucelle_P32BH_DLC.rar';dr.write_bytes(rr)
 q.update(version='P32BH experimental',jp_source_sha256=JP,base_patch_sha256=BG,donor_patch_sha256=DONOR,input_sfo_sha256=SFO,iso_title=TITLE,disc_id='NPJH50201',disc_version='1.00',region_preserved=True,preserved_sfo_non_title_keys=12,new_sfo_sha256=sha(newsfo),patched_elf_sha256=sha(newelf),donor_accent_advances=adv,patch_sha256=sha(out),patch_bytes=len(out),target_bytes=nw[-1][2]+nw[-1][3],vcdiff_windows=len(nw),vcdiff_windows_reencoded=c,symbolic_iso_verification=sym,rar_sha256=sha(rr),rar_bytes=len(rr),identical_edat=4,dlc_title='La Pucelle: Ragnarok - Contenido adicional (ES)',dlc_compatible_id='ULJS00244',runtime_verified=False,full_iso_hash_verified=False,release_allowed=False)
 (output/'QA_P32BH.json').write_text(json.dumps(q,ensure_ascii=False,indent=2)+'\n')
 print(json.dumps(q,ensure_ascii=False,indent=2))
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
