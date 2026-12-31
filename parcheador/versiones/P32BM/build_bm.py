#!/usr/bin/env python3
"""P32BM: exact terminology update, on the cumulative Japanese ISO patch P32BL."""
import sys
from pathlib import Path
for name in ('P32BL','bl','P32BK','bk','P32BJ','bj'):
 sys.path.insert(0,str(Path(__file__).resolve().parents[1]/name))
from build_bl import *
BL='0ae4f3646364a9ba9f9dec9ff948049964ee39bda08b4b10c4065441b32a53b4'
ELF_BL='19876d5c0b72b457aeb3fc75f019a50380ef00d4ee7c10273069d22ccc19259e'
OLD='Ｒｏｓｅｎｑｕｅｅｎ'.encode('cp932')
NEW='Ｒｏｓｅｎ　Ｑｕｅｅｎ'.encode('cp932')
COMPANY=b'Compa\xf0J\xf0Ba Rosen\x82\x91ueen'
COMPANY_NEW=b'Compa\xf0J\xf0Ba Rosen Queen'
CHAR_OLD=b'Compa\xf0J\xf0Ba Rosenqueen'
CHAR_AT=30608
LABELS=((709324,COMPANY,COMPANY_NEW),(710512,b'Tierra de Rosenqueen',b'Tierra de Rosen Queen'),(784816,COMPANY,COMPANY_NEW))
def labels(e):
 assert sha(e)==ELF_BL
 z=bytearray(e)
 for p,a,b in LABELS:
  assert e[p:p+len(a)+1]==a+b'\0'
  assert e[p+len(a):p+len(b)+1]==bytes(len(b)-len(a)+1)
  z[p:p+len(b)+1]=b+b'\0'
 return bytes(z)
def char_label(c):
 assert c[CHAR_AT:CHAR_AT+24]==CHAR_OLD.ljust(24,b'\0')
 return c[:CHAR_AT]+COMPANY_NEW.ljust(24,b'\0')+c[CHAR_AT+24:]
def width_or_none(w,line):
 try:return w(line)
 except ValueError:return None
def safe_fit(line,w,lim,old):
 if line in old and width_or_none(w,line) is None:return expanded_bytes(line)*8<=PAYLOAD_BITS
 return fit(line,w,lim)
def process(name,raw,jp,w):
 m,ev=events(raw);jm,je=events(jp);assert m['n']==jm['n']
 edits=[];journal=[]
 for i,one in enumerate(ev):
  rr=event_runs(raw,one)
  for j,r in enumerate(rr):
   if r['kind']!='r':continue
   old=r['pages'];n=material(old).count(OLD)
   if not n:continue
   new=[[line.replace(OLD,NEW) for line in p] for p in old]
   assert material(new)==material(old).replace(OLD,NEW)
   extra=0
   for pi,(pg,c) in enumerate(zip(new,r['ctx'])):
    if all(safe_fit(line,w,lim,old[pi]) for line,lim in zip(pg,cap(c,len(pg)))):continue
    # For these inherited first pages, an additional row is allowed only
    # with the original JP script as positive evidence and a following clear.
    assert len(old)==1 and len(pg)==2 and c==(False,0,False)
    assert rr[j+1]['op']==3
    jr=event_runs(jp,je[i])
    assert jr[j]['kind']=='r' and jr[j]['ctx'][0]==c
    assert len(jr[j]['pages'])==1 and len(jr[j]['pages'][0])==3 and jr[j+1]['op']==3
    assert raw[12+32*i:40+32*i]==jp[12+32*i:40+32*i]
    assert fit(pg[0],w,390)
    words=split(pg[1])
    # Keep the compound name together and avoid isolating one final word.
    a,b=SPACE.join(words[:-3]),SPACE.join(words[-3:])
    assert fit(a,w,390) and fit(b,w,390)
    new[pi]=[pg[0],a,b];extra+=1
   assert material(new)==material(old).replace(OLD,NEW)
   assert all(NEW in p for p in [material(new)])
   for pi,(pg,c) in enumerate(zip(new,r['ctx'])):
    assert len(pg)+c[1]<=3 and sum(expanded_bytes(line)*8 for line in pg)<=PAGE_BITS
    assert all(safe_fit(line,w,lim,old[pi]) for line,lim in zip(pg,cap(c,len(pg))))
   edits.append((r['a'],r['z'],payload(new)))
   journal.append(dict(resource=name,event=i,run=j,occurrences=n,added_rows=extra,old_pages=len(old),new_pages=len(new),row_bits=[expanded_bytes(line)*8 for pg in new for line in pg],row_widths=[width_or_none(w,line) for pg in new for line in pg]))
 assert sum(x['occurrences'] for x in journal)==raw.count(OLD)
 out,_=replace(raw,edits) if edits else (raw,[])
 assert out.count(OLD)==0 and out.count(NEW)==raw.count(NEW)+raw.count(OLD)
 return out,journal
