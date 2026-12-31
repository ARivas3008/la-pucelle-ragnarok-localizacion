#!/usr/bin/env python3
"""P32BJ: ISO-only cumulative corrective builder. Requires own JP ISO and P32BI delta."""
import struct,hashlib,json,sys
from pathlib import Path
from collections import Counter
from bisect import bisect_right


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

def sha(x):return hashlib.sha256(x).hexdigest()

def read32(x,p):return struct.unpack_from('<I',x,p)[0]

def w32(x,p,v):struct.pack_into('<I',x,p,v)

def seg(d,t,n,o,s,a,z):
 assert t<=a<z<=t+n
 if o is None:return (19,z-a,s+a-t)
 if o<0:return (0,z-a,d[-o-1:-o])
 return (1,z-a,d[o+a-t:o+z-t])

def encode_window(segs):
 src=[(v,n) for op,n,v in segs if op==19];base=min((v for v,n in src),default=0);end=max((v+n for v,n in src),default=0)
 ds=bytearray();ins=bytearray();ads=bytearray();target=0
 for op,n,v in segs:
  assert n>0;target+=n;ins+=bytes([op])+enc(n)
  if op==19:ads+=enc(v-base)
  elif op==1:assert len(v)==n;ds+=v
  else:assert len(v)==1;ds+=v
 delta=enc(target)+b'\0'+enc(len(ds))+enc(len(ins))+enc(len(ads))+ds+ins+ads
 return (b'\1'+enc(end-base)+enc(base) if src else b'\0')+enc(len(delta))+delta

def overlay(d,ww,edits):
 ed=sorted(edits);assert all(a+len(v)<=b for (a,v),(b,_) in zip(ed,ed[1:]))
 out=bytearray(d[:5]);changed=0;seen=0
 for beg,end,t,n,sp in ww:
  mods=[(a,v) for a,v in ed if a<t+n and a+len(v)>t]
  if not mods:out+=d[beg:end];continue
  changed+=1;segs=[]
  for p,l,o,s in sp:
   pos=p
   for a,v in mods:
    lo=max(p,a);hi=min(p+l,a+len(v))
    if lo>=hi:continue
    if pos<lo:segs.append(seg(d,p,l,o,s,pos,lo))
    segs.append((1,hi-lo,v[lo-a:hi-a]));seen+=hi-lo;pos=hi
   if pos<p+l:segs.append(seg(d,p,l,o,s,pos,p+l))
  out+=encode_window(segs)
 assert seen==sum(len(v) for _,v in ed)
 return bytes(out),changed

