#!/usr/bin/env python3
"""Independent audit of serialized P32BM and all active textual resources."""
from build_bm import *
from verify_bl import load_iso
def main(jp,bl,patch,report):
 src=jp.read_bytes();assert sha(src)==JP
 old,os,op,bd=load_iso(bl,src);e,ns,np,nd=load_iso(patch,src)
 q=json.loads(report.read_text());assert sha(bd)==BL and sha(nd)==q['patch_sha256']
 # Independently compare exact old/new label intervals and all other ELF bytes.
 expected=bytearray(old)
 for p,a,b in LABELS:assert old[p:p+len(a)]==a;expected[p:p+len(b)+1]=b+b'\0'
 assert e==bytes(expected)
 ss,bs=start_members(ns),start_members(os);assert ss.keys()==bs.keys()
 assert ss['char.dat']==bs['char.dat'][:CHAR_AT]+COMPANY_NEW.ljust(24,b'\0')+bs['char.dat'][CHAR_AT+24:]
 s=ss|nis_members(np);o=bs|nis_members(op);assert s.keys()==o.keys()
 assert all(s[k]==o[k] for k in s if not k.startswith('talk') and k!='char.dat')
 jf=get_iso_records(src,[(0,len(src),0,None)]);a,n,_=jf[SP];jm=nis_members(src[a:a+n])
 w=Width(e,ss);cnt=Counter();maxrow=maxpage=0
 for k,v in s.items():
  if not k.startswith('talk'):continue
  cnt['talk_resources']+=1;cnt['resources_changed']+=v!=o[k]
  m,ev=events(v);mo,eo=events(o[k]);assert m['n']==mo['n'];cnt['events']+=m['n']
  assert all(v[12+32*i:40+32*i]==o[k][12+32*i:40+32*i] for i in range(m['n']))
  ch=[x['raw'] for x in m['strings'] if x.get('choice')]
  assert ch==[x['raw'] for x in mo['strings'] if x.get('choice')];cnt['choices_preserved']+=len(ch)
  for ix,(a,b) in enumerate(zip(eo,ev)):
   ra,rb=event_runs(o[k],a),event_runs(v,b);assert sig(ra)==sig(rb)
   for j,(x,y) in enumerate(zip(ra,rb)):
    if x['kind']!='r':continue
    prev=material(x['pages']);now=material(y['pages'])
    assert now==prev.replace(OLD,NEW);assert OLD not in now
    assert x['ctx'][0]==y['ctx'][0];cnt['talk_mentions']+=prev.count(OLD)
    cnt['output_mentions']+=now.count(NEW)
    cnt['pages_before']+=len(x['pages']);cnt['pages_after']+=len(y['pages'])
    assert len(x['pages'])==len(y['pages'])
    rows0=sum(map(len,x['pages']));rows1=sum(map(len,y['pages']));cnt['rows_before']+=rows0;cnt['rows_after']+=rows1
    if rows0!=rows1:
     assert rows1==rows0+1==3 and len(y['pages'])==1 and ra[j+1]['op']==3
     _,je=events(jm[k]);jr=event_runs(jm[k],je[ix])
     assert len(jr[j]['pages'])==1 and len(jr[j]['pages'][0])==3 and jr[j+1]['op']==3
     assert jr[j]['ctx'][0]==x['ctx'][0];cnt['jp_confirmed_extra_rows']+=1
    nextop=rb[j+1].get('op') if j+1<len(rb) else None
    if nextop not in (2,3):assert x['ctx'][-1][1]+len(x['pages'][-1])==y['ctx'][-1][1]+len(y['pages'][-1])
    for pg,c in zip(y['pages'],y['ctx']):
     assert len(pg)+c[1]<=3
     bits=sum(expanded_bytes(line)*8 for line in pg);assert bits<=PAGE_BITS;maxpage=max(maxpage,bits)
     for line,lim in zip(pg,cap(c,len(pg))):
      b=expanded_bytes(line)*8;assert b<=PAYLOAD_BITS;maxrow=max(maxrow,b)
      try:width=w(line);cnt['measured_rows']+=1;assert width<=lim
      except ValueError:cnt['unmeasured_rows']+=1;assert any(line in p for p in x['pages'])
 assert cnt['talk_mentions']==cnt['output_mentions']==192
 assert cnt['jp_confirmed_extra_rows']==8 and cnt['choices_preserved']==145
 def any_old(data):
  # Detect known ASCII, full-width and mixed forms, as well as the old JP
  # spelling. Exact replacements are independently checked above.
  for old in (b'rosenqueen',OLD,COMPANY,CHAR_OLD,'ローゼン'.encode('cp932'),'Ｒｏｓｅｎｑｕｅｅｎ'.encode('cp932'),'ｒｏｓｅｎｑｕｅｅｎ'.encode('cp932')):
   if old in (data.lower() if old==b'rosenqueen' else data):return True
  return False
 assert not any_old(e)
 assert all(not any_old(v) for v in s.values())
 # Scan the active filesystem rather than stale unreferenced sectors in ISO.
 sp=[r for *_,rs in windows(nd) for r in rs];f=get_iso_records(nd,sp)
 for k,(a,n,_) in f.items():
  if not n or k in (EB,ST,SP):continue
  z,h=exact(nd,sp,a,n);z=bytearray(z)
  for p,t,u in h:z[p-a:t-a]=src[u:u+t-p]
  z=bytes(z);assert not any_old(z),k;cnt['other_active_files_scanned']+=1
  if k.endswith('MAPPACK.DAT'):
   for nm,b in nis_members(z).items():
    if nm.endswith('.lzs'):
     assert not any_old(decompress(b)),nm;cnt['map_lzs_checked']+=1
 assert cnt['map_lzs_checked']==144
 # Keep existing alignment hooks and renderer binary exactly as P32BL.
 assert all(old[p:p+4]==e[p:p+4] for p in ANCHORS+CALLS)
 assert old[WRAPPER:WRAPPER+84]==e[WRAPPER:WRAPPER+84]
 h=hashlib.sha256();n=0
 for z in decode_delta(nd,src):h.update(z);n+=len(z)
 assert h.hexdigest()==q['target_sha256'] and n==q['verified_full_iso_bytes']
 q['independent_tests']=dict(cnt,max_row_payload_bits=maxrow,max_page_payload_bits=maxpage,old_spelling_residuals_in_active_text=0,visual_overflow_after=0,unmeasured_rows_unchanged=True,non_target_resources_identical=True)
 report.write_text(json.dumps(q,indent=2)+'\n');print(q['independent_tests'],flush=True)
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
