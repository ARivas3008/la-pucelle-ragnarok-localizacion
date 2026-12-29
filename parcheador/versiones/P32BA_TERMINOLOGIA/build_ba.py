#!/usr/bin/env python3
"""P32BA: source-anchored terminology. No original game resources distributed."""
from pathlib import Path
import collections,functools,json,re,shutil,struct,sys
V=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(V/'P32AZ_CIERRE'))
import build_az as Z
from terms import TERMS,CHAR,MAP,KIS,ELF
X=Z.X;Y=Z.Y;F=Z.F;W=Z.W;t=Z.t;a=Z.a;aq=X.aq
PIN='27c12622a56e8421b065e8d7e5ef1b9f4b33fc6b3e0ed728867e5bea0e1dc5aa'
wide=functools.lru_cache(maxsize=1024)(X.A.A.wide);SPACE=aq.SPACE
def jtxt(b):return b.split(b'\0')[0].decode('cp932','replace')
def mixed(x):
 # q/y are valid in the verified single-byte path used by AZ. Use the
 # established legacy-safe mixed format for all other characters.
 return X.term(x)
def txt(b):
 try:return X.text(b)
 except:return b.decode('cp932','replace')
def word(q):
 try:return X.text(q).isalpha()
 except:return False
def replace_term(row,old,new):
 # TALKB units are fixed two-byte; never match across a glyph's middle.
 x=wide(old);y=wide(new);idx=0;count=0
 while True:
  k=row.find(x,idx)
  if k<0:break
  z=k+len(x);idx=k+2
  if k%2:continue
  if old[0].isalpha() and k and word(row[k-2:k]):continue
  if old[-1].isalpha() and z<len(row) and word(row[z:z+2]):continue
  row=row[:k]+y+row[z:];idx=k+len(y);count+=1
 return row,count
def apply_terms(row,jp):
 result=row;applied=[];wrong=[]
 for key,anchor,canon,pairs in TERMS:
  # Only the named entity is allowed; do not conflate Dark Knight enemy
  # and Black Knight character if both names appear in one JP event.
  ok=bool(re.search(anchor,jp))
  if key=='black_knight' and 'ダークナイト' in jp:ok=False
  for old,new in sorted(pairs,key=lambda q:-len(q[0])):
   trial,n=replace_term(result,old,new)
   if not n:continue
   if ok:
    result=trial;applied.append((key,old,new,n))
   else:wrong.append((key,old,n))
 return result,applied,wrong
def native_width(row,width,e):
 if any(row[i:i+1]==b'A' and row[i+1] in range(48,58) for i in range(0,len(row)-1,2)):
  return Y.upper_bound(row,width,e)[0]
 try:return width(row)
 except ValueError:return a.measure(e,row,True)
def fit(row,ctx,n,width,e):
 if len(row)%2:return None
 caps=aq.budgets(ctx,n)
 words=row.split(SPACE)
 if any(not w for w in words):return None
 @functools.lru_cache(None)
 def solve(i,k):
  if k==n:return () if i==len(words) else None
  if len(words)-i<n-k:return None
  candidates=[]
  for z in range(i+1,len(words)-(n-k-1)+1):
   r=SPACE.join(words[i:z])
   if len(r)>128 or native_width(r,width,e)>caps[k]:break
   candidates.append((z,r))
  for z,r in reversed(candidates):
   tail=solve(z,k+1)
   if tail is not None:return (r,)+tail
  return None
 return solve(0,0)
