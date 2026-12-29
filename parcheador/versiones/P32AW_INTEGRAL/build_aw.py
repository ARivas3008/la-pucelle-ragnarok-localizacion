#!/usr/bin/env python3
"""P32AW: native atlas corrections, JP-identity DLC synchronization.
No game assets bundled. Inputs: verified original JP, exact cumulative AU,
original DLC directory, exact AI DLC directory and user-corrected SYS6 PNG.
"""
import sys,struct,json,collections,hashlib,shutil,subprocess,re,zlib,unicodedata
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import binary_dilation,distance_transform_edt
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'P32AU_HUD'))
import build_au as A
F=A.F;t=A.t;U=A.N.N.unpack;P=A.N.N.pack;req=A.req
sha=lambda b:hashlib.sha256(b).hexdigest()
PIN='dd2e46a56fa6ccccb5b727bb9fee38d3fa60924ca67a3aeb045b666d9ee35cd3'
JPPIN=A.JP
def bb(mask):
 y,x=np.where(mask);return (int(x.min()),int(y.min()),int(x.max()+1),int(y.max()+1))
def savepreview(r,pal,p):
 Image.fromarray(pal[r],'RGBA').resize((r.shape[1]*3,r.shape[0]*3),Image.Resampling.NEAREST).save(p)
def sys6(au,jp,png,scratch):
 # Preserve the user's already edited stats (native equivalent in AU), and
 # replace just JP label cells. Full cells clear prior Spanish glyph tails.
 raw=au['sys6.txp'];orig=jp['sys6.txp'];p=U(raw,256,256,1040,8);before=p.copy()
 q=U(orig,256,256,1040,8);pal=np.frombuffer(raw[16:1040],np.uint8).reshape(256,4)
 src=np.asarray(Image.open(png).convert('RGBA'));assert src.shape==(256,256,4)
 assert A.b.file_sha(png)=='9b6f08fdc916fc35ef8f530c64a1a011ea3b70c488c14bae85becc4049347703'
 specs=[((7,67,58,82),(6,67,162,82),'Ef. atrib.'),
 ((201,30,251,45),(200,29,252,46),'Orientar'),
 ((44,140,109,155),(44,140,114,155),'Longitud:'),
 ((117,140,141,155),(114,140,157,155),'cas.'),
 ((160,140,199,155),(160,140,255,155),'Portal'),
 ((44,156,68,170),(44,156,73,170),'En'),
 ((76,156,158,170),(73,156,160,170),'turnos sale'),
 ((160,156,212,170),(160,156,255,170),'Corr. osc.')]
 specs += [((5,y,160,y+15),(5,y,160,y+15),label) for y,label in zip((172,190,208,226),('Tiene algo de interés','Duda si unirse al grupo','Parece querer unirse','Quiere unirse sí o sí'))]
 allowed=np.zeros(p.shape,bool)
 for (x,y,r,b),(xx,yy,rr,bb_),label in specs:
  white=140<=y<171
  # Use original indexed blank background (no compression artefacts).
  if white:p[yy:bb_,xx:rr]=135
  else:
   for j in range(yy,bb_):
    vals=q[j,xx:rr];rgb=pal[vals];good=vals[(rgb[:,:3].mean(1)>220)&(rgb[:,3]==255)]
    if len(good):p[j,xx:rr]=np.bincount(good,minlength=256).argmax()
    else:p[j,xx:rr]=q[j,xx:rr]
  pix=src[y:b,x:r];colors=pal.astype(np.int32)
  arr=pix.astype(np.int32);val=np.argmin(((arr[:,:,None,:]-colors[None,None,:,:])**2*[1,1,1,4]).sum(3),axis=2).astype(np.uint8)
  # New ink already uses exact native CLUT; ignore pale WebP background.
  ink=(pix[:,:,3]>0) if white else (pix[:,:,:3].mean(2)<218)
  target=p[y:b,x:r];target[ink]=val[ink]
  allowed[yy:bb_,xx:rr]=True
 # The inherited tiny PV stamp was actually fragmented. Preserve native P
 # from the original HP and form the V from its native yellow stroke pixels.
 stamp=np.full((10,16),135,np.uint8)
 stamp[1:9,:8]=q[245:253,7:15]
 v=np.zeros((9,8),bool)
 for row,(lo,hi) in enumerate([(1,6),(1,6),(1,6),(2,5),(2,5),(3,4),(3,4)],1):
  v[row,lo:lo+1]=True;v[row,hi:hi+1]=True
 edge=binary_dilation(v,structure=np.ones((3,3),bool))&~v
 vimg=np.full((9,8),135,np.uint8);vimg[edge]=7;vimg[v]=253
 stamp[:9,8:16]=vimg
 p[244:254,:16]=stamp;allowed[244:254,:16]=True
 # Preserve all top stats and ornament pixels.
 assert np.array_equal(p[~allowed],before[~allowed])
 dst=raw[:1040]+P(p,8);assert np.array_equal(U(dst,256,256,1040,8),p)
 savepreview(p,pal,scratch/'sys6_integrated.png')
 return dst,dict(labels=[x[2] for x in specs]+['PV standalone'],palette_preserved=True,outside_label_cells_unchanged=True,modified_pixels=int((p!=before).sum()))
