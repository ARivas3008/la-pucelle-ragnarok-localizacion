"""P15 accumulated experimental compilation. Full JP ISO authenticated; no runtime certification."""
import argparse,json,struct,subprocess,hashlib,shutil
from pathlib import Path
from bisect import bisect_right
from collections import Counter
import fontb_p11 as m
import fontb_p14 as f14
import fontb_p15 as f15
import talk_p15 as r

def relocate_script(raw,entries):
 n=struct.unpack_from('<I',raw)[0];base=4+8*n
 assert 0<n<50000 and base<len(raw)
 ptr=list(struct.unpack_from(f'<{n}I',raw,4))
 assert ptr[0]==0 and ptr==sorted(ptr) and ptr[-1]<=len(raw)-base
 output=bytearray(raw[:base]);pos=base;ends=[];shifts=[];shift=0;journal=[];anchors={}
 for j in sorted(entries,key=lambda x:x['offset']):
  o=j['offset'];old=bytes.fromhex(j['before']);new=bytes.fromhex(j['after'])
  assert o-2>=pos and raw[o:o+len(old)]==old and old[-1]==new[-1]==0
  assert raw[o-2:o]==bytes([0x32,len(old)]) and 1<=len(new)<=65
  assert 0 not in new[:-1]
  if len(old)!=len(new):
   assert not any(o-base<x<o+len(old)-1-base for x in ptr)
  output+=raw[pos:o-1]+bytes([len(new)])+new
  newpos=o+shift
  journal.append((newpos,len(new),old))
  # The pointer at the NUL follows the new NUL; interior pointers in fixed
  # edits retain their original phase, exactly as P13 did.
  if len(old)!=len(new):
   for i,x in enumerate(ptr):
    if x==o+len(old)-1-base:anchors[i]=newpos+len(new)-1-base
  shift+=len(new)-len(old);pos=o+len(old)
  ends.append(pos-base);shifts.append(shift)
 output+=raw[pos:]
 for i,x in enumerate(ptr):
  z=bisect_right(ends,x)-1
  y=anchors.get(i,x+(shifts[z] if z>=0 else 0))
  assert 0<=y<=len(output)-base
  struct.pack_into('<I',output,4+4*i,y)
 assert list(struct.unpack_from(f'<{n}I',output,4))==sorted(struct.unpack_from(f'<{n}I',output,4))
 assert output[4+4*n:base]==raw[4+4*n:base]
 restored=bytearray(output)
 for pos2,num,old in reversed(journal):
  restored[pos2-1:pos2+num]=bytes([len(old)])+old
 restored[:base]=raw[:base]
 assert restored==raw
 return bytes(output)

