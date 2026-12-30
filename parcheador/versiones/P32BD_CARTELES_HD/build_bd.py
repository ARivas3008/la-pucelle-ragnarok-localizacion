#!/usr/bin/env python3
"""P32BD — two visual changes only, from P32BC. No gameplay data changes."""
import json,struct,shutil,sys,hashlib
from pathlib import Path
import numpy as np
import render_hd as G
V=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(V/'P32AY_REGRESION'))
import build_ay as Y
A=G.A;F=A.F;t=A.t;b=A.A.b
EB='PSP_GAME/SYSDIR/EBOOT.BIN';ST='PSP_GAME/USRDIR/START_JP.LZS'
PIN='a4c0af643df36f213ae7f28d1a67f0c7018c23f167942a73634a699c8b2da183'
JP='304b5dc4c51b06abed312c2215215a55ec20326dea4adfd960f913790fd1dfc1'
DLC_SHA=['6b5e4725e9520d0206036b33967c21e6ffa3e16c5a048d4cfc2f14abf40cc659','5053f964dc2c3e9bdcb014b18e6db287f0e82c751cad508a259545b71de2188b','08f157b92a6a32c32ab3546c461bdeb6cfd33f90669ab8b5a824432e0be9d681','34ee62c20ea82b7dcdf0eb3866aefe1f21b02bb832a8da33d6e830f8194c2490']
def main(base,jp,jpelf,base_dlc,jpdlc,out,work,rar,qa,packer):
 assert b.file_sha(base)==PIN and b.file_sha(jp)==JP
 work.mkdir(exist_ok=True,parents=True)
 e=F.member(base,EB);je=jpelf.read_bytes();s=F.extract(base);j=F.extract(jp)
 ne,level,ls=G.level(e,je,work)
 nr,reaction,rs=G.reaction(s['sys7.txp'],j['sys7.txp'],work)
 G.sheet(ls,rs,work)
 # Strictly only pixels in the named two cells can change.
 assert ne[:860756]==e[:860756] and ne[860756+32848:]==e[860756+32848:] and ne[860756:860836]==e[860756:860836]
 assert nr[:80]==s['sys7.txp'][:80] and nr!=s['sys7.txp'] and ne!=e
 st=A.start_pack(F.member(base,ST),{'sys7.txp':nr},work,'bd',packer)
 assert t.start_members(F.decompress(st))==s|{'sys7.txp':nr}
 mods={EB:ne,ST:st}
 members=b.members_iso(base);end=base.stat().st_size;shutil.copyfile(base,out)
 with out.open('r+b') as f:
  for n,v in mods.items():
   at,size,rec=members[n]
   if len(v)>((size+2047)//2048)*2048:
    at=end;end+=((len(v)+2047)//2048)*2048;f.truncate(end);f.seek(rec+2);f.write(struct.pack('<I',at//2048)+struct.pack('>I',at//2048))
   f.seek(at);f.write(v)
   if len(v)<size:f.write(bytes(size-len(v)))
   f.seek(rec+10);f.write(struct.pack('<I',len(v))+struct.pack('>I',len(v)))
  f.seek(16*2048+80);f.write(struct.pack('<I',end//2048)+struct.pack('>I',end//2048))
 assert set(b.members_iso(out))==set(members)
 assert all(F.member(out,n)==(mods[n] if n in mods else F.member(base,n)) for n in members)
 # The DLC overlays contain SYS7, and all four original JP copies are
 # byte-identical to that in ISO. Their previous ES versions differed
 # only within the same reaction caption region, safely synchronized.
 dest=work/'ULJS00244';dest.mkdir(exist_ok=True);dlog=[];pairs=[('ISO/kis.dat',j['kis.dat'],s['kis.dat'])]
 allowed=np.zeros((64,128),bool);allowed[6:26,40:96]=1;allowed[38:58,2:60]=1
 for i in range(4):
  n=f'DL_JP_{i:02}.EDAT';p=base_dlc/n;assert b.file_sha(p)==DLC_SHA[i]
  old=p.read_bytes();os=Y.overlay(p);js=Y.overlay(jpdlc/n)
  assert js['sys7.txp']==j['sys7.txp']
  raw=os['sys7.txp'];assert raw[:80]==nr[:80]
  a0=G.U(raw,128,64,80);a1=G.U(nr,128,64,80)
  assert np.array_equal(a0[~allowed],a1[~allowed])
  oldlz=t.nis_members(old)['start_jp.lzs'];newlz=A.start_pack(oldlz,{'sys7.txp':nr},work,f'bd{i}',packer)
  new=t.nis_repack(old,{'start_jp.lzs':newlz})
  p2=dest/n;p2.write_bytes(new);check=Y.overlay(p2)
  assert check==os|{'sys7.txp':nr}
  assert t.nis_members(new)==t.nis_members(old)|{'start_jp.lzs':newlz}
  pairs.append((n,js['kis.dat'],check['kis.dat']))
  dlog.append(dict(file=n,source_sha256=DLC_SHA[i],target_sha256=b.file_sha(p2),changed_resources=['sys7.txp'],target_sys7_sha256=G.sha(nr),preserved_other_resources=len(os)-1))
  print('DLC',i,'only sys7.txp',flush=True)
 shutil.copyfile(base_dlc/'PARAM.PBP',dest/'PARAM.PBP')
 A.rar4([(f'ULJS00244/{p.name}',p) for p in sorted(dest.iterdir())],rar)
 shop=Y.regression(je,ne,pairs,Y.X.a.BASE)
 report=dict(version='P32BD experimental',source_sha256=JP,base_sha256=PIN,target_sha256=b.file_sha(out),target_bytes=out.stat().st_size,
  font=G.FONT.name,font_sha256=b.file_sha(G.FONT),hd_supersampling=G.S,level=level,reaction=reaction,iso_members_changed=list(mods),iso_members_unchanged=len(members)-2,start_resources_unchanged=len(s)-1,start_resources_changed=['sys7.txp'],sys7_sha256=G.sha(nr),
  eboot_bytes_changed=sum(x!=y for x,y in zip(e,ne)),other_eboot_bytes_identical=True,palette_bytes_identical=True,other_texture_pixels_identical=True,shop=shop,dlc=dlog,rar_sha256=b.file_sha(rar),rar_bytes=rar.stat().st_size,
  hd_artifacts={p.name:b.file_sha(p) for p in [work/'Nivel_HD.png',work/'Reaccion_HD.png',work/'Nivel_native.png',work/'Reaccion_native.png',work/'Comparacion.png']},runtime_verified=False,release_allowed=False)
 qa.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
 print('READY',report['target_sha256'],flush=True)
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
