"""Typography from a single scalable family, then supersampled reduction to the
two native PSP atlas regions. No generative AI, no changes to CLUTs/UVs."""
from pathlib import Path
import sys,hashlib
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from scipy.ndimage import binary_dilation,distance_transform_edt
V=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(V/'P32AW_INTEGRAL'))
import build_aw as A
U=A.U;P=A.P
S=16
FONT=Path('/usr/share/fonts/truetype/dejavu/DejaVuSerif-BoldItalic.ttf')
assert hashlib.sha256(FONT.read_bytes()).hexdigest()=='ed336a3d81f5a2d6a3d12c16dda400b28ba7304792254fc9e96c0d6835fbeab2','wrong font version'
def sha(b):return hashlib.sha256(b).hexdigest()
def bounds(a):
 y,x=np.where(a);assert len(x);return (int(x.min()),int(y.min()),int(x.max()+1),int(y.max()+1))
def masks(text,size,tracking,space_factor=1):
 # Render one typeface and one baseline; advances retain pair kerning.
 f=ImageFont.truetype(str(FONT),size)
 asc,desc=f.getmetrics()
 w=int(f.getlength(text)+(len(text)+1)*tracking+size*3)
 h=asc+desc+size
 x0=size;baseline=asc+size//2
 items=[];extra=0.0
 for i,c in enumerate(text):
  adv=f.getlength(text[:i+1])-f.getlength(c)+i*tracking+extra
  if c==' ':
   extra+=(space_factor-1)*f.getlength(c);continue
  a=Image.new('L',(w,h));d=ImageDraw.Draw(a)
  d.text((round(x0+adv),baseline),c,font=f,fill=255,anchor='ls')
  items.append((c,np.asarray(a)))
 union=np.maximum.reduce([a for c,a in items]);l,t,r,b=bounds(union>12)
 return union[t:b,l:r],[(c,a[t:b,l:r]) for c,a in items],(baseline-t)
def layout(text,w,h,max_w,max_h,tracking=.25,space_factor=1,align_seam=None):
 lo,hi=8,800
 while lo<hi:
  mid=(lo+hi+1)//2;m,items,baseline=masks(text,mid,tracking*S,space_factor)
  if m.shape[0]<=max_h*S and m.shape[1]<=max_w*S:lo=mid
  else:hi=mid-1
 m,items,baseline=masks(text,lo,tracking*S,space_factor)
 H,W=h*S,w*S
 x=(W-m.shape[1])//2;y=(H-m.shape[0])//2
 center_x=x
 if align_seam:
  k,target=align_seam
  # An italic glyph can overhang into the next glyph's bounding rectangle.
  # Determine the actual projected ink gap and align the tile split there.
  left=np.maximum.reduce([a for c,a in items[:k]]);right=np.maximum.reduce([a for c,a in items[k:]])
  l=bounds(left>96)[2];r=bounds(right>96)[0];gap=r-l
  x1=round(target*S-(l+r)/2)
  # Center must not shift more than three native pixels. If it does, retain
  # optical center; logical strip reassembly still carries every pixel.
  if gap>=S*.4 and abs(x1-center_x)<=3*S:x=x1
 else:gap=None
 canvas=np.zeros((H,W),'uint8');canvas[y:y+m.shape[0],x:x+m.shape[1]]=m
 gb=[];min_gaps=[]
 for i,(c,a) in enumerate(items):
  assert np.count_nonzero(a>=128)>0
  box=bounds(a>=128);gb.append({'char':c,'bbox_native':[round((box[z]+(x if z%2==0 else y))/S,3) for z in range(4)]})
  if i:
   prev=items[i-1][1]>=128;cur=a>=128
   assert not np.any(prev&cur),(text,i)
   d=distance_transform_edt(~prev)[cur].min()/S
   min_gaps.append(round(float(d),3))
 assert min(min_gaps)>=0.30,(text,min_gaps)
 return canvas,dict(font_size_hd=lo,scale=S,ink_box_hd=bounds(canvas>12),baseline_hd=y+baseline,tracking_native=tracking,minimum_core_distance_native=min(min_gaps),glyphs=gb,seam_projected_core_gap=gap/S if gap is not None else None,center_shift_x_native=round((x-center_x)/S,3))
def layers(mask,stroke):
 im=Image.fromarray(mask,'L')
 # Stroke is a continuous high-resolution morphological expansion, not
 # a chunky one-pixel outline added after downsampling.
 rad=max(1,round(stroke*S));edge=im.filter(ImageFilter.MaxFilter(rad*2+1))
 return im,edge
