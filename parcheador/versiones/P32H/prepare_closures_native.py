"""Generate native black-edge closure deltas from approved artwork and JP originals.
Usage: python prepare_closures_native.py original.iso capas.zip aprobado.zip
Requires Pillow and numpy; the final applicator does not.
"""
import argparse,io,json,struct,zipfile
from pathlib import Path
import numpy as np
from PIL import Image
import build_p32h as core
JP='304b5dc4c51b06abed312c2215215a55ec20326dea4adfd960f913790fd1dfc1'
ANM='PSP_GAME/USRDIR/ANMPACK.DAT'
def unpack(b,po):
 d=np.frombuffer(b[po:],np.uint8).reshape(8,4,8,16).transpose(0,2,1,3).reshape(64,64)
 return np.stack((d&15,d>>4),axis=-1).reshape(64,128)
def pack(a):return (a[:,::2]|a[:,1::2]<<4).reshape(8,8,4,16).transpose(0,2,1,3).tobytes()
def prem(a):
 a=a.astype(np.float32)/255
 return np.concatenate((a[...,:3]*a[...,3:],a[...,3:]),axis=-1)
def main(orig,bases,approved):
 assert core.filehash(orig)==JP
 with zipfile.ZipFile(bases) as z:m=json.loads(z.read('QA.json'))['closing_bases']
 with zipfile.ZipFile(approved) as z:artwork={k:z.read(k) for k in z.namelist()};qa=json.loads(artwork['QA.json'])
 with orig.open('rb') as f:rr=core.records(f);raw=core.member(f,rr[ANM])
 assert raw[:8]==b'NISPACK\0';e='>' if struct.unpack_from('<I',raw,8)[0] else '<';n=struct.unpack_from(e+'I',raw,12)[0];idx={}
 for i in range(n):
  name,o,s,_=struct.unpack_from(e+'32sIII',raw,16+i*44);idx[name.split(b'\0')[0].decode('cp932')]=(o,s)
 manifest={'source_iso_sha256':JP,'artwork_sha256':core.filehash(approved),'groups':{},'scope':'14 groups, 22 occurrences; no openings'}
 for gid,q in m.items():
  loc=q['locations'][0];o,s=idx[loc['member']];b=raw[o+loc['offset']:o+loc['offset']+loc['size']];assert core.sha(b)==q['source_sha256'];pal=q['palette_offset'];po=q['pixel_offset'];a=unpack(b,po);assert pack(a)==b[po:];cl=np.frombuffer(b[pal:pal+64],np.uint8).reshape(16,4).copy()
  x,y,w,h=q['rect'];allowed=np.zeros(a.shape,bool);allowed[y:y+45,x:x+w]=True
  target=np.array(Image.open(io.BytesIO(artwork[f'02_FIN/{gid}_COMPUESTO.png'])).convert('RGBA'));assert np.array_equal(target[~allowed],cl[a[~allowed]])
  free=sorted((set(range(1,16))-set(a[~allowed].tolist()))-{15});assert len(free)>=3
  changes={free[0]:[0,0,0,64],free[-2]:[0,0,0,160],free[-1]:[112,112,112,224]}
  for k,v in changes.items():cl[k]=v
  desired=prem(target[allowed]);palette=prem(cl);dist=((desired[:,None,:]-palette[None,:,:])**2).sum(-1);a1=a.copy();a1[allowed]=dist.argmin(-1).astype('u1');assert np.array_equal(a[~allowed],a1[~allowed]);assert np.array_equal(cl[a1[~allowed]],target[~allowed]);assert np.any(np.isin(a1[allowed],list(changes)))
  nb=bytearray(b);nb[pal:pal+64]=cl.tobytes();nb[po:]=pack(a1);nb=bytes(nb);assert len(nb)==len(b) and nb[:pal]==b[:pal] and nb[pal+64:po]==b[pal+64:po] and np.array_equal(unpack(nb,po),a1)
  for loc in q['locations']:
   o,s=idx[loc['member']];assert loc['offset']+loc['size']<=s and raw[o+loc['offset']:o+loc['offset']+loc['size']]==b
  patches=[[j,v] for j,v in enumerate(nb) if b[j]!=v]
  manifest['groups'][gid]={'source_sha256':core.sha(b),'target_sha256':core.sha(nb),'locations':q['locations'],'delta':patches,'palette_entries':changes,'changed_bytes':len(patches),'changed_pixels':int(np.count_nonzero(a1!=a)),'title':qa['closing'][gid]['title'],'ornament_unchanged':True,'premultiplied_mae':float(np.abs(prem(target[allowed])-prem(cl[a1][allowed])).mean())}
 assert len(manifest['groups'])==14 and sum(len(v['locations']) for v in manifest['groups'].values())==22
 Path(__file__).with_name('closures_delta.json').write_text(json.dumps(manifest,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('original',type=Path);p.add_argument('bases',type=Path);p.add_argument('approved',type=Path);a=p.parse_args();main(a.original,a.bases,a.approved)
