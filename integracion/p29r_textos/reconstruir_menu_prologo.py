"""P29R menu/intro reconstruction. Local authentic JP members only.
Requires numpy, Pillow and the exact locally installed fonts. No -O.
Never writes commercial inputs; no complete ISO is distributed.
"""
import argparse,hashlib,struct,json
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
def sha(b):return hashlib.sha256(b).hexdigest()
def intro_rebuild(orig,lines,font):
 assert sha(orig)=="4b985673ab0a62d0907214192674476d6c51750e0261915fad9709c18c9f1de3"
 OFF=0xc60;S=65536
 def decode(b,i):
  a=np.frombuffer(b[OFF+i*S:OFF+(i+1)*S],dtype='u1').reshape(32,16,8,16).transpose(0,2,1,3).reshape(256,256)
  return np.stack([a&15,a>>4],axis=-1).reshape(256,512).copy()
 def encode(a):
  b=a[:,::2]|(a[:,1::2]<<4);return b.reshape(32,8,16,16).transpose(0,2,1,3).tobytes()
 def cut(i):return struct.unpack_from('<8H',orig,0x55c+i*16)
 out=bytearray(orig);base=[decode(orig,i) for i in range(4)];A=[a.copy() for a in base];masks=[np.zeros_like(a,dtype=bool) for a in A]
 for i in range(1,23):
  t,_,_,_,x,y,w,h=cut(i);A[t][y:y+h,x:x+w]=0;masks[t][y:y+h,x:x+w]=True
 for i,j,mi,si,(x,y,w,h),ink_h,text in lines:
  t=cut(i)[0];assert cut(j)[0]==t+2
  f=ImageFont.truetype(str(font),64)
  bb=f.getbbox(text);im=Image.new('L',(bb[2]-bb[0]+8,bb[3]-bb[1]+8))
  ImageDraw.Draw(im).text((4-bb[0],4-bb[1]),text,font=f,fill=255);im=im.crop(im.getbbox())
  iw=min(w-10,round(im.width*ink_h/im.height))
  im=im.resize((iw,ink_h),Image.Resampling.LANCZOS)
  main=Image.new('L',(w,h));main.paste(im,((w-iw)//2,(h-ink_h)//2))
  shadow=Image.new('L',(w,h));shadow.paste(im,((w-iw)//2,(h-ink_h)//2+2));shadow=shadow.filter(ImageFilter.GaussianBlur(1.3))
  for k,p,a in [(i,t,np.array(main)),(j,t+2,np.minimum(np.array(shadow,dtype=float)*1.8,255))]:
   region=A[p][y:y+h,x:x+w];assert not region.any()
   region[:]=np.rint(a.astype(float)*15/255).astype('u1')
   masks[p][y:y+h,x:x+w]=True
   struct.pack_into('<8H',out,0x55c+k*16,*cut(k)[:4],x,y,w,h)
  for k in {mi,si}:
   tr=list(struct.unpack_from('<8h',orig,0x6dc+k*16));tr[2:6]=[w//2,h//2,100,100]
   struct.pack_into('<8h',out,0x6dc+k*16,*tr)
 for i,a in enumerate(A):
  assert np.array_equal(a[~masks[i]],base[i][~masks[i]])
  assert encode(base[i])==orig[OFF+i*S:OFF+(i+1)*S]
  out[OFF+i*S:OFF+(i+1)*S]=encode(a)
  assert np.array_equal(decode(out,i),a)
 assert out[:0x55c]==orig[:0x55c] and out[0x85c:OFF]==orig[0x85c:OFF] and out[OFF+4*S:]==orig[OFF+4*S:]
 assert out[0x55c+23*16:0x55c+24*16]==orig[0x55c+23*16:0x55c+24*16]
 assert out[0x6dc+22*16:0x6dc+24*16]==orig[0x6dc+22*16:0x6dc+24*16]
 return bytes(out)
def presenta_rebuild(orig,edited,font):
 assert sha(orig[0x40c60:])=="76e03cc1de2b5e12b4c2ad4d8f44562171a8d83aa4ba7c6c62f3366b604fd5f9"
 assert orig[0x40c60:]==edited[0x40c60:]
 a=np.frombuffer(orig[0x41180:],dtype='u1').reshape(16,8,8,16).transpose(0,2,1,3).reshape(128,128)
 base=np.stack([a&15,a>>4],axis=-1).reshape(128,256);px=base.copy()
 x,y,w,h=96,29,118,22
 f=ImageFont.truetype(str(font),88);b=f.getbbox('Presenta')
 im=Image.new('L',(b[2]-b[0]+8,b[3]-b[1]+8))
 ImageDraw.Draw(im).text((4-b[0],4-b[1]),'Presenta',font=f,fill=255)
 im=im.crop(im.getbbox());ih=min(h-2,round(im.height/4));iw=min(w-2,round(im.width*ih/im.height))
 im=im.resize((iw,ih),Image.Resampling.LANCZOS)
 px[y:y+h,x:x+w]=0
 px[y+(h-ih)//2:y+(h-ih)//2+ih,x+(w-iw)//2:x+(w-iw)//2+iw]=np.rint(np.array(im).astype(float)*15/255).astype('u1')
 mask=np.zeros_like(px,bool);mask[y:y+h,x:x+w]=True
 assert np.array_equal(base[~mask],px[~mask])
 b=px[:,::2]|(px[:,1::2]<<4)
 out=edited[:0x41180]+b.reshape(16,8,8,16).transpose(0,2,1,3).tobytes()
 assert len(out)==len(orig) and out[:0x41180]==edited[:0x41180]
 return out
def patch_elf(raw,recipe,fnt):
 assert sha(raw)==recipe['source_sha256']
 ft=struct.unpack('<11616H',fnt);out=bytearray(raw);rev=[]
 for o,jp,es in recipe['menu']:
  before=jp.encode('cp932');dst=es.encode('ascii')
  assert raw[o:o+len(before)+1]==before+b'\0'
  assert len(dst)<=len(before) and all(ft[b-31] for b in dst)
  out[o:o+len(before)]=dst+b'\0'*(len(before)-len(dst));rev.append((o,before))
 before=bytes.fromhex(recipe['before']);after=bytes.fromhex(recipe['after'])
 for o in recipe['mips_offsets']:
  assert raw[o:o+4]==before
  out[o:o+4]=after;rev.append((o,before))
 check=bytearray(out)
 for o,b in rev:check[o:o+len(b)]=b
 assert bytes(check)==raw and sha(out)==recipe['target_sha256']
 return bytes(out)
def main():
 p=argparse.ArgumentParser(description=__doc__)
 for n in ('anm','elf','fnt','noto','liberation','out'):p.add_argument(n,type=Path)
 a=p.parse_args()
 rec=json.loads(Path(__file__).with_name('receta_menu_prologo.json').read_text(encoding='utf8'))
 orig=a.anm.read_bytes();r=rec['intro']
 assert sha(a.noto.read_bytes())==r['font_sha256'] and sha(a.liberation.read_bytes())==r['presenta_font_sha256']
 narrative=intro_rebuild(orig,r['lines'],a.noto)
 assert sha(narrative)==r['narrative_sha256']
 intro=presenta_rebuild(orig,narrative,a.liberation)
 assert sha(intro)==r['target_sha256']
 e=patch_elf(a.elf.read_bytes(),rec['elf'],a.fnt.read_bytes())
 a.out.mkdir(parents=True,exist_ok=False)
 (a.out/'anm3000_p29r.dat').write_bytes(intro)
 (a.out/'EBOOT_p29r_piloto.elf').write_bytes(e)
 print(json.dumps(dict(anm=sha(intro),elf=sha(e),runtime_verified=False),indent=2))
if __name__=='__main__':main()
