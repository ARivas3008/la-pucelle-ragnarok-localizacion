#!/usr/bin/env python3
"""P32BF — JP-aligned TALK reflow. No translated words or other commands change."""
from pathlib import Path
import sys,struct,collections,bisect,functools,unicodedata,hashlib
V=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(V/'P32AM_LAYOUT'))
import build as b
aq=b.load(V/'P32AQ_FULLWIDTH/build.py')
F=b.font;t=aq.t
SPACE=b'\x81\x40';ROW_BYTES=128
EB='PSP_GAME/SYSDIR/EBOOT.BIN';ST='PSP_GAME/USRDIR/START_JP.LZS';SP='PSP_GAME/USRDIR/SCRIPTPACK.DAT'
def sha(x): return hashlib.sha256(x).hexdigest()
def identity(raw,m):return [raw[12+32*i:40+32*i] for i in range(m['n'])]
def parse(raw):
 m=b.talk.inspect(raw);assert not m['unknown']
 choices={r['offset']-1:r for r in m['strings'] if r.get('choice')}
 toks=sorted(v for v in m['tokens'] if v[0] not in choices)
 starts=[a for a,z,o in toks];es=[]
 for i,o in enumerate(m['offsets']):
  l=m['base']+o;r=m['base']+m['offsets'][i+1] if i+1<m['n'] else len(raw)
  ev=toks[bisect.bisect_left(starts,l):bisect.bisect_left(starts,r)]
  assert all(l<=a<z<=r for a,z,_ in ev)
  runs=[];i2=0
  while i2<len(ev):
   a,z,op=ev[i2]
   if op!=1:
    key=raw[a:z]
    if op==0x14:
     # Remove just string payloads, not branch operands or delimiters.
     bits=[];pos=a
     for c in sorted(x for x in choices if a<x<z):
      v=choices[c];bits.append(raw[pos:v['offset']]);pos=v['end']
     bits.append(raw[pos:z]);key=b''.join(bits)
    runs.append(dict(kind='c',a=a,z=z,op=op,key=key));i2+=1;continue
   j=i2+1
   while j<len(ev) and (ev[j][2]==1 or (ev[j][2]==2 and j+1<len(ev) and ev[j+1][2]==1)):j+=1
   tok=ev[i2:j];pages=[[]]
   for a1,z1,op1 in tok:
    if op1==2:
     assert raw[a1:z1]==b'\2' and pages[-1];pages.append([])
    else:
     assert raw[a1:a1+1]==b'\1' and raw[z1-1:z1]==b'\0'
     pages[-1].append((a1,z1,raw[a1+1:z1-1]))
   assert all(pages)
   runs.append(dict(kind='r',a=a,z=tok[-1][1],pages=pages));i2=j
  es.append(runs)
 return m,es
def sig(runs):return [(x['kind'],x.get('key')) for x in runs]
def flatten(pages):return SPACE.join(r[2] for page in pages for r in page)
def payload(pages):return b'\2'.join(b''.join(b'\1'+r+b'\0' for r in pg) for pg in pages)
def words_ok(rows,width):
 if not rows or any(not r or len(r)%2 or len(r)>ROW_BYTES or b'\0' in r for r in rows):return None,'empty_or_special'
 try:
  tx=[unicodedata.normalize('NFKC',aq.decode(r)) for r in rows]
  # Measured Latin prose only. Don't guess how control glyphs, lists,
  # native variables, or unmeasured/JP strings should wrap.
  if any(any(c in v for c in '♪□△○×†￥') or not any(c.isalpha() for c in v) for v in tx):return None,'control_or_nonprose'
  if any(any(c.isalpha() and 'LATIN' not in unicodedata.name(c,'') for c in v) for v in tx):return None,'nonlatin'
  if any(v.endswith(('-', '‐','ー','－',':','：')) or v.startswith(('-', '‐','・','•')) for v in tx[:-1]):return None,'manual_break'
  for r in rows:width(r)
  words=[w for r in rows for w in b.split_words(r)]
  assert SPACE.join(words)==SPACE.join(rows)
  if len(words)<2:return None,'single_word'
  return words,'ok'
 except (ValueError,UnicodeError):return None,'unmeasured_or_spacing'