def sys3(st,scratch):
 raw=st['sys3.txp'];p=U(raw,256,256,1040,4);old=p.copy();log=[]
 # Original banner texture is eight 30px row cells; the two split rows
 # have separate image rectangles. The DM sprite is outside the title slot.
 for x,y,r,h,txt in [(0,0,256,30,'TU TURNO'),(0,30,256,30,'TURNO RIVAL'),(0,60,211,30,'FIN DE LA PARTIDA'),(0,90,256,30,'INICIO DE FASE'),(0,120,256,30,'FASE SUPERADA'),(0,150,128,30,'VICTORIA'),(128,150,256,30,'EMPATE'),(0,180,128,30,'DERROTA'),(128,180,256,30,'¡COMBATE!')]:
  a=p[y:y+h,x:r].copy();before=bb(a!=0)
  if txt=='¡COMBATE!':
   # Move the intact inverted punctuation separately: its original
   # descender consumed the bottom margin and biased the optical center.
   for lo,hi in [(0,7),(7,r-x)]:
    k=a[:,lo:hi].copy();bx,by,br,bz=bb(k!=0);d=k[by:bz].copy();a[:,lo:hi]=0;ny=(h-len(d))//2;a[ny:ny+len(d),lo:hi]=d
  else:
   bx,by,br,bz=before;glyph=a[by:bz].copy();a[:]=0;ny=(h-len(glyph))//2;a[ny:ny+len(glyph)]=glyph
  p[y:y+h,x:r]=a;after=bb(a!=0);assert abs((after[1]+after[3])-h)<=1
  assert collections.Counter(a.flatten())==collections.Counter(old[y:y+h,x:r].flatten())
  log.append(dict(label=txt,rect=[x,y,r-x,h],before=list(before),after=list(after)))
 assert np.array_equal(p[210:],old[210:]);assert np.array_equal(p[60:90,211:],old[60:90,211:])
 dst=raw[:1040]+P(p,4);assert np.array_equal(U(dst,256,256,1040,4),p)
 savepreview(p,np.frombuffer(raw[16:1040],np.uint8).reshape(256,4),scratch/'sys3_centered.png')
 return dst,log
