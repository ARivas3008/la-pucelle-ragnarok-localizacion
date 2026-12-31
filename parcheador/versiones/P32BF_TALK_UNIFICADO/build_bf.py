#!/usr/bin/env python3
"""Build P32BF from exact P32BE ISO/DLC and user-supplied JP originals."""
from pathlib import Path
import collections,json,shutil,struct,subprocess,sys,zlib
import reflow as R
F=R.F;t=R.t;b=R.b
JP='304b5dc4c51b06abed312c2215215a55ec20326dea4adfd960f913790fd1dfc1'
BE='ab23473e2bd73a1456fbd8e2b03f23f5ad794ff2d51b6985d9af1a2f1ae3d444'
DLC_BE=['2a3c98ec701d7201abdac86f5d9e4337c3f9c079436019d085dc5e7d69f2562b','1b37ef00d202d9504a9a07827c13da0c87cc53b9f55e8320611620d1d362dea6','1a6561c19b4fd67099806e3289913c6c83b3d20a0dc91e0184642dc9950f8a05','ec17a77b09dbce9966abaf1e16883caa109b1335eac851d47a9a34d50d35672a']
DLC_JP=['723720fb885a092d1adb71b7ca24b90b6b03e828460669edb662ae6f38dfef00','fc2bcc6cdb9ff84d0a365b1f873e12d7d4546b5215a165473eb292a8d72ce17d','bd88a3409a1d78b810ff1a07f1eb0d4ded05b9056bea874e720dbdca64bc329e','bb879fc608d42e326f41d1e460f97a6beacf6ead86b5734e2c200e515847175e']
def pack(old,mods,work,tag,packer):
 raw=F.decompress(old);s=t.start_members(raw);n=t.start_repack(raw,s,mods)
 assert t.start_members(n)=={k:t.padn(mods.get(k,v),16) for k,v in s.items()}
 p=work/(tag+'.raw');q=work/(tag+'.lzs');p.write_bytes(n)
 subprocess.run([str(packer.resolve()),str(p),str(q),old[:4].rstrip(b'\0').decode(),str(old[12])],check=True)
 v=q.read_bytes();assert F.decompress(v)==n;p.unlink();q.unlink()
 return v
def rar4(files,out):
 def head(typ,flags,body):
  r=struct.pack('<BHH',typ,flags,7+len(body))+body
  return struct.pack('<H',zlib.crc32(r)&65535)+r
 with out.open('wb') as f:
  f.write(b'Rar!\x1a\x07\x00');f.write(head(0x73,0,struct.pack('<HI',0,0)))
  for filename,path in files:
   n=filename.encode();data=path.read_bytes()
   r=struct.pack('<IIBIIBBHI',len(data),len(data),3,zlib.crc32(data),0x5d9c0000,20,0x30,len(n),0o100644)+n
   f.write(head(0x74,0x8000,r));f.write(data)
  f.write(head(0x7b,0,b''))