def main():
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('iso',type=Path);p.add_argument('dlc',type=Path);p.add_argument('out',type=Path)
 a=p.parse_args();here=Path(__file__).resolve().parent
 plan=json.loads((here/'plan_p13.json').read_text())
 extra=json.loads((here/'plan_p14_extra.json').read_text())
 more=json.loads((here/'plan_p15_extra.json').read_text())
 oldblocks=json.loads((here/'bloqueos_P14.json').read_text())
 assert a.iso.stat().st_size==596967424 and hashlib.file_digest(a.iso.open('rb'),'sha256').hexdigest()=='304b5dc4c51b06abed312c2215215a55ec20326dea4adfd960f913790fd1dfc1'
 lz=m.member(a.iso,'PSP_GAME/USRDIR/START_JP.LZS');sp=m.member(a.iso,'PSP_GAME/USRDIR/SCRIPTPACK.DAT')
 assert m.sha(lz)==plan['source_sha256']['START_JP.LZS'] and m.sha(sp)==plan['source_sha256']['SCRIPTPACK.DAT']
 dlcs={k:(a.dlc/k).read_bytes() for k in plan['dlc_talk']}
 assert all(m.sha(b)==plan['source_sha256'][k] for k,b in dlcs.items())
 a.out.mkdir(parents=True,exist_ok=False);work=a.out.resolve()
 subprocess.run(['g++','-O3','-std=c++17',str(here/'pack.cpp'),'-o',str(work/'pack')],check=True)
 raw=m.decompress(lz);st=r.start_members(raw);spm=r.nis_members(sp)
 fonts,glyphs=f15.extend(st);m.CODES.update(f14.CODES);r.fnt=tuple(m.tables(fonts)[0])
 counts={};blocked={}
 def talk(k,source,rows):
  added=more['talk'].get(k,{})
  assert not (rows.keys() & added.keys())
  combined={**rows,**added}
  out,qa,why,bb,installed=r.rewrite_talk(source,{int(o):(tuple(v[0]),v[1],v[2]) for o,v in combined.items()})
  prev={int(o,16) for o,_ in oldblocks[k]};now={int(o,16) for o,_ in bb}
  assert (now & set(map(int,rows)))<=prev and qa.get('unmatched',0)==0
  counts[k]=dict(qa=qa,reasons=why,new=len(prev-now))
  blocked[k]=bb
  return out
 def table(k,mem):
  return r.apply_journal(mem,plan['table_journal'][k]+extra['table'][k]+more['table'][k])
 def scripts(mem,prefix):
  changes={};by={}
  for j in plan['script_journal']+extra['script']+more['script']:
   if j['resource'].startswith(prefix):by.setdefault(j['resource'].split('/')[-1],[]).append(j)
  for k,ls in by.items():changes[k]=relocate_script(mem[k],ls)
  return changes
 changes={**fonts,**table('ISO_START',st),**scripts(st,'ISO_START/')}
 k='ISO_START/talk00.dat';changes['talk00.dat']=talk(k,st['talk00.dat'],plan['talk'][k])
 newsp=scripts(spm,'ISO/')
 for k,rr in plan['talk'].items():
  if k.startswith('ISO/'):
   name=k.split('/')[-1];newsp[name]=talk(k,spm[name],rr)
 out={'START_JP.LZS':r.pack_start('start',st,raw,lz,changes,work),'SCRIPTPACK.DAT':r.nis_repack(sp,newsp)}
 assert r.nis_members(out['SCRIPTPACK.DAT'])=={**spm,**newsp}
 for k,ed in dlcs.items():
  dlz=next(iter(r.nis_members(ed).values()));draw=m.decompress(dlz);dm=r.start_members(draw)
  assert tuple(m.sha(dm[n]) for n in m.NAMES)==m.HASHES
  cc={**fonts,**table(k,dm),'talk00.dat':talk(k+'/talk00.dat',dm['talk00.dat'],plan['dlc_talk'][k])}
  new=r.pack_start(k,dm,draw,dlz,cc,work)
  out[k]=r.nis_repack(ed,{'start_jp.lzs':new})
  assert r.nis_members(out[k])=={'start_jp.lzs':new}
 hashes={k:m.sha(v) for k,v in out.items()}
 if 'expected_sha256' in more:assert hashes==more['expected_sha256']
 for k,v in out.items():(work/k).write_bytes(v)
 (work/'pack').unlink()
 report={'target_sha256':hashes,'talk':counts,'talk_inserted':sum(x['qa'].get('inserted',0) for x in counts.values()),
 'talk_selected':sum(map(len,plan['talk'].values()))+sum(map(len,plan['dlc_talk'].values()))+sum(map(len,more['talk'].values())),
 'table_inserted':sum(map(len,plan['table_journal'].values()))+sum(map(len,extra['table'].values()))+sum(map(len,more['table'].values())),
 'script_inserted':len(plan['script_journal'])+len(extra['script'])+len(more['script_source_records']),
 'script_borrowed_empty_rows':len(more['script'])-len(more['script_source_records']),
 'glyphs':glyphs,'runtime_verified':False,'iso_generated':True,'experimental':True}
 iso_target=work/'JP_ES_P15_EXPERIMENTAL.iso'
 report['iso']=build_iso(a.iso,iso_target,out)
 (work/'QA_P15.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
 (work/'bloqueos_talk.json').write_text(json.dumps(blocked,ensure_ascii=False),encoding='utf8')
 print(json.dumps({k:v for k,v in report.items() if k not in ('talk','glyphs')},indent=2))

def iso_records(iso):
 with open(iso,'rb') as f:
  f.seek(16*2048);pvd=f.read(2048)
  def walk(lba,size,prefix):
   f.seek(lba*2048);data=f.read(size);i=0
   while i<len(data):
    n=data[i]
    if not n:i=(i//2048+1)*2048;continue
    o=i;r=data[i:i+n];i+=n;name=r[33:33+r[32]]
    if name in (b'\0',b'\1'):continue
    name=prefix+name.decode().split(';')[0]
    l,sz=struct.unpack_from('<I',r,2)[0],struct.unpack_from('<I',r,10)[0]
    if r[25]&2:yield from walk(l,sz,name+'/')
    else:yield name,(l,sz,lba*2048+o)
  return dict(walk(struct.unpack_from('<I',pvd,158)[0],struct.unpack_from('<I',pvd,166)[0],''))

def build_iso(source,dest,outputs):
 d=iso_records(source)
 shutil.copyfile(source,dest)
 replacements={f'PSP_GAME/USRDIR/{name}':outputs[name] for name in ('START_JP.LZS','SCRIPTPACK.DAT')}
 with dest.open('r+b') as f:
  for name,v in replacements.items():
   f.seek(0,2);off=f.tell();assert off%2048==0;f.write(r.padn(v,2048))
   rec=d[name][2];f.seek(rec+2);f.write(struct.pack('<I',off//2048)+struct.pack('>I',off//2048)+struct.pack('<I',len(v))+struct.pack('>I',len(v)))
  f.seek(0,2);total=f.tell()//2048
  for sec in range(16,32):
   f.seek(sec*2048);h=f.read(7)
   if h[1:6]!=b'CD001' or h[0]==255:break
   if h[0] in (1,2):f.seek(sec*2048+80);f.write(struct.pack('<I',total)+struct.pack('>I',total))
 assert set(iso_records(dest))==set(d)
 for name in d:
  if name in replacements:assert m.member(dest,name)==replacements[name]
  else:assert m.member(dest,name)==m.member(source,name)
 return dict(sha256=hashlib.file_digest(dest.open('rb'),'sha256').hexdigest(),size=dest.stat().st_size,unchanged_files=len(d)-len(replacements),total_files=len(d))
if __name__=='__main__':main()
