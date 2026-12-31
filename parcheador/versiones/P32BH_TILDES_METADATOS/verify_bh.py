#!/usr/bin/env python3
"""Independent MIPS integer simulation and FontB accent mask checks; no game data bundled."""
from build_bh import *
import string
def run(e,off,txt,first=None,caller=0):
 mem=0x10000000;stack=0x20000000;ret=0x12345678;raw=txt+b'\0\0';r=[0]*32;r[4]=mem;r[31]=ret;pc=BASE+off
 ram={stack+76:caller}
 if first:
  r[17]=first[0];r[16]=first[1] if len(first)==2 else 0;r[18]=mem;r[21]=100;r[22]=15;r[23]=8;r[30]=14;r[29]=stack
 def load(a):
  if mem<=a<mem+len(raw):return raw[a-mem]
  if BASE<=a<BASE+len(e):return e[a-BASE]
  raise ValueError(('byte address',hex(a)))
 def get(pc):
  a=pc-BASE;assert 0<=a<=len(e)-4 and a%4==0
  return struct.unpack_from('<I',e,a)[0]
 def simple(w):
  op=w>>26;rs=w>>21&31;rt=w>>16&31;rd=w>>11&31;fn=w&63;im=w&65535;si=im-(65536 if im>=32768 else 0)
  if op==0:
   if fn==0:r[rd]=r[rt]<<(w>>6&31)
   elif fn==2:r[rd]=r[rt]>>(w>>6&31)
   elif fn==6:r[rd]=r[rt]>>(r[rs]&31)
   elif fn==33:r[rd]=r[rs]+r[rt]
   elif fn==35:r[rd]=r[rs]-r[rt]
   elif fn==36:r[rd]=r[rs]&r[rt]
   elif fn==37:r[rd]=r[rs]|r[rt]
   else:raise ValueError(('R',fn,hex(w),pc-BASE))
  elif op==9:r[rt]=r[rs]+si
  elif op==11:r[rt]=int(r[rs]<(si&0xffffffff))
  elif op==12:r[rt]=r[rs]&im
  elif op==13:r[rt]=r[rs]|im
  elif op==15:r[rt]=im<<16
  elif op==36:r[rt]=load((r[rs]+si)&0xffffffff)
  elif op==35:r[rt]=ram[(r[rs]+si)&0xffffffff]
  elif op==43:ram[(r[rs]+si)&0xffffffff]=r[rt]
  else:raise ValueError(('I',op,hex(w),pc-BASE))
  r[0]=0
  for i in range(1,32):r[i]&=0xffffffff
 for _ in range(10000):
  if first and pc==BASE+361528:return ram[stack+108],r[22]
  if pc==BASE+126156:return None
  w=get(pc);op=w>>26;rs=w>>21&31;rt=w>>16&31;im=w&65535;si=im-(65536 if im>=32768 else 0)
  if op in (4,5,7,20,21):
   take=r[rs]==r[rt] if op in (4,20) else (r[rs]!=r[rt] if op in (5,21) else 0<r[rs]<0x80000000)
   if op not in (20,21) or take:simple(get(pc+4))
   pc=pc+4+4*si if take else pc+8
  elif op==2:
   dest=(pc&0xf0000000)|((w&0x3ffffff)<<2);simple(get(pc+4));pc=dest
  elif op==0 and w&63==8:
   dest=r[rs];simple(get(pc+4));assert dest==ret
   return r[2]
  else:simple(w);pc+=4
 raise ValueError('instruction budget')
def encs(c):
 if c in ACCENTS:return [bytes([0xf0,0x40+ACCENTS.index(c)])]
 return [c.encode(),chr(ord(c)+0xfee0).encode('cp932')]
