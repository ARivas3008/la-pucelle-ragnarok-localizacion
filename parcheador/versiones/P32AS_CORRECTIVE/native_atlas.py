"""Manual PSP indexed-pixel label work. No palettes/UV geometry altered
except objective text positions inside their original source rectangles."""
import numpy as np
from pathlib import Path
# Original hand-authored 5x7 glyph masks; one-pixel native-palette outline.
MASK={
'A':('01110','11011','11011','11111','11011','11011','11011'),
'B':('11110','11011','11011','11110','11011','11011','11110'),
'C':('01111','11000','11000','11000','11000','11000','01111'),
'D':('11110','11011','11011','11011','11011','11011','11110'),
'E':('11111','11000','11000','11110','11000','11000','11111'),
'F':('11111','11000','11000','11110','11000','11000','11000'),
'G':('01111','11000','11000','11011','11011','11011','01111'),
'H':('11011','11011','11011','11111','11011','11011','11011'),
'I':('111','010','010','010','010','010','111'),
'J':('00111','00011','00011','00011','11011','11011','01110'),
'K':('11011','11011','11110','11100','11110','11011','11011'),
'L':('11000','11000','11000','11000','11000','11000','11111'),
'M':('11011','11111','11111','11011','11011','11011','11011'),
'N':('11001','11101','11101','11011','11011','11011','11011'),
'O':('01110','11011','11011','11011','11011','11011','01110'),
'P':('11110','11011','11011','11110','11000','11000','11000'),
'Q':('01110','11011','11011','11011','11011','11110','01101'),
'R':('11110','11011','11011','11110','11011','11011','11011'),
'S':('01111','11000','11000','01110','00011','00011','11110'),
'T':('11111','00100','00100','00100','00100','00100','00100'),
'U':('11011','11011','11011','11011','11011','11011','01110'),
'V':('11011','11011','11011','11011','11011','01110','00100'),
'W':('11011','11011','11011','11011','11111','11111','01010'),
'X':('11011','11011','01110','00100','01110','11011','11011'),
'Y':('11011','11011','01110','00100','00100','00100','00100'),
'Z':('11111','00011','00110','01100','11000','11000','11111'),
'!':('1','1','1','1','1','0','1'),
'.':('0','0','0','0','0','0','1'),
'+':('00000','00100','00100','11111','00100','00100','00000'),
'-':('00000','00000','00000','11111','00000','00000','00000'),
' ':('00',)*7,
}
def pixtext(tx):
 cols=[]
 hasaccent=any(c in 'ÁÉÍÓÚ' for c in tx)
 for c in tx:
  base={'Á':'A','É':'E','Í':'I','Ó':'O','Ú':'U'}.get(c,c)
  m=np.array([[v=='1' for v in row] for row in MASK[base]],bool)
  if hasaccent:
   body=m;m=np.pad(body,((2,0),(0,0)))
   if c!=base:m[0,min(m.shape[1]-1,3)]=True;m[1,min(m.shape[1]-1,2)]=True
  if cols: cols.append(np.zeros((m.shape[0],1),bool))
  cols.append(m)
 return np.concatenate(cols,axis=1)
