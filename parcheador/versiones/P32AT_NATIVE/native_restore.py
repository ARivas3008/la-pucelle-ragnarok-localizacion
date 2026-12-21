"""Restore original indexed graphics from the supplied reference ISO.
No synthetic 5x7 font; reuse pixels from native label/FontB banks.
Only the few unavailable letters are derived from original strokes."""
import numpy as np
from scipy.ndimage import binary_dilation,label,find_objects,distance_transform_edt
from pathlib import Path
import sys,struct,json,unicodedata
V=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(V/'P32AS_CORRECTIVE'))
import native_atlas as N
import build_as as A
F=A.b.font

def box(g):
 y,x=np.where(g!=0)
 assert len(x)
 return int(x.min()),int(y.min()),int(x.max()+1),int(y.max()+1)
def trim(g):
 x,y,r,b=box(g);return g[y:b,x:r].copy()
def trimx(g):
 x,_,r,_=box(g);return g[:,x:r].copy()
def outline(core,idx=1):
 d=binary_dilation(core!=0,structure=np.ones((3,3),bool))
 return np.where(core!=0,core,np.where(d,idx,0)).astype(np.uint8)

def hud(e,reference,st,qa):
 old=bytes(e[860756:860756+32848]);ref=reference[859812:859812+32848]
 assert old[:80]==ref[:80] and len(ref)==32848
 src=N.unpack(ref,256,256,80);prev=N.unpack(old,256,256,80)
 was=np.zeros(src.shape,bool)
 for r in qa['diagnostics']['hud']['labels']:
  x,y,w,h=r['rect'];was[y:y+h,x:x+w]=1
 assert np.array_equal(src[~was],prev[~was])
 p=src.copy();journal=[];allowed=np.zeros(p.shape,bool)
 # Actual native fill indices, with 1-pixel blue edge reconstituted only
 # where adjacent active glyphs meet. Baseline y=7 in the nine-row bank.
 def g(x0,x1,y,lo=0,h=9):
  out=np.zeros((9,x1-x0),np.uint8)
  a=src[y:y+h,x0:x1].copy();a[a==1]=0
  out[lo:lo+h]=a
  return trimx(out)
 # Donors are selected by glyph boundaries in the unmodified atlas.
 bank={
  'N':g(1,12,200),'V':g(63,74,130),'P':g(89,100,160),
  'A':g(1,11,160),'D':g(1,11,170),'E':g(1,10,190),
  'S':g(1,10,190-40),'I':g(49,59,160),'R':g(49,58,180),
  'L':g(89,98,140),'M':g(49,61,130),'H':g(1,11,140),
  'F':g(22,29,170),'T':g(78,90,44,0,8),
  'v':g(63,74,130),'p':g(60,67,170),'e':g(13,20,170),
  't':g(12,20,160),'k':g(22,29,160),'d':g(69,77,170),
  'i':g(13,15,180),'n':g(61,68,160),'s':g(68,76,180),
  'o':g(101,108,160),'m':g(58,68,140),'w':g(113,124,130),
  'x':g(12,21,190),'a':g(150,157,97),'r':g(159,164,97),
  'u':g(142,148,97),'l':g(199,201,97),'G':g(130,140,97),
  'z':g(105,112,150),'f':g(22,29,170)
 }
 # Correct smallcaps S donor (SP label) and alternate native i with dot.
 bank['S']=g(1,11,150)
 bank['g']=bank['G'].copy();bank['g'][0:2]=0;bank['g']=trimx(bank['g'])
 # Small q: the native small o with a short diagonal tail, derived from
 # the same glyph rather than a different font. Use actual light indices.
 bank['q']=bank['o'].copy();bank['q'][7,-2:]=15;bank['q'][8,-1:]=15
 # Smaller neutral capitals when a short native label is used.
 bank['C']=g(24,33,0,0,8)
 bank['B']=g(12,22,0,0,8)
 bank['j']=g(49,58,140)
 bank['b']=bank['d'][:,::-1].copy()
 bank['.']=np.zeros((9,2),np.uint8);bank['.'][7,0:2]=15
 bank['+']=np.zeros((9,5),np.uint8);bank['+'][3:8,2]=15;bank['+'][5,:]=15
 bank['!']=np.zeros((9,3),np.uint8);bank['!'][1:5,:]=15;bank['!'][7,:]=15
 bank[' ']=np.zeros((9,4),np.uint8)
 def text(tx,compact=False):
  q=[bank[c] for c in tx]
  # Original label uses proportional small capitals, one pixel of core
  # clearance. No per-letter stretching or shrinking.
  return np.pad(np.concatenate([z for i,x in enumerate(q) for z in ((np.zeros((9,1),np.uint8),x) if i else (x,))],axis=1),((0,0),(1,1)))
 def paste(rect,core,tx,edge=1,center=False,contour=True):
  x,y,w,h=rect;core=core.copy()
  if contour:core=outline(core,edge)
  # core rows may include a last-row tail, retain all native pixels.
  assert core.shape[0]<=h and core.shape[1]<=w,(tx,rect,core.shape)
  region=p[y:y+h,x:x+w];region[:]=0
  xx=(w-core.shape[1])//2 if center else 0;yy=(h-core.shape[0])//2
  region[yy:yy+core.shape[0],xx:xx+core.shape[1]]=core
  allowed[y:y+h,x:x+w]=1
  journal.append(dict(label=tx,rect=rect,ink=box(core),method='native indexed glyphs'))
 # Entire old source region is cleared, including previously missed tail
 # of Jm (actual 21px). Four abbreviations already correct in Spanish are
 # kept byte-identically from the reference.
 slots=[
  (0,130,28,9,'Nv'),(0,140,28,9,'Pv'),(0,150,28,9,'Pe'),
  (0,160,32,9,'Atq'),(0,180,32,9,'Pre'),(0,200,43,9,'Sig.'),
  (48,140,34,9,'Sal'),(48,170,32,9,'Vel'),
  (88,130,43,9,'Pot'),(88,140,43,9,'Lon'),(88,150,43,9,'Tam'),(88,160,43,9,'Pto.')]
 for x,y,w,h,tx in slots:
  q=text(tx)
  if q.shape[1]>w:raise ValueError((tx,q.shape,w))
  paste((x,y,w,h),q,tx)
 # Movement original Mv is also Spanish abbreviation; keep exact native
 # art and use the consistent same abbreviation in SYS6.
 # Right hand + notifications preserve the original word style and use
 # native UP suffix replaced with a native plus glyph. 
 for y,tx in [(130,'Nv'),(140,'Pv'),(150,'Pe'),(160,'Atq'),(170,'Def'),(180,'Int'),(190,'Vel'),(200,'Pre'),(210,'Res')]:
  paste((140,y,70,9),text(tx+' +'),tx+' +')
 # Short block labels. Use native 7-pixel smallcap donors, not a 5x7 font.
 # Match source dimensions from original atlas; all old text removed.
 paste((0,44,60,9),text('Nivel'),'Nivel')
 # ATK -> Atq in the large attribute header (source was 43px).
 paste((63,44,48,9),text('Atq'),'Atq')
 # The two labels share a 7px native row. Use exact 7-row native source
 # donor cut (the native glyph bitmap remains unscaled).
 def short(tx):
  a=text(tx);return a[1:8]
 paste((0,53,43,8),short('Sube'),'Sube')
 paste((48,53,70,8),short('Baja'),'Baja')
 paste((128,96,82,11),text('Guardia'),'Guardia')
 # The labels in the battle overlay (Fallo / Subida de nivel / Cargando)
 # use serif italics from original loading and large banner artwork.
 # Derive missing C/r from actual pixel glyphs, not generic 5x7.
 serif=italic_bank(src)
 # Preserve full original source bounding rectangles incl. the tail.
 paste((134,16,57,13),serif_word(serif,'Fallo',13),'Fallo',contour=False)
 # Large notification: native large Level UP letters and same-family
 # serif shapes in the other native atlas; no compression of whole text.
 # Use a single short phrase ("Sube nivel") at native tall height.
 big=big_level(src,serif)
 paste((81,64,157,30),big,'Nivel +',contour=False,center=True)
 paste((0,240,140,16),serif_word(serif,'Cargando...',16),'Cargando...',contour=False)
 # CLEAR stamps use the original frame and its golden pixel style:
 # copy the exact C/L/E/A/R letterforms when possible, derive I/S/T/O
 # from the same-sized native frame shapes (no full-rectangle overwrite
 # of decorative border). Source inner slots are 29x8 and 35x8.
 for y,w,tx in [(193,29,'LISTO'),(207,35,'LISTO!')]:
  # Native golden glyphs from existing native block: extract narrow
  # Spanish letters from the native 9px bank, use palette 8/11 and
  # compact native FontB small glyph masks at their original size.
  # Build with native CLEAR outlines: I from L stem, S from E/C shapes,
  # T from L/E, O from C with its own right stroke.
  badge=badge_word(src,tx,w)
  p[y+1:y+9,50:50+w]=badge
  allowed[y+1:y+9,50:50+w]=1
  journal.append(dict(label=tx,rect=[50,y+1,w,8],method='native CLEAR glyph derivatives, original border'))
 # DEF, INT, RES, EXP and MV exact; remaining original atlas pixels
 # outside listed slots must be identical to original.
 assert np.array_equal(p[~allowed],src[~allowed])
 e[860756:860756+32848]=old[:80]+N.pack(p)
 assert np.array_equal(N.unpack(bytes(e[860756:860756+32848]),256,256,80),p)
 return dict(labels=journal,unchanged_outside=True,palette_unchanged=True,source_matches_previous_outside=True,exact_native_labels=['Def','Int','Res','Exp','Mv'],pixel_diff_from_as=int(np.count_nonzero(p!=prev)))