def main(jp,bl,packer,out):
 out.mkdir(parents=True,exist_ok=True);src=jp.read_bytes();d=bl.read_bytes();assert sha(src)==JP and sha(d)==BL
 ww=list(windows(d));sp=[r for *_,rs in ww for r in rs];f=get_iso_records(d,sp)
 def req(a,n):
  z,h=exact(d,sp,a,n);z=bytearray(z)
  for p,q,s in h:z[p-a:q-a]=src[s:s+q-p]
  return bytes(z)
 jf=get_iso_records(src,[(0,len(src),0,None)])
 a,n,_=jf[SP];jm=nis_members(src[a:a+n])
 e=req(*f[EB][:2]);ne=labels(e);edits=[(f[EB][0],ne)]
 oldstart=req(*f[ST][:2]);st=start_members(oldstart);wid=Width(ne,st);journal=[]
 newchar=char_label(st['char.dat'])
 nz=pack_start(oldstart,{'char.dat':newchar},packer,out,'start');p,z,rec=f[ST]
 assert len(nz)<=ww[-1][2]+ww[-1][3]-p
 edits.extend([(p,nz.ljust(max(z,len(nz)),b'\0')),(rec+10,struct.pack('<I',len(nz))+struct.pack('>I',len(nz)))])
 a,n,_=f[SP];head=req(a,16+44*read32(req(a,16),12));N=read32(head,12)
 for i in range(N):
  nm,o,z,u=struct.unpack_from('<32sIII',head,16+44*i);k=nm.split(b'\0')[0].decode()
  if not k.startswith('talk'):continue
  r=req(a+o,z);new,j=process(k,r,jm[k],wid);journal.extend(j)
  if new!=r:
   following=read32(head,16+44*(i+1)+32) if i+1<N else n;assert o+len(new)<=following
   assert len(new)>=z
   edits.extend([(a+o,new),(a+16+44*i+36,struct.pack('<I',len(new)))])
  print(k,'mentions',sum(x['occurrences'] for x in j),'added rows',sum(x['added_rows'] for x in j),flush=True)
 assert sum(x['occurrences'] for x in journal)==192 and sum(x['added_rows'] for x in journal)==8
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
   assert len(old.read(len(v)))==len(v);assert new.read(len(v))==v;p+=len(v)
  while z:=old.read(1024*1024):assert z==new.read(len(z));p+=len(z)
  assert not new.read(1)
 with newpath.open('rb') as h:target=hashlib.file_digest(h,'sha256').hexdigest()
 assert oldpath.stat().st_size==newpath.stat().st_size==p
 oldpath.unlink();newpath.unlink()
 patch=out/'LaPucelle_P32BM_JP_ES_Experimental.xdelta';patch.write_bytes(nd)
 result=dict(version='P32BM experimental',source_sha256=JP,base_patch_sha256=BL,patch_sha256=sha(nd),target_sha256=target,verified_full_iso_bytes=p,modified_windows=changed,iso_only=True,byte_identical_outside_overlays=True,terminology='Rosen Queen',talk_mentions=192,other_labels=4,added_rows=8,new_pages=0,labels=[p for p,_,_ in LABELS],char_record=153,char_offset=CHAR_AT,row_payload_bits=PAYLOAD_BITS,page_payload_bits=PAGE_BITS,runtime_verified=False)
 (out/'QA_P32BM.json').write_text(json.dumps(result,indent=2)+'\n')
 (out/'audit_P32BM.jsonl').write_text(''.join(json.dumps(x)+'\n' for x in journal))
 print('BUILT',result,flush=True)
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