def rewrite(name,raw,jraw,width,e):
 m=X.b.talk.inspect(raw);jm=X.b.talk.inspect(jraw)
 assert m['n']==jm['n'] and Y.identity(raw,m)==Y.identity(jraw,jm)
 jpby=collections.defaultdict(list);jchoices=collections.defaultdict(list)
 for r in jm['strings']:
  jpby[r['entry']].append(jtxt(r['raw']))
  if r.get('choice'):jchoices[r['entry']].append(jtxt(r['raw']))
 jpby={i:''.join(rows) for i,rows in jpby.items()}
 edits=[];applied=[];unresolved=[];unanchored=[]
 def log(rows,changes,kind):
  return dict(resource=name,entry=rows[0]['entry'],offset=rows[0]['offset'],kind=kind,changes=changes,jp_event_header_sha256=X.sha(Y.identity(jraw,jm)[rows[0]['entry']]))
 ids=Y.identity(jraw,jm)
 # fixed count of rows and no changes to non-text controls.
 for g,ctx in aq.groups(raw,m):
  rows=[r['raw'] for r in g]
  if any(len(v)%2 for v in rows):continue
  joined=SPACE.join(rows);modified,changes,unknown=apply_terms(joined,jpby[g[0]['entry']])
  if unknown:unanchored.append(log(g,unknown,'no source anchor'))
  if not changes:continue
  direct=[apply_terms(r,jpby[g[0]['entry']])[0] for r in rows]
  if SPACE.join(direct)==modified and all(len(r)<=128 and native_width(r,width,e)<=c for r,c in zip(direct,aq.budgets(ctx,len(g)))):
   result=direct
  else:result=fit(modified,ctx,len(g),width,e)
  if result is None:
   # Conservative: keep original rows if source-specific term still cannot
   # fit without an unverified new page. Report, never silently abbreviate.
   unresolved.append(log(g,changes,'does not fit original row count'));continue
  assert SPACE.join(result)==modified and len(result)==len(g)
  assert all(r.count(b'\x00')==0 for r in result)
  for q,n in zip(g,result):
   if q['raw']!=n:edits.append((q['offset']-1,q['end']+1,b'\x01'+n+b'\0'))
  applied.append(log(g,changes,'dialogue'))
 # Selectors need exact JP choice identity and never change the branch token.
 choice_ordinal=collections.Counter()
 for r in m['strings']:
  if not r.get('choice'):continue
  i=r['entry'];k=choice_ordinal[i];choice_ordinal[i]+=1
  assert k<len(jchoices[i]),(name,i,k)
  old=r['raw'];mode=old[:1] if old.startswith(b'\x1b') else b'';p=old[len(mode):]
  if len(p)%2:continue
  new,changes,unknown=apply_terms(p,jchoices[i][k])
  if unknown:unanchored.append(log([r],unknown,'choice no source anchor'))
  if not changes:continue
  if a.measure(e,mode+new,True)>384 or len(mode+new)>128:
   unresolved.append(log([r],changes,'choice width'));continue
  edits.append((r['offset']-1,r['end']+1,b'\x01'+mode+new+b'\0'));applied.append(log([r],changes,'choice'))
 if not edits:return raw,applied,unresolved,unanchored
 assert all(choice_ordinal[i]==len(v) for i,v in jchoices.items())
 new,_=X.b.talk.replace(raw,edits);n=X.b.talk.inspect(new)
 assert Y.identity(raw,m)==Y.identity(new,n)==ids
 assert X.A.control_projection(raw,m)==X.A.control_projection(new,n)
 return new,applied,unresolved,unanchored
def fixed(s,j,e):
 mods={};journal=[]
 for name,rules,jstride,estride,offset,capacity in [('char.dat',CHAR,200,200,0,24),('mapinfo.dat',MAP,96,128,12,28),('kis.dat',KIS,148,148,0,21)]:
  old=s[name];buf=bytearray(old);src=j[name]
  for i,(jp,new) in rules.items():
   p=8+jstride*i+offset;q=8+estride*i+offset
   assert jtxt(src[p:p+capacity])==jp,(name,i,jtxt(src[p:p+capacity]),jp)
   val=mixed(new);assert len(val)<capacity,(name,i,new,len(val),capacity)
   fields=[(q,capacity)]
   if name=='mapinfo.dat':fields.append((8+estride*i+96,32))
   before=[Z.decode_mixed(old[o:o+c].split(b'\0')[0]) for o,c in fields]
   for o,c in fields:buf[o:o+c]=val.ljust(c,b'\0')
   assert all(Z.decode_mixed(bytes(buf[o:o+c]).split(b'\0')[0])==new for o,c in fields)
   journal.append(dict(resource=name,record=i,source=jp,old=before,new=new,width=a.measure(e,val,True),fields=fields))
  if bytes(buf)!=old:mods[name]=bytes(buf)
 return mods,journal
def elf(old,j):
 e=bytearray(old);journal=[]
 for (o,n),(jp,new) in ELF.items():
  assert jtxt(j[o:o+n])==jp,(o,jtxt(j[o:o+n]),jp)
  val=mixed(new)
  assert len(val)<n
  before=Z.decode_mixed(old[o:o+n].split(b'\0')[0])
  if before==new:continue
  e[o:o+n]=val.ljust(n,b'\0')
  journal.append(dict(offset=o,capacity=n,source=jp,old=before,new=new,width=a.measure(e,val,True)))
 return bytes(e),journal