def get_iso_records(d,sp):
 def req(a,n):
  v,h=exact(d,sp,a,n);assert not h;return v
 p=req(16*2048,2048);assert p[:7]==b'\x01CD001\x01'
 def walk(lba,n,prefix):
  data=req(lba*2048,n);i=0
  while i<len(data):
   ln=data[i]
   if not ln:i=(i//2048+1)*2048;continue
   r=data[i:i+ln];pos=lba*2048+i;i+=ln;k=r[33:33+r[32]]
   if k in (b'\0',b'\1'):continue
   k=prefix+k.decode().split(';')[0];o=read32(r,2)*2048;z=read32(r,10)
   if r[25]&2:yield from walk(o//2048,z,k+'/')
   else:yield k,(o,z,pos)
 return dict(walk(read32(p,158),read32(p,166),''))

class TalkError(ValueError):pass

def inspect(raw):
 if len(raw)<40:raise TalkError('Talk truncado')
 n,n2=struct.unpack_from('<II',raw);base=8+32*n
 if not 0<n<10000 or n!=n2 or base>len(raw):raise TalkError('Tabla talk inválida')
 offsets=[struct.unpack_from('<I',raw,8+32*i)[0] for i in range(n)]
 if offsets[0]!=0 or offsets!=sorted(offsets) or offsets[-1]>len(raw)-base:raise TalkError('Índice talk inválido')
 args={5:2,6:2,7:2,9:2,10:2,11:3,12:3,0xc9:1,0x14:1}
 pos=base;strings=[];tokens=[];unknown=Counter()
 while pos<len(raw):
  start=pos;op=raw[pos];pos+=1
  if op==0x14:
   # El selector no ejecuta linealmente las ramas: busca N marcadores 01
   # y el terminador FD (EBOOT 0x08844a7c..0x08844b14). Un 14 01 entre
   # opciones no es una segunda instrucción de menú independiente.
   count=raw[pos];pos+=1
   for k in range(count):
    mark=raw.find(b'\x01',pos)
    if mark<0:raise TalkError('Opción sin marcador')
    end=raw.find(b'\0',mark+1)
    if end<0:raise TalkError('Opción sin terminador')
    strings.append(dict(offset=mark+1,end=end,raw=bytes(raw[mark+1:end]),entry=bisect_right(offsets,mark-base)-1,choice=True))
    tokens.append((mark,end+1,1));pos=end+1
   tail=raw.find(b'\xfd',pos)
   if tail<0:raise TalkError('Selector sin fin FD')
   pos=tail+1
  elif op==1:
   end=raw.find(b'\0',pos)
   if end<0:raise TalkError('String talk sin terminador')
   strings.append(dict(offset=pos,end=end,raw=bytes(raw[pos:end]),entry=bisect_right(offsets,pos-base)-1))
   pos=end+1
  else:
   pos+=args.get(op,0)
   if op not in args and op not in (0,2,3,0xfa,0xfd,0xfe,0xff):unknown[op]+=1
  if pos>len(raw):raise TalkError('Argumento talk fuera del recurso')
  tokens.append((start,pos,op))
 starts={a-base for a,b,op in tokens}
 bad=[x for x in offsets if x not in starts and x!=len(raw)-base]
 if bad:raise TalkError(f'{len(bad)} entradas no apuntan a opcodes: {bad[:5]}')
 return dict(n=n,base=base,offsets=offsets,strings=strings,tokens=tokens,unknown=dict(unknown))

def replace(raw,edits):
 """Sustituye intervalos de tokens completos y mueve solo la columna offset."""
 meta=inspect(raw);base=meta['base'];pos=base;delta=0;parts=[bytes(raw[:base])];ends=[];shifts=[];journal=[]
 starts={a for a,b,op in meta['tokens']};ends_allowed={b for a,b,op in meta['tokens']}
 for a,b,new in sorted(edits):
  if a<pos or a not in starts or b not in ends_allowed:raise TalkError('Edición no delimitada por opcodes')
  if any(a<base+p<b for p in meta['offsets']):raise TalkError('Entrada interior a la edición')
  parts.extend([bytes(raw[pos:a]),new]);newpos=a+delta
  delta+=len(new)-(b-a);ends.append(b-base);shifts.append(delta)
  journal.append(dict(offset_original=a,offset_nuevo=newpos,antes_hex=bytes(raw[a:b]).hex(),despues_hex=new.hex()))
  pos=b
 parts.append(bytes(raw[pos:]));out=bytearray(b''.join(parts))
 for i,p in enumerate(meta['offsets']):
  ix=bisect_right(ends,p)-1;shift=shifts[ix] if ix>=0 else 0
  struct.pack_into('<I',out,8+i*32,p+shift)
 check=inspect(out)
 assert check['n']==meta['n']
 for i in range(meta['n']):assert raw[12+32*i:40+32*i]==out[12+32*i:40+32*i]
 # Restauración independiente: se quita cada destino y se repone el original.
 restored=bytearray(out)
 for j in reversed(journal):
  a=j['offset_nuevo'];new=bytes.fromhex(j['despues_hex'])
  assert restored[a:a+len(new)]==new
  restored[a:a+len(new)]=bytes.fromhex(j['antes_hex'])
 restored[:base]=raw[:base]
 if restored!=raw:raise TalkError('Reversión no idéntica')
 return bytes(out),journal

def decompress(b):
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
 return bytes(out)

def start_members(b):
 b=decompress(b);n=struct.unpack_from('<I',b)[0];base=16+32*n;prev=0;files={}
 for i in range(n):
  end,name=struct.unpack_from('<I28s',b,16+32*i);name=name.split(b'\0')[0].decode()
  assert prev<=end<=len(b)-base and name not in files
  files[name]=b[base+prev:base+end];prev=end
 assert base+prev==len(b);return files


import functools,re,string,unicodedata,subprocess
from collections import defaultdict
SPACE=b'\x81\x40';EX='áéíóúÁÉÍÓÚñÑüÜ¿¡«»'
def decode(row):
 return unicodedata.normalize('NFKC',''.join(EX[row[i+1]-64] if row[i]==0xf0 and 64<=row[i+1]<64+len(EX) else row[i:i+2].decode('cp932','replace') for i in range(0,len(row),2)))
def decompress(b):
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
 return bytes(out)
def start_members(b):
 b=decompress(b);n=struct.unpack_from('<I',b)[0];base=16+32*n;prev=0;files={}
 for i in range(n):
  end,name=struct.unpack_from('<I28s',b,16+32*i);name=name.split(b'\0')[0].decode()
  assert prev<=end<=len(b)-base and name not in files
  files[name]=b[base+prev:base+end];prev=end
 assert base+prev==len(b);return files
def nis_members(raw):
 n=struct.unpack_from('<I',raw,12)[0]
 return {name.split(b'\0')[0].decode():raw[off:off+size] for name,off,size,_ in [struct.unpack_from('<32sIII',raw,16+44*i) for i in range(n)]}
def events(raw):
 m=inspect(raw);assert not m['unknown'];choices={r['offset']-1 for r in m['strings'] if r.get('choice')}
 ev=[[] for _ in m['offsets']]
 for a,z,op in sorted(m['tokens']):
  if a in choices:continue
  ix=bisect_right(m['offsets'],a-m['base'])-1;ev[ix].append((a,z,op))
 return m,ev

ROW_BYTES=256
CAPS={True:(364,364,326),False:(428,428,390)}
def sha(x):return hashlib.sha256(x).hexdigest()
def glyphidx(p):
 a,b=p
 if not (0x81<=a<=0x9f or 0xe0<=a<=0xfc) or not 0x40<=b<=0xfc or b==0x7f:raise ValueError('not CP932')
 return 96+(a-0x81 if a<=0x9f else 31+a-0xe0)*192+b-0x40
class Width:
 def __init__(self,e,st):
  self.e=e;self.adv={};self.ink={};self.cls={}
  f=struct.unpack('<11616H',st['fontB.fnt'])
  for page,lead in enumerate((0x81,0x82,0xf0)):
   for lo in range(0x40,0xfd):
    if lo==0x7f:continue
    q=bytes((lead,lo));at=3901344+512*page+2*(lo-64)
    bearing,advance=e[at:at+2]
    if not 0<advance<=16:continue
    g=f[glyphidx(q)]
    if not g:continue
    pg,idx=divmod(g,1296)
    if pg>1:continue
    tx=st[f'FontB{pg:04d}.txp'];pal=[tx[19+4*i] for i in range(16)]
    x0=idx%36*14;y0=idx//36*14;xs=[]
    for y in range(y0,y0+14):
     for x in range(x0,x0+14):
      v=tx[1040+(y//8*16+x//32)*128+(y%8)*16+(x%32)//2]
      if pal[(v>>(4*(x%2)))&15]:xs.append(x-x0)
    if not xs and q!=SPACE:continue
    if xs and min(xs)!=bearing:continue
    self.adv[q]=advance;self.ink[q]=max(xs)+1-bearing if xs else 0
    self.cls[q]=e[3903524+256*page+lo] if page else 0
  self.adv[SPACE]=3;self.ink[SPACE]=0;self.cls[SPACE]=0
  self.mat=e[3904292:3911444]
  # all BH 14-pixel routes share per-letter bearing and pair table;
  # do not rely on a fixed character-count approximation.
  assert self.adv[bytes.fromhex('f047')]==4
 @functools.lru_cache(maxsize=200000)
 def measure(self,row):
  if not row or len(row)%2:raise ValueError('odd/empty row')
  units=[row[i:i+2] for i in range(0,len(row),2)]
  pen=bound=0
  for i,q in enumerate(units):
   if q not in self.adv:raise ValueError('unmeasured')
   bound=max(bound,pen+self.ink[q]);v=self.adv[q]
   if i+1<len(units):
    l,r=self.cls[q],self.cls.get(units[i+1],0)
    if l and r:
     red=((self.mat[l*60+r//2]>>(4*(r%2)))&15)-3
     if v-red>=2:v-=red
   pen+=v
  return max(pen,bound)
 def __call__(self,row):return self.measure(row)
def rows(x):return [x[i:i+2] for i in range(0,len(x),2)]
def split(x):
 v=[];z=bytearray()
 for q in rows(x):
  if q==SPACE:
   if not z:raise ValueError('spacing')
   v.append(bytes(z));z.clear()
  else:z.extend(q)
 if not z:raise ValueError('spacing')
 v.append(bytes(z));assert SPACE.join(v)==x;return v
def text(x):
 return decode(x).replace('、',',').replace('。','.')
def eligible(rs,w):
 try:
  for z in rs:
   if not z or len(z)%2 or len(z)>ROW_BYTES:return False
   s=text(z)
   if any(c in s for c in '♪□△○×†￥\ufffd') or not any(c.isalpha() for c in s):return False
   if any(c.isalpha() and 'LATIN' not in unicodedata.name(c,'') for c in s):return False
   if s.startswith(('-', '‐','・','•','—')) or s.endswith(('-', '‐','ー','－',':','：')):return False
   split(z);w(z)
  return True
 except (ValueError,UnicodeError,IndexError):return False
def continuation(left,right):
 # Only clear incomplete clauses in ISO when no JP page map is available.
 # Complete sentences, dramatic ellipses, lists and title boundaries remain.
 s=text(left).rstrip();t=text(right).lstrip()
 if not s or not t or s.endswith(('.', '…','!','?','»','”','"',')',':',';','—','-')):return False
 if t.startswith(('—','-','•','¿','¡','(', '…')):return False
 if s.endswith(','):return t[0].islower()
 if t[0].islower():return True
 # Incomplete prepositional/article construction including quoted names.
 return bool(re.search(r'\b(?:el|la|los|las|un|una|unos|unas|del|al|de|por|para|con|en|a|y|o|que|su|sus|este|esta|ese|esa|mi|tu|se|como|hacia|sobre|sin|padre|madre|señor|señora|hermano|hermana|doctor|doctora)\s*$',s,re.I))
def plan(words,w,caps,limit,minrows=1):
 # Find minimum rows; maximize early row fill without forcing overflow.
 # caps is a sequence of per-row geometry, not per-character length.
 n=len(words)
 @functools.lru_cache(None)
 def solve(i,k,end):
  if i==n:return () if k==end else None
  if k==end or n-i<end-k:return None
  good=[]
  for j in range(i+1,n+1):
   z=SPACE.join(words[i:j])
   if len(z)>ROW_BYTES or w(z)>caps[k]:break
   good.append((j,z))
  for j,z in reversed(good):
   tail=solve(j,k+1,end)
   if tail is not None:return (z,)+tail
  return None
 for count in range(minrows,limit+1):
  p=solve(0,0,count)
  if p is not None:return p
 return None
def event_runs(raw,ev):
 state=None;idx=0;known=False;out=[];i=0
 while i<len(ev):
  a,z,op=ev[i]
  if op!=1:
   out.append({'kind':'c','a':a,'z':z,'op':op,'raw':raw[a:z]})
   if op==5:state=raw[a+1:z]!=b'\xff\xff'
   if op in (2,3):idx=0;known=True
   if op in (0x14,0xff,0xfe,0x0c):idx=0;known=False;state=None
   i+=1;continue
  pp=[];ctx=[];j=i
  while j<len(ev) and ev[j][2]==1:
   if not pp or prev==2:pp.append([]);ctx.append((state,idx,known))
   a0,z0,_=ev[j];pp[-1].append(raw[a0+1:z0-1]);idx+=1;j+=1;prev=1
   if j+1<len(ev) and ev[j][2]==2 and ev[j+1][2]==1:
    prev=2;idx=0;known=True;j+=1
  out.append({'kind':'r','a':a,'z':ev[j-1][1],'pages':pp,'ctx':ctx});i=j
 return out
def sig(run):return [(x['kind'],x['raw'] if x['kind']=='c' and x['op']!=0x14 else x.get('op')) for x in run]
def material(pp):return SPACE.join(r for p in pp for r in p)
def payload(pp):return b'\2'.join(b''.join(b'\1'+r+b'\0' for r in p) for p in pp)
def cap(ctx,rowcount,expand=False):
 portrait,start,known=ctx;caps=CAPS[portrait is not False]
 # Without proven reset use conservative icon reservation; original row
 # count is a hard ceiling until a known reset.
 if not known:return [caps[2]]*rowcount
 return [caps[min(2,start+i)] for i in range(rowcount)]
def optimize(run,jrun,w,safe,ct):
 pp=run['pages'];ctx=run['ctx'];result=[];changes=[];i=0
 singlejp=jrun is not None and len(jrun['pages'])==1
 while i<len(pp):
  # Coalesce only consecutive pages of one same uninterrupted run.
  j=i+1
  if safe and ctx[i][1]==0 and eligible(pp[i],w):
   while j<len(pp) and ctx[j][1]==0 and eligible(pp[j],w) and (singlejp or continuation(pp[j-1][-1],pp[j][0])):
    j+=1
  old=pp[i:j];rs=[r for p in old for r in p]
  if not eligible(rs,w):
   ct['protected_nonprose_or_unmeasured']+=len(old);result+=old;i=j;continue
  if ctx[i][1]!=0: # inherited rows: same count, no cross-page relocation
   ct['protected_inherited']+=len(old);result+=old;i=j;continue
  # Known reset allows 3 rows; otherwise never exceed observed row count.
  # Last page before non-reset opcode retains row count.
  slots=[3 if ctx[k][2] and safe else len(pp[k]) for k in range(i,j)]
  caps=[v for k,n in zip(range(i,j),slots) for v in cap(ctx[k],n)]
  words=[word for r in rs for word in split(r)]
  # If terminal not reset, don't change row count. Preserve script semantics.
  minrows=1 if safe or j<len(pp) else len(rs)
  p=plan(words,w,caps,len(caps),minrows)
  if p is None:
   ct['no_fit_preserved']+=len(old);result+=old;i=j;continue
  new=[];pos=0
  for n in slots:
   if pos>=len(p):break
   new.append(list(p[pos:pos+n]));pos+=n
  assert material(new)==material(old)
  if len(new)>len(old):raise AssertionError('page expansion')
  oldrows=len(rs);nr=len(p)
  # Never increase row count unless a verified reset enables collapsing
  # a page; equal pages may improve first/earlier line utilization.
  improvement=(len(new)<len(old) or (len(new)==len(old) and (nr<oldrows or (nr==oldrows and [w(r) for r in p]>[w(r) for r in rs]))))
  if improvement:
   assert all(len(pg)<=3 for pg in new)
   for k,pg in enumerate(new):
    assert all(len(r)<=ROW_BYTES and w(r)<=c for r,c in zip(pg,cap(ctx[i+k],len(pg))))
   changes.append(dict(first_page=i,last_page=j-1,old_pages=len(old),new_pages=len(new),old_rows=oldrows,new_rows=nr,before_px=[[w(r) for r in pg] for pg in old],after_px=[[w(r) for r in pg] for pg in new],caps=[cap(ctx[i+k],len(pg)) for k,pg in enumerate(new)],text_sha256=sha(material(old)),basis='JP single-page' if j-i>1 and singlejp else 'Spanish syntactic continuation' if j-i>1 else 'native widths within page'))
   result+=new
  else:result+=old;ct['unchanged_fit']+=len(old)
  i=j
 return result,changes
def rewrite(raw,w,jp=None):
 m,ev=events(raw);ct=Counter();journal=[];edits=[];plans={};es=[event_runs(raw,x) for x in ev]
 js=None
 if jp:
  jm,jev=events(jp)
  assert jm['n']==m['n'] and all(raw[12+32*i:40+32*i]==jp[12+32*i:40+32*i] for i in range(m['n']))
  js=[event_runs(jp,x) for x in jev]
 for i,runs in enumerate(es):
  ct['events']+=1;jruns=js[i] if js and sig(runs)==sig(js[i]) else None
  if jruns is not None:ct['jp_aligned_events']+=1
  for k,r in enumerate(runs):
   if r['kind']!='r':continue
   old=r['pages'];ct['runs']+=1;ct['before_pages']+=len(old);ct['before_rows']+=sum(map(len,old))
   safe=k+1<len(runs) and runs[k+1]['kind']=='c' and runs[k+1]['op'] in (2,3)
   new,changes=optimize(r,jruns[k] if jruns is not None else None,w,safe,ct)
   ct['after_pages']+=len(new);ct['after_rows']+=sum(map(len,new))
   if new!=old:
    assert changes and material(new)==material(old)
    plans[i,k]=new;edits.append((r['a'],r['z'],payload(new)));ct['runs_changed']+=1
    for c in changes:
     c.update(entry=i,run=k,id=raw[12+32*i:16+32*i].hex(),offset=r['a']);journal.append(c);ct[c['basis']]+=1
    if any(x in text(material(old)) for x in ('La Orden de la Doncella fue fundada','Dicho en pocas palabras','Cuando el índice alcance un determinado valor')):
     for c in changes:
      if c['old_pages']>c['new_pages']: print('reported case',i,c['first_page'],c['old_pages'],c['new_pages'],c['before_px'],c['after_px'],flush=True)
  ct['events_changed']+=any((i,k) in plans for k in range(len(runs)))
 out,_=replace(raw,edits);om,oe=events(out);assert m['n']==om['n'];assert all(raw[12+32*i:40+32*i]==out[12+32*i:40+32*i] for i in range(m['n']))
 for i,(a,e) in enumerate(zip(es,oe)):
  b=event_runs(out,e);assert sig(a)==sig(b)
  for k,(x,y) in enumerate(zip(a,b)):
   if (i,k) not in plans:assert raw[x['a']:x['z']]==out[y['a']:y['z']]
   else:assert y['pages']==plans[i,k] and material(x['pages'])==material(y['pages'])
 assert [r['raw'] for r in m['strings'] if r.get('choice')]==[r['raw'] for r in om['strings'] if r.get('choice')]
 ct['choices_preserved']=sum(bool(r.get('choice')) for r in om['strings'])
 ct['pages_saved']=ct['before_pages']-ct['after_pages'];ct['rows_saved']=ct['before_rows']-ct['after_rows']
 return out,dict(ct),journal

def pack_start(old,mods,packer,work,tag):
 raw=decompress(old);items=start_members(old);n=len(items);base=16+32*n;head=bytearray(raw[:base]);body=bytearray()
 for i,(k,v) in enumerate(items.items()):
  z=mods.get(k,v);z+=bytes(-len(z)%16);body+=z;w32(head,16+32*i,len(body))
 new=bytes(head+body);a=work/(tag+'.raw');b=work/(tag+'.lzs');a.write_bytes(new)
 subprocess.run([str(packer.resolve()),str(a),str(b),old[:4].rstrip(b'\0').decode(),str(old[12])],check=True)
 z=b.read_bytes();assert decompress(z)==new;assert start_members(z)=={k:(mods.get(k,v)+bytes(-len(mods.get(k,v))%16)) for k,v in items.items()}
 a.unlink();b.unlink();return z

def reverify(raw,w):
 m,ev=events(raw);maxrows=maxbytes=0;over=0;mea=0;un=0
 for one in ev:
  for r in event_runs(raw,one):
   if r['kind']!='r':continue
   for p,c in zip(r['pages'],r['ctx']):
    maxrows=max(maxrows,c[1]+len(p));assert c[1]+len(p)<=3
    for z,b in zip(p,cap(c,len(p))):
     maxbytes=max(maxbytes,len(z));assert len(z)<=ROW_BYTES
     try:x=w(z);mea+=1;over+=x>b
     except ValueError:un+=1
 return dict(maxrows=maxrows,maxbytes=maxbytes,measured=mea,unmeasured=un,overflow=over)

JP='304b5dc4c51b06abed312c2215215a55ec20326dea4adfd960f913790fd1dfc1'
BI='4420144103186cd64662c5e1a3a76f6e5d5b5ecfa7068e6a829c29f59a10ad5e'
ELF='ef3282fd34431badca287c3733bd0606f48596493ca831107af79159190603d6'
BASE=0x08804000-84
EB='PSP_GAME/SYSDIR/EBOOT.BIN';SP='PSP_GAME/USRDIR/SCRIPTPACK.DAT';ST='PSP_GAME/USRDIR/START_JP.LZS'
def patch_elf(e):
 assert sha(e)==ELF
 x=bytearray(e);log=[]
 def edit(p,old,new,kind):
  assert x[p:p+len(old)]==old,(p,old.hex(),x[p:p+len(old)].hex())
  assert len(old)==len(new);x[p:p+len(old)]=new;log.append(dict(offset=p,old=old.hex(),new=new.hex(),type=kind))
 def wd(p,old,new,kind):edit(p,struct.pack('<I',old),struct.pack('<I',new),kind)
 def imm(p,old,new,kind):
  w=read32(e,p);assert w&65535==old;wd(p,w,(w&0xffff0000)|new,kind)
 def j(p):return 0x08000000|((BASE+p)>>2&0x3ffffff)
 # Each row is 257 bytes: 256 payload + NUL, 2048 payload bits.
 # All five address computations, both clear offsets and draw stride.
 # 3 rows end at 4778, before first separately used state offset 10288.
 imm(261952,129,257,'row_stride')
 for p in (264644,264776,264844,264876,264908):
  w=read32(e,p);assert w>>6&31==7;wd(p,w,(w&~(31<<6))|(8<<6),'row_stride')
 imm(264628,4008+129,4008+257,'row_clear')
 imm(264632,4008+258,4008+514,'row_clear')
 # Generic printable ASCII punctuation (<46) currently consumes next
 # byte. Guard control codes and preserve all original glyph selection.
 # 361452: bnel v0,zero,361480; delay sh s0,104(sp).
 cave=3899200
 assert e[cave:cave+40]==bytes(40)
 # No entry points target this cave; only this new jump will enter.
 for p in range(84,0xb0000,4):
  w=read32(e,p)
  if w>>26 in (2,3):
   t=((w&0x3ffffff)<<2)-BASE;assert not cave<=t<cave+40
 # v0 is boolean s1 < 46; for >=46 the old branch fell through.
 # if v0 == 0 => old continuation; else if s1 < 33 => original
 # branch destination; else rewind one byte before original draw.
 words=[0x10400005,0,0x2e280021,0x15000005,0xa7b00068,
        j(361472),0,j(361460),0,j(361480)]
 # branch offsets: index0 -> index6? use explicit correct targets.
 # index 0 -> index7 (normal); index3 -> index9 (control).
 words[0]=0x10400006;words[3]=0x15000005
 words.append(0) # delay slot for jump to 361480
 assert e[cave:cave+44]==bytes(44)
 edit(cave,bytes(44),struct.pack('<11I',*words),'ascii_punctuation_guard')
 wd(361452,0x54400006,j(cave),'ascii_punctuation_hook')
 wd(361456,0xa7b00068,0,'ascii_punctuation_hook')
 # Stats both pages: same left column x = panel+8, same right
 # column x = panel+220. Remove printf left padding from all values.
 for p,v in {389536:180,389636:285,389732:210,389828:210,389924:270,390020:270,390144:225,390240:270,390336:270,390432:270,390528:255}.items():
  imm(p,v,220,'stats_value_column')
 for p,old,new in [(0xbfe64,b'%4d\x81F%02d\x81F%02d\0',b'%d\x81F%02d\x81F%02d\0'),(0xbfe7c,b'%3d\0',b'%d\0'),(0xbfe90,b'%8d\0',b'%d\0'),(0xbfebc,b'%4d\0',b'%d\0'),(0xbfee4,b'%7d\0',b'%d\0'),(0xbff04,b'%3d\x81\x93\0',b'%d\x81\x93\0'),(0xbff30,b'Piso %3d\0',b'Piso %d\0')]:
  edit(p,old,new.ljust(len(old),b'\0'),'stats_format')
 # Footer only one caller; keep right edge and page indicator anchored.
 # Origin 369->353; width 92->108. Text & icon move left together;
 # right-side counter positions +16 relative to new origin.
 imm(390568,369,353,'footer_origin')
 imm(327792,92,108,'footer_width')
 for p,v in [(327896,62),(327964,70),(328000,78)]:imm(p,v,v+16,'footer_counter_anchor')
 # NV additional five native UV routes; retain original pixels/UV,
 # give adjacent values two or more pixels when fixed neighbor exists.
 for p,v,new in [(302168,286,281),(303544,152,149),(304392,160,157),(329196,6,3),(576940,338,335)]:
  imm(p,v,new,'nv_position')
 imm(302180,12,16,'nv_native_destination_width')
 # Native source UV preserved at all nine callsites.
 hits=[]
 for p in range(84,0xb0000,4):
  if read32(x,p)!=0x0e2073f0:continue
  pre=[read32(x,j) for j in range(p-100,p,4)]
  if all(z in pre for z in (0x24020082,0x24020019,0x2402000a)) and read32(x,p+4)==0x240b0000:hits.append(p)
 assert hits==[148268,302188,303564,304412,308568,329224,339304,567692,576960]
 assert x[0xbfec0:0xbfec0+22]==e[0xbfec0:0xbfec0+22]==b'Bajas aliadas (vuelta)'
 assert len(x)==len(e)
 return bytes(x),log,hits
def decode_delta(d,src):
 for _,_,_,_,sp in windows(d):
  for _,n,a,b in sp:
   z=src[b:b+n] if a is None else d[-a-1:-a]*n if a<0 else d[a:a+n]
   assert len(z)==n;yield z
def patch_talk(raw):
 m=inspect(raw);assert not m['unknown'];ed=[];count=0;maxbits=0;vars=0;maxexpanded=0
 q=b'\x82n\x82j\x81I';inv=b'\xf0O'
 for r in m['strings']:
  z=r['raw'];new=z
  # CP932 2-byte tokens; standalone OK!, never double-open.
  for i in reversed(range(0,len(z)-len(q)+1,2)):
   if z[i:i+6]==q and (i==0 or z[i-2:i]==b'\x81@'):
    new=new[:i]+inv+new[i:];count+=1
  if new!=z:
   assert not r.get('choice')
   ed.append((r['offset']-1,r['end']+1,b'\1'+new+b'\0'))
  # choices retain independent 65 byte rows; audit without enlarging.
  if not r.get('choice'):
   maxbits=max(maxbits,len(new)*8);assert len(new)%2==0 and len(new)<=256
   # A0..A9 variables copy from 32-byte slots; conservative upper
   # bound includes full 32-byte payload. Existing row terms excluded.
   n=sum(new[i]==0x41 and 48<=new[i+1]<=57 for i in range(0,len(new),2))
   vars+=n;expanded=len(new)+30*n;maxexpanded=max(maxexpanded,expanded*8)
   assert expanded<=256
 if not ed:return raw,count,maxbits,maxexpanded,vars
 out,_=replace(raw,ed);nm=inspect(out)
 assert len(nm['strings'])==len(m['strings'])
 assert nm['n']==m['n'] and len(nm['strings'])==len(m['strings'])
 for a,b in zip(m['strings'],nm['strings']):
  assert a['entry']==b['entry'] and a.get('choice')==b.get('choice')
  assert b['raw'].replace(inv+q,q)==a['raw'].replace(inv+q,q)
 return out,count,maxbits,maxexpanded,vars
def main(jp,bi,packer,out):
 out.mkdir(parents=True,exist_ok=True);src=jp.read_bytes();d=bi.read_bytes()
 assert sha(src)==JP and sha(d)==BI
 ww=list(windows(d));sp=[r for *_,rs in ww for r in rs];f=get_iso_records(d,sp)
 def req(a,n):
  z,h=exact(d,sp,a,n);assert not h;return z
 e=req(*f[EB][:2]);ne,elog,nv=patch_elf(e);edits=[(f[EB][0],ne)]
 a,n,_=f[SP];head=req(a,16+44*read32(req(a,16),12));N=read32(head,12)
 info={};total=0;oldstart=req(*f[ST][:2]);start=start_members(oldstart);wid=Width(ne,start);startmods={}
 def process(name,r):
  nonlocal total
  zz,c,_,_,_=patch_talk(r);total+=c
  new,counts,journal=rewrite(zz,wid)
  # Validate bit length after actual line expansion, including A variables.
  # The second pass must not add a second ¡ or change any bytes.
  chk,extra,mb,me,v=patch_talk(new);assert chk==new and extra==0
  before=reverify(zz,wid);after=reverify(new,wid)
  assert after['overflow']<=before['overflow'] and after['unmeasured']==before['unmeasured']
  m,ev=events(new);longrows=sum(len(q)>128 for e in ev for run in event_runs(new,e) if run['kind']=='r' for page in run['pages'] for q in page)
  info[name]=dict(corrected=c,max_payload_bits=mb,max_expanded_bits=me,variables=v,rows_over_previous_limit=longrows,reflow_runs=counts.get('runs_changed',0),rows_saved=counts.get('rows_saved',0),pages_saved=counts.get('pages_saved',0),width_audit=after)
  return new
 for k,r in start.items():
  if k.startswith('talk'):
   new=process(k,r)
   if r!=new:startmods[k]=new
 if startmods:
  nz=pack_start(oldstart,startmods,packer,out,'start')
  p,z,rec=f[ST];limit=ww[-1][2]+ww[-1][3]-p
  assert len(nz)<=limit
  edits.extend([(p,nz.ljust(max(z,len(nz)),b'\0')),(rec+10,struct.pack('<I',len(nz))+struct.pack('>I',len(nz)))])
 for i in range(N):
  nm,o,z,u=struct.unpack_from('<32sIII',head,16+44*i);name=nm.split(b'\0')[0].decode()
  if not name.startswith('talk'):continue
  old=req(a+o,z);new=process(name,old)
  if new!=old:
   following=struct.unpack_from('<I',head,16+44*(i+1)+32)[0] if i+1<N else n
   assert o+len(new)<=following
   edits.extend([(a+o,new),(a+16+44*i+36,struct.pack('<I',len(new)))])
 assert total>0
 edits.sort();assert all(p+len(v)<=q for (p,v),(q,_) in zip(edits,edits[1:]))
 nd,changed=overlay(d,ww,edits);nw=list(windows(nd));assert len(nw)==len(ww)
 # Verify all 731 MB against the authenticated source: independent
 # streaming hashes and byte-for-byte comparison of the whole target.
 oldpath=out/'base.tmp';newpath=out/'target.tmp'
 for data,path in ((d,oldpath),(nd,newpath)):
  with path.open('wb') as h:
   for z in decode_delta(data,src):h.write(z)
 del src
 with oldpath.open('rb') as old,newpath.open('rb') as new:
  pos=0
  for p,v in edits:
   while pos<p:
    l=min(p-pos,1024*1024);assert old.read(l)==new.read(l);pos+=l
   old.read(len(v));assert new.read(len(v))==v;pos+=len(v)
  while z:=old.read(1024*1024):assert z==new.read(len(z));pos+=len(z)
  assert not new.read(1)
 with newpath.open('rb') as h:targethash=hashlib.file_digest(h,'sha256').hexdigest()
 assert oldpath.stat().st_size==newpath.stat().st_size==pos
 oldpath.unlink();newpath.unlink()
 patch=out/'LaPucelle_P32BJ_JP_ES_Experimental.xdelta';patch.write_bytes(nd)
 result=dict(version='P32BJ experimental',source_sha256=JP,base_patch_sha256=BI,patch_sha256=sha(nd),target_sha256=targethash,verified_full_iso_bytes=pos,modified_windows=changed,iso_only=True,original_iso_authenticated=True,byte_identical_outside_overlays=True,corrected_ok=total,reflow_runs=sum(q['reflow_runs'] for q in info.values()),rows_over_previous_limit=sum(q['rows_over_previous_limit'] for q in info.values()),max_payload_bits=max(q['max_payload_bits'] for q in info.values()),max_expanded_bits=max(q['max_expanded_bits'] for q in info.values()),talk=info,storage=dict(old_payload_bits=1024,new_payload_bits=2048,slot_bits=2056,slot_bytes=257,terminator_bits=8,rows=3,choice_buffer_unchanged=True),nv_routes=nv,nv_new_positions=5,mips_edits=elog,runtime_verified=False)
 (out/'QA_P32BJ.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
 print(json.dumps({k:v for k,v in result.items() if k not in ('talk','mips_edits')},indent=2))
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