def layout(words,width,caps,min_rows=1):
 # Minimize rows, then greedily maximize earlier rows, with complete
 # backtracking for the narrower third row (continue icon).
 @functools.lru_cache(None)
 def solve(i,k,limit):
  if i==len(words):return () if k==limit else None
  if k==limit:return None
  good=[]
  for j in range(i+1,len(words)+1):
   r=SPACE.join(words[i:j])
   if len(r)>ROW_BYTES or width(r)>caps[k]:break
   good.append((j,r))
  for j,r in reversed(good):
   tail=solve(j,k+1,limit)
   if tail is not None:return (r,)+tail
  return None
 for n in range(min_rows,len(caps)+1):
  v=solve(0,0,n)
  if v is not None:return list(v)
 return None
def page_caps(ctx,n):
 return aq.budgets(ctx,n)
def page_rows(p):return [r[2] for r in p]
def count_rows(p):return sum(map(len,p))
def better(old,new,width):
 if new==old:return False
 if len(new)!=len(old):return len(new)<len(old)
 return [width(r) for r in new]>[width(r) for r in old]
def candidate(run,jrun,ctx,width,safe_terminal):
 old=run['pages'];opages=[page_rows(p) for p in old]
 # A new first page may grow to 3 rows only where row reset is proven.
 first=ctx[old[0][0][0]]
 # Never expand unknown inherited row state; never cross an original
 # JP page, expression, speaker change, choice, jump, or other opcode.
 if first[1]!=0:return None,'inherited_nonzero_state'
 if len(old)>1 and len(jrun['pages'])==1 and safe_terminal:
  words,reason=words_ok([r for p in opages for r in p],width)
  if words is not None:
   slots=[];caplist=[]
   for i,p in enumerate(old):
    c=ctx[p[0][0]]
    if c[1]!=0:break
    n=3 if c[2] else max(len(p), min(3,len(jrun['pages'][0])) if i==0 else len(p))
    slots.append(n);caplist.extend(page_caps(c,n))
   if len(slots)==len(old):
    flat=layout(words,width,caplist)
    if flat:
     new=[];k=0
     for n in slots:
      if k>=len(flat):break
      new.append(flat[k:k+n]);k+=n
     assert k>=len(flat) and all(1<=len(pg)<=3 for pg in new)
     # If reset is not proven, allow at most the source-JP row count
     # or the already-executed ES row count. Both share the exact event controls.
     assert all(len(pg)<=slots[i] for i,pg in enumerate(new))
     if len(new)<len(old) or (len(new)==len(old) and (count_rows(new)<count_rows(old) or (count_rows(new)==count_rows(old) and [len(p) for p in new]>[len(p) for p in opages]))):
      return new,'artificial_pages_reflowed'
 # Preserve each existing page boundary where JP contains pauses or
 # an artificial/original boundary cannot be aligned uniquely.
 new=[];change=False;reason_counts=collections.Counter()
 for i,p in enumerate(old):
  rows=opages[i];c=ctx[p[0][0]]
  if c[1]!=0: new.append(rows);reason_counts['inherited_nonzero_state']+=1;continue
  words,reason=words_ok(rows,width)
  if words is None:new.append(rows);reason_counts[reason]+=1;continue
  caps=page_caps(c,len(rows))
  # A trailing non-reset opcode could depend on number of rows; keep
  # the final page count exact in that case.
  min_rows=1 if i<len(old)-1 or safe_terminal else len(rows)
  plan=layout(words,width,caps,min_rows=min_rows)
  if plan is None:new.append(rows);reason_counts['no_fit']+=1;continue
  if better(rows,plan,width):
   new.append(plan);change=True
  else:new.append(rows);reason_counts['already_filled']+=1
 if change:return new,'within_pages_reflowed'
 return None,reason_counts.most_common(1)[0][0] if reason_counts else 'already_filled'