def sys7(st,scratch):
 raw=st['sys7.txp'];p=U(raw,128,64,80,4);before=p.copy();pal=np.frombuffer(raw[16:80],np.uint8).reshape(16,4)
 q=np.hstack((p[:32,:96],p[32:,:96]));old=q.copy()
 # Native serif donors from the supplied SYS4 title and the original
 # SYS7 capital R / exclamation; match lower-case body heights and tilt.
 f=U(st['sys4.txp'],256,256,1040,4)
 def font(x,y,z,b,accent=False):
  g=f[y:b,x:z].copy();g=np.where(g>=12,np.where(g>=14,15,14),0).astype(np.uint8)
  l,t,r,bt=bb(g!=0);g=g[t:bt,l:r]
  # native 11px x-height; keep proportions. Smaller source donors are
  # already in the intended body size.
  if g.shape[0]>11 and (b-y)>13 and not (x==76):
   h=11;g=np.asarray(Image.fromarray(g).resize((max(1,round(g.shape[1]*h/g.shape[0])),h),Image.Resampling.NEAREST))
  v=np.zeros((17,g.shape[1]+2),np.uint8);bottom=15
  for i,row in enumerate(g):
   yy=bottom-len(g)+1+i;dx=(15-yy)//5
   v[yy,dx:dx+len(row)]=row
  if accent:
   cx=v.shape[1]//2;v[2,cx+1:cx+3]=15;v[3,cx:cx+2]=15
  l,_,r,_=bb(v!=0);return v[:,l:r]
 def donor(x,z):
  k=q[7:24,x:z].copy();k[~np.isin(k,[14,15])]=0
  l,_,r,_=bb(k!=0);return k[:,l:r]
 R=donor(41,55);e=font(49,37,59,48);a=font(97,37,107,48);c=font(71,37,80,48)
 i=font(76,125,82,141);o=font(93,11,106,26,True);n=font(59,37,71,48);ex=donor(144,150)
 def line(gs):
  return np.concatenate([v for k,g in enumerate(gs) for v in ((np.zeros((17,1),np.uint8),g) if k else (g,))],axis=1)
 left=line([R,e,a,c]);right=line([c,i,o,n,ex,ex])
 # Keep every outer ornament, frame and unused seam pixel untouched.
 allowed=np.zeros(q.shape,bool);allowed[7:24,40:96]=1;allowed[7:24,98:156]=1
 # Restore the solid pale plate tone per row from native pixels.
 for yy in range(7,24):
  sample=q[yy,allowed[yy]&np.isin(q[yy],[8,9,10,11,12,13])]
  fill=int(np.median(sample)) if len(sample) else 12
  q[yy,allowed[yy]]=fill
 for g,x,z in [(left,40,96),(right,98,156)]:
  if g.shape[1]+2>z-x:
   g=np.asarray(Image.fromarray(g).resize((z-x-2,17),Image.Resampling.NEAREST))
  xx=x+(z-x-g.shape[1])//2
  core=np.zeros(q.shape,np.uint8);core[7:24,xx:xx+g.shape[1]]=g
  m=core!=0;edge=binary_dilation(m,structure=np.ones((3,3),bool))&~m&allowed
  q[edge]=2;q[m&allowed]=core[m&allowed]
 assert np.array_equal(q[~allowed],old[~allowed])
 p[:32,:96]=q[:,:96];p[32:,:96]=q[:,96:];dst=raw[:80]+P(p,4)
 assert np.array_equal(U(dst,128,64,80,4),p);savepreview(p,pal,scratch/'sys7_reaccion.png')
 return dst,dict(label='Reacción!!',method='native serif pixel donors, original CLUT/ornaments; lowercase a and acute derived from same glyphs',native_palette=True)
def groups(raw):
 n=struct.unpack_from('<I',raw)[0];o=16;out=[]
 for _ in range(n):
  ln,k=struct.unpack_from('<IH',raw,o);assert ln>=6 and o+ln<=len(raw)
  out.append((k,raw[o:o+ln]));o+=ln
 return raw[:16],out,raw[o:]
def sync_anm(j,a,d,old):
 _,jg,_=groups(j);_,ag,_=groups(a);h,dg,tail=groups(d);oh,og,ot=groups(old)
 assert len(jg)==len(ag) and len(dg)==len(og) and h==oh
 mapping={(k,b):nb for (k,b),(nk,nb) in zip(jg,ag) if k==nk and len(b)==len(nb)};n=0;out=[]
 for (k,b),(ok,ob) in zip(dg,og):
  assert k==ok
  v=mapping.get((k,b),ob);assert len(v)==len(ob);n+=v!=ob;out.append(v)
 return oh+b''.join(out)+ot,n
def sync_records(j,a,d,old,stride,newstride):
 assert (len(j)-8)//stride==(len(a)-8)//newstride==(len(d)-8)//stride==(len(old)-8)//newstride
 n=(len(j)-8)//stride;out=bytearray(old);count=0
 for i in range(n):
  jo=8+i*stride;ao=8+i*newstride
  if j[jo:jo+stride]==d[jo:jo+stride] and old[ao:ao+newstride]!=a[ao:ao+newstride]:
   out[ao:ao+newstride]=a[ao:ao+newstride];count+=1
 return bytes(out),count
def events(raw):
 m=A.b.talk.inspect(raw);off=m['offsets'];base=m['base'];out=[]
 for i,o in enumerate(off):
  head=raw[12+32*i:40+32*i];z=off[i+1] if i+1<len(off) else len(raw)-base
  out.append((head,raw[base+o:base+z]))
 return m,out
