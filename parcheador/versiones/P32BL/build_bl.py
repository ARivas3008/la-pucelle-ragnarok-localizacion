#!/usr/bin/env python3
"""P32BL: global TALK pagination and numeric right-column alignment."""
import sys,struct,json,re,hashlib,functools,unicodedata
from pathlib import Path
from collections import Counter
for name in ('P32BK','bk','P32BJ','bj'):
 sys.path.insert(0,str(Path(__file__).resolve().parents[1]/name))
from build_bk import *
BK='4d516cd722c8b7ca5d602fdef25578e7f37dc13933b472101f1f0a37af872536'
ELF_BK='0de5bd3d0a4b2ef31a15854d457ee03a0e41e356355de6a82c28999e2028cc69'
# Each of these is an already-formatted value passed to the normal font renderer.
ANCHORS=(389536,389636,389732,389828,389924,390020,390144,390240,390336,390432,390528)
CALLS=tuple(p+24 for p in ANCHORS)
RIGHT=330
WRAPPER=3913536
PAYLOAD_BITS=2048
PAGE_BITS=3*PAYLOAD_BITS
def jlink(p):return J(p)|0x04000000
def patch_stats(e):
 assert sha(e)==ELF_BK
 x=bytearray(e);log=[]
 def word(p,v,kind):
  old=read32(x,p);w32(x,p,v);log.append(dict(offset=p,old=f'{old:08x}',new=f'{v:08x}',type=kind))
 # Right-alignment wrapper: preserve original callsite return address and
 # all arguments to the actual renderer. Tail-jump to avoid changing caller-
 # dependent font routing. Width is measured AFTER snprintf, not by digit count.
 ws=[I(9,29,29,-48)]
 for i,r in enumerate((4,5,6,7,8,9,10,31)):ws.append(I(43,29,r,i*4))
 ws += [jlink(3911444),R(8,0,4,33),I(35,29,4,0),R(4,2,4,35)]
 for i,r in enumerate((5,6,7,8,9,10,31),1):ws.append(I(35,29,r,i*4))
 ws += [J(139372),I(9,29,29,48)]
 zz=struct.pack('<%dI'%len(ws),*ws);assert e[WRAPPER:WRAPPER+len(zz)]==bytes(len(zz));assert WRAPPER+len(zz)<=read32(e,32)
 x[WRAPPER:WRAPPER+len(zz)]=zz
 for p,c in zip(ANCHORS,CALLS):
  assert read32(e,p)==I(9,17,4,220) and read32(e,c)==jlink(139372) and read32(e,c+4)==0x00005021
  word(p,I(9,17,4,RIGHT),'right_column_anchor')
  word(c,jlink(WRAPPER),'right_alignment_call')
 # Percentage is already defined in the left-hand label. No glyph follows
 # the last digit, including percent. Preserve the printf conversion.
 p=0xbff04;assert e[p:p+8]==b'%d\x81\x93\0\0\0\0';x[p:p+8]=b'%d\0\0\0\0\0\0'
 log.append(dict(offset=p,old=e[p:p+8].hex(),new=x[p:p+8].hex(),type='percent_unit_left_only'))
 return bytes(x),log
def expanded_bytes(line):
 # A0..A9 consume 2 encoded bytes but may substitute a 32-byte payload.
 return len(line)+30*sum(line[i]==0x41 and 48<=line[i+1]<=57 for i in range(0,len(line)-1,2))
def fit(line,w,lim):
 return bool(line) and len(line)%2==0 and expanded_bytes(line)*8<=PAYLOAD_BITS and w(line)<=lim
def page_kind(page,w):
 # Prose means all glyphs measured, Latin text, no dynamic or button tokens,
 # no intentional marker/list formatting. Punctuation at end of a sentence,
 # colon, and quoted fragments do NOT protect an artificial page boundary.
 try:
  if not page:return 'empty'
  strings=[]
  for r in page:
   if len(r)%2 or not r:return 'nonstandard'
   if expanded_bytes(r)!=len(r):return 'dynamic'
   s=text(r);strings.append(s)
   if '\ufffd' in s or any(c in s for c in '♪□△○×†￥★☆※'):return 'symbol'
   if any(c.isalpha() and 'LATIN' not in unicodedata.name(c,'') for c in s):return 'nonlatin'
   if s.startswith(('-', '‐','・','•','—','→','※')):return 'list'
   split(r);w(r)
  if not any(c.isalpha() for s in strings for c in s):return 'reaction_or_numeric'
  # preserve numeric or lettered enumerations and repeated bullet-style
  # prefixes. Normal prose punctuation is never a pagination barrier.
  if any(re.match(r'^\s*(?:\d{1,2}[.)]|[A-Za-z][.)])\s+',s) for s in strings):return 'list'
  return 'prose'
 except (ValueError,UnicodeError,IndexError):return 'unmeasured'
