#!/usr/bin/env python3
"""Independent checks of actual patched instructions and resource bounds."""
from pathlib import Path
import json,sys,struct
from build_bj import *
def simulate_punct(e,c,nextbyte):
 # Start after original lookahead; s2 has already advanced by two bytes.
 r=[0]*32;r[2]=int(c<46);r[17]=c;r[16]=nextbyte;r[18]=2;r[29]=0x10000
 pc=361452;ram={}
 def simple(w):
  op=w>>26;rs=w>>21&31;rt=w>>16&31;imm=w&65535
  if w==0:return
  if op==11:r[rt]=int(r[rs]<imm)
  elif op==9:r[rt]=(r[rs]+(imm if imm<32768 else imm-65536))&0xffffffff
  elif op==41:ram[r[rs]+imm]=r[rt]&65535
  else:raise ValueError(hex(w))
 for _ in range(20):
  if pc in (361460,361472,361480):
   if pc==361472:simple(read32(e,pc));pc=361476
   if pc==361476:simple(read32(e,pc));pc=361480
   return pc,r[18],ram
  w=read32(e,pc);op=w>>26
  if op==2:
   simple(read32(e,pc+4));pc=(w&0x3ffffff)*4-BASE
  elif op in (4,5,20,21):
   rs=w>>21&31;rt=w>>16&31;take=(r[rs]==r[rt]) if op in (4,20) else (r[rs]!=r[rt])
   if op not in (20,21) or take:simple(read32(e,pc+4))
   imm=w&65535;pc=pc+4+4*(imm if imm<32768 else imm-65536) if take else pc+8
  else:simple(w);pc+=4
 raise ValueError('control flow timeout')
def main(jp,base,patch,report):
 src=jp.read_bytes();assert sha(src)==JP;b=base.read_bytes();p=patch.read_bytes()
 def load(d):
  sp=[i for *_,s in windows(d) for i in s];f=get_iso_records(d,sp)
  def get(name):
   a,n,_=f[name];v,h=exact(d,sp,a,n);v=bytearray(v)
   for x,y,t in h:v[x-a:y-a]=src[t:t+y-x]
   return bytes(v)
  return get(EB),get(ST),get(SP)
 old,os,osp=load(b);e,ns,nsp=load(p)
 tests=0
 for ch in range(256):
  for following in range(256):
   a=simulate_punct(old,ch,following);z=simulate_punct(e,ch,following)
   if 33<=ch<=45:
    assert a[:2]==(361480,2) and z[:2]==(361480,1)
    assert a[2]==z[2]
   else:assert a==z
   tests+=1
 # Decode both storage address instructions independently and check
 # terminators do not overwrite any adjacent row, including full payload.
 shifts=[(read32(e,i)>>6)&31 for i in (264644,264776,264844,264876,264908)]
 assert shifts==[8]*5
 stride=read32(e,261952)&65535
 assert stride==(1<<8)+1
 starts=[4008+i*stride for i in range(3)]
 assert starts[1:]==[read32(e,i)&65535 for i in (264628,264632)]
 ram=bytearray([0xcc])*10288
 for i,o in enumerate(starts):
  ram[o:o+256]=bytes([i+1])*256;ram[o+256]=0
 for i,o in enumerate(starts):assert ram[o:o+257]==bytes([i+1])*256+b'\0'
 assert ram[starts[-1]+257:]==bytes([0xcc])*(10288-starts[-1]-257)
 # Both stats pages use identical label/value anchors.
 assert all(read32(e,p)&65535==220 for p in (389536,389636,389732,389828,389924,390020,390144,390240,390336,390432,390528))
 assert all(read32(e,p)&65535==8 for p in (389460,389576,389676,389772,389868,389964,390088,390184,390280,390376,390472))
 assert (read32(e,390568)&65535)+(read32(e,327792)&65535)==461
 assert (read32(e,390568)&65535)+(read32(e,327896)&65535)==431
 # Test expanded line sizes from output, not from builder journal.
 def readpack(z):
  return {nm.split(b'\0')[0].decode():z[o:o+n] for nm,o,n,u in (struct.unpack_from('<32sIII',z,16+44*i) for i in range(read32(z,12)))}
 ss=start_members(ns);bb=start_members(os);assert ss.keys()==bb.keys()
 assert all(ss[k]==bb[k] for k in ss if not k.startswith('talk'))
 s=ss|readpack(nsp);o=bb|readpack(osp);assert s.keys()==o.keys()
 assert all(s[k]==o[k] for k in s if not k.startswith('talk'))
 w=Width(e,ss);count=0;maxbits=0;rows=0;events_count=0;choices=0
 for k in s:
  if not k.startswith('talk'):continue
  m,ev=events(s[k]);mo,eo=events(o[k]);assert m['n']==mo['n'];events_count+=m['n']
  assert all(s[k][12+32*i:40+32*i]==o[k][12+32*i:40+32*i] for i in range(m['n']))
  ch=[x['raw'] for x in m['strings'] if x.get('choice')];assert ch==[x['raw'] for x in mo['strings'] if x.get('choice')];choices+=len(ch)
  for a,b in zip(eo,ev):
   ra,rb=event_runs(o[k],a),event_runs(s[k],b);assert sig(ra)==sig(rb)
   for x,y in zip(ra,rb):
    if x['kind']!='r':continue
    assert material(x['pages']).replace(b'\xf0O\x82n\x82j\x81I',b'\x82n\x82j\x81I')==material(y['pages']).replace(b'\xf0O\x82n\x82j\x81I',b'\x82n\x82j\x81I')
    for pg,ctx in zip(y['pages'],y['ctx']):
     assert len(pg)+ctx[1]<=3
     for line in pg:
      rows+=1;maxbits=max(maxbits,len(line)*8);count+=len(line)>128;assert len(line)<=256
 q=json.loads(report.read_text());assert count==q['rows_over_previous_limit'] and maxbits==q['max_payload_bits']
 q['independent_tests']=dict(punctuation_instruction_paths=tests,storage_rows_tested=3,full_row_payload_bits=2048,stats_value_anchors=11,stats_label_anchors=11,footer_right=461,events=events_count,dialogue_rows=rows,choices_unchanged=choices,new_long_rows=count,max_payload_bits=maxbits,all_other_members_preserved=True)
 report.write_text(json.dumps(q,indent=2,ensure_ascii=False)+'\n');print(q['independent_tests'])
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