def metric(e,c):
 code=0x40+ACCENTS.index(c) if c in ACCENTS else ord(c)
 g=code+64 if c in ACCENTS else code
 idx=code+256 if c in ACCENTS else code
 return (e[0x10e3a4+g//2]>>(4*(g%2)))&15,e[0x18a4d0+0x2840+idx]
def pair(e,l,r):
 return (e[0x18a4d0+0x2840+512+l*32+r//4]>>(2*(r%4)))&3
def start(b):
 _,n,sz,m=struct.unpack_from('<4sIIB',b);assert sz+4==len(b)
 out=bytearray();i=16
 while i<len(b):
  c=b[i];i+=1
  if c!=m:out.append(c);continue
  d=b[i];i+=1
  if d==m:out.append(m);continue
  d-=d>m;k=b[i];i+=1
  assert 0<d<=len(out) and len(out)+k<=n
  if k<=d:out.extend(out[len(out)-d:len(out)-d+k])
  else:
   for _ in range(k):out.append(out[-d])
 assert len(out)==n
 n=read32(out,0);base=16+32*n;prev=0;files={}
 for i in range(n):
  end,name=struct.unpack_from('<I28s',out,16+32*i);name=name.split(b'\0')[0].decode()
  assert prev<=end<=len(out)-base and name not in files
  if name in ('fontB.fnt','fontB.ftd','FontB0000.txp','FontB0001.txp'):files[name]=out[base+prev:base+end]
  prev=end
 assert base+prev==len(out);return files
def glyph(st,code):
 lead,low=code;idx=96+(31+lead-0xe0)*192+low-0x40
 f=struct.unpack_from('<H',st['fontB.fnt'],idx*2)[0];m=struct.unpack_from('<H',st['fontB.ftd'],idx*2)[0]
 assert f
 page,i=divmod(f,1296);raw=st[f'FontB{page:04d}.txp'];pal=[raw[19+4*i] for i in range(16)]
 assert len(set(pal))==16 and min(pal)==0
 x0=i%36*14;y0=i//36*14;pixels=[]
 for y in range(y0,y0+14):
  for x in range(x0,x0+14):
   b=raw[1040+(y//8*16+x//32)*128+(y%8)*16+(x%32)//2]
   pixels.append(sorted(pal).index(pal[(b>>(4*(x%2)))&15]))
 return m,pixels
def main(bg,donor,patch,qa):
 d=bg.read_bytes();dn=donor.read_bytes();p=patch.read_bytes()
 assert sha(d)==BG and sha(dn)==DONOR
 sp=lambda x:[s for *_,r in windows(x) for s in r]
 ds=sp(d);ps=sp(p);dns=sp(dn)
 old,h=exact(d,ds,0x2ab8e800,3914656);assert not h
 e,h=exact(p,ps,0x2ab8e800,3914656);assert not h
 de,adv=donor_info(dn);counts=collections.Counter()
 for a in string.ascii_letters+ACCENTS:
  for b in string.ascii_letters+ACCENTS:
   ma,ca=metric(de,a);mb,cb=metric(de,b);red=pair(de,ca,cb)
   for x in encs(a):
    for y in encs(b):
     for caller in (0,0x08850af0,0x08846dec):
      # Render via caller-sensitive native path.
      z=run(e,3899476,y,first=x,caller=caller)
      assert z==(100,ma-red),(a,b,x.hex(),y.hex(),caller,z,ma-red)
      counts['render_pair_tests']+=1
     if len(x)==len(y)==2:
      z=run(e,3911444,x+y);assert z==ma+mb-red-1,(a,b,z,ma+mb-red-1)
      counts['measure_wide_pair_tests']+=1
     if a in ACCENTS or b in ACCENTS:counts['accent_encoding_pair_cases']+=1
 # Compare the 14 exact pixel masks and FTD values in the ISO target and donor.
 f=get_members(p,ps);s,n=f['PSP_GAME/USRDIR/START_JP.LZS'];z,h=exact(p,ps,s,n);assert not h;st=start(z)
 z,h=exact(dn,dns,0x1e7f0000,4987126);assert not h;dt=start(z)
 for c in ACCENTS:
  code=encs(c)[0];m,v=glyph(st,code);dm,dv=glyph(dt,code);assert m==dm and v==dv and 15-(m>>8)==adv[c]
  counts['exact_donor_accent_masks']+=1
 for c in 'áÍ':
  q=encs(c)[0]
  print(c,'old/new render',run(old,3899476,b'',first=q,caller=0x08846dec),run(e,3899476,b'',first=q,caller=0x08846dec))
 q=json.loads(qa.read_text());q['mips_and_glyph_verification']=dict(counts);qa.write_text(json.dumps(q,ensure_ascii=False,indent=2)+'\n');print(counts)
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
