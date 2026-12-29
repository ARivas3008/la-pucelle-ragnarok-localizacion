"""Indexed texture edits, authentic donor pixels and preserved native palettes.
No game resources included. Requires previous user-supplied P32N manifest."""
from pathlib import Path
import sys, json,struct,hashlib
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from scipy.ndimage import binary_dilation,distance_transform_edt
V=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(V/'P32AW_INTEGRAL'))
import build_aw as A
U=A.U; P=A.P; sha=A.sha
def bbox(a):
 y,x=np.where(a!=0);return int(x.min()),int(y.min()),int(x.max()+1),int(y.max()+1)
def trim(a):
 x,y,r,b=bbox(a);return a[y:b,x:r]
def trimx(a):
 x,_,r,_=bbox(a);return a[:,x:r]
def resize(a,w,h):
 return np.asarray(Image.fromarray(a).resize((w,h),Image.Resampling.NEAREST))
def prev(old,new,pal,path):
 imgs=[]
 for a in [old,new]:
  im=Image.fromarray(pal[a],'RGBA');bg=Image.new('RGBA',im.size,(48,44,54,255));bg.alpha_composite(im);imgs.append(bg)
 out=Image.new('RGB',(max(i.width for i in imgs),sum(i.height for i in imgs)+4),(48,44,54));out.paste(imgs[0],(0,0));out.paste(imgs[1],(0,imgs[0].height+4));out.resize((out.width*3,out.height*3),Image.Resampling.NEAREST).save(path)
def loading(donor,orig):
 # D2 ADD-only window extraction is pinned by header and full patch hash in manifest.
 r=donor[3414016+0x171624:3414016+0x171624+33808]
 assert r[:16].hex()=='00010001100000001000100001000100'
 d=U(r,256,256,1040,4);pal=np.frombuffer(r[16:80],np.uint8).reshape(16,4)
 g=trim(d[120:146,124:236]);assert g.shape==(24,110),g.shape
 # Source contains soft-alpha dark outline; remap preserving luminance,
 # never introduce a new palette or horizontally squeeze the lettering.
 rgba=pal[g];im=Image.fromarray(rgba,'RGBA').resize((73,16),Image.Resampling.LANCZOS)
 px=np.asarray(im).astype('int32');op=orig.astype('int32')
 dist=((px[:,:,None,:3]-op[None,None,:,:3])**2).sum(3)+((px[:,:,None,3]-op[None,None,:,3])**2)*2
 ix=np.argmin(dist,axis=2).astype('uint8');ix[px[:,:,3]<96]=0
 # Native loading is left-aligned; keep left anchor and vertical center.
 out=np.zeros((16,140),'uint8');out[:,0:73]=ix
 return out,dict(donor_rect=[124,120,110,24],source_palette_sha256=sha(r[16:80]),proportional_resize=[73,16],destination=[0,240,140,16],donor_texture_sha256=sha(r),no_horizontal_stretch=True)
def hud(e,jelf,st,donor,work):
 at=860756;raw=e[at:at+32848];jraw=jelf[at:at+32848]
 p=U(raw,256,256,80,4);old=p.copy();q=U(jraw,256,256,80,4);pal=np.frombuffer(raw[16:80],np.uint8).reshape(16,4)
 assert raw[:80]==jraw[:80]
 # Recover large serif N from the original JP turn-banner, retain Level
 # e/v/l body pixels and use its own serif stem for i. Preserve row colors.
 f=U(st['sys3.txp'],256,256,1040,4)
 n=trim(f[:30,220:249]);n=resize(n,n.shape[1],24)
 N=np.zeros((30,n.shape[1]),'uint8')
 # Convert white+alpha to native Level gold/blue gradient.
 for y,row in enumerate(n,4):
  high=15 if y<20 else (12 if y<26 else 10)
  N[y]=np.where(row>=12,high,np.where(row>=7,9,np.where(row>=3,6,0)))
 L=q[64:94,81:238]
 def glyph(x,z):
  a=L[:,x:z].copy();a[a<6]=0;return trimx(a)
 e1=glyph(23,41);v=glyph(41,61);l=glyph(78,97)
 # i is the cropped native l x-height stem, with original dot and serif.
 i=l.copy();i[:10]=0
 # Shift the upper dot to follow the italic axis; source i dot from same bank is unavailable.
 i[5:9,8:12]=L[5:9,88:92]
 i=trimx(i)
 # Use original small + sprite, scaled by integer pixels.
 plus=q[32:40,145:155].copy();plus[plus<6]=0
 if np.any(plus):plus=trim(plus)
 else:raise AssertionError('native plus unavailable')
 print('level glyph sizes',[(g.shape) for g in (N,i,v,e1,l,plus)])
 plus=resize(plus,plus.shape[1]*2,plus.shape[0]*2)
 C=np.zeros((30,157),'uint8')
 gs=[N,i,v,e1,l];w=sum(g.shape[1] for g in gs)+2*4+8+plus.shape[1]
 assert w<=153,(w,[g.shape for g in gs]);x=(157-w)//2
 for g in gs:
  C[:,x:x+g.shape[1]]=g;x+=g.shape[1]+2
 x+=6;y=(30-plus.shape[0])//2;C[y:y+plus.shape[0],x:x+plus.shape[1]]=plus
 # Reconstruct only native dark outline around existing ink.
 ed=binary_dilation(C!=0,structure=np.ones((3,3),bool));C=np.where(C!=0,C,np.where(ed,2,0)).astype('uint8')
 p[64:94,81:238]=C
 load,log=loading(donor,pal);p[240:256,:140]=load
 allow=np.zeros(p.shape,bool);allow[64:94,81:238]=True;allow[240:256,:140]=True
 assert np.array_equal(p[~allow],old[~allow]);out=bytearray(e);out[at:at+32848]=raw[:80]+P(p,4)
 assert np.array_equal(U(bytes(out[at:at+32848]),256,256,80,4),p)
 prev(old[64:94,81:238],p[64:94,81:238],pal,work/'Nivel_antes_despues.png')
 prev(old[240:256,:140],p[240:256,:140],pal,work/'Cargando_antes_despues.png')
 return bytes(out),dict(level=dict(label='Nivel +',source='native Level + N from JP sys3, native plus; i derived from l',ink_bbox=bbox(C)),loading=log,palette_unchanged=True,outside_slots_unchanged=True)
