"""P32H: reinsert approved texture into exact P32G, no dependencies."""
import argparse,hashlib,json,os,shutil,struct,tempfile
from pathlib import Path
BASE='928c8385e6c74268fc4752275556c1237ecba3375308f6033c5add585bdcde09'
EBOOT='c618d97597f53325044af12814f5ab8eced6edfab44d2aad0163a7011841053a'
START='PSP_GAME/USRDIR/START_JP.LZS'
SOURCE='eacc3913b55094cc44f2b22cdbac7258185df49379d4f2ad3a96cac3aba6fef3'
TARGET='5a3eda459d4d3e5bb8e8b960b0ef7c5a33413ed70fc1dc4cf805e4e6e18b088e'
def need(ok,msg):
 if not ok: raise ValueError(msg)
def sha(b):return hashlib.sha256(b).hexdigest()
def filehash(p):
 with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def records(f):
 def read(o,s):
  f.seek(o);b=f.read(s);need(len(b)==s,'truncated ISO');return b
 p=read(32768,2048);need(p[:7]==b'\x01CD001\x01','ISO9660')
 def walk(l,s,prefix=''):
  data=read(l*2048,s);i=0
  while i<len(data):
   n=data[i]
   if not n:i=(i//2048+1)*2048;continue
   o=i;r=data[i:i+n];i+=n;name=r[33:33+r[32]]
   if name in (b'\0',b'\1'):continue
   name=prefix+name.decode().split(';')[0];a,b=struct.unpack_from('<I',r,2)[0],struct.unpack_from('<I',r,10)[0]
   need(a==struct.unpack_from('>I',r,6)[0] and b==struct.unpack_from('>I',r,14)[0],'endian mismatch')
   if r[25]&2:yield from walk(a,b,name+'/')
   else:yield name,(a,b,l*2048+o)
 return dict(walk(struct.unpack_from('<I',p,158)[0],struct.unpack_from('<I',p,166)[0]))
def member(f,rec):
 l,s,_=rec;f.seek(l*2048);b=f.read(s);need(len(b)==s,'truncated ISO');return b
def decode(b,lo=None,hi=None):
 _,n,sz,m=struct.unpack_from('<4sIIB',b);need(sz+4==len(b),'LZS size');out=bytearray();i=16;left=right=None
 while i<len(b):
  if lo is not None and len(out)<=lo:left=(i,len(out))
  if hi is not None and len(out)>=hi and right is None:right=(i,len(out))
  c=b[i];i+=1
  if c!=m:out.append(c);continue
  d=b[i];i+=1
  if d==m:out.append(m);continue
  d-=d>m;k=b[i];i+=1;need(0<d<=len(out) and len(out)+k<=n,'LZS reference')
  if k<=d:out.extend(out[len(out)-d:len(out)-d+k])
  else:
   for _ in range(k):out.append(out[-d])
 need(len(out)==n,'LZS output');return bytes(out),left,right or (len(b),len(out))
def index(raw):
 n=struct.unpack_from('<I',raw)[0];base=16+32*n;prev=0;entries={}
 need(0<n<100000 and base<=len(raw),'START header')
 for i in range(n):
  end,name=struct.unpack_from('<I28s',raw,16+32*i);name=name.split(b'\0')[0].decode();need(prev<=end<=len(raw)-base and name not in entries,'START index');entries[name]=(base+prev,base+end);prev=end
 need(base+prev==len(raw),'START end');return entries
def patch_texture(tex):
 d=json.loads(Path(__file__).with_name('delta_atributos_aprobado.json').read_text());need(sha(tex)==SOURCE==d['source_sha256'] and len(tex)==9232,'texture input hash');b=bytearray(tex);seen=set();pixels=0
 for o,v in d['changes']:
  need(1040<=o<len(b) and o not in seen and 0<=v<=255 and b[o]!=v and ((o-1040)//128)//4*8>=96,'invalid delta');seen.add(o);x=b[o]^v;pixels+=bool(x&15)+bool(x&240);b[o]=v
 need(len(seen)==230 and pixels==333 and sha(b)==TARGET==d['candidate_sha256'],'texture output hash');return bytes(b)
def encode_span(raw,a,z,m):
 out=bytearray();i=a
 while i<z:
  best=dist=0
  for d in range(1,min(i,254)+1):
   if raw[i-d]!=raw[i]:continue
   k=1;limit=min(d,z-i,255)
   while k<limit and raw[i-d+k]==raw[i+k]:k+=1
   if k>best:best=k;dist=d
  if best>=3:out.extend((m,dist+(dist>=m),best));i+=best
  else:
   c=raw[i];out.append(c)
   if c==m:out.append(c)
   i+=1
 return out
def patch_start(b):
 raw,_,_=decode(b);ix=index(raw);a,z=ix['item.txp'];tex=raw[a:z];newtex=patch_texture(tex);changed=[i for i,(x,y) in enumerate(zip(tex,newtex)) if x!=y]
 _,left,right=decode(b,a+min(changed),min(len(raw),a+max(changed)+255));l,ra=left;r,rz=right;newraw=raw[:a]+newtex+raw[z:]
 need(raw[:ra]==newraw[:ra] and raw[rz:]==newraw[rz:],'splice range')
 out=bytearray(b[:l])+encode_span(newraw,ra,rz,b[12])+b[r:];struct.pack_into('<I',out,8,len(out)-4);check,_,_=decode(out);need(check==newraw and index(check)==ix,'roundtrip');need(all(raw[x:y]==check[x:y] for k,(x,y) in ix.items() if k!='item.txp'),'member isolation')
 return bytes(out),dict(start_members=len(ix),unchanged_start_members=len(ix)-1,old_start_sha256=sha(b),new_start_sha256=sha(out),old_size=len(b),new_size=len(out),changed_texture_bytes=230,changed_pixels=333,texture_sha256=sha(newtex),compressed_prefix_preserved=l,compressed_suffix_preserved=len(b)-r)
def build(base,out):
 need(filehash(base)==BASE,'Se requiere ISO P32G exacta');need(not out.exists(),'Output exists')
 with base.open('rb') as f:
  rr=records(f);need(sha(member(f,rr['PSP_GAME/SYSDIR/EBOOT.BIN']))==EBOOT,'EBOOT mismatch');new,q=patch_start(member(f,rr[START]))
 fd,tmp=tempfile.mkstemp(prefix=out.name+'.',dir=out.parent);os.close(fd);t=Path(tmp)
 try:
  shutil.copyfile(base,t)
  with t.open('r+b') as f:
   l,s,rec=rr[START];f.seek(0,2);pos=f.tell();need(pos%2048==0,'ISO alignment');f.write(new);f.write(bytes((-len(new))%2048));total=f.tell()//2048
   f.seek(rec+2);f.write(struct.pack('<I',pos//2048)+struct.pack('>I',pos//2048)+struct.pack('<I',len(new))+struct.pack('>I',len(new)))
   for sec in range(16,32):
    f.seek(sec*2048);h=f.read(7)
    if h[1:6]!=b'CD001' or h[0]==255:break
    if h[0] in (1,2):f.seek(sec*2048+80);f.write(struct.pack('<I',total)+struct.pack('>I',total))
   check=records(f);need(check.keys()==rr.keys() and member(f,check[START])==new,'ISO readback')
   with base.open('rb') as g:
    for k in rr:
     if k!=START:need(check[k]==rr[k] and member(f,check[k])==member(g,rr[k]),'ISO member changed: '+k)
  q.update(base_sha256=BASE,output_sha256=filehash(t),unchanged_iso_members=len(rr)-1,iso_members=len(rr),eboot_sha256=EBOOT,runtime_verified=False);t.rename(out);return q
 finally:
  if t.exists():t.unlink()
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('base',type=Path);p.add_argument('output',type=Path);a=p.parse_args();print(json.dumps(build(a.base,a.output),indent=2))