HANG=set("el la los las un una unos unas al del de a con en por para sin y e o u que si".split())
def greedy(words,w,caps,page_ends=()):
 """Maximal-prefix packing with positive glyph advances. For a fixed sequence
 of row capacities, any suffix of a fitting row fits too; taking the greatest
 prefix minimizes the number of rows. Validate both byte and native width."""
 out=[];i=0
 for ri,lim in enumerate(caps):
  if i==len(words):break
  end=i;z=b''
  while end<len(words):
   trial=words[end] if end==i else z+SPACE+words[end]
   if not fit(trial,w,lim):break
   z=trial;end+=1
  if not z:return None
  if ri in page_ends and end<len(words):
   # Avoid a dangling article/conjunction at a page turn only when the
   # resulting layout does not need more rows than the optimum.
   while end>i+1 and text(words[end-1]).casefold() in HANG:end-=1
   z=SPACE.join(words[i:end])
  out.append(z);i=end
 return out if i==len(words) else None
def better_group(old,ctx,w,terminal_reset):
 # All pages after the first are known reset. Use the actual portrait
 # geometry and explicit 3 x 2048 payload bits, never a character quota.
 guarded=ctx[0][1]!=0 or not ctx[0][2]
 assert all(c[0]==ctx[0][0] and c[1]==0 and c[2] for c in ctx[1:])
 # In an inherited/unproven first page, constrain capacity to the
 # exact number of rows originally emitted; later explicit 02 resets
 # give all three slots. This permits cross-page reflow without
 # assuming an unknown cursor reset.
 slots=[len(old[0]) if guarded else 3]+[3]*(len(old)-1)
 words=split(material(old));caps=[v for c,n in zip(ctx,slots) for v in cap(c,n)]
 z=greedy(words,w,caps)
 if not z:return old
 page_ends=set();tot=0
 for n in slots:tot+=n;page_ends.add(tot-1)
 alt=greedy(words,w,caps,page_ends)
 if alt is not None and len(alt)<=len(z):z=alt
 new=[];pos=0
 for n in slots:
  if pos>=len(z):break
  new.append(z[pos:pos+n]);pos+=n
 assert pos>=len(z)
 if len(new)>len(old):return old
 # The terminal row cursor must be identical when no reset follows.
 old_end=ctx[-1][1]+len(old[-1])
 new_end=(ctx[0][1] if len(new)==1 else 0)+len(new[-1])
 if not terminal_reset and (new_end!=old_end or (guarded and len(old)>1 and len(new)==1)):
  if len(old)>1:return better_group(old[:-1],ctx[:-1],w,True)+[old[-1]]
  return old
 assert material(new)==material(old)
 for pg,c in zip(new,ctx):
  assert len(pg)<=3 and sum(expanded_bytes(r)*8 for r in pg)<=PAGE_BITS
  assert all(fit(r,w,b) for r,b in zip(pg,cap(c,len(pg))))
 # Fix orphaned *short* final word when same page/row count can be retained.
 # Move a previous word to the last line only if it will still fit.
 if len(new[-1])>=2:
  a,b=new[-1][-2:]
  wa,wb=split(a),split(b)
  if len(wb)==1 and len(wa)>=3 and w(b)<35:
   aa=SPACE.join(wa[:-1]);bb=SPACE.join(wa[-1:]+wb)
   c=ctx[len(new)-1];limits=cap(c,len(new[-1]))
   if fit(aa,w,limits[-2]) and fit(bb,w,limits[-1]):
    new[-1][-2:]=[aa,bb]
 # Never worsen the number of pages or lines; retain deliberately separated
 # nonprose pages via page_kind. If equal, prefer maximal early line usage
 # or the above avoidance of an isolated short last word.
 orows=[r for p in old for r in p];nrows=[r for p in new for r in p]
 if len(new)<len(old) or len(nrows)<len(orows):return new
 if len(nrows)==len(orows) and nrows!=orows:
  old_orphan=sum(len(split(p[-1]))==1 and w(p[-1])<35 and len(p)>1 for p in old)
  new_orphan=sum(len(split(p[-1]))==1 and w(p[-1])<35 and len(p)>1 for p in new)
  old_dangle=sum(text(split(p[-1])[-1]).casefold() in HANG for p in old[:-1])
  new_dangle=sum(text(split(p[-1])[-1]).casefold() in HANG for p in new[:-1])
  if (new_orphan,new_dangle)<(old_orphan,old_dangle) or ((new_orphan,new_dangle)==(old_orphan,old_dangle) and [w(r) for r in nrows]>[w(r) for r in orows]):return new
 return old
