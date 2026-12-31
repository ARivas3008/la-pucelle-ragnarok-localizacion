#!/usr/bin/env python3
"""Independent validation of serialized P32BL: rendering instructions and TALK."""
from build_bl import *
def load_iso(p,src):
 d=p.read_bytes();sp=[r for *_,s in windows(d) for r in s];f=get_iso_records(d,sp)
 def get(k):
  a,n,_=f[k];z,h=exact(d,sp,a,n);z=bytearray(z)
  for p,q,t in h:z[p-a:q-a]=src[t:t+q-p]
  return bytes(z)
 return get(EB),get(ST),get(SP),d
def align_case(e,w,call,s,panel=70):
 # Simulate the actual wrapper to the original renderer entry, including
 # register save/restore and native width function. Then execute the
 # post-decode drawing/kerning instructions for every glyph to establish
 # the rightmost ink pixel (not merely the string starting position).
 sp=0x09b00000;ptr=0x09a00000;ram={ptr+i:b for i,b in enumerate(s+b'\0')};ra=BASE+call+8
 anchor=panel+RIGHT
 regs={4:anchor,5:45,6:0xc7a7,7:0x088c3ccc,8:ptr,9:8,10:0,31:ra,29:sp}
 pc,r,m=cpu(e,WRAPPER,regs,ram.copy(),{139372})
 assert pc==139372 and all(r[k]==regs[k] for k in regs if k!=4)
 start=r[4];pen=start;i=0;last=None
 while i<len(s):
  ch=s[i];code=3899476
  if ch==32:code=3899484;lead=32;trail=0;i+=1
  elif 48<=ch<=57:lead=130;trail=ch+31;i+=1
  elif ch==45:lead=129;trail=124;i+=1
  elif ch>=128:lead=ch;trail=s[i+1];i+=2
  else:lead=ch;trail=s[i+1] if i+1<len(s) else 0;i+=1
  mm=ram.copy()
  for j in range(4):mm[sp+76+j]=(ra>>(8*j))&255
  _,res,mem=cpu(e,code,{17:lead,16:trail,18:ptr+i,21:pen,20:45,23:8,30:14,22:15,29:sp,31:ra},mm,{361528,360800})
  if code==3899484:pen=res[21];continue
  base=int.from_bytes(bytes(mem.get(sp+108+k,0) for k in range(4)),'little')
  bearing=pen-base;last=(lead,trail,pen,bearing,res[22]);pen+=res[22]
 assert pen==anchor,(s,pen,anchor)
 lead,trail,lastpen,bearing,advance=last
 q=bytes((lead,trail));assert lead==130 and 79<=trail<=88
 # Width() independently reads the native atlas ink extents. All final
 # digits have their ink ending exactly one pixel before their advance.
 ink=w.ink[q];assert ink==advance-1 and w.adv[q]==advance
 assert lastpen+ink-1==anchor-2,(s,lead,trail,lastpen,ink,anchor)
 return start-panel,pen-panel,lastpen+ink-1-panel
