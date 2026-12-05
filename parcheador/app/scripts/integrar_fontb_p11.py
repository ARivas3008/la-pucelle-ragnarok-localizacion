"""P11: extensión FontB JP de 18 gaiji; sin modificar EBOOT ni TALK.
Adaptado de P04, con seis mayúsculas derivadas de la fuente nativa.
Entrada autenticada por los cuatro hashes originales. Recurso local, no distribuir.
"""
import struct,json,sys
from pathlib import Path
import hashlib

def sha(b):return hashlib.sha256(b).hexdigest()

NAMES=('fontB.fnt','fontB.ftd','FontB0000.txp','FontB0001.txp')
HASHES=('fbabe00c74f29115491b4683f721eaad5d9c839c9d9d5e7cbc9ccf13b956ed08','08040642d7f85e752a97cfe85acb5d84b1a44c600ca97d6d1088e4fd9c5a2a95','b56b6af03bbbf9ccf888726565b0b9260945087c5081ea79f644719cb9e22589','a94498c1a2527150dabceee18beb258918d45d56580ae0e14f9fd2212bddf8c3')
ALPHA=[0,17,34,51,68,85,102,119,135,153,170,187,204,221,238,255]
MASKS={
'F040':'00008e/0008e3/000f8/00262/07fff9/0e908f/1438ef/09fd8f/3f704f/6f54df/1dffcf5/0042142//',
'F041':'00008e/0008e3/000f8/00152/08eef8/2f909f3/6f989f4/7f87872/5f20283/2f918f2/06eff8/00041//',
'F042':'0027f/004f//0028/004f/004f/004f/004f/004f/004f/004f/0014//',
'F043':'00008e/0008e3/000f8/00161/08ffe8/5f808f3/7f000f8/8f000f7/7f000f8/5f808f3/08efe8/0014//',
'F044':'00008e/0008e3/000f8/2800272/4f004f4/4f004f4/4f004f4/4f004f4/4f005f4/4f22bf4/0efeaf4/0041141//',
'F047':'00007f/0000f/002f2/004f4/004f4/004f4/004f4/004f4/004f4/004f4/004f4/0004//001',
'F04A':'00df006/0f24df/040004/28026/4fbffd/4fd24f3/4f600f4/4f100f4/4f000f4/4f000f4/4f000f4/1400041//',
'F04C':'0fa00fa/40004//2800272/4f004f4/4f004f4/4f004f4/4f004f4/4f005f4/4f22bf4/0efeaf4/0041141//',
'F04E':'/000db6/000ff7/000442/0006b3/0008f4/000fe1/004f3/06ff0044/3fe00061/7f7444dc/5ffffff9/09b9774/',
'F04F':'/00bb3/00ff4/00441/0068/00af/00bf/00bf/00bf/00bf/00bf/0067/',
'F050':'////000000900009/00000e0000f/0000e0000e/000f0000f/00e0000e/000f0000f/0000e0000e/00000e0000f/000000900009/',
'F051':'////00900009/000e0000e/0000e0000e/00000f0000f/000000e0000e/00000f0000f/0000e0000e/000e0000e/00900009/'
}
CHARS='áéíóúÁÉÍÓÚñÑüÜ¿¡«»'
BASES='aeiouAEIOUnNuU'
def index(code):
 a,b=code
 return 96+(a-0x81 if a<=0x9f else 31+a-0xe0)*192+b-0x40
def trans(raw, pixels=None):
 if len(raw)!=132112 or raw[:4]!=b'\x00\x02\x00\x02':raise ValueError('atlas')
 d=bytearray(raw);out=bytearray(512*512)
 for by in range(64):
  for bx in range(16):
   for y in range(8):
    s=1040+(by*16+bx)*128+y*16
    a=(by*8+y)*512+bx*32
    for x in range(16):
     if pixels is None:
      b=d[s+x];out[a+2*x]=b&15;out[a+2*x+1]=b>>4
     else:d[s+x]=pixels[a+2*x]|(pixels[a+2*x+1]<<4)
 return out if pixels is None else bytes(d)