def resize_mask(m,w,h):
 # nearest-neighbour sampling only; no generative reconstruction
 y=np.minimum(np.arange(h)*m.shape[0]//h,m.shape[0]-1)
 x=np.minimum(np.arange(w)*m.shape[1]//w,m.shape[1]-1)
 return m[y[:,None],x[None,:]]
def stamp(p,rect,label,fg=15,edge=1,scale=1,center=False):
 x,y,w,h=rect;m=pixtext(label)
 ww=min(w-2,m.shape[1]*scale);hh=min(h-2,m.shape[0]*scale)
 assert ww>=len(label)*2 and hh>=4,(label,rect)
 m=resize_mask(m,ww,hh)
 # Native 1px outline and fill; leave row/slot dimensions unchanged.
 b=np.pad(m,1);d=b.copy()
 for dy in range(-1,2):
  for dx in range(-1,2):
   d|=np.roll(np.roll(b,dy,axis=0),dx,axis=1)
 z=np.zeros(b.shape,np.uint8);z[d]=edge;z[b]=fg
 area=p[y:y+h,x:x+w];area[:]=0
 yy=(h-z.shape[0])//2;xx=(w-z.shape[1])//2 if center else 0
 area[yy:yy+z.shape[0],xx:xx+z.shape[1]]=z
 return dict(label=label,rect=rect,ink=[ww,hh],native_indices=[fg,edge])
def unpack(raw,w,h,off,bpp=4):
 d=np.frombuffer(raw[off:],np.uint8);bw=w if bpp==8 else w//2
 assert d.size==bw*h
 d=d.reshape(h//8,bw//16,8,16).transpose(0,2,1,3).reshape(h,bw)
 return d.copy() if bpp==8 else np.stack((d&15,d>>4),axis=-1).reshape(h,w)
def pack(p,bpp=4):
 d=p if bpp==8 else p[:,::2]|(p[:,1::2]<<4)
 h,w=d.shape
 return d.reshape(h//8,8,w//16,16).transpose(0,2,1,3).tobytes()
def hud(e):
 o=860756;n=80+32768;raw=bytes(e[o:o+n]);assert raw[:16]==bytes.fromhex('00010001100000001000010001000100')
 p=unpack(raw,256,256,80);orig=p.copy();changes=[]
 # Native SYS1 texture loaded into 0x08a0cdf0 at startup (682908-682924).
 # Groups exactly match the source rectangles of equipment/status panels.
 for x,y,w,h,label in [
 (0,130,28,9,'NV'),(0,140,28,9,'PV'),(0,150,28,9,'PE'),
 (0,160,32,9,'ATQ'),(0,170,32,9,'DEF'),(0,180,32,9,'PRE'),
 (0,190,35,9,'EXP'),(0,200,43,9,'SIG.'),
 (48,130,29,9,'MOV'),(48,140,17,9,'SAL'),
 (48,160,32,9,'INT'),(48,170,32,9,'VEL'),(48,180,32,9,'RES'),
 (88,130,43,9,'POD'),(88,140,43,9,'LON'),(88,150,43,9,'TAM'),(88,160,43,9,'PUNTOS'),
 (140,130,69,9,'NV +'),(140,140,69,9,'PV +'),(140,150,69,9,'PE +'),(140,160,69,9,'ATQ +'),
 (140,170,69,9,'DEF +'),(140,180,69,9,'INT +'),(140,190,69,9,'VEL +'),(140,200,69,9,'PRE +'),(140,210,69,9,'RES +'),
 (134,16,52,12,'FALLO'),(0,44,58,9,'NIVEL'),(63,44,48,9,'ATQ'),
 (0,53,39,8,'SUBE'),(48,53,66,8,'BAJA'),
 (82,65,154,29,'SUBE NIVEL'),(128,96,82,11,'GUARDIA'),
 (0,240,140,16,'CARGANDO...')]:
  changes.append(stamp(p,(x,y,w,h),label,scale=2 if h>=16 else 1))
 # CLEAR badges retain their exact tan border and transparent interior.
 for x,y,w,h,label in [(50,193,29,9,'LISTO'),(50,207,34,9,'LISTO!')]:
  changes.append(stamp(p,(x,y,w,h),label,fg=8,edge=11))
 allowed=np.zeros(p.shape,bool)
 for c in changes:
  x,y,w,h=c['rect'];allowed[y:y+h,x:x+w]=True
 assert np.array_equal(orig[~allowed],p[~allowed])
 dst=raw[:80]+pack(p);assert np.array_equal(unpack(dst,256,256,80),p)
 e[o:o+n]=dst
 return dict(offset=o,bytes=len(raw),labels=changes,changed_pixels=int(np.count_nonzero(p!=orig)),palette_unchanged=True)
def textures(st):
 result={};journal={}
 # Objective title and all seven individual lines: center the actual
 # nontransparent pixels inside the width passed by the original MIPS.
 raw=st['sys4.txp'];p=unpack(raw,256,256,1040);orig=p.copy();log=[]
 for y,z,left,right,width in [(5,29,6,110,110),(32,48,4,129,200),(55,72,4,178,256),(80,93,141,245,256),(101,120,4,119,152),(124,144,4,130,256),(149,168,57,245,256)]:
  q=p[y:z,left:right+1].copy();new=(width-q.shape[1])//2
  p[y:z,:]=0;p[y:z,new:new+q.shape[1]]=q
  assert np.array_equal(q,p[y:z,new:new+q.shape[1]])
  log.append(dict(y=y,end=z,original_x=left,new_x=new,width=q.shape[1],source_width=width))
 result['sys4.txp']=raw[:1040]+pack(p);journal['sys4.txp']=log
 # "Skip" label under the triangle; preserve the original button and CLUT.
 raw=st['sys2.txp'];p=unpack(raw,128,128,80);cl=np.frombuffer(raw[16:80],np.uint8).reshape(16,4)
 # Pick the bright native ink and the darkest nontransparent native edge.
 valid=np.flatnonzero(cl[:,3]>0);fg=int(max(valid,key=lambda i:int(cl[i,:3].sum())));edge=int(min(valid,key=lambda i:int(cl[i,:3].sum())))
 # original label at (0,60..66), the button occupies y51..59.
 jp=stamp(p,(0,60,20,7),'OMITIR',fg=fg,edge=edge)
 result['sys2.txp']=raw[:80]+pack(p);journal['sys2.txp']=[jp]
 # Additional HP at the bottom of sys6; native palette unchanged.
 raw=st['sys6.txp'];p=unpack(raw,256,256,1040,8);cl=np.frombuffer(raw[16:1040],np.uint8).reshape(256,4)
 old=p[244:254,:16];ids=set(old.flatten());ids={i for i in ids if cl[i,3]>0}
 fg=int(max(ids,key=lambda i:int(cl[i,:3].sum())));edge=int(min(ids,key=lambda i:int(cl[i,:3].sum())))
 j=stamp(p,(0,244,16,10),'PV',fg=fg,edge=edge)
 result['sys6.txp']=raw[:1040]+pack(p,8);journal['sys6.txp']=[j]
 return result,journal

def ability_titles(st):
 # Group 9207 in START/anm0000.dat. Texture is 4bpp with 16 palette banks.
 # Native palette 0 is white alpha ramp; other banks reuse the same mask.
 import struct
 raw=st['anm0000.dat'];p=16;nblocks=struct.unpack_from('<I',raw)[0]
 for _ in range(nblocks):
  n,kind=struct.unpack_from('<IH',raw,p)
  if kind==9207:break
  p+=n
 else:raise ValueError('ability title group missing')
 po=struct.unpack_from('<I',raw,p+56)[0]+1024
 assert n-po==32768
 block=raw[p:p+n];px=unpack(block,256,256,po);old=px.copy();j=[];allowed=np.zeros(px.shape,bool)
 # Seven title variants (light and bold), preserve decorated plate and
 # all source rectangles; Spanish proper names fit without line breaks.
 titles=['RAGNAROK','RÉQUIEM','TESTAMENTO','GÓSPEL','LOCURA SUPREMA','EVANGELIO','ARMAGEDÓN']
 # Horizontal source slots are inferred from the native UV atlas; the
 # wide fifth right-hand title ends at x255 and starts x118.
 for tx,rec in zip(titles*2,[
  (26,46,79,18),(28,66,79,17),(21,84,94,17),(35,102,62,17),
  (0,120,135,18),(13,139,113,18),(22,158,95,18),
  (144,106,81,20),(146,128,81,19),(139,148,96,19),(153,169,64,19),
  (119,190,136,19),(131,211,115,20),(140,234,97,20)]):
  x,y,w,h=rec
  j.append(stamp(px,rec,tx,fg=15,edge=8,scale=2,center=True));allowed[y:y+h,x:x+w]=True
 assert np.array_equal(px[~allowed],old[~allowed]);new=block[:po]+pack(px);assert np.array_equal(unpack(new,256,256,po),px)
 return raw[:p]+new+raw[p+n:],dict(group=9207,labels=j,palette_unchanged=True)