def sync_talk(j,a,d,old):
 jm,je=events(j);am,ae=events(a);dm,de=events(d);om,oe=events(old)
 assert [h for h,_ in je]==[h for h,_ in ae] and [h for h,_ in de]==[h for h,_ in oe]
 # Match the entire original Japanese event AND its header, not event index.
 mapping={}
 for (h,b),(ah,ab) in zip(je,ae):
  key=(h,b)
  if key in mapping and mapping[key]!=ab:mapping[key]=None
  else:mapping[key]=ab
 out=bytearray(old[:om['base']]);body=bytearray();count=common=0
 for i,((h,b),(oh,ob)) in enumerate(zip(de,oe)):
  v=mapping.get((h,b));common+=v is not None
  if v is None:v=ob
  count+=v!=ob;struct.pack_into('<I',out,8+32*i,len(body));body+=v
 out=bytes(out+body);m,e=events(out)
 assert [h for h,_ in e]==[h for h,_ in oe]
 for i,(h,b) in enumerate(de):
  if mapping.get((h,b)) is None:assert e[i]==oe[i]
 return out,dict(events=len(de),exact_JP_matches=common,changed_common_events=count,exclusive_or_different_preserved=len(de)-common)
def start_pack(old,mods,scratch,tag,packer):
 raw=F.decompress(old);st=t.start_members(raw);new=t.start_repack(raw,st,mods)
 assert t.start_members(new)=={n:t.padn(mods.get(n,v),16) for n,v in st.items()}
 path=scratch/(tag+'.raw');dest=scratch/(tag+'.lzs');path.write_bytes(new)
 subprocess.run([str(packer.resolve()),str(path),str(dest),old[:4].rstrip(b'\0').decode(),str(old[12])],check=True)
 v=dest.read_bytes();assert F.decompress(v)==new;path.unlink();dest.unlink();return v
def rar4(files,out):
 def head(typ,flags,body):
  r=struct.pack('<BHH',typ,flags,7+len(body))+body
  return struct.pack('<H',zlib.crc32(r)&65535)+r
 with out.open('wb') as f:
  f.write(b'Rar!\x1a\x07\x00');f.write(head(0x73,0,struct.pack('<HI',0,0)))
  for filename,path in files:
   n=filename.encode();data=path.read_bytes()
   r=struct.pack('<IIBIIBBHI',len(data),len(data),3,zlib.crc32(data),0x5d9c0000,20,0x30,len(n),0o100644)+n
   f.write(head(0x74,0x8000,r));f.write(data)
  f.write(head(0x7b,0,b''))
