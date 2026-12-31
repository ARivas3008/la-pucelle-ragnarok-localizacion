#!/usr/bin/env python3
"""Verified A09AT FontB donor -> P32BG. Only user-provided deltas and JP originals.
Never embed or publish extracted font data; recover from exact donor ADD spans.
"""
import sys,struct,string,collections,hashlib,json,shutil
from pathlib import Path
V=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(V/'P32BF_TALK_UNIFICADO'))
import build_bf as B
R=B.R;F=B.F;t=B.t;b=B.b
SHA='8328ffc85ba52788fe8d388cf1f2b42f67a6317ccb86549f746b18d2dfc1580c'
BF='41db6131852868eaac63f3f7784870c70348f079fe4593d9f93e40531c62741d'
NAMES=F.NAMES
START=0x1e7f0000;START_LEN=4987126;ELF=0x33341800;ELF_LEN=0x392800+16733*128
MAP=3902756+768;MAT=MAP+768;MET=3901344;ASCII=3900896
def vi(d,p):
 n=0
 while True:
  x=d[p];p+=1;n=n*128+(x&127)
  if x<128:return n,p
def extract(d):
 assert R.sha(d)==SHA and d[:5]==b'\xd6\xc3\xc4\0\0'
 # Read only exact ADDs overlapping the two authenticated ranges.
 ranges=[(START,START_LEN),(ELF,ELF_LEN)];out=[bytearray(),bytearray()];p=5;tgt=0
 while p<len(d):
  kind=d[p];p+=1;assert kind in (0,1)
  if kind:sl,p=vi(d,p);ss,p=vi(d,p)
  ln,p=vi(d,p);end=p+ln;n,p=vi(d,p);assert d[p]==0;p+=1
  dl,p=vi(d,p);il,p=vi(d,p);al,p=vi(d,p)
  data=p;ins=p+dl;ip=ins;ap=ins+il;ad=ap;ini=tgt
  assert ap+al==end
  while ip<ad:
   op=d[ip];ip+=1;assert op in (1,19);nn,ip=vi(d,ip)
   for j,(q,z) in enumerate(ranges):
    a=max(tgt,q);c=min(tgt+nn,q+z)
    if a<c:
     assert op==1 and len(out[j])==a-q,'reference depends on missing original'
     out[j]+=d[data+a-tgt:data+c-tgt]
   if op==1:data+=nn
   else:off,ap=vi(d,ap);assert kind and off+nn<=sl
   tgt+=nn
  assert data==ins and ip==ad and ap==end and tgt-ini==n;p=end
 assert [len(x) for x in out]==[START_LEN,ELF_LEN]
 st=t.start_members(F.decompress(bytes(out[0])));e=bytes(out[1]);assert e[:4]==b'\x7fELF'
 return {k:st[k] for k in NAMES},e
def codes():
 c={c:0x5c+i+(0x5c+i>=0x7f) for i,c in enumerate(string.printable[:95]) if 32<=ord(c)<=126}
 c.update({c:0x40+i for i,c in enumerate('áéíóúÁÉÍÓÚñÑüÜäàìùāō')})
 c.update({c:0x54+i for i,c in enumerate('¡¿«»º—·–')})
 return c