def main(jp,bk,patch,report):
 src=jp.read_bytes();assert sha(src)==JP
 old,os,op,bd=load_iso(bk,src);e,ns,np,nd=load_iso(patch,src);q=json.loads(report.read_text())
 assert sha(bd)==BK and sha(nd)==q['patch_sha256']
 assert e==patch_stats(old)[0]
 for p,c in zip(ANCHORS,CALLS):
  assert read32(e,p)==I(9,17,4,RIGHT) and read32(e,c)==jlink(WRAPPER)
 assert e[0xbff04:0xbff0c]==b'%d\0\0\0\0\0\0'
 assert e[0xbfe64:0xbfe64+11]==old[0xbfe64:0xbfe64+11] and e[0xbff30:0xbff38]==old[0xbff30:0xbff38]
 ss=start_members(ns);bs=start_members(os);assert ss.keys()==bs.keys()
 s=ss|nis_members(np);o=bs|nis_members(op);assert s.keys()==o.keys()
 assert all(s[k]==o[k] for k in s if not k.startswith('talk'))
 w=Width(e,ss);cnt=Counter();maxrow=maxpage=0;residual=Counter()
 for k,v in s.items():
  if not k.startswith('talk'):continue
  m,ev=events(v);mo,eo=events(o[k]);assert m['n']==mo['n'];cnt['events']+=m['n']
  assert all(v[12+32*i:40+32*i]==o[k][12+32*i:40+32*i] for i in range(m['n']))
  ch=[x['raw'] for x in m['strings'] if x.get('choice')];assert ch==[x['raw'] for x in mo['strings'] if x.get('choice')];cnt['choices_preserved']+=len(ch)
  for ix,(a,b) in enumerate(zip(eo,ev)):
   ra,rb=event_runs(o[k],a),event_runs(v,b)
   if ix==len(ev)-1 and sig(ra)!=sig(rb):
    # START members retain 16-byte container alignment. Only terminal
    # zero-padding may be added by the packer; real opcodes must match.
    assert k in ss
    def trim(rr):
     j=len(rr)
     while j and rr[j-1].get("raw")==b"\0":j-=1
     return rr[:j],len(rr)-j
    ra,pad0=trim(ra);rb,pad1=trim(rb);assert 0<=pad1-pad0<=15;cnt["container_padding_added"]+=pad1-pad0
   assert sig(ra)==sig(rb)
   for j,(x,y) in enumerate(zip(ra,rb)):
    if x['kind']!='r':continue
    assert material(x['pages'])==material(y['pages']);assert x['ctx'][0]==y['ctx'][0]
    cnt['pages_before']+=len(x['pages']);cnt['pages_after']+=len(y['pages'])
    cnt['rows_before']+=sum(map(len,x['pages']));cnt['rows_after']+=sum(map(len,y['pages']))
    assert len(y['pages'])<=len(x['pages'])
    nextop=rb[j+1].get('op') if j+1<len(rb) else None
    if nextop not in (2,3):
     assert x['ctx'][-1][1]+len(x['pages'][-1])==y['ctx'][-1][1]+len(y['pages'][-1])
    for pg,c in zip(y['pages'],y['ctx']):
     assert len(pg)+c[1]<=3
     bits=sum(expanded_bytes(line)*8 for line in pg);assert bits<=PAGE_BITS;maxpage=max(maxpage,bits)
     for line,lim in zip(pg,cap(c,len(pg))):
      b=expanded_bytes(line)*8;assert b<=PAYLOAD_BITS;maxrow=max(maxrow,b)
      try:width=w(line);cnt['measured_rows']+=1;assert width<=lim
      except ValueError:cnt['unmeasured_rows']+=1
    # Audit repeat pass on final data; record any further eligible changes.
    zz=reflow_run(y,nextop,w,Counter())
    if zz!=y['pages']:
     residual['runs_eligible_for_further_change']+=1
     residual['pages_further_reducible']+=len(y['pages'])-len(zz)
 for key in ('events','pages_before','pages_after','rows_before','rows_after'):
  assert cnt[key]==q['totals'][key]
 assert cnt['choices_preserved']==145
 # Verify all three numeric orders, 0-999 exhaustively on a shared entry,
 # and representative boundary values at every callsite.
 labels=['Tiempo total','Ciclos','Daño máximo','Daño total máximo','Purificación máxima','Bajas aliadas (vuelta)','Bajas enemigas','Nivel máximo','Objetos obtenidos (%)','Visitas al Mundo Oscuro','Estrato máximo del Mundo Oscuro']
 # Format widths per actual PSP caller: first is hh:mm:ss with u16 hour;
 # stats are printf signed integers. Stress the full signed range even
 # where the original field is narrower.
 basevals=[0,1,2,3,4,5,6,7,8,9,10,11,19,90,99,100,101,109,110,199,999,1000,9999,65535,2147483647,-2147483648]
 nt=0;mingap=1000;cases=[]
 for i,(call,label) in enumerate(zip(CALLS,labels)):
  if i==0:
   vs=[f'{h:01d}'.encode()+b'\x81F'+f'{m:02d}'.encode()+b'\x81F'+f'{z:02d}'.encode() for h in (0,1,9,10,99,100,65535) for m in (0,9,59) for z in (0,1,2,3,4,5,6,7,8,9,10,59)]
  elif i==10:vs=[f'Piso {n}'.encode() for n in basevals]
  else:vs=[str(n).encode() for n in basevals]
  if i==1:vs+= [str(n).encode() for n in range(1000)]
  widths=[];rightmost=set();lb=measured(e,enc_es(label))+1
  for val in vs:
   a,b,c=align_case(e,w,call,val);nt+=1;rightmost.add(c);widths.append(RIGHT-a)
   gap=a-(8+lb);assert gap>=8,(label,val,gap);mingap=min(mingap,gap)
  assert rightmost=={328}
  cases.append(dict(label=label,values_tested=len(vs),rightmost_ink=328,max_value_width=max(widths),minimum_gap=RIGHT-max(widths)-(8+lb)))
 h=hashlib.sha256();n=0
 for z in decode_delta(nd,src):h.update(z);n+=len(z)
 assert h.hexdigest()==q['target_sha256'] and n==q['verified_full_iso_bytes']
 q['independent_tests']=dict(cnt,max_row_payload_bits=maxrow,max_page_payload_bits=maxpage,non_talk_members_identical=True,stats_value_cases=nt,stats_rightmost_ink=328,minimum_label_value_gap=mingap,stats_cases=cases,repeated_pass_audit=dict(residual),visual_overflow_after=0)
 report.write_text(json.dumps(q,ensure_ascii=False,indent=2)+'\n');print(q['independent_tests'],flush=True)
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