def build(base,jp,dlc_jp,dlc_ai,png,out,rar,qa,scratch,packer):
 assert A.b.file_sha(base)==PIN and A.b.file_sha(jp)==JPPIN
 scratch.mkdir(parents=True,exist_ok=True)
 j=F.extract(jp);st=F.extract(base);elf=F.member(base,'PSP_GAME/SYSDIR/EBOOT.BIN')
 mods={};report={}
 for name,fn in [('sys6.txp',lambda:sys6(st,j,png,scratch)),('sys3.txp',lambda:sys3(st,scratch)),('sys7.txp',lambda:sys7(st,scratch))]:
  mods[name],report[name]=fn()
 final=st|mods
 # Source-confirmed remaining capitalization variant of the same town.
 packname='PSP_GAME/USRDIR/SCRIPTPACK.DAT'
 oldpack=F.member(base,packname);sp=t.nis_members(oldpack)
 jpack=t.nis_members(F.member(jp,packname));tn='talk15_jp.dat'
 r=sp[tn];m=A.b.talk.inspect(r);jm=A.b.talk.inspect(jpack[tn])
 oldtext=A.A.wide('Pot-au-feu');newtext=A.A.wide('Pot-au-Feu')
 edits=[]
 for row in m['strings']:
  if oldtext in row['raw']:
   assert row['entry']==489 and any('ポトフ' in x['raw'].decode('cp932','ignore') for x in jm['strings'] if x['entry']==489)
   edits.append((row['offset']-1,row['end']+1,b'\x01'+row['raw'].replace(oldtext,newtext)+b'\0'))
 assert len(edits)==1
 rn,_=A.b.talk.replace(r,edits);_,_,over=A.aq.audit_stream(rn,A.aq.Width(elf,st));assert not over
 newpack=t.nis_repack(oldpack,{tn:rn});assert t.nis_members(newpack)==sp|{tn:rn}
 report['terminology']=dict(resource=tn,entry=489,japanese='ポトフ',before='Pot-au-feu',after='Pot-au-Feu')
 oldstart=F.member(base,'PSP_GAME/USRDIR/START_JP.LZS');new=start_pack(oldstart,mods,scratch,'iso',packer)
 members=A.b.members_iso(base);modfiles={'PSP_GAME/USRDIR/START_JP.LZS':new,packname:newpack};end=base.stat().st_size
 shutil.copyfile(base,out)
 with out.open('r+b') as f:
  for name,data in modfiles.items():
   at,size,rec=members[name]
   if len(data)>((size+2047)//2048)*2048:
    at=end;end+=((len(data)+2047)//2048)*2048;f.truncate(end);f.seek(rec+2);f.write(struct.pack('<I',at//2048)+struct.pack('>I',at//2048))
   f.seek(at);f.write(data)
   if len(data)<size:f.write(bytes(size-len(data)))
   f.seek(rec+10);f.write(struct.pack('<I',len(data))+struct.pack('>I',len(data)))
  f.seek(16*2048+80);f.write(struct.pack('<I',end//2048)+struct.pack('>I',end//2048))
 assert set(A.b.members_iso(out))==set(members)
 assert all(F.member(out,n)==modfiles.get(n,F.member(base,n)) for n in members)
 report['iso']=dict(base_sha256=PIN,target_sha256=A.b.file_sha(out),size=out.stat().st_size,unchanged_iso_members=len(members)-2)
 info=dict(version='P32AW experimental',target_sha256=report['iso']['target_sha256'],source_sha256=JPPIN,graphics=report,runtime_verified=False,release_allowed=False)
 qa.write_text(json.dumps(info,ensure_ascii=False,indent=2)+'\n')
 # DLC originals are distinct overlays; only exactly identical original
 # resources, groups, records, and original-JP event identities are shared.
 dest=scratch/'ULJS00244';dest.mkdir(exist_ok=True);dlq=[]
 width=A.aq.Width(elf,final)
 for k in range(4):
  nm='DL_JP_%02d.EDAT'%k;old=(dlc_ai/nm).read_bytes();ori=(dlc_jp/nm).read_bytes()
  oldlz=t.nis_members(old)['start_jp.lzs'];d=t.start_members(F.decompress(t.nis_members(ori)['start_jp.lzs']))
  o=t.start_members(F.decompress(oldlz));assert d.keys()==j.keys()==o.keys()
  dm={n:final[n] for n,v in d.items() if v==j[n]}
  stats={};dm['anm0000.dat'],stats['anm_groups_changed']=sync_anm(j['anm0000.dat'],final['anm0000.dat'],d['anm0000.dat'],o['anm0000.dat'])
  dm['magic.dat'],stats['magic_records_changed']=sync_records(j['magic.dat'],final['magic.dat'],d['magic.dat'],o['magic.dat'],116,256)
  # Character records size 144 is inferred only after checking count/layout;
  # keep the DLC-exclusive char, face and script untouched.
  dm['talk00.dat'],stats['talk']=sync_talk(j['talk00.dat'],final['talk00.dat'],d['talk00.dat'],o['talk00.dat'])
  # Existing DLC-specific rows can contain legacy split pages; apply the
  # proven plain-row optimizer only where its own checks pass. No guessing.
  try:
   x,log,check,journal=A.aq.rewrite(dm['talk00.dat'],width)
   dm['talk00.dat']=x;stats['reflow']=log;stats['row_audit']=check['after'];stats['overflow']=check['overflows']
  except (ValueError,AssertionError,SystemExit) as ex:
   stats['reflow_blocked']=str(ex)
  newlz=start_pack(oldlz,dm,scratch,'dlc'+str(k),packer)
  v=t.nis_repack(old,{'start_jp.lzs':newlz});assert t.nis_members(v)=={'start_jp.lzs':newlz}
  (dest/nm).write_bytes(v)
  stats.update(name=nm,source_sha256=sha(ori),base_ai_sha256=sha(old),target_sha256=sha(v),common_resources=len([n for n in dm if d[n]==j[n]]),preserved_distinct=[n for n in d if d[n]!=j[n] and n not in dm])
  dlq.append(stats);print('DLC',k,stats,flush=True)
 shutil.copyfile(dlc_ai/'PARAM.PBP',dest/'PARAM.PBP')
 assert (dest/'PARAM.PBP').read_bytes()==(dlc_jp/'PARAM.PBP').read_bytes()
 rar4([('ULJS00244/'+p.name,p) for p in sorted(dest.iterdir())],rar)
 info['dlc']=dlq;info['rar_sha256']=A.b.file_sha(rar);info['rar_bytes']=rar.stat().st_size;info['param_unchanged']=True
 qa.write_text(json.dumps(info,ensure_ascii=False,indent=2)+'\n');print('COMPLETE',info['target_sha256'],flush=True)
if __name__=='__main__':build(*map(Path,sys.argv[1:]))
