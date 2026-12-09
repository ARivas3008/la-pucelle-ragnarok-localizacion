"""Reinsert approved item icons and chapter endings; exact authenticated inputs only.
Original JP is accepted ONLY with --laboratorio, not as the cumulative build.
No opening cards are replaced: clean native backgrounds remain unavailable.
"""
import argparse,json,os,struct,shutil,tempfile
from pathlib import Path
import build_p32h as core
JP='304b5dc4c51b06abed312c2215215a55ec20326dea4adfd960f913790fd1dfc1'
JP_EBOOT='2b3b3aeebbe5609b0dae7cec0da74642939e37721b218deaf346dfacf5b026e0'
ANM='PSP_GAME/USRDIR/ANMPACK.DAT'
ELF='PSP_GAME/SYSDIR/EBOOT.BIN'
def nis_index(raw):
 core.need(raw[:8]==b'NISPACK\0','NISPACK signature');e='>' if struct.unpack_from('<I',raw,8)[0] else '<';n=struct.unpack_from(e+'I',raw,12)[0];core.need(0<n<100000 and 16+n*44<=len(raw),'NISPACK index');r={}
 for i in range(n):
  name,o,s,_=struct.unpack_from(e+'32sIII',raw,16+i*44);name=name.split(b'\0')[0].decode('cp932');core.need(name not in r and 16+n*44<=o and o+s<=len(raw),'NISPACK member');r[name]=(o,s)
 return r
def patch_anm(raw):
 d=json.loads(Path(__file__).with_name('closures_delta.json').read_text());idx=nis_index(raw);out=bytearray(raw);blocks=[]
 core.need(len(d['groups'])==14,'group count')
 for gid,q in d['groups'].items():
  for loc in q['locations']:
   o,s=idx[loc['member']];a=o+loc['offset'];z=a+loc['size'];core.need(0<=loc['offset'] and z<=o+s,'block bounds');b=raw[a:z];core.need(core.sha(b)==q['source_sha256'] and struct.unpack_from('<H',b,4)[0]==int(gid),'closure source mismatch '+gid+' '+loc['member']);v=bytearray(b);seen=set()
   for k,c in q['delta']:
    core.need(0<=k<len(v) and k not in seen and 0<=c<=255 and v[k]!=c,'invalid closure delta');v[k]=c;seen.add(k)
   core.need(core.sha(v)==q['target_sha256'],'closure target hash');out[a:z]=v;blocks.append((a,z,gid,loc['member']))
 core.need(len(blocks)==22,'physical count');end=0
 for a,z,_,_ in sorted(blocks):
  core.need(end<=a and raw[end:a]==out[end:a],'outside closure blocks changed');end=z
 core.need(raw[end:]==out[end:] and nis_index(out)==idx,'ANMPACK isolation');return bytes(out),{'groups':14,'occurrences':22,'unchanged_members':len(idx)-len({b[3] for b in blocks}),'total_members':len(idx),'old_sha256':core.sha(raw),'new_sha256':core.sha(out),'same_size':len(raw)==len(out)}
def build(base,out,lab=False):
 expected,elf=(JP,JP_EBOOT) if lab else (core.BASE,core.EBOOT);core.need(core.filehash(base)==expected,'Se requiere ISO exacta: '+expected);core.need(not out.exists(),'output exists')
 with base.open('rb') as f:
  r=core.records(f);core.need(core.sha(core.member(f,r[ELF]))==elf,'EBOOT mismatch');anm,aq=patch_anm(core.member(f,r[ANM]));start,sq=core.patch_start(core.member(f,r[core.START]))
 fd,tmp=tempfile.mkstemp(prefix=out.name+'.',dir=out.parent);os.close(fd);t=Path(tmp)
 try:
  shutil.copyfile(base,t)
  with t.open('r+b') as f:
   l,s,_=r[ANM];core.need(s==len(anm),'ANM size');f.seek(l*2048);f.write(anm)
   _,_,rec=r[core.START];f.seek(0,2);pos=f.tell();core.need(pos%2048==0,'ISO alignment');f.write(start);f.write(bytes((-len(start))%2048));total=f.tell()//2048
   f.seek(rec+2);f.write(struct.pack('<I',pos//2048)+struct.pack('>I',pos//2048)+struct.pack('<I',len(start))+struct.pack('>I',len(start)))
   for sec in range(16,32):
    f.seek(sec*2048);h=f.read(7)
    if h[1:6]!=b'CD001' or h[0]==255:break
    if h[0] in (1,2):f.seek(sec*2048+80);f.write(struct.pack('<I',total)+struct.pack('>I',total))
   check=core.records(f);core.need(check.keys()==r.keys() and core.member(f,check[ANM])==anm and core.member(f,check[core.START])==start,'ISO readback')
   with base.open('rb') as g:
    for name in r:
     if name not in (ANM,core.START):core.need(check[name]==r[name] and core.member(f,check[name])==core.member(g,r[name]),'unrelated member changed '+name)
  q={'base_sha256':expected,'output_sha256':core.filehash(t),'output_size':t.stat().st_size,'laboratory_original_jp':lab,'cumulative':not lab,'opening_cards_modified':0,'unchanged_iso_members':len(r)-2,'iso_members':len(r),'eboot_sha256':elf,'closures':aq,'attributes':sq,'runtime_verified':False};t.rename(out);return q
 finally:
  if t.exists():t.unlink()
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('base',type=Path);p.add_argument('output',type=Path);p.add_argument('--laboratorio',action='store_true');a=p.parse_args();print(json.dumps(build(a.base,a.output,a.laboratorio),indent=2))