def reflow_run(r,nextop,w,counts):
 old=r['pages'];ctx=r['ctx'];new=[];i=0
 while i<len(old):
  kind=page_kind(old[i],w)
  if kind!='prose':
   counts['protected_'+kind]+=1;new.append(old[i]);i+=1;continue
  if ctx[i][1]!=0 or not ctx[i][2]:counts['guarded_first_pages']+=1
  j=i+1
  while j<len(old) and ctx[j][0]==ctx[i][0] and ctx[j][1]==0 and ctx[j][2] and page_kind(old[j],w)=='prose':j+=1
  # A page separator before a protected page is a verified reset boundary.
  terminal_reset=j<len(old) or nextop in (2,3)
  z=better_group(old[i:j],ctx[i:j],w,terminal_reset)
  counts['prose_groups']+=1
  if z!=old[i:j]:counts['groups_changed']+=1
  new.extend(z);i=j
 assert material(old)==material(new)
 assert len(new)<=len(old)
 return new
def process(name,raw,w):
 m,ev=events(raw);counts=Counter();ed=[];journal=[]
 for i,one in enumerate(ev):
  rr=event_runs(raw,one);counts['events']+=1
  for j,r in enumerate(rr):
   if r['kind']!='r':continue
   old=r['pages'];counts['runs']+=1
   counts['pages_before']+=len(old);counts['rows_before']+=sum(map(len,old))
   nextop=rr[j+1].get('op') if j+1<len(rr) else None
   new=reflow_run(r,nextop,w,counts)
   counts['pages_after']+=len(new);counts['rows_after']+=sum(map(len,new))
   if new!=old:
    counts['runs_changed']+=1
    ed.append((r['a'],r['z'],payload(new)))
    entry=dict(resource=name,event=i,run=j,old_pages=len(old),new_pages=len(new),old_rows=sum(map(len,old)),new_rows=sum(map(len,new)),text_sha256=sha(material(old)))
    if 'arte secreto del' in text(material(old)):
     entry.update(example_before=[[text(q) for q in pg] for pg in old if any('arte secreto' in text(q) or 'Síntesis mágica' in text(q) for q in pg)],example_after=[[text(q) for q in pg] for pg in new if any('arte secreto' in text(q) or 'Síntesis mágica' in text(q) for q in pg)])
    journal.append(entry)
 out,_=replace(raw,ed) if ed else (raw,[])
 nm,ne=events(out);assert nm['n']==m['n']
 assert all(raw[12+32*i:40+32*i]==out[12+32*i:40+32*i] for i in range(m['n']))
 assert [x['raw'] for x in m['strings'] if x.get('choice')]==[x['raw'] for x in nm['strings'] if x.get('choice')]
 for a,b in zip(ev,ne):
  ra,rb=event_runs(raw,a),event_runs(out,b);assert sig(ra)==sig(rb)
  for j,(x,y) in enumerate(zip(ra,rb)):
   if x['kind']!='r':continue
   assert material(x['pages'])==material(y['pages'])
   assert x['ctx'][0]==y['ctx'][0],(name,j,x['ctx'],y['ctx'])
   for pg,c in zip(y['pages'],y['ctx']):
    assert len(pg)+c[1]<=3 and sum(expanded_bytes(r)*8 for r in pg)<=PAGE_BITS
    assert all(expanded_bytes(r)*8<=PAYLOAD_BITS for r in pg)
 before=reverify(raw,w);after=reverify(out,w)
 assert after['overflow']<=before['overflow'] and after['unmeasured']==before['unmeasured']
 counts.update({'measured_rows_before':before['measured'],'measured_rows_after':after['measured'],'unmeasured_rows':after['unmeasured'],'overflow_after':after['overflow']})
 return out,dict(counts),journal