def loc(g):
 pg,s=divmod(g,1296);return pg,(s%36)*14,(s//36)*14
def positions(g):
 pg,x,y=loc(g);return pg,[(y+i)*512+x+j for i in range(14) for j in range(14)]
def extend(m):
 if tuple(sha(m[n]) for n in NAMES)!=HASHES:raise ValueError('JP fonts not authenticated')
 f=list(struct.unpack('<11616H',m[NAMES[0]]));t=list(struct.unpack('<11616H',m[NAMES[1]]))
 oldf,oldt=f[:],t[:]
 atlas=[m[n] for n in NAMES[2:]];before=[trans(x) for x in atlas];pix=[bytearray(x) for x in before]
 allowed=[set(),set()];idxs=set();journal=[]
 for i,c in enumerate(CHARS):
  code=bytes((0xf0,0x40+i));key=code.hex().upper()
  ix=index(code);gid=2417+i
  pg,pos=positions(gid)
  if f[ix] or gid in f[1:] or any(pix[pg][j] for j in pos):raise ValueError('occupied glyph')
  alphas=[atlas[pg][19+4*j] for j in range(16)]
  if sorted(alphas)!=ALPHA:raise ValueError('CLUT')
  if key in MASKS:
   rows=MASKS[key].split('/')
   if len(rows)!=14 or any(len(z)>14 for z in rows):raise ValueError('mask dimensions')
   vals=[alphas.index(ALPHA[int(v,16)]) for z in rows for v in z.ljust(14,'0')]
   origin='RC041 manual'
  else:
   base=f[ord(BASES[i])-31];sp,spx=positions(base)
   vals=[alphas.index(atlas[sp][19+4*before[sp][j]]) for j in spx]
   if any(vals[-28:]):raise ValueError('would crop A')
   vals=[0]*28+vals[:-28]
   points=[(3,2),(4,1),(5,0)] if c in 'ÁÉÓÚ' else [(1,1),(2,0),(3,0),(4,1),(5,1),(6,0)] if c=='Ñ' else [(1,0),(2,0),(5,0),(6,0)]
   for x,y in points:vals[y*14+x]=alphas.index(255)
   origin='JP native uppercase candidate; RC041 accent method'
  for j,v in zip(pos,vals):pix[pg][j]=v
  allowed[pg].update(pos);idxs.add(ix);f[ix]=gid
  t[ix]=t[ord(BASES[i])-31] if i<14 else (0x0101 if c in '«»' else t[index(('？' if c=='¿' else '！').encode('cp932'))])
  journal.append(dict(char=c,code=key,gid=gid,origin=origin,ftd=t[ix],pixels=sum(v!=0 for v in vals)))
 out={NAMES[0]:struct.pack('<11616H',*f),NAMES[1]:struct.pack('<11616H',*t)}
 for n,raw,b,a,ok in zip(NAMES[2:],atlas,before,pix,allowed):
  z=trans(raw,a)
  if z[:1040]!=raw[:1040] or trans(z)!=a or any(x!=y and i not in ok for i,(x,y) in enumerate(zip(b,a))):raise ValueError('texture isolation')
  out[n]=z
 if any((f[i]!=oldf[i] or t[i]!=oldt[i]) and i not in idxs for i in range(len(f))):raise ValueError('metadata isolation')
 return out,journal

def missing_p02(text, fnt):
 """Preflight para P02: un par CP932 válido no implica glifo disponible.
 No aplica alias ni normalizaciones implícitas. Bloquea signos no asignados.
 fnt son los bytes de fontB.fnt del mismo contenedor a reconstruir.
 """
 f=struct.unpack('<11616H',fnt)
 if f[0]!=11615:raise ValueError('FNT header')
 missing=[]
 for c in dict.fromkeys(text):
  try:
   code=bytes((0xf0,0x40+CHARS.index(c))) if c in CHARS else ('　' if c==' ' else '、' if c==',' else '。' if c=='.' else chr(ord(c)+0xfee0) if 0x21<=ord(c)<=0x7e else c).encode('cp932')
   if len(code)!=2 or code[1]==0x7f or not ((0x81<=code[0]<=0x9f) or (0xe0<=code[0]<=0xfc)) or not (0x40<=code[1]<=0xfc) or not f[index(code)]:missing.append(c)
  except (UnicodeError,ValueError,IndexError):missing.append(c)
 return missing

def require_coverage(text, fnt):
 missing=missing_p02(text,fnt)
 if missing:raise ValueError('FontB sin cobertura: '+repr(missing))

def main():
 import argparse
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('original',type=Path);p.add_argument('out',type=Path)
 a=p.parse_args()
 m={n:(a.original/n).read_bytes() for n in NAMES}
 out,journal=extend(m)
 require_coverage(CHARS,out['fontB.fnt'])
 if len(journal)!=18:raise ValueError('expected 18')
 a.out.mkdir(parents=True,exist_ok=False)
 for n,b in out.items():(a.out/n).write_bytes(b)
 (a.out/'QA_P11.json').write_text(json.dumps(dict(glyphs=journal,hashes={n:sha(b) for n,b in out.items()},runtime_verified=False),ensure_ascii=False,indent=2),encoding='utf8')
if __name__=='__main__':main()
