import argparse, hashlib, struct, string, json
from pathlib import Path
import numpy as np
sha=lambda b:hashlib.sha256(b).hexdigest()
names=('fontB.fnt','fontB.ftd','FontB0000.txp','FontB0001.txp')

def lzs_decompress(data):
 ext,size,comp,mark=struct.unpack_from('<4sIIB',data); assert comp+4==len(data)
 out=bytearray();i=16
 while len(out)<size:
  b=data[i];i+=1
  if b!=mark:out.append(b);continue
  dist=data[i];i+=1
  if dist==mark:out.append(mark);continue
  if dist>mark:dist-=1
  n=data[i];i+=1
  assert dist and dist<=len(out)
  if n<=dist:out.extend(out[len(out)-dist:len(out)-dist+n])
  else:
   for k in range(n):out.append(out[-dist])
 assert i==len(data) and len(out)==size
 return bytes(out)

def members(raw):
 n=struct.unpack_from('<I',raw)[0];base=16+32*n;last=0;out={}
 for i in range(n):
  end,name=struct.unpack_from('<I28s',raw,16+32*i);out[name.split(b'\0')[0].decode('cp932')]=raw[base+last:base+end];last=end
 assert base+last==len(raw)
 return out

def idx(p):
 a,b=p;return 96+(a-0x81 if a<=0x9f else 31+a-0xe0)*192+b-0x40

def pix(raw):
 data=np.frombuffer(raw[1040:],dtype=np.uint8).reshape(64,16,8,16).transpose(0,2,1,3).reshape(512,256)
 a=np.empty((512,512),dtype=np.uint8);a[:,::2]=data&15;a[:,1::2]=data>>4;return a

def alpha(raw):return np.array([raw[19+4*i] for i in range(16)],dtype=np.uint8)

def tiles(m):return [alpha(m[n])[pix(m[n])] for n in names[2:]]