def rewrite(raw,jp,width):
 m,es=parse(raw);jm,js=parse(jp)
 assert m['n']==jm['n'] and identity(raw,m)==identity(jp,jm),'JP event identity mismatch'
 ctx={g[0]['offset']-1:c for g,c in aq.groups(raw,m)}
 cnt=collections.Counter();edits=[];journal=[];plans={}
 for i,(a,j) in enumerate(zip(es,js)):
  cnt['events']+=1
  aligned=sig(a)==sig(j);cnt['events_aligned']+=int(aligned)
  if not aligned:
   cnt['events_protected_unaligned']+=1
  for k,x in enumerate(a):
   if x['kind']!='r':continue
   old=x['pages'];cnt['runs']+=1;cnt['rows_before']+=count_rows(old);cnt['pages_before']+=len(old)
   if not aligned:
    cnt['runs_protected_unaligned']+=1;cnt['rows_after']+=count_rows(old);cnt['pages_after']+=len(old);continue
   jp_run=j[k];assert jp_run['kind']=='r'
   if len(old)>1 and len(jp_run['pages'])>1:cnt['multipage_original_or_ambiguous_protected']+=1
   if len(old)>1 and len(jp_run['pages'])==1:cnt['artificial_multipage_candidates']+=1
   # Existing trailing 02/03 reset is a verified barrier. Do not alter
   # row count before flow, expression, or unresolved terminal commands.
   safe_terminal=k+1<len(a) and a[k+1]['kind']=='c' and a[k+1]['op'] in (2,3)
   news,why=candidate(x,jp_run,ctx,width,safe_terminal)
   cnt[why]+=1
   if news is None:
    cnt['rows_after']+=count_rows(old);cnt['pages_after']+=len(old);continue
   if len(news)<len(old):assert len(jp_run['pages'])==1
   if len(news)==len(old) and why!='artificial_pages_reflowed':
    assert all(SPACE.join(page_rows(p))==SPACE.join(v) for p,v in zip(old,news))
   assert SPACE.join(r for p in news for r in p)==flatten(old)
   assert all(0<len(p)<=3 for p in news)
   for n,p in enumerate(news):
    c=ctx[old[n][0][0]]
    if p==page_rows(old[n]):continue
    for r,cap in zip(p,page_caps(c,len(p))):assert len(r)<=ROW_BYTES and width(r)<=cap
   cnt['runs_changed']+=1;cnt['rows_after']+=count_rows(news);cnt['pages_after']+=len(news)
   cnt['rows_saved']+=count_rows(old)-count_rows(news);cnt['pages_saved']+=len(old)-len(news)
   repl=payload(news);edits.append((x['a'],x['z'],repl));plans[(i,k)]=news
   journal.append(dict(entry=i,run=k,offset=x['a'],jp_pages=len(jp_run['pages']),before_pages=len(old),after_pages=len(news),before_rows=[len(p) for p in old],after_rows=[len(p) for p in news],before_widths=[[width.bound(r[2])[0] for r in p] for p in old],after_widths=[[width.bound(r)[0] for r in p] for p in news],text_sha256=sha(flatten(old)),kind=why))
  cnt['events_changed']+=any(key[0]==i for key in plans)
 if not edits:out=raw
 else:out,_=b.talk.replace(raw,edits)
 # Independent reread: exact sequence of events, including all controls;
 # edited runs equal their planned rows; unedited runs byte-for-byte;
 # no other event or text record can borrow a neighboring line.
 n,after=parse(out);assert identity(raw,m)==identity(out,n)
 assert len(after)==len(es)
 for i,(a,z) in enumerate(zip(es,after)):
  assert sig(a)==sig(z)
  for k,(x,y) in enumerate(zip(a,z)):
   if (i,k) not in plans:
    assert raw[x['a']:x['z']]==out[y['a']:y['z']]
   else:
    assert x['kind']==y['kind']=='r'
    assert flatten(x['pages'])==flatten(y['pages'])
    assert out[y['a']:y['z']]==payload(plans[i,k])
 assert cnt['rows_before']-cnt['rows_after']==cnt['rows_saved']
 assert cnt['pages_before']-cnt['pages_after']==cnt['pages_saved']
 assert len([r for r in m['strings'] if r.get('choice')])==len([r for r in n['strings'] if r.get('choice')])
 assert [r['raw'] for r in m['strings'] if r.get('choice')]==[r['raw'] for r in n['strings'] if r.get('choice')]
 cnt['choices_preserved']=sum(bool(r.get('choice')) for r in n['strings'])
 before,unm,over=aq.audit_stream(raw,width);afteraudit,unm2,over2=aq.audit_stream(out,width)
 assert afteraudit['overflows_measured']<=before['overflows_measured']
 assert afteraudit['unmeasured']==before['unmeasured']
 return out,dict(cnt),dict(before=before,after=afteraudit),journal
