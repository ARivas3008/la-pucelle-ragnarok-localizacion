#!/usr/bin/env python3
"""Verify serialized cumulative patch, not only the builder's intermediates."""
from build_bk import *
def main(jp,bj,patch,report):
 src=jp.read_bytes();assert sha(src)==JP
 def openpatch(p):
  d=p.read_bytes();sp=[r for *_,s in windows(d) for r in s];f=get_iso_records(d,sp)
  def get(k):
   a,n,_=f[k];z,h=exact(d,sp,a,n);z=bytearray(z)
   for p,q,t in h:z[p-a:q-a]=src[t:t+q-p]
   return bytes(z)
  return get(EB),get(ST),get(SP),d
 old,os,op,bd=openpatch(bj);new,ns,np,nd=openpatch(patch);q=json.loads(report.read_text())
 assert sha(bd)==BJ and sha(nd)==q['patch_sha256']
 # Actual decoder guard: every possible next byte for each selected symbol,
 # plus all printable/control cases at both normal and alternate font sizes.
 counts=0
 for ch in range(128):
  if ch in (32,45,46) or 48<=ch<=57:continue # earlier native dispatch
  for nxt in range(256):
   for font,height in [(8,14),(8,12),(7,14)]:
    regs={2:int(ch<46),17:ch,16:nxt,18:2,23:font,30:height,29:0x10000}
    _,or_,om=cpu(old,361452,regs,{}, {361480})
    _,nr,nm=cpu(new,361452,regs,{}, {361480})
    if ch in MAP and (font,height)==(8,14):
     assert nr[17]==129 and nr[16]==MAP[ch] and nr[18]==1
     assert nm[0x10068]==MAP[ch]
    else:
     assert (or_[16:19],om)==(nr[16:19],nm),(ch,nxt,font,height)
    counts+=1
 # Width from actual MIPS routine; native ASCII should equal CP932 glyph
 # in isolation and with left/right neighbors for both entry variants.
 wtests=0
 for c,l in MAP.items():
  for left,right in [(b'',b''),(b'A',b'v'),(b'f',b'j')]:
   for entry in (3911444,3911452):
    a=left+bytes([c])+right;b=left+bytes([129,l])+right
    assert measured(new,a,entry)==measured(new,b,entry),(c,left,right,entry)
    wtests+=1
 # Beyond mapped chars, normal punctuation, digits and button glyphs retain
 # their original measured advances, including the previously fixed OK.
 for b in [b'0123456789',b'L1 R1',b'A. B-C',enc_es('¡OK!')[:-1],b'ABC xyz',b'[abc']:
  if any(c in MAP for c in b):continue
  for entry in (3911444,3911452):assert measured(old,b,entry)==measured(new,b,entry)
 ytests=0
 for ch in (0xf0,0x81,0x82,0x41):
  for trail in range(0x40,0x52):
   for font in (7,8):
    for size in (12,14,16):
     for y in (-30,0,1,200,270,0xfffffff0):
      ptr=0x10000;ram={ptr+8+i:(y>>(i*8))&255 for i in range(4)}
      v={4:ptr,17:ch,16:trail,23:font,30:size}
      _,ro,mo=cpu(old,3912052,v,ram.copy(),{482148});_,rn,mn=cpu(new,3912052,v,ram.copy(),{482148})
      a=int.from_bytes(bytes(mo[ptr+8+i] for i in range(4)),'little')
      b=int.from_bytes(bytes(mn[ptr+8+i] for i in range(4)),'little')
      assert b==(a+int(ch==240 and 69<=trail<=73 and font==8 and size==14))&0xffffffff
      assert all(mo[k]==mn[k] for k in mo if not ptr+8<=k<ptr+12)
      ytests+=1
 ss=start_members(ns);bs=start_members(os);assert ss.keys()==bs.keys()
 s=ss|nis_members(np);o=bs|nis_members(op);assert s.keys()==o.keys()
 assert all(s[k]==o[k] for k in s if not k.startswith('talk'))
 w=Width(new,ss);events_count=choices=rows=unmeasured=ob=oa=0
 for k in s:
  if not k.startswith('talk'):continue
  mr,ev=events(s[k]);mo,eo=events(o[k]);events_count+=mr['n'];assert mr['n']==mo['n']
  assert all(s[k][12+32*i:40+32*i]==o[k][12+32*i:40+32*i] for i in range(mr['n']))
  ch=[x['raw'] for x in mr['strings'] if x.get('choice')];assert ch==[x['raw'] for x in mo['strings'] if x.get('choice')];choices+=len(ch)
  for i,(a,b) in enumerate(zip(eo,ev)):
   ra,rb=event_runs(o[k],a),event_runs(s[k],b);assert sig(ra)==sig(rb)
   for j,(x,y) in enumerate(zip(ra,rb)):
    if x['kind']!='r':continue
    ds=decisions(k,i,j);expected=patched_pages(x,ds,w) if ds else x['pages']
    assert expected==y['pages'];assert x['ctx']==y['ctx']
    for pg,ctx in zip(y['pages'],y['ctx']):
     assert len(pg)+ctx[1]<=3
     for line in pg:assert len(line)<=256
  a=reverify(o[k],w);b=reverify(s[k],w);rows+=b['measured'];unmeasured+=b['unmeasured'];ob+=a['overflow'];oa+=b['overflow']
 for r in q['labels']:
  h,l=r['high'],r['low'];hi,lo=read32(new,h),read32(new,l);a=((hi&65535)<<16)+(lo&65535 if lo&65535<32768 else (lo&65535)-65536)-BASE
  assert a==r['destination'];b=enc_es(r['new'])+b'\0';assert new[a:a+len(b)]==b
  assert measured(new,b[:-1])+1<=r['budget']
 # Existing P32BJ row capacity, two-column statistics, and NV hooks unchanged.
 for p in (261952,264644,264776,264844,264876,264908,264628,264632,389536,389636,389732,389828,389924,390020,390144,390240,390336,390432,390528,390568,327792,327896,302168,303544,304392,329196,576940,302180):
  assert read32(old,p)==read32(new,p)
 # Calculate full target digest independently, without writing another ISO.
 h=hashlib.sha256();n=0
 for z in decode_delta(nd,src):h.update(z);n+=len(z)
 assert h.hexdigest()==q['target_sha256'] and n==q['verified_full_iso_bytes']
 q['independent_tests']=dict(decoder_instruction_paths=counts,width_mapping_cases=wtests,accent_vertical_instruction_paths=ytests,events=events_count,choices_preserved=choices,measured_rows=rows,unmeasured_rows=unmeasured,visual_overflow_before=ob,visual_overflow_after=oa,non_talk_resources_unchanged=True,all_label_pointers_verified=True,parenthesis_advance_before=measured(old,b'(vuelta)'),parenthesis_advance_after=measured(new,b'(vuelta)'),stats_row_before=measured(old,b'Bajas aliadas (vuelta)'),stats_row_after=measured(new,b'Bajas aliadas (vuelta)'))
 report.write_text(json.dumps(q,ensure_ascii=False,indent=2)+'\n');print(q['independent_tests'])
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