def loc(g):pg,s=divmod(g,1296);return pg,(s//36)*14,(s%36)*14

def tile(p,g):pg,y,x=loc(g);return p[pg][y:y+14,x:x+14]

def width(t):
 x=np.where(t>0)[1];return int(x.max()-x.min()+1) if x.size else 0

def fontindex(p):
 return p[0]-31 if len(p)==1 else idx(p)

def wide(c):return chr(ord(c)+0xfee0).encode('cp932')

def mask(code):
 r=manual[code].split('/')
 assert len(r)==14,(code,len(r))
 return levels[np.array([[int(x,16) for x in y.ljust(14,'0')] for y in r])]

def widen(t,w):
 ys,xs=np.where(t>0);l,r=int(xs.min()),int(xs.max())+1
 if r-l==w:return t.copy()
 # nearest column resampling preserves native 4-bit alpha levels
 out=np.zeros((14,14),dtype=np.uint8);x0=min(l,14-w)
 ix=np.minimum((np.arange(w)*(r-l)/w).astype(int),r-l-1)
 out[:,x0:x0+w]=t[:,l:r][:,ix]
 return out

def replace_start(raw,replacements):
 n=struct.unpack_from('<I',raw)[0];base=16+32*n;old=members(raw);head=bytearray(raw[:base]);body=bytearray()
 for i,(name,v) in enumerate(old.items()):
  body.extend(replacements.get(name,v));struct.pack_into('<I',head,16+32*i,len(body))
 result=bytes(head+body)
 check=members(result)
 assert all(check[k]==replacements.get(k,v) for k,v in old.items())
 return result

letters=string.ascii_letters
gids=[2437, 2438, 2439, 2441, 2442, 2443, 2444, 2445, 2447, 2450, 2451, 2452, 2453, 2454, 2455, 2456, 2457, 2458, 2459, 2460, 2461, 2462, 2463, 2465, 2466, 2468, 2469, 2471, 2472, 2473, 2474, 2475, 2476, 2479, 2452, 2480, 2481, 2482, 2483, 2484, 2485, 2486, 2487, 2488, 2489, 2490, 2491, 2492, 2493, 2494, 2495, 2496]
dg=[2497, 2498, 2499, 2500, 2501, 2502, 2503, 2504, 2506, 2507]
manual={'3f': '/04779b9/9ffffff5/cd4447f7/16000ef3/4400ff6/0003f4/001ef/004f8/003b6/00244/007ff/006bd/',
 '8141': '/////////00271/00af7/004ad/0dad/0000001',
 '8144': '///////////0007fb/0007fb/',
 '8163': '//////////0271006400172/0af703fe007fa/04a20097002a4/',
 '8169': '0000006f4/000002e7/000009e1/00000f8/00004f4/00007f/00007f/00007f/00005f3/00002f6/00000cb/000005f4/000000ad1/000000175',
 'f040': '00008e/0008e3/000f8/00262/07fff9/0e908f/1438ef/09fd8f/3f704f/6f54df/1dffcf5/0042142//',
 'f041': '00008e/0008e3/000f8/00152/08eef8/2f909f3/6f989f4/7f87872/5f20283/2f918f2/06eff8/00041//',
 'f042': '0027f/004f//0028/004f/004f/004f/004f/004f/004f/004f/0014//',
 'f043': '00008e/0008e3/000f8/00161/08ffe8/5f808f3/7f000f8/8f000f7/7f000f8/5f808f3/08efe8/0014//',
 'f044': '00008e/0008e3/000f8/2800272/4f004f4/4f004f4/4f004f4/4f004f4/4f005f4/4f22bf4/0efeaf4/0041141//',
 'f047': '00007f/0000f/002f2/004f4/004f4/004f4/004f4/004f4/004f4/004f4/004f4/0004//001',
 'f04a': '00df006/0f24df/040004/28026/4fbffd/4fd24f3/4f600f4/4f100f4/4f000f4/4f000f4/4f000f4/1400041//',
 'f04c': '0fa00fa/40004//2800272/4f004f4/4f004f4/4f004f4/4f005f4/4f22bf4/0efeaf4/0041141//',
 'f04e': '/000db6/000ff7/000442/0006b3/0008f4/000fe1/004f3/06ff0044/3fe00061/7f7444dc/5ffffff9/09b9774/',
 'f04f': '/00bb3/00ff4/00441/0068/00af/00bf/00bf/00bf/00bf/00bf/0067//',
 'f050': '////000000900009/00000e0000f/0000e0000e/000f0000f/00e0000e/000f0000f/0000e0000e/00000e0000f/000000900009/',
 'f051': '////00900009/000e0000e/0000e0000e/00000f0000f/000000e0000e/00000f0000f/0000e0000e/000e0000e/00900009/'}
levels=np.array([0,17,34,51,68,85,102,119,135,153,170,187,204,221,238,255],dtype=np.uint8)

def construct():
 f=list(jf); t=list(struct.unpack('<11616H',jmem[names[1]])); dst=[a.copy() for a in jt]; changed={}; audit=[]
 def put(code,g,bitmap,origin):
  i=fontindex(code);old=f[i];pg,y,x=loc(g)
  if g in changed:assert np.array_equal(changed[g],bitmap),(code,g)
  else:
   if g>=2417:assert g not in jf[1:] and not np.any(tile(jt,g)),g
   else:assert jf[i]==g,(code,g,jf[i])
   dst[pg][y:y+14,x:x+14]=bitmap;changed[g]=bitmap.copy()
  f[i]=g
  # FTD is native edge trimming, NOT P29A runtime advance table.
  xs=np.where(bitmap>0)[1]
  if xs.size: t[i]=int(xs.min())|(int(13-xs.max())<<8)
  audit.append(dict(code=code.hex(),gid=g,old_gid=old,ink=width(bitmap),origin=origin,alpha_sha256=sha(bitmap.tobytes())))
 for c,g in zip(letters,gids):
  code=wide(c); donor=tile(et,ef[idx(code)])
  target={'a':8,'e':8,'o':8,'m':11,'w':11,'M':11,'W':12}.get(c,width(donor))
  put(code,g,widen(donor,target),'EN wide Latin; adapted ink width')
 for c,g in zip(string.digits,dg):
  code=wide(c);donor=tile(et,ef[ord(c)-31]);target=6 if c=='1' else 9
  put(code,g,widen(donor,target),'EN ASCII digit; adapted ink width')
 chars='áéíóúÁÉÍÓÚñÑüÜ¿¡«»'
 for i,c in enumerate(chars):
  code=bytes((0xf0,0x40+i));key=code.hex()
  if key in manual:bitmap=mask(key);origin='RC041 manual'
  else:
   # recreate uppercase accent with existing donor Latin, not a restored original bitmap
   b=tile(et,ef[idx(wide(c.translate(str.maketrans('ÁÉÓÚÑÜ','AEOUNU'))))]);bitmap=np.zeros_like(b);bitmap[2:]=b[:12]
   points=[(3,1),(4,0),(5,0)] if c in 'ÁÉÓÚ' else [(1,1),(2,0),(3,0),(4,1),(5,1),(6,0)] if c=='Ñ' else [(1,0),(2,0),(5,0),(6,0)]
   for x,y in points:bitmap[y,x]=255
   origin='new uppercase accent candidate from EN Latin'
  put(code,2417+i,bitmap,origin)
 for code,g,src in [('8141',2515,'8141'),('2c',2516,'8141'),('8142',2518,'8144'),('2e',2519,'8144'),('8144',71,'8144'),('8163',81,'8163'),('8169',84,'8169'),('8148',74,'3f'),('3f',2522,'3f')]:
  put(bytes.fromhex(code),g,mask(src),'RC041 manual punctuation')
 # ensure actual glyph mapping for journal's known ASCII symbols if original missing; donor native mapped glyph verified no overwrites
 for c in '*=;\\]_':
  code=wide(c);i=idx(code)
  if not f[i]:
   g=ef[ord(c)-31]
   if not g: continue
   dest=next(k for k in range(2530,2592) if k not in changed and k not in jf[1:] and not np.any(tile(jt,k)))
   put(code,dest,tile(et,g).copy(),'EN ASCII symbol; new safe slot')
 # preserve unrelated pixels and palettes; pack indices resolved against JP CLUT
 outputs={names[0]:struct.pack('<11616H',*f),names[1]:struct.pack('<11616H',*t)}
 for i,n in enumerate(names[2:]):
  raw=jmem[n];pal=alpha(raw);lookup={int(a):k for k,a in enumerate(pal)}
  idxpix=np.array([lookup[int(v)] for v in dst[i].ravel()],dtype=np.uint8).reshape(512,512)
  packed=idxpix[:,::2]|(idxpix[:,1::2]<<4)
  b=raw[:1040]+packed.reshape(64,8,16,16).transpose(0,2,1,3).tobytes()
  assert np.array_equal(alpha(b)[pix(b)],dst[i]);outputs[n]=b
 return outputs,audit,changed,dst


def main():
 global jmem, emem, jf, ef, jt, et
 p=argparse.ArgumentParser()
 p.add_argument("jp_start",type=Path)
 p.add_argument("en_start",type=Path)
 p.add_argument("talk",type=Path)
 p.add_argument("out",type=Path)
 a=p.parse_args()
 jp=a.jp_start.read_bytes();en=a.en_start.read_bytes();talk=a.talk.read_bytes()
 assert sha(jp)=="fdaa31cbdebf34369eed3d560e9c20a1b656a582a5b12af4f5d4289f5cce340f"
 assert sha(en)=="22be383708fe5520cf9da7efa302a2502a9fca82727874b644ab64ad2d72620a"
 assert sha(talk)=="ee6c23cc061426915c4dd1a02f530ba3790bf94ccfca85a4f64c8ef4afd929b5"
 jr=lzs_decompress(jp);er=lzs_decompress(en)
 jmem=members(jr);emem=members(er)
 jf=struct.unpack('<11616H',jmem[names[0]]);ef=struct.unpack('<11616H',emem[names[0]])
 jt=tiles(jmem);et=tiles(emem)
 fontout,audit,changed,dst=construct()
 for pg in (0,1):
  allowed=np.zeros((512,512),bool)
  for g in changed:
   page,y,x=loc(g)
   if page==pg:allowed[y:y+14,x:x+14]=True
  assert np.array_equal(jt[pg][~allowed],dst[pg][~allowed])
  assert fontout[names[2+pg]][:1040]==jmem[names[2+pg]][:1040]
 raw=replace_start(jr,{**fontout,'talk00.dat':talk})
 assert sha(raw)=="a2baa88ca3283235f1348da42960c94e404bd134509d856fd759a14461684abf"
 a.out.mkdir(parents=True,exist_ok=False)
 (a.out/"START_P29R.raw").write_bytes(raw)
 (a.out/"qa_font.json").write_text(json.dumps({"glyphs":audit,"hashes":{k:sha(v) for k,v in fontout.items()},"start_raw_sha256":sha(raw),"runtime_verified":False},indent=2),encoding="utf8")
if __name__=="__main__":main()
