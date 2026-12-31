"""MIPS integer width/selector test, exact donor pair table and unchanged TALK."""
from build_bg import *
import functools
BASE=0x08804000-84
def run(e,off,txt):
 mem=0x10000000;ret=0x12345678;raw=txt+b'\0\0';r=[0]*32;r[4]=mem;r[31]=ret;pc=BASE+off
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
   else:raise ValueError(('R',fn,hex(w)))
  elif op==9:r[rt]=r[rs]+si
  elif op==11:r[rt]=int(r[rs]<(si&0xffffffff))
  elif op==12:r[rt]=r[rs]&im
  elif op==13:r[rt]=r[rs]|im
  elif op==15:r[rt]=im<<16
  elif op==36:r[rt]=load((r[rs]+si)&0xffffffff)
  else:raise ValueError(('I',op,hex(w)))
  r[0]=0
  for i in range(1,32):r[i]&=0xffffffff
 for _ in range(200000):
  if pc==BASE+126156:return None
  w=get(pc);op=w>>26;rs=w>>21&31;rt=w>>16&31;im=w&65535;si=im-(65536 if im>=32768 else 0)
  if op in (4,5,7,20):
   take=r[rs]==r[rt] if op in (4,20) else (r[rs]!=r[rt] if op==5 else 0<r[rs]<0x80000000)
   if op!=20 or take:simple(get(pc+4))
   pc=pc+4+4*si if take else pc+8
  elif op==2:
   dest=(pc&0xf0000000)|((w&0x3ffffff)<<2);simple(get(pc+4));pc=dest
  elif op==0 and w&63==8:
   dest=r[rs];simple(get(pc+4));assert dest==ret
   return r[2]
  else:simple(w);pc+=4
 raise ValueError('instruction budget')
def main(base,new,bd,nd,donor,qa):
 q=json.loads(qa.read_text());ds,de=extract(donor.read_bytes());e=F.member(new,R.EB)
 a=F.extract(base);st=F.extract(new);mods,sm,g=data(a,ds,de)
 assert st==a|mods and sm
 # All 4,356 combinations are stored without interpolation.
 for l in range(1,67):
  for r in range(1,67):
   v=((e[MAT+l*60+r//2]>>(4*(r%2)))&15)-3
   assert v==donor_pair(de,l,r)
 # Verify all selected glyph ranks and metrics in the executable, not just hashes.
 for k,(adv,cls) in sm.items():
  if len(k)==1 and 65<=k[0]<=122:assert e[ASCII+2*(k[0]-65):ASCII+2*(k[0]-65)+2]==bytes([0,adv])
  if len(k)==2 and k[0] in (0x81,0x82,0xf0):
   p={0x81:0,0x82:1,0xf0:2}[k[0]];i=MET+512*p+2*(k[1]-64);assert e[i:i+2]==bytes([0,adv])
   if p:assert e[MAP+256*p+k[1]]==cls
 # All ordinary resources match BF byte-for-byte, and scriptpack exactly.
 assert F.member(new,R.SP)==F.member(base,R.SP)
 tables={k:v for k,v in (st|t.nis_members(F.member(new,R.SP))).items() if k.startswith('talk')}
 for p in sorted(nd.glob('*.EDAT')):
  x=t.nis_members(p.read_bytes());y=t.nis_members((bd/p.name).read_bytes())
  aa=t.start_members(F.decompress(x['start_jp.lzs']));bb=t.start_members(F.decompress(y['start_jp.lzs']))
  dm,_,_=data(bb,ds,de);assert aa==bb|dm
  tables[p.name]=aa['talk00.dat']
 c=collections.Counter()
 for k,v in tables.items():
  for rec in b.talk.inspect(v)['strings']:
   if not rec.get('choice'):continue
   txt=rec['raw'];z=run(e,3900220,txt);c['total']+=1
   if z is None:c['fallback']+=1;continue
   assert z==run(e,3911444,txt)
   c['common_exact']+=1;c['max_common_width']=max(c['max_common_width'],z)
 # Check the donor spacing model through the actual MIPS width routine for
 # every Latin-Latin pair, both ASCII and wide/F0, and space/punctuation.
 # Final bounding width removes a pixel for a terminal coded letter.
 for left in string.ascii_letters+F.EXTRAS[:14]:
  for right in string.ascii_letters+F.EXTRAS[:14]:
   l=F.CODES.get(left) or F.wide(left);r=F.CODES.get(right) or F.wide(right)
   a1,c1=sm[l];a2,c2=sm[r];expect=a1+a2-donor_pair(de,c1,c2)-1
   z=run(e,3911444,l+r)
   assert z==expect,(left,right,z,expect)
   c['native_wide_pair_tests']+=1
 q['selector_mips']=dict(c);q['donor_matrix_exact']=True;q['independent_font_and_talk_reread']=True
 qa.write_text(json.dumps(q,ensure_ascii=False,indent=2)+'\n');print(c)
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