def main(jp,bk,packer,out):
 out.mkdir(parents=True,exist_ok=True);src=jp.read_bytes();d=bk.read_bytes();assert sha(src)==JP and sha(d)==BK
 ww=list(windows(d));sp=[r for *_,rs in ww for r in rs];f=get_iso_records(d,sp)
 def req(a,n):
  z,h=exact(d,sp,a,n);z=bytearray(z)
  for p,q,s in h:z[p-a:q-a]=src[s:s+q-p]
  return bytes(z)
 e=req(*f[EB][:2]);ne,elog=patch_stats(e);edits=[(f[EB][0],ne)]
 oldstart=req(*f[ST][:2]);st=start_members(oldstart);wid=Width(ne,st);mods={};journal=[];aud={}
 def one(k,r):
  z,a,j=process(k,r,wid);aud[k]=a;journal.extend(j)
  print(k,'pages',a['pages_before'],a['pages_after'],'rows',a['rows_before'],a['rows_after'],flush=True);return z
 for k,r in st.items():
  if k.startswith('talk'):
   z=one(k,r)
   if z!=r:mods[k]=z
 if mods:
  nz=pack_start(oldstart,mods,packer,out,'start');p,z,rec=f[ST];assert len(nz)<=ww[-1][2]+ww[-1][3]-p,(len(nz),ww[-1][2]+ww[-1][3]-p)
  edits.extend([(p,nz.ljust(max(z,len(nz)),b'\0')),(rec+10,struct.pack('<I',len(nz))+struct.pack('>I',len(nz)))])
 a,n,_=f[SP];head=req(a,16+44*read32(req(a,16),12));N=read32(head,12)
 for i in range(N):
  nm,o,z,u=struct.unpack_from('<32sIII',head,16+44*i);k=nm.split(b'\0')[0].decode()
  if not k.startswith('talk'):continue
  r=req(a+o,z);new=one(k,r)
  if new!=r:
   following=read32(head,16+44*(i+1)+32) if i+1<N else n;assert o+len(new)<=following
   edits.extend([(a+o,new),(a+16+44*i+36,struct.pack('<I',len(new)))])
 edits.sort();assert all(p+len(v)<=q for (p,v),(q,_) in zip(edits,edits[1:]))
 nd,changed=overlay(d,ww,edits)
 oldpath=out/'base.tmp';newpath=out/'target.tmp'
 for data,path in ((d,oldpath),(nd,newpath)):
  with path.open('wb') as h:
   for z in decode_delta(data,src):h.write(z)
 del src
 with oldpath.open('rb') as old,newpath.open('rb') as new:
  p=0
  for a,v in edits:
   while p<a:
    l=min(a-p,1024*1024);assert old.read(l)==new.read(l);p+=l
   old.read(len(v));assert new.read(len(v))==v;p+=len(v)
  while z:=old.read(1024*1024):assert z==new.read(len(z));p+=len(z)
  assert not new.read(1)
 with newpath.open('rb') as h:target=hashlib.file_digest(h,'sha256').hexdigest()
 assert oldpath.stat().st_size==newpath.stat().st_size==p
 oldpath.unlink();newpath.unlink()
 patch=out/'LaPucelle_P32BL_JP_ES_Experimental.xdelta';patch.write_bytes(nd)
 totals=Counter()
 for a in aud.values():totals.update(a)
 result=dict(version='P32BL experimental',source_sha256=JP,base_patch_sha256=BK,patch_sha256=sha(nd),target_sha256=target,verified_full_iso_bytes=p,modified_windows=changed,iso_only=True,byte_identical_outside_overlays=True,storage=dict(row_payload_bits=PAYLOAD_BITS,page_payload_bits=PAGE_BITS,row_slot_bytes=257,rows=3),stats=dict(right_anchor=RIGHT,callers=list(CALLS),wrapper=WRAPPER,percent_only_in_label=True),mips_edits=elog,totals=dict(totals),talk=aud,example=[r for r in journal if 'example_before' in r],runtime_verified=False)
 (out/'QA_P32BL.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
 # Journal contains stable IDs and hashes, not redistributable corpus.
 with (out/'reflow_P32BL.jsonl').open('w') as h:
  for r in journal:h.write(json.dumps({k:v for k,v in r.items() if not k.startswith('example_')},ensure_ascii=False)+'\n')
 print('OK',result['patch_sha256'],dict(totals),flush=True)
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
