#!/usr/bin/env python3
"""P32BE: restore original diagonal frame pixels, keeping P32BD lettering."""
import json, struct, shutil, sys, hashlib
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
V=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(V/'P32BD_CARTELES_HD'))
import render_hd as G
sys.path.insert(0,str(V/'P32AY_REGRESION'))
import build_ay as Y
A=G.A; F=A.F; t=A.t; b=A.A.b
EB='PSP_GAME/SYSDIR/EBOOT.BIN'; ST='PSP_GAME/USRDIR/START_JP.LZS'
JP='304b5dc4c51b06abed312c2215215a55ec20326dea4adfd960f913790fd1dfc1'
BD='29d580cf0983cb2037f9556024e8b06f787b76c8aa9862914162282ac8e23ac4'
SYS_JP='d5f011143ffef4532348ee50bb64ba9996c7403f9be4a3bb5e3ff77b3e7d4761'
SYS_BD='338512db77eca34e8cacb80bf146d678245abc7c0de018e9c996d29ee8257b7f'
DLC_SHA=['66b88bb78fbdccef6abe3f22d2a9f465ebc26b99c5bab0ad2da8f3b3274f39fd','518aae6466a748476616c11cfa5498ab9e68a79ee2988f8be62c2f79cdfbcdd8','bd9bd6cfe6829067fc700aacf8f913ee370806e02a04811ec5bb27bead9c2179','3351cfe53fa737603e853b802e4be19f0e8fac78f1116bea8077f174947742ad']

def correct(raw,orig,hd_source,work):
 assert G.sha(raw)==SYS_BD and G.sha(orig)==SYS_JP
 assert raw[:80]==orig[:80]
 a=G.U(raw,128,64,80); source=G.U(orig,128,64,80)
 old=G.logical_strip(a); q=G.logical_strip(source)
 pal=np.frombuffer(orig[16:80],np.uint8).reshape(16,4)
 # Exact scanline intersections of the native diagonal rim with the old
 # rectangular replacement. The original English lettering is NOT copied.
 left={6:43,7:41,25:42}
 right={6:150,7:153,23:153,24:152,25:150}
 rim=np.zeros(q.shape,bool)
 for y in range(6,26):
  rim[y,40:left.get(y,40)]=1
  rim[y,right.get(y,154):154]=1
 new=old.copy();new[rim]=q[rim]
 changed=new!=old
 # The existing Spanish text's entire stroke remains bit-exact.
 m,_=G.layout('¡Reacción!',190,32,110,15.5,tracking=.3,align_seam=(5,96))
 _,edge=G.layers(m,1.05)
 ink=np.asarray(edge.resize((190,32),Image.Resampling.BOX))>0
 assert not np.any(rim&ink)
 assert np.array_equal(new[ink],old[ink])
 assert np.count_nonzero(changed)==18
 assert np.array_equal(new[rim],q[rim])
 assert np.array_equal(new[~rim],old[~rim])
 # All native transparency, including partial alpha, matches JP.
 assert np.array_equal(pal[new][:,:,3],pal[q][:,:,3])
 new_atlas=a.copy();new_atlas[:32,:96]=new[:,:96];new_atlas[32:,2:96]=new[:,96:]
 permitted=np.zeros(a.shape,bool);permitted[:32,:96]=rim[:,:96];permitted[32:,2:96]=rim[:,96:]
 assert np.array_equal(new_atlas[~permitted],a[~permitted])
 assert np.all(new_atlas[32:,:2]==0)
 out=raw[:80]+G.P(new_atlas)
 assert np.array_equal(G.U(out,128,64,80),new_atlas)
 # Keep the accepted HD master and restore the original rim only.
 im=Image.open(hd_source).convert('RGBA');assert im.size==(190*G.S,32*G.S)
 base=np.asarray(im).copy();hd_mask=np.repeat(np.repeat(rim,G.S,axis=0),G.S,axis=1)
 src=np.repeat(np.repeat(pal[q],G.S,axis=0),G.S,axis=1)
 hd=base.copy();hd[hd_mask]=src[hd_mask]
 assert np.array_equal(hd[~hd_mask],base[~hd_mask])
 Image.fromarray(hd).save(work/'Reaccion_HD.png')
 G.preview(new,pal).save(work/'Reaccion_native.png')
 # Pixel-accurate comparison at a nearest-neighbor 5x scale.
 sheet=Image.new('RGB',(1060,570),(48,44,54));d=ImageDraw.Draw(sheet)
 for i,(label,p) in enumerate([('Original JP',q),('P32BD — antes',old),('P32BE — corregido',new)]):
  y=i*190;d.text((18,y+8),label,fill='white')
  sheet.paste(G.preview(p,pal).resize((950,160),Image.Resampling.NEAREST),(95,y+25))
 sheet.save(work/'Comparacion_P32BE.png')
 return out,dict(changed_native_pixels=int(changed.sum()),restored_coordinates_yx=np.argwhere(changed).tolist(),rim_exact=True,alpha_plane_matches_jp=True,text_pixels_identical=True,nonrim_pixels_identical=True,palette_identical=True,gutter_identical=True,hd_nonrim_pixels_identical=True)