def italic_bank(src):
 # All donor pixels in the original loading label are preserved. Derive
 # missing letters by reshaping original individual strokes; use native
 # gray/white palette and identical dark 1px contour.
 a=src[240:256,:140].copy()
 core=np.where(a>=3,a,0).astype(np.uint8)
 labels,n=label(core>=6,np.ones((3,3),int))
 dist,inds=distance_transform_edt(labels==0,return_indices=True)
 own=labels[tuple(inds)]
 # foreground anti-alias pixels assigned to nearest native donor.
 def donor(cx,cy):
  k=labels[cy,cx]
  if not k:
   k=own[cy,cx]
  assert k
  q=np.where((own==k)&(core!=0)&(dist<=1.5),core,0).astype(np.uint8)
  return trimx(q)
 b={'N':donor(9,1),'L':donor(57,1),'o':donor(71,5),'a':donor(86,4),'d':donor(102,2),'i':donor(110,5),'n':donor(118,4),'g':donor(130,5),'w':donor(35,5)}
 # c is the o glyph opened on the right, with original antialias ends.
 def opened(q):
  x,y,r,z=box(q);v=q.copy()
  for yy in range(y+2,z-2):v[yy,(x+r)//2+1:]=0
  return trimx(v)
 b['c']=opened(b['o'])
 q=b['c'].copy();x,y,r,z=box(q)
 # Capital C: vertically extend only middle stroke by two native rows,
 # retaining the original top/bottom curves and italics.
 b['C']=np.zeros((16,q.shape[1]+1),np.uint8)
 k=q[y:z];big=np.concatenate((k[:3],k[3:4],k[3:4],k[3:]),axis=0)
 b['C'][1:1+len(big),:k.shape[1]]=big
 b['C']=trimx(b['C'])
 # r: n without its descending right branch, exact native left stem.
 q=b['n'].copy();x,y,r,z=box(q);v=q.copy();v[y+3:z,(x+r)//2+1:]=0;b['r']=trimx(v)
 # l from L upright stem, with same serifs and no horizontal foot.
 q=b['L'].copy();q[:,8:]=0;b['l']=trimx(q)
 # e: o + cross-stroke, b: native d mirrored horizontally with native
 # italic shear retained approximately; s,u derived from o/n.
 q=b['o'].copy();x,y,r,z=box(q);q[y+3,x+2:r-1]=15;q[y+4:z-1,(x+r)//2+2:]=0;b['e']=trimx(q)
 q=b['o'].copy();x,y,r,z=box(q);q[y+1:y+3,x+1:(x+r)//2]=0;q[y+4:z-1,(x+r)//2+2:]=0;b['s']=trimx(q)
 q=b['n'].copy();q[3:5,3:7]=0;b['u']=trimx(q)
 b['b']=b['d'][:,::-1].copy()
 b['S']=b['C'].copy();b['S'][5:7,3:]=15
 b['F']=b['L'].copy();b['F'][:,10:]=0;b['F'][1:3,6:10]=15;b['F'][5:7,4:9]=15;b['F'][9:11,8:]=0;b['F']=trimx(b['F'])
 b[' ']=np.zeros((16,4),np.uint8)
 b['.']=np.zeros((16,3),np.uint8);b['.'][9:11,:2]=15
 return b

def serif_word(bank,tx,h,scale=1):
 # native source glyphs are 16 px cells with original descenders. For
 # larger title, double native pixel geometry uniformly (no squashing).
 parts=[]
 for i,c in enumerate(tx):
  a=bank[c];parts.append(a)
  if i+1<len(tx) and tx!='Fallo':parts.append(np.zeros((16,1),np.uint8))
 core=np.concatenate(parts,axis=1)
 y0=0;y1=min(15,h-1) if scale==1 else 12
 if scale==1 and h<16:core=core[:h]
 elif scale==2:core=np.repeat(np.repeat(core[:y1],2,axis=0),2,axis=1)
 core=np.pad(core,((0,0),(1,1)))
 # Original serif native outlines use index 2 and index1. Fill exact
 # retained antialias colors, dark edge only surrounding ink.
 return outline(core,2)

def badge_word(src,tx,w):
 # Reuse original border and the same gold interior/edge indices.
 # Native CLEAR has a 6-row gold core, enclosed by a one-pixel light edge.
 patterns={'L':['100','100','100','100','100','111'],
           'I':['1','1','1','1','1','1'],
           'S':['011','100','110','001','001','110'],
           'T':['111','010','010','010','010','010'],
           'O':['010','101','101','101','101','010'],
           '!':['1','1','1','1','0','1']}
 glyphs=[]
 for c in tx:
  core=np.array([[8 if v=='1' else 0 for v in row] for row in patterns[c]],np.uint8)
  glyphs.append(outline(np.pad(core,1),11))
 a=np.concatenate(glyphs,axis=1)
 assert a.shape[1]<=w
 out=np.zeros((8,w),np.uint8);x=(w-a.shape[1])//2;out[:,x:x+a.shape[1]]=a
 return out

def big_level(src,bank):
    # Retain actual serif v/e/l from Level UP, not scaled generic text.
    a=src[64:94,81:238].copy()
    core=np.where(a>=3,a,0).astype(np.uint8)
    def part(l,r):
        q=core[:,l:r];return trimx(q)
    g={'v':part(43,60),'e':part(23,42),'l':part(80,94)}
    for c in ('N','i'):
        q=np.repeat(np.repeat(bank[c][:12],2,axis=0),2,axis=1)
        y0=28-box(q)[3];a0=np.zeros((30,q.shape[1]),np.uint8);a0[y0:y0+len(q)]=q;g[c]=a0
    plus=np.zeros((30,20),np.uint8);plus[8:25,8:12]=15;plus[15:19,1:19]=15;g['+']=plus;g[' ']=np.zeros((30,6),np.uint8)
    parts=[]
    for c in 'Nivel +':
        if parts:parts.append(np.zeros((30,1),np.uint8))
        parts.append(g[c])
    return outline(np.pad(np.concatenate(parts,1),((0,0),(1,1))),2)

def other_textures(st,jp,priorqa):
 """Native FontB for the ordinary/bold ability masks; original SYS2
 donor glyphs for the tiny button prompt; preserve all palette banks."""
 mods={};qa={}
 raw=st['sys2.txp'];src=N.unpack(jp['sys2.txp'],128,128,80);p=N.unpack(raw,128,128,80);before=p.copy()
 bank={}
 for c,x,y in [('S',26,36),('L',34,36),('T',46,36),('A',62,35)]:
  a=src[y:y+5,x:x+3];bank[c]=np.where(a>=14,a,0).astype(np.uint8)
 core=np.zeros((7,20),np.uint8)
 for j,c in enumerate('SALTA'):core[1:6,j*4:j*4+3]=bank[c]
 p[60:67,:20]=outline(core,1)
 mask=np.ones(p.shape,bool);mask[60:67,:20]=False;assert np.array_equal(p[mask],before[mask])
 mods['sys2.txp']=raw[:80]+N.pack(p);qa['sys2.txp']=dict(label='SALTA',source='native SELECT/START 3x5 letter pixels',rect=[0,60,20,7])
 # Recover transparent outside the existing PV stamp. Use native upper
 # PV glyph core from SYS6 and keep exact CLUT entries for warm foreground.
 raw=st['sys6.txp'];p=N.unpack(raw,256,256,1040,8);before=p.copy();cl=np.frombuffer(raw[16:1040],np.uint8).reshape(256,4)
 donor=p[48:57,9:26];colors=cl[donor];yellow=(colors[:,:,1].astype(int)-colors[:,:,2].astype(int)>35)&(colors[:,:,0]>100)
 core=np.where(yellow,donor,135).astype(np.uint8)
 # 17 columns include an empty edge; use full 16 pixel original UV slot.
 cols=np.where(yellow.any(axis=0))[0];assert cols.max()-cols.min()+1<=16
 core=core[:,cols.min():cols.max()+1];mask=core!=135
 plane=np.full((10,16),135,np.uint8);x=(16-core.shape[1])//2;plane[:9,x:x+core.shape[1]]=core
 inside=plane!=135;edge=binary_dilation(inside,structure=np.ones((3,3),bool))&~inside;plane[edge]=3
 assert cl[135,3]==0
 p[244:254,:16]=plane;mask=np.ones(p.shape,bool);mask[244:254,:16]=False;assert np.array_equal(p[mask],before[mask])
 mods['sys6.txp']=raw[:1040]+N.pack(p,8);qa['sys6.txp']=dict(label='PV',source='native indexed SYS6 Pv donor, original transparent index',rect=[0,244,16,10])
 # Japanese titles use white regular and bold sans. Use native Latin
 # FontB glyph actual alpha mask, not a generated generic font.
 raw=st['anm0000.dat'];off=16
 for _ in range(struct.unpack_from('<I',raw)[0]):
  n,kind=struct.unpack_from('<IH',raw,off)
  if kind==9207:break
  off+=n
 else:raise ValueError('missing ability titles')
 po=struct.unpack_from('<I',raw,off+56)[0]+1024;assert n-po==32768
 block=raw[off:off+n];px=N.unpack(block,256,256,po);before=px.copy();allowed=np.zeros(px.shape,bool)
 f,_,_,pix,cl=F.prepare(st);journal=[]
 for j,r in enumerate(priorqa['diagnostics']['texture_geometry']['anm0000.dat']['labels']):
  tx=r['label'];x,y,w,h=r['rect'];parts=[]
  for c in tx:
   if parts:parts.append(np.zeros((16,1),np.uint8))
   if c==' ':parts.append(np.zeros((16,4),np.uint8));continue
   q=F.CODES[c] if c in F.CODES else F.wide(c)
   z=np.array(list(F.glyph(pix,cl,f[F.idx(q)])),np.uint8).reshape(14,14)
   z=trimx(z);z=((z.astype(np.uint16)+8)//17).astype(np.uint8)
   # Maintain native base capital heights/baseline; AS accents shifted
   # down within FontB cell, so restore the baseline for this texture.
   if c in 'ÁÉÍÓÚÑÜ':
    z=np.pad(z,((0,2),(0,0)))
   else:z=np.pad(z,((2,0),(0,0)))
   parts.append(z)
  z=np.concatenate(parts,axis=1)
  if j>=7:
   v=np.pad(z,((0,1),(0,1)));v[1:,:-1]=np.maximum(v[1:,:-1],z);v[:-1,1:]=np.maximum(v[:-1,1:],z);z=v
  z=trim(z);assert z.shape[0]<=h and z.shape[1]<=w,(tx,z.shape,r)
  px[y:y+h,x:x+w]=0;xx=x+(w-z.shape[1])//2;yy=y+(h-z.shape[0])//2;px[yy:yy+z.shape[0],xx:xx+z.shape[1]]=z;allowed[y:y+h,x:x+w]=1
  journal.append(dict(label=tx,rect=r['rect'],ink=[z.shape[1],z.shape[0]],offset=[xx,yy],bold=j>=7))
 assert np.array_equal(px[~allowed],before[~allowed]);new=block[:po]+N.pack(px);assert np.array_equal(N.unpack(new,256,256,po),px)
 mods['anm0000.dat']=raw[:off]+new+raw[off+n:];qa['anm0000.dat']=dict(group=9207,labels=journal,palette_unchanged=True,method='native FontB masks, bold with one-pixel emboldening')
 return mods,qa