def solid_layer(color,alpha):
 z=Image.new('RGBA',alpha.size,tuple(color));z.putalpha(alpha);return z
def quantize(im,pal,transparent=False):
 a=np.asarray(im).astype(np.int32);rgb=a[:,:,:3];p=pal.astype(np.int32)
 # Opaque colors only; preserve the original transparent index by alpha.
 ids=np.where(p[:,3]==255)[0];dist=((rgb[:,:,None,:]-p[ids][None,None,:,:3])**2).sum(3)
 out=ids[np.argmin(dist,axis=2)].astype(np.uint8)
 if transparent:out[a[:,:,3]<107]=0
 return out
def check_glyphs(a,log,indices):
 counts=[]
 for g in log['glyphs']:
  x,y,r,b=g['bbox_native'];z=a[int(y):int(np.ceil(b)),int(x):int(np.ceil(r))]
  n=int(np.count_nonzero(np.isin(z,indices)));assert n>=3,(g,n)
  counts.append({'char':g['char'],'native_light_pixels':n})
 return counts
def preview(p,pal):
 im=Image.fromarray(pal[p],'RGBA');bg=Image.new('RGBA',im.size,(48,44,54,255));bg.alpha_composite(im);return bg.convert('RGB')
def level(old,orig,work):
 at=860756;raw=old[at:at+32848];src=orig[at:at+32848];assert raw[:80]==src[:80]
 p=U(raw,256,256,80);j=U(src,256,256,80);pal=np.frombuffer(raw[16:80],np.uint8).reshape(16,4)
 r=p[64:94,81:238].copy();source=j[64:94,81:238]
 m,log=layout('Nivel +',157,30,151,25,tracking=.15,space_factor=.5)
 core,edge=layers(m,1.05)
 # Native white-to-blue Level UP fill gradient from the original atlas.
 selected=[]
 for yy in range(30):
  s=source[yy];z=s[np.isin(s,[10,11,12,13,14,15])]
  selected.append(int(np.bincount(z,minlength=16).argmax()) if len(z)>=3 else (15 if yy<20 else 12))
 for yy in range(30):
  if yy<19:selected[yy]=15
  elif yy==19:selected[yy]=11
  elif yy>20:selected[yy]=12
 grad=np.repeat(pal[np.array(selected)],S,axis=0)
 colors=np.repeat(grad[:,None,:],157*S,axis=1)
 im=solid_layer(pal[2],edge);ink=Image.fromarray(colors.astype('uint8'),'RGBA');ink.putalpha(core);im.alpha_composite(ink)
 im.save(work/'Nivel_HD.png')
 down=im.resize((157,30),Image.Resampling.LANCZOS)
 a=quantize(down,pal,True)
 counts=check_glyphs(a,log,[10,11,12,13,14,15]);log['native_visible_pixels_per_glyph']=counts
 log.update(label='Nivel +',native_slot=[81,64,157,30],ink_bbox=bounds(a!=0),font=FONT.name,palette_preserved=True,hd_size=list(im.size))
 assert a[0].sum()==0 and a[-1].sum()==0 and a[:,0].sum()==0 and a[:,-1].sum()==0
 p[64:94,81:238]=a
 allow=np.zeros(p.shape,bool);allow[64:94,81:238]=1;before=U(raw,256,256,80);assert np.array_equal(p[~allow],before[~allow])
 dst=bytearray(old);dst[at:at+32848]=raw[:80]+P(p);assert np.array_equal(U(bytes(dst[at:at+32848]),256,256,80),p)
 preview(a,pal).save(work/'Nivel_native.png')
 return bytes(dst),log,(source,r,a,pal)