def main(base,jp,jpelf,base_dlc,jpdlc,hd_source,out,work,rar,qa,packer):
 assert b.file_sha(base)==BD and b.file_sha(jp)==JP
 work.mkdir(exist_ok=True,parents=True)
 s=F.extract(base);j=F.extract(jp)
 nr,detail=correct(s['sys7.txp'],j['sys7.txp'],hd_source,work)
 st=A.start_pack(F.member(base,ST),{'sys7.txp':nr},work,'be',packer)
 assert t.start_members(F.decompress(st))==s|{'sys7.txp':nr}
 members=b.members_iso(base);end=base.stat().st_size;shutil.copyfile(base,out)
 with out.open('r+b') as f:
  at,size,rec=members[ST]
  if len(st)>((size+2047)//2048)*2048:
   at=end;end+=((len(st)+2047)//2048)*2048;f.truncate(end)
   f.seek(rec+2);f.write(struct.pack('<I',at//2048)+struct.pack('>I',at//2048))
  f.seek(at);f.write(st)
  if len(st)<size:f.write(bytes(size-len(st)))
  f.seek(rec+10);f.write(struct.pack('<I',len(st))+struct.pack('>I',len(st)))
  f.seek(16*2048+80);f.write(struct.pack('<I',end//2048)+struct.pack('>I',end//2048))
 assert set(b.members_iso(out))==set(members)
 assert all(F.member(out,n)==(st if n==ST else F.member(base,n)) for n in members)
 e=F.member(out,EB);assert e==F.member(base,EB)
 dest=work/'ULJS00244';dest.mkdir(exist_ok=True);dlog=[];pairs=[('ISO/kis.dat',j['kis.dat'],s['kis.dat'])]
 for i in range(4):
  n=f'DL_JP_{i:02}.EDAT';p=base_dlc/n;assert b.file_sha(p)==DLC_SHA[i]
  old=p.read_bytes();os=Y.overlay(p);js=Y.overlay(jpdlc/n)
  assert js['sys7.txp']==j['sys7.txp'] and os['sys7.txp']==s['sys7.txp']
  oldlz=t.nis_members(old)['start_jp.lzs'];newlz=A.start_pack(oldlz,{'sys7.txp':nr},work,f'be{i}',packer)
  new=t.nis_repack(old,{'start_jp.lzs':newlz});p2=dest/n;p2.write_bytes(new)
  check=Y.overlay(p2)
  assert check==os|{'sys7.txp':nr}
  assert t.nis_members(new)==t.nis_members(old)|{'start_jp.lzs':newlz}
  pairs.append((n,js['kis.dat'],check['kis.dat']))
  dlog.append(dict(file=n,source_sha256=DLC_SHA[i],target_sha256=b.file_sha(p2),changed_resources=['sys7.txp'],target_sys7_sha256=G.sha(nr),other_resources_preserved=len(os)-1))
  print('DLC',i,'only sys7.txp',flush=True)
 shutil.copyfile(base_dlc/'PARAM.PBP',dest/'PARAM.PBP')
 A.rar4([(f'ULJS00244/{p.name}',p) for p in sorted(dest.iterdir())],rar)
 shop=Y.regression(jpelf.read_bytes(),e,pairs,Y.X.a.BASE)
 report=dict(version='P32BE experimental',source_sha256=JP,base_sha256=BD,target_sha256=b.file_sha(out),target_bytes=out.stat().st_size,reaction=detail,iso_members_changed=[ST],iso_members_unchanged=len(members)-1,eboot_identical=True,nivel_plus_identical=True,start_resources_changed=['sys7.txp'],start_resources_unchanged=len(s)-1,sys7_sha256=G.sha(nr),dlc=dlog,rar_sha256=b.file_sha(rar),rar_bytes=rar.stat().st_size,shop=shop,runtime_verified=False,release_allowed=False)
 qa.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n');print('READY',report['target_sha256'],flush=True)
if __name__=='__main__': main(*map(Path,sys.argv[1:]))