def reaction(oldraw,jraw,work):
 p=U(oldraw,128,64,80,4);old=p.copy();j=U(jraw,128,64,80,4);pal=np.frombuffer(jraw[16:80],np.uint8).reshape(16,4)
 assert oldraw[:80]==jraw[:80]
 q=np.hstack((j[:32,:96],j[32:,:96]));before=np.hstack((old[:32,:96],old[32:,:96]))
 # Original Re-Action!! glyphs: body baseline and italic forms retained.
 def g(x,z):
  a=q[7:24,x:z].copy();m=a>=14
  near=binary_dilation(m,structure=np.ones((3,3),bool))
  # Keep the original character's light antialias pixels along edges.
  a[~(m|(near&(a==13)))]=0
  return trimx(a)
 R=g(40,55);e=g(55,66);c=g(91,104);i=g(113,119);o=g(119,131);n=g(131,144);ex=g(144,150)
 # The source c straddles the atlas seam: discard the known split gap.
 # c width is not allowed to depend on the padding between the two tiles.
 c=np.delete(c,[k for k in range(c.shape[1]) if not np.any(c[:,k])],axis=1)
 # Build single-storey italic a from original o and right italic stem.
 a=o.copy()
 for yy in range(7,16):
  xx=min(a.shape[1]-1,max(0,a.shape[1]-3-(yy-7)//5))
  a[yy,xx:xx+2]=15
 acute=o.copy();cx=acute.shape[1]//2;acute[2,cx+1:cx+3]=15;acute[3,cx:cx+2]=15
 inv=np.rot90(ex,2)
 def line(gs):
  return np.hstack([u for k,g in enumerate(gs) for u in ((np.zeros((17,1),'uint8'),g) if k else (g,))])
 left=line([inv,R,e,a,c]);right=line([c,i,acute,n,ex])
 # Maintain native upper/lower frame, background and side ornament.
 allowed=np.zeros(q.shape,bool);allowed[7:24,40:96]=1;allowed[7:24,98:156]=1
 dst=before.copy()
 for yy in range(7,24):
  sample=q[yy,allowed[yy]&np.isin(q[yy],[8,9,10,11,12,13])]
  dst[yy,allowed[yy]]=int(np.median(sample)) if len(sample) else 12
 for z,x,r in [(left,40,96),(right,98,156)]:
  assert z.shape[1]<=r-x,(z.shape,x,r)
  xx=(r-z.shape[1]) if x==40 else x
  C=np.zeros(q.shape,'uint8');C[7:24,xx:xx+z.shape[1]]=z;m=C!=0
  edge=binary_dilation(m,structure=np.ones((3,3),bool))&~m&allowed
  dst[edge]=2;dst[m&allowed]=C[m&allowed]
 assert np.array_equal(dst[~allowed],before[~allowed])
 p[:32,:96]=dst[:,:96];p[32:,:96]=dst[:,96:]
 out=oldraw[:80]+P(p,4);assert np.array_equal(U(out,128,64,80,4),p)
 prev(before,dst,pal,work/'Reaccion_antes_despues.png')
 return out,dict(label='¡Reacción!',source='native JP Re-Action glyphs, a/acute/inverted punctuation derived from native pixels',palette_unchanged=True,outside_body_unchanged=True)
def pack(b):
 assert b[:7]==b'NISPACK';out={}
 for i in range(struct.unpack_from('<I',b,12)[0]):
  x=16+i*44;n=b[x:x+32].split(b'\0')[0].decode('ascii');o,s,c=struct.unpack_from('<III',b,x+32);out[n]=(o,s,c)
 return out
def atlas(b):
 ct,cluts=struct.unpack_from('<HH',b,12);t=struct.unpack_from('<I',b,40)[0];start=struct.unpack_from('<I',b,56)[0]
 w,h,bpp,c,c2,banks=struct.unpack_from('<2H4B',b,t+4)
 assert ct==1 and bpp==4 and c==c2 and banks==1
 off=start+cluts*1024;size=w*h//2
 a=U(b,w,h,off,4);pal=np.frombuffer(b[start:start+64],np.uint8).reshape(16,4)
 assert b[off:off+size]==P(a,4);return a,pal,off,size
ZONE={'9402':'Ciudad de Utsusemi','9412':'Grand Champignon','9415':'Patio de Cresson','9422':'Bosque Meuniere','9432':'Fortaleza de Montblanc'}
def zones(bb,jp,metadata,work):
 m=json.loads(metadata.read_text());bm=pack(bb);jm=pack(jp);dst=bytearray(bb);report=[];pre=[]
 def block(raw,pm,v,l):
  o,s,c=pm[l['member']];off=o+l['offset'];data=raw[off:off+l['size']];return off,data
 donor=m['groups']['9420'];_,d=block(jp,jm,donor,donor['locations'][0]);assert sha(d)==donor['source_sha256'];a,dp,_,_=atlas(d)
 pieces=[a[y:b,x:r] for x,y,r,b in [m['source_pieces'][k] for k in ('left_xyxy','middle_xyxy','right_xyxy')]]
 # Match the pre-existing P32N title treatment. The original installed
 # exact condensed font is not provided; NotoSerif Bold is the closest
 # measured same-family face; no resizing/squeezing of individual letters.
 font=ImageFont.truetype('/usr/share/fonts/truetype/noto/NotoSerif-Bold.ttf',104)
 for key,v in m['groups'].items():
  if 'plaque_visible_width' not in v:continue
  l=v['locations'][0];off,b=block(bb,bm,v,l);assert sha(b)==v['target_sha256'],key
  p,pal,po,sz=atlas(b);r=v['tiles'];strip=np.concatenate([p[y:y+h,x:x+w] for x,y,w,h in r],axis=1);old=strip.copy();name=ZONE.get(key,v['text'])
  if key in ZONE:
   W=strip.shape[1];mask=Image.new('L',(W*4,45*4));dr=ImageDraw.Draw(mask);dr.text((W*2,120),name,font=font,fill=255,anchor='ms')
   g=np.asarray(mask.resize((W,45),Image.Resampling.LANCZOS));bx,by,br,bt=bbox(g>80);width=br-bx+77;assert width<=W,(key,width,W)
   # Original donor ornament (same native blank background) remapped
   # only to this plaque's original 4bpp palette.
   mp=np.argmin(((dp.astype('int32')[:,None,:]-pal.astype('int32')[None,:,:])**2).sum(2),axis=1).astype('uint8')
   L,M,R=(mp[x] for x in pieces);mw=width-L.shape[1]-R.shape[1];assert mw>0
   plaque=np.hstack((L,np.tile(M,(1,(mw+M.shape[1]-1)//M.shape[1]))[:,:mw],R))
   strip[:]=0;x=(W-width)//2;strip[:,x:x+width]=plaque
   core=g>=128;edge=binary_dilation(core,structure=np.ones((3,3),bool));shadow=np.zeros_like(edge);shadow[1:,2:]=edge[:-1,:-2]
   safe=np.zeros_like(core);safe[4:41,x+34:x+width-34]=True
   assert not np.any(core&~safe)
   strip[shadow&safe]=3;strip[edge&safe]=1;strip[(g>=40)&(g<128)&safe]=7;strip[(g>=128)&(g<210)&safe]=13;strip[g>=210]=15
   cursor=0
   for xx,yy,w,h in r:p[yy:yy+h,xx:xx+w]=strip[:,cursor:cursor+w];cursor+=w
   new=b[:po]+P(p,4)+b[po+sz:];assert len(new)==len(b) and np.array_equal(atlas(new)[0],p)
   for loc in v['locations']:
    z,orig=block(bb,bm,v,loc);assert orig==b;dst[z:z+len(new)]=new
   method='native blank ornament and existing P32N 26px baseline; local same-family Noto Serif Bold'
  else:width=v['plaque_visible_width'];method='exact existing approved P32N pixels'
  pre.append((name,pal[strip]));report.append(dict(group=key,previous=v['text'],canonical=name,physical_occurrences=len(v['locations']),modified=key in ZONE,width=width,method=method))
 assert pack(dst)==bm
 out=Image.new('RGB',(620,62*len(pre)),(48,44,54));dr=ImageDraw.Draw(out)
 for k,(name,p) in enumerate(pre):
  dr.text((4,k*62),name,fill='white');im=Image.fromarray(p,'RGBA');out.paste(im,((620-im.width)//2,k*62+16),im)
 out.save(work/'Carteles_zonas.png')
 return bytes(dst),report
