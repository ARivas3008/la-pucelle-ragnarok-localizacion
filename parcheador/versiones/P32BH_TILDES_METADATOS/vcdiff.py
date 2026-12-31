import struct,hashlib
from pathlib import Path
def vi(d,p):
 n=0
 while True:
  x=d[p];p+=1;n=n*128+(x&127)
  if x<128:return n,p
def enc(n):
 p=[n&127];n>>=7
 while n:p.append(128|(n&127));n>>=7
 return bytes(p[::-1])
def windows(d):
 assert d[:5]==b'\xd6\xc3\xc4\0\0'
 p=5;t=0
 while p<len(d):
  beg=p;k=d[p];p+=1;assert k in (0,1)
  if k:sl,p=vi(d,p);ss,p=vi(d,p)
  else:sl=ss=0
  size,p=vi(d,p);end=p+size;n,p=vi(d,p);assert d[p]==0;p+=1
  dl,p=vi(d,p);il,p=vi(d,p);al,p=vi(d,p);data=p;ins=p+dl;ip=ins;ap=ins+il;ad=ap;start=t;sp=[]
  assert ap+al==end
  while ip<ad:
   op=d[ip];ip+=1;assert op in (0,1,19);nn,ip=vi(d,ip)
   if op==1:sp.append((t,nn,data,None));data+=nn
   elif op==0:sp.append((t,nn,-data-1,None));data+=1
   else:o,ap=vi(d,ap);assert k and o+nn<=sl;sp.append((t,nn,None,ss+o))
   t+=nn
  assert data==ins and ip==ad and ap==end and t-start==n;p=end
  yield beg,end,start,n,sp
def exact(d,sp,start,n):
 out=bytearray();holes=[]
 for t,l,o,s in sp:
  a=max(start,t);z=min(start+n,t+l)
  if a<z:
   if o is None:holes.append((a,z,s+a-t));out+=bytes(z-a)
   elif o<0:out+=d[-o-1:-o]*(z-a)
   else:out+=d[o+a-t:o+z-t]
 assert len(out)==n
 return bytes(out),holes
def scan(d,sp,needles):
 for t,n,o,s in sp:
  if o is None or o<0:continue
  for q in needles:
   a=d.find(q,o,o+n)
   while a!=-1:
    yield q,t+a-o,a
    a=d.find(q,a+1,o+n)
if __name__=='__main__':
 d=Path('work/bg.xdelta').read_bytes();w=list(windows(d));sp=[s for _,_,_,_,p in w for s in p]
 print('target',w[-1][2]+w[-1][3],'windows',len(w),'spans',len(sp))
 for i in sp[:50]:print(i)
 for q,t,o in scan(d,sp,[b'\x7fELF',b'\0PSF',b'PARAM.SFO',b'EBOOT.BIN',b'START_JP.LZS',b'NP JH',b'NP JH50201'.replace(b' ',b''),b'NP JH50201'.replace(b' ',b'').decode().encode('utf-16le')]):print(q,hex(t),hex(o))