def data(s,j,e):
 mods,fix=fixed(s,j,e);width=aq.Width(e,s|mods);applied=[];unresolved=[];unanchored=[]
 for name,raw in s.items():
  if not name.startswith('talk'):continue
  new,app,un,unk=rewrite(name,raw,j[name],width,e)
  if new!=raw:mods[name]=new
  applied+=app;unresolved+=un;unanchored+=unk
 return mods,dict(fixed=fix,talk=applied,unresolved=unresolved,source_unmatched=unanchored)
def main(base,jp,jpelf,jpdlc,azdlc,out,scratch,rar,qa,packer):
 assert X.b.file_sha(base)==PIN and X.b.file_sha(jp)==X.JP
 scratch.mkdir(parents=True,exist_ok=True)
 s=F.extract(base);j=F.extract(jp);eb=F.member(base,X.EB);e,ej=elf(eb,jpelf.read_bytes())
 sp=t.nis_members(F.member(base,X.SP));jsp=t.nis_members(F.member(jp,X.SP))
 mods,q=data(s|sp,j|jsp,e)
 print('iso',len(q['fixed']),len(q['talk']),len(q['unresolved']),len(q['source_unmatched']),flush=True)
 # Do not touch the original game economy: only display name field of kis.
 partitions={X.ST:W.start_pack(F.member(base,X.ST),{n:v for n,v in mods.items() if n in s},scratch,'ba',packer),
             X.SP:t.nis_repack(F.member(base,X.SP),{n:v for n,v in mods.items() if n in sp}),X.EB:e}
 assert t.nis_members(partitions[X.SP])==sp|{n:v for n,v in mods.items() if n in sp}
 assert t.start_members(F.decompress(partitions[X.ST]))==s|{n:t.padn(v,16) for n,v in mods.items() if n in s}
 members=X.b.members_iso(base);end=base.stat().st_size;shutil.copyfile(base,out)
 with out.open('r+b') as f:
  for n,v in partitions.items():
   at,size,rec=members[n]
   if len(v)>((size+2047)//2048)*2048:
    at=end;end+=((len(v)+2047)//2048)*2048;f.truncate(end);f.seek(rec+2);f.write(struct.pack('<I',at//2048)+struct.pack('>I',at//2048))
   f.seek(at);f.write(v)
   if len(v)<size:f.write(bytes(size-len(v)))
   f.seek(rec+10);f.write(struct.pack('<I',len(v))+struct.pack('>I',len(v)))
  f.seek(16*2048+80);f.write(struct.pack('<I',end//2048)+struct.pack('>I',end//2048))
 assert set(X.b.members_iso(out))==set(members)
 assert all(F.member(out,n)==(partitions[n] if n in partitions else F.member(base,n)) for n in members)
 dest=scratch/'ULJS00244';dest.mkdir(exist_ok=True);dl=[];pairs=[('ISO/kis.dat',j['kis.dat'],mods.get('kis.dat',s['kis.dat']))]
 for i in range(4):
  n=f'DL_JP_{i:02}.EDAT';orig=Y.overlay(jpdlc/n);current=Y.overlay(azdlc/n)
  d,q1=data(current,orig,e);p=(azdlc/n).read_bytes()
  newlz=W.start_pack(t.nis_members(p)['start_jp.lzs'],d,scratch,f'ba{i}',packer);p=t.nis_repack(p,{'start_jp.lzs':newlz})
  (dest/n).write_bytes(p);check=Y.overlay(dest/n);assert check==current|{n:t.padn(v,16) for n,v in d.items()}
  pairs.append((n,orig['kis.dat'],check['kis.dat']));q1['file']=n;q1['layout']=Z.audit(check,orig,e);q1['sha256']=X.sha(p);dl.append(q1)
  print('dlc',i,len(q1['fixed']),len(q1['talk']),len(q1['unresolved']),len(q1['source_unmatched']),flush=True)
 shutil.copyfile(azdlc/'PARAM.PBP',dest/'PARAM.PBP')
 W.rar4([(f'ULJS00244/{p.name}',p) for p in sorted(dest.iterdir())],rar)
 q.update(version='P32BA experimental',base_sha256=PIN,source_sha256=X.JP,target_sha256=X.b.file_sha(out),target_bytes=out.stat().st_size,elf=ej,layout=Z.audit((s|sp)|mods,j|jsp,e),shop=Y.regression(jpelf.read_bytes(),e,pairs,a.BASE),dlc=dl,rar_sha256=X.b.file_sha(rar),runtime_verified=False,release_allowed=False)
 qa.write_text(json.dumps(q,ensure_ascii=False,indent=2)+'\n')
 print('READY',q['target_sha256'],flush=True)
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