def inject(base,out,mods):
 members=b.members_iso(base);end=base.stat().st_size;shutil.copyfile(base,out)
 with out.open('r+b') as f:
  for name,val in mods.items():
   at,size,rec=members[name]
   if len(val)>((size+2047)//2048)*2048:
    at=end;end+=((len(val)+2047)//2048)*2048;f.truncate(end)
    f.seek(rec+2);f.write(struct.pack('<I',at//2048)+struct.pack('>I',at//2048))
   f.seek(at);f.write(val)
   if len(val)<size:f.write(bytes(size-len(val)))
   f.seek(rec+10);f.write(struct.pack('<I',len(val))+struct.pack('>I',len(val)))
  f.seek(16*2048+80);f.write(struct.pack('<I',end//2048)+struct.pack('>I',end//2048))
 n=b.members_iso(out);assert set(n)==set(members)
 assert all(F.member(out,k)==(mods[k] if k in mods else F.member(base,k)) for k in members)
 return len(members)-len(mods)
def main(base,jp,base_dlc,jp_dlc,out,work,rar,qa,packer):
 assert b.file_sha(base)==BE and b.file_sha(jp)==JP
 work.mkdir(exist_ok=True,parents=True)
 st=F.extract(base);js=F.extract(jp);spold=F.member(base,R.SP);sp=t.nis_members(spold);jpsp=t.nis_members(F.member(jp,R.SP))
 e=F.member(base,R.EB)
 for a,(_,new,label) in R.aq.PATCHES.items():assert struct.unpack_from('<I',e,a)[0]==new,label
 width=R.aq.Width(e,st);detail={};total=collections.Counter();dtotal=collections.Counter();edits={}
 for n,raw in (st|sp).items():
  if not n.startswith('talk'):continue
  v,c,q,j=R.rewrite(raw,(js|jpsp)[n],width)
  edits[n]=v;detail[n]=dict(counts=c,audit=q,changes=j);total.update(c)
  print(n,c.get('runs_changed',0),c.get('pages_saved',0),c.get('rows_saved',0),flush=True)
 assert len(edits)==17 and total['runs_changed']>0
 stnew=pack(F.member(base,R.ST),{'talk00.dat':edits['talk00.dat']},work,'bf',packer)
 spnew=t.nis_repack(spold,{n:v for n,v in edits.items() if n in sp})
 unchanged=inject(base,out,{R.ST:stnew,R.SP:spnew})
 reread=F.extract(out);rsp=t.nis_members(F.member(out,R.SP))
 assert reread==st|{'talk00.dat':t.padn(edits['talk00.dat'],16)}
 assert rsp==sp|{n:v for n,v in edits.items() if n in sp}
 assert F.member(out,R.EB)==e
 dest=work/'ULJS00244';dest.mkdir(exist_ok=True);dlc=[]
 for i in range(4):
  n=f'DL_JP_{i:02}.EDAT';p=base_dlc/n;p_j=jp_dlc/n
  assert b.file_sha(p)==DLC_BE[i] and b.file_sha(p_j)==DLC_JP[i]
  old=p.read_bytes();o=t.nis_members(old);j=t.nis_members(p_j.read_bytes())
  a=t.start_members(F.decompress(o['start_jp.lzs']));s=t.start_members(F.decompress(j['start_jp.lzs']))
  w=R.aq.Width(e,a);v,c,q,jour=R.rewrite(a['talk00.dat'],s['talk00.dat'],w)
  newlz=pack(o['start_jp.lzs'],{'talk00.dat':v},work,f'bf{i}',packer)
  new=t.nis_repack(old,{'start_jp.lzs':newlz});p2=dest/n;p2.write_bytes(new)
  check=t.nis_members(new);assert check==o|{'start_jp.lzs':newlz}
  assert t.start_members(F.decompress(check['start_jp.lzs']))==a|{'talk00.dat':t.padn(v,16)}
  dtotal.update(c);detail[n]=dict(counts=c,audit=q,changes=jour)
  dlc.append(dict(file=n,base_sha256=DLC_BE[i],jp_sha256=DLC_JP[i],target_sha256=b.file_sha(p2),unchanged_start_resources=len(a)-1,talk_variant_sha256=R.sha(a['talk00.dat']),target_talk_sha256=R.sha(v)))
  print(n,c.get('runs_changed',0),c.get('pages_saved',0),c.get('rows_saved',0),flush=True)
 shutil.copyfile(base_dlc/'PARAM.PBP',dest/'PARAM.PBP')
 rar4([(f'ULJS00244/{p.name}',p) for p in sorted(dest.iterdir())],rar)
 # Proven same build, no logic or economy mutations: executable and
 # every non-TALK resource match audited P32BE exactly.
 summary=dict(version='P32BF experimental',source_sha256=JP,base_sha256=BE,target_sha256=b.file_sha(out),target_bytes=out.stat().st_size,iso_totals=dict(total),dlc_totals=dict(dtotal),iso_talk_tables=17,dlc_unique_talk_variants=len({x['talk_variant_sha256'] for x in dlc}),dlc=dlc,unchanged_iso_members=unchanged,changed_iso_members=[R.ST,R.SP],eboot_identical=True,non_talk_members_identical=True,rar_sha256=b.file_sha(rar),rar_bytes=rar.stat().st_size,row_bytes_including_terminator=129,geometry={'portrait':[364,364,326],'no_portrait':[428,428,390],'unknown_row_state':'326/390 px conservatively'},runtime_verified=False,release_allowed=False)
 qa.write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n')
 (work/'QA_TALK_DETALLE.json').write_text(json.dumps(detail,ensure_ascii=False,indent=2)+'\n')
 print('READY',summary,flush=True)
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