def logical_strip(a):return np.concatenate((a[:32,:96],a[32:,2:96]),axis=1)
def physical_strip(a):return np.concatenate((a[:32,:96],a[32:,:96]),axis=1)
def reaction(raw,orig,work):
 assert raw[:80]==orig[:80];p=U(raw,128,64,80);source_atlas=U(orig,128,64,80);pal=np.frombuffer(raw[16:80],np.uint8).reshape(16,4)
 before=p.copy();q=logical_strip(source_atlas);old=logical_strip(p)
 assert q.shape==(32,190) and np.all(source_atlas[32:,:2]==0)
 # Text is composed in actual continuous logical coordinates, excluding
 # the two transparent gutter columns. They are restored unchanged.
 m,log=layout('¡Reacción!',190,32,110,15.5,tracking=.3,align_seam=(5,96))
 core,edge=layers(m,1.05)
 # Restrict restoration to the central parchment (not ornaments/borders).
 allow=np.zeros(q.shape,bool);allow[6:26,40:154]=1
 # Recover the source's parchment variation inside the original caption
 # by preserving the JP background pixels, replacing only ink and its
 # immediate vicinity with actual neighboring native parchment colors.
 b=q.copy()
 source_text=np.isin(q,[2,4,14,15])&allow
 ink=binary_dilation(source_text,structure=np.ones((3,3),bool))&allow
 for yy in range(6,26):
  bad=ink[yy,40:154]
  good=q[yy,40:154][~bad]
  good=good[np.isin(good,[11,12,13])]
  if not len(good):
   good=q[yy,35:159];good=good[np.isin(good,[10,11,12,13])]
  if not len(good):good=np.array([12],np.uint8)
  # deterministic native-index inpainting, no smoothing outside the slot
  idx=np.where(bad)[0]
  for xx in idx:b[yy,40+xx]=good[(xx+yy*3)%len(good)]
 # Compose at HD then area quantize in the native palette. Original frame
 # uses nearest-neighbor enlargement, so reducing it restores exact pixels.
 bg=Image.fromarray(pal[b],'RGBA').resize((190*S,32*S),Image.Resampling.NEAREST)
 bg.alpha_composite(solid_layer(pal[2],edge))
 bg.alpha_composite(solid_layer(pal[15],core))
 bg.save(work/'Reaccion_HD.png')
 reduced=bg.resize((190,32),Image.Resampling.BOX)
 a=quantize(reduced,pal,True)
 # To preserve every original non-caption byte, use only the text crop.
 dst=old.copy();dst[allow]=a[allow]
 # Native source gutters untouched; no individual character is cropped.
 aa=np.asarray(edge.resize((190,32),Image.Resampling.BOX))
 assert not np.any(aa[~allow]>20),(bounds(aa>20),bounds(allow))
 p[:32,:96]=dst[:,:96];p[32:,2:96]=dst[:,96:]
 permitted=np.zeros(p.shape,bool);permitted[:32,:96]=allow[:,:96];permitted[32:,2:96]=allow[:,96:]
 assert np.array_equal(p[~permitted],before[~permitted])
 assert np.all(p[32:,:2]==0)
 out=raw[:80]+P(p);assert np.array_equal(U(out,128,64,80),p)
 counts=check_glyphs(dst,log,[14,15]);log['native_visible_pixels_per_glyph']=counts
 accent=log['glyphs'][7]['bbox_native'];x0,y0,x1,y1=accent;assert np.count_nonzero(np.isin(dst[int(y0):int(y0)+3,int(x0):int(np.ceil(x1))],[14,15]))>0
 log['acute_accent_visible']=True
 log.update(label='¡Reacción!',native_logical_slot=[40,6,114,20],font=FONT.name,hd_size=list(bg.size),gutter_width=2,gutter_preserved=True,palette_preserved=True,ink_bbox=bounds(aa>20))
 preview(dst,pal).save(work/'Reaccion_native.png')
 return out,log,(q,old,dst,pal)
def sheet(a,b,work):
 items=[('NIVEL +',a),('¡REACCIÓN!',b)]
 w=800;h=2*3*160+80
 out=Image.new('RGB',(w,h),(48,44,54));d=ImageDraw.Draw(out);y=0;label_font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',13)
 for title,(source,old,new,pal) in items:
  d.text((10,y+3),title,fill='white',font=label_font);y+=23
  for l,p in [('Original JP',source),('P32BC',old),('P32BD',new)]:
   d.text((10,y+3),l,fill='white',font=label_font);im=preview(p,pal);im=im.resize((im.width*3,im.height*3),Image.Resampling.NEAREST);out.paste(im,(100,y));y+=im.height+15
 out.crop((0,0,w,y)).save(work/'Comparacion.png')
if __name__=='__main__':
 jp=Path(sys.argv[1]);bc=Path(sys.argv[2]);je=Path(sys.argv[3]).read_bytes();work=Path(sys.argv[4]);work.mkdir(exist_ok=True,parents=True)
 e=A.F.member(bc,'PSP_GAME/SYSDIR/EBOOT.BIN');j=A.F.extract(jp);s=A.F.extract(bc)
 ne,q,a=level(e,je,work);nr,r,b=reaction(s['sys7.txp'],j['sys7.txp'],work);sheet(a,b,work)
 import json;print(json.dumps([q,r],ensure_ascii=False,indent=2))
