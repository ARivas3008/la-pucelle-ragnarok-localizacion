#!/usr/bin/env python3
"""Independent historical TALK parser check after container reinsertion."""
import bisect,collections,json,sys,struct
from pathlib import Path
import reflow as R
t=R.t;F=R.F;b=R.b
def extract(iso):return F.extract(iso)|t.nis_members(F.member(iso,R.SP))
def dlc(p):return t.start_members(F.decompress(t.nis_members(p.read_bytes())['start_jp.lzs']))
def normalize(raw):
 n,base,offs,strings,tokens=t.parse_talk(raw)
 choice={a-1 for a,z,i,c in strings if c}
 ev=[[] for _ in range(n)]
 for a,z,o in sorted(tokens):
  if a in choice:continue
  i=bisect.bisect_right(offs,a-base)-1;assert i>=0
  ev[i].append((a,z,o))
 # Final START alignment can add NUL padding. Only ignore trailing zero
 # opcodes of the last event (separate from each text record's terminator).
 while ev[-1] and ev[-1][-1][2]==0:ev[-1].pop()
 out=[];pages=[];rows=0
 for toks in ev:
  x=[];y=[];i=0
  while i<len(toks):
   a,z,o=toks[i]
   if o!=1:
    x.append(('command',raw[a:z]));y.append(None);i+=1;continue
   ls=[];counts=[];count=0;i0=i
   while i<len(toks):
    a,z,o=toks[i]
    if o==1:
     r=raw[a+1:z-1];assert b'\0' not in r
     ls.append(r);count+=1;i+=1;continue
    if o==2 and i+1<len(toks) and toks[i+1][2]==1:
     counts.append(count);count=0;i+=1;continue
    break
   counts.append(count);x.append(('prose',R.SPACE.join(ls)));y.append(counts);rows+=len(ls)
  out.append(x);pages.append(y)
 return n,[raw[12+32*i:40+32*i] for i in range(n)],out,pages,rows,[raw[a:z] for a,z,i,c in strings if c]
def verify(a,z,j):
 na,ha,ea,pa,ra,ca=normalize(a);nz,hz,ez,pz,rz,cz=normalize(z);nj,hj,ej,pj,rj,cj=normalize(j)
 assert na==nz==nj and ha==hz==hj and ea==ez and ca==cz
 p0=p1=changed=0
 for i,(x,y) in enumerate(zip(pa,pz)):
  for k,(p,q) in enumerate(zip(x,y)):
   if p is None:assert q is None;continue
   assert q is not None and all(1<=n<=3 for n in q) and len(q)<=len(p)
   p0+=len(p);p1+=len(q);changed+=p!=q
   if len(q)<len(p):
    assert len(ea[i])==len(ej[i]) and all(u[0]==v[0] for u,v in zip(ea[i],ej[i]))
    assert pj[i][k] is not None and len(pj[i][k])==1
 # Original text with exact inter-row spaces and ordinary control bytes
 # match. Selector bytes and all event metadata match.
 return dict(events=na,rows_before=ra,rows_after=rz,pages_before=p0,pages_after=p1,choices=len(ca),changed_page_shapes=changed)
def main(base,jp,out,bdlc,jdlc,odlc,qa):
 s=extract(base);j=extract(jp);n=extract(out);rr={}
 for k in s:
  if k.startswith('talk'):rr[k]=verify(s[k],n[k],j[k])
  else:assert s[k]==n[k]
 for p in sorted(bdlc.glob('*.EDAT')):
  a=dlc(p);z=dlc(odlc/p.name);jj=dlc(jdlc/p.name)
  for k in a:
   if k.startswith('talk'):rr[p.name]=verify(a[k],z[k],jj[k])
   else:assert a[k]==z[k]
 q=json.loads(qa.read_text());q['independent_talk_parser']=rr
 for group,which in [('iso_totals',lambda k:k.endswith('.dat')),('dlc_totals',lambda k:k.endswith('.EDAT'))]:
  for key in ['events','rows_before','rows_after','pages_before','pages_after']:
   assert sum(v[key] for k,v in rr.items() if which(k))==q[group][key],(group,key)
 q['independent_talk_reparse_verified']=True
 qa.write_text(json.dumps(q,ensure_ascii=False,indent=2)+'\n')
 print('Verified',len(rr),'physical TALK tables, exact normalized event content')
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