def donor_metrics(e,c):
 code=codes()[c];g=ord(c) if ord(c)<128 else code+64;idx=ord(c) if ord(c)<128 else code+256
 raw=e[0x10e3a4+g//2];adv=(raw>>(4*(g%2)))&15
 return adv,e[0x18a4d0+0x2840+idx]
def donor_pair(e,l,r):
 k=0x18a4d0+0x2840+512+l*32+r//4
 return (e[k]>>(2*(r%4)))&3
def alpha_rank(raw):return [raw[19+4*i] for i in range(16)]
def bbox(g):
 xs=[i%14 for i,x in enumerate(g) if x];ys=[i//14 for i,x in enumerate(g) if x]
 return [min(xs),min(ys),max(xs),max(ys)] if xs else None
def data(st,ds,de):
 f,ft,raw,pix,cl=F.prepare(st);df,dt=F.tables(ds)
 dr=[ds[n] for n in NAMES[2:]];dp=[F.unpack(x) for x in dr];dc=[alpha_rank(x) for x in dr]
 assert all(sorted(z)==list(range(0,256,17)) for z in dc)
 oldft=ft[:];oldpix=[p[:] for p in pix];allowed=[set(),set()];j={};smap={};gdict={};idxs=set()
 # Both encodings share the same donor glyph, but use LP's existing IDs.
 # Preserve controls and any nonexistent/native-only punctuation.
 for c in string.ascii_letters+string.digits+F.EXTRAS+'!?,.;:()-+%&/<>*=\'_':
  donor=bytes((0xf0,codes()[c]));di=F.idx(donor);gid=df[di]
  if not gid:continue
  adv,cls=donor_metrics(de,c);assert 1<=adv<=15 and 15-(dt[di]>>8)==adv
  pg,pos=F.loc(gid);mask=bytes(dc[pg][dp[pg][i]]//17 for i in pos)
  assert any(mask) and bbox(mask)[0]==0 and bbox(mask)[2]+1<adv+1
  targets=[F.CODES[c]] if c in F.CODES else [F.wide(c),c.encode('ascii')]
  real=[]
  for q in targets:
   ix=F.idx(q);g=f[ix]
   if not g:continue
   if g in gdict:assert gdict[g]==mask,'shared target glyph conflict'
   gdict[g]=mask
   if ix in idxs:assert ft[ix]==dt[di]
   ft[ix]=dt[di];idxs.add(ix);real.append(q.hex());smap[q]=(adv,cls)
   pg2,pos2=F.loc(g);pal=sorted(cl[pg2])
   for k,val in zip(pos2,mask):pix[pg2][k]=cl[pg2].index(pal[val])
   allowed[pg2].update(pos2)
  if real:j[c]={'source_code':donor.hex(),'target_codes':real,'advance':adv,'class':cls,'bbox':bbox(mask)}
 # Space has no ink. Keep the LP mapping to the native blank glyph.
 a,_=donor_metrics(de,' ');assert a==3
 for q in (b'\x81\x40',b' '):
  ix=F.idx(q);ft[ix]=0x0c00;idxs.add(ix);smap[q]=(a,0)
 mods={NAMES[1]:struct.pack('<11616H',*ft)}
 for k,o,p,old,allow in zip(NAMES[2:],raw,pix,oldpix,allowed):
  n=F.pack(o,p);assert n[:1040]==o[:1040] and F.unpack(n)==p
  assert all(x==y or i in allow for i,(x,y) in enumerate(zip(old,p)));mods[k]=n
 assert all(x==y or i in idxs for i,(x,y) in enumerate(zip(oldft,ft)))
 return mods,smap,j
def install(e,smap,de):
 n=bytearray(e);allow=set()
 def setb(a,x):
  n[a:a+len(x)]=x;allow.update(range(a,a+len(x)))
 def patch(a,old,new):
  assert struct.unpack_from('<I',e,a)[0]==old,(hex(a),hex(struct.unpack_from('<I',e,a)[0]));setb(a,struct.pack('<I',new))
 for q,(adv,cls) in smap.items():
  if len(q)==1:
   if 65<=q[0]<=122:
    setb(ASCII+2*(q[0]-65),bytes([0,adv]));setb(MAP+q[0],bytes([cls]))
  elif q[0] in (0x81,0x82,0xf0):
   p={0x81:0,0x82:1,0xf0:2}[q[0]]
   setb(MET+512*p+2*(q[1]-64),bytes([0,adv]))
   if p:setb(MAP+256*p+q[1],bytes([cls]))
 # Native LP stores signed reduction as nibble minus 3; donor stores 2-bit reduction.
 ids=sorted({c for _,c in smap.values() if c});assert ids==list(range(1,67))
 for l in ids:
  for r in ids:
   a=MAT+l*60+r//2;shift=(r%2)*4;val=donor_pair(de,l,r)
   setb(a,bytes([(n[a]&~(15<<shift))|((3+val)<<shift)]))
 # Existing native drawing and measuring code use equivalent current/next pair deductions.
 # Equalize only known literal advances and selectors (the prior validator remains).
 for a,old,new in ((3900540,0x26b50004,0x26b50003),  # ascii space render
                   (3900584,0x240a0004,0x240a0003), # period advance
                   (3900576,0x240a0003,0x240a0004), # colon advance
                   (3911532,0x240e0004,0x240e0003), # ascii space width
                   (3911564+8,0x240b0004,0x240b0003), # period width
                   (3911576+8,0x240b0003,0x240b0004), # colon width
                   (3911828,0x240e0006,0x240e0003), # wide space width
                   (3900480,0x03e00008,0x08000000|((0x08804000-84+3911444)>>2&0x3ffffff))): # selector exact common widths
  patch(a,old,new)
 assert len(n)==len(e) and all(x==y or i in allow for i,(x,y) in enumerate(zip(e,n)))
 for a,(_,new,_) in R.aq.PATCHES.items():assert struct.unpack_from('<I',n,a)[0]==new
 return bytes(n),len([i for i in allow if n[i]!=e[i]])
def audit_table(raw,w):
 c,unm,over=R.aq.audit_stream(raw,w);return c
def render_preview(st,ds,de,old,new,sm,work):
 # Native 14 px alpha masks / actual advances. No newly generated glyphs.
 from PIL import Image,ImageDraw
 samples=['Por mucho que te quejes, no hay remedio.','¿Y qué vas a hacer si se me ensucia la ropa?','Sí / No   áéíóú ÁÉÍÓÚ ñÑ üÜ 0123456789','aj uj op  AV  Vamos a purificar.']
 def row(m,e,txt):
  f,ft,rr,p,c=F.prepare(m);x=0
  im=Image.new('L',(500,14),0)
  pairs=[]
  for ch in txt:
   q=F.CODES.get(ch) or F.wide(ch);p0={0x81:0,0x82:1,0xf0:2}[q[0]];a=e[MET+p0*512+2*(q[1]-64)+1];gid=f[F.idx(q)]
   cls=e[MAP+p0*256+q[1]] if p0 else 0
   pairs.append((q,a,cls,gid))
  for i,(q,a,cls,gid) in enumerate(pairs):
   if q!=b'\x81\x40':
    mask=Image.frombytes('L',(14,14),F.glyph(p,c,gid));im.paste(mask,(x,0),mask)
   nxt=pairs[i+1][2] if i+1<len(pairs) else 0
   red=((e[MAT+cls*60+nxt//2]>>(4*(nxt%2)))&15)-3 if cls and nxt else 0
   x+=max(2,a-red)
  return im.crop((0,0,min(500,x+2),14)),x
 before=st;after=st|new;out=Image.new('RGB',(1100,4*140+28),'white');draw=ImageDraw.Draw(out);rec=[]
 for i,txt in enumerate(samples):
  y=i*140
  for j,(label,m,e) in enumerate((('P32BF',before,old),('P32BG (A09AT)',after,sm))):
   im,w=row(m,e,txt);draw.text((8,y+j*64),f'{label} / {w}px',fill='black')
   im=im.resize((im.width*2,28),Image.Resampling.NEAREST);out.paste(Image.new('RGB',im.size,'black'),(8,y+j*64+17),im)
   rec.append({'sample':i,'version':label,'width':w})
 out.save(work/'P32BG_tipografia_comparada.png');return rec
def main(base,jp,bd,jd,donor,out,work,rar,qa,packer):
 assert b.file_sha(base)==BF and b.file_sha(jp)==B.JP
 ds,de=extract(donor.read_bytes());st=F.extract(base);old=F.member(base,R.EB)
 mods,smap,glyphs=data(st,ds,de);ne,delta=install(old,smap,de)
 work.mkdir(exist_ok=True);newst=st|mods;wi=R.aq.Width(ne,newst);spold=F.member(base,R.SP);sp=t.nis_members(spold)
 # Keep the TALK bytes and all scene identities exact for this font-only pass.
 # The existing BF layout is retained; check all measurable rows again.
 iso={};dlc=[];tot=collections.Counter();dtotal=collections.Counter()
 for k,v in (st|sp).items():
  if k.startswith('talk'):
   c=audit_table(v,wi);iso[k]=c;tot.update(c)
 print('ISO audit',dict(tot),flush=True)
 stnew=B.pack(F.member(base,R.ST),mods,work,'bg',packer);unchanged=B.inject(base,out,{R.ST:stnew,R.EB:ne})
 assert F.extract(out)=={**st,**mods}
 dest=work/'ULJS00244';dest.mkdir(exist_ok=True)
 for p in sorted(bd.glob('*.EDAT')):
  ed=t.nis_members(p.read_bytes());a=t.start_members(F.decompress(ed['start_jp.lzs']))
  dm,sm,g=data(a,ds,de);assert sm==smap
  c=audit_table(a['talk00.dat'],R.aq.Width(ne,a|dm));dtotal.update(c)
  lz=B.pack(ed['start_jp.lzs'],dm,work,p.stem,packer);new=t.nis_repack(p.read_bytes(),{'start_jp.lzs':lz})
  p2=dest/p.name;p2.write_bytes(new);assert t.nis_members(new)==ed|{'start_jp.lzs':lz}
  assert t.start_members(F.decompress(lz))==a|dm
  dlc.append({'file':p.name,'base_sha256':b.file_sha(p),'target_sha256':b.file_sha(p2),'audit':c})
  print(p.name,c,flush=True)
 assert len(dlc)==4
 shutil.copyfile(bd/'PARAM.PBP',dest/'PARAM.PBP');B.rar4([(f'ULJS00244/{p.name}',p) for p in sorted(dest.iterdir())],rar)
 samples=render_preview(st,ds,de,old,mods,ne,work)
 q=dict(version='P32BG experimental',base_sha256=BF,donor_patch_sha256=SHA,donor_font_sha256={k:R.sha(v) for k,v in ds.items()},donor_eboot_sha256=R.sha(de),donor_literal_bytes=START_LEN+ELF_LEN,source_sha256=B.JP,target_sha256=b.file_sha(out),target_bytes=out.stat().st_size,transferred_glyphs=glyphs,encoded_glyph_entries=len(smap),kerning_pairs=66*66,changed_eboot_bytes=delta,unchanged_iso_members=unchanged,talk_byte_exact=True,changed_iso_members=[R.ST,R.EB],iso_audit=iso,iso_total=dict(tot),dlc=dlc,dlc_total=dict(dtotal),rar_sha256=b.file_sha(rar),rar_bytes=rar.stat().st_size,preview=samples,runtime_verified=False,release_allowed=False)
 qa.write_text(json.dumps(q,ensure_ascii=False,indent=2)+'\n');print('READY',q['target_sha256'],dict(dtotal),flush=True)
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
