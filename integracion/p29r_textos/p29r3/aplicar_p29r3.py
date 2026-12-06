"""Actualizador P29R2 -> P29R3. Requiere una ISO propia ya parcheada con P29R2."""
import argparse,hashlib,json,shutil,struct,subprocess,sys,tempfile,zipfile
from pathlib import Path
from compilar_guion import H
HERE=Path(__file__).resolve().parent
BASE_SHA='52ecd2dd17d9132f6667f94fac6d962e6a96dcb5fdd53553817921e159a5ac19'
TARGET_SHA='f4c9e5507083f51517913ecf162698568c17cf846922d175c4e0c601c99e5cda'
MASTER_SHA='37663495c02808c6247d1199bf8e66ac7b20fae8aa5eabc915bd4760c81dacc4'
PACK_SHA='4dd8bef19dae036a0e20ca169d259521e9d09ebbb57190d8a6bf8b2dc05c8e65'
def hashfile(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(4*1024*1024),b''):h.update(b)
 return h.hexdigest()
def need(ok,msg):
 if not ok:raise ValueError(msg)
def read_at(p,o,n):
 with p.open('rb') as f:f.seek(o);b=f.read(n)
 need(len(b)==n,'resource truncated');return b
def iso_records(p):
 out={}
 with p.open('rb') as f:
  def rec(r):return struct.unpack_from('<I',r,2)[0],struct.unpack_from('<I',r,10)[0],r[25],r[33:33+r[32]].decode('ascii')
  f.seek(16*2048);pvd=f.read(2048);need(pvd[:7]==b'\x01CD001\x01','ISO9660 PVD');root=rec(pvd[156:190])
  def walk(lba,n,prefix):
   f.seek(lba*2048);data=f.read(n);i=0
   while i<len(data):
    size=data[i]
    if not size:i=(i//2048+1)*2048;continue
    l,s,fl,name=rec(data[i:i+size]);pos=lba*2048+i;i+=size
    if name in ('\0','\1'):continue
    key=prefix+'/'+name.split(';')[0]
    if fl&2:walk(l,s,key)
    else:out[key]=(l*2048,s,pos)
  walk(root[0],root[1],'')
 return out
def lzs_decompress(data):
 ext,size,comp,mark=struct.unpack_from('<4sIIB',data);need(comp+4==len(data) and size<=64*1024*1024,'LZS header');out=bytearray();i=16
 while len(out)<size:
  b=data[i];i+=1
  if b!=mark:out.append(b);continue
  dist=data[i];i+=1
  if dist==mark:out.append(mark);continue
  if dist>mark:dist-=1
  n=data[i];i+=1;need(0<dist<=len(out) and n<=size-len(out),'LZS reference')
  if n<=dist:out.extend(out[len(out)-dist:len(out)-dist+n])
  else:
   for _ in range(n):out.append(out[-dist])
 need(i==len(data) and len(out)==size,'LZS length');return bytes(out)
def members(raw):
 n=struct.unpack_from('<I',raw)[0];base=16+32*n;last=0;out={};need(0<n<5000 and base<=len(raw),'START header')
 for i in range(n):
  end,name=struct.unpack_from('<I28s',raw,16+32*i);key=name.split(b'\0')[0].decode('cp932');need(key not in out and last<=end<=len(raw)-base,'START member');out[key]=raw[base+last:base+end];last=end
 need(base+last==len(raw),'START tail');return out
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('base',type=Path);p.add_argument('output',type=Path);p.add_argument('--editorial',type=Path,default=HERE/'jp-es-editorial-migracion.zip');a=p.parse_args()
 need(a.base.is_file() and hashfile(a.base)==BASE_SHA,'Base incorrecta: se requiere ISO P29R2 exacta');need(hashfile(a.editorial)==MASTER_SHA,'Snapshot editorial incorrecto');need(not a.output.exists(),'Destino ya existe')
 records=iso_records(a.base);key='/PSP_GAME/USRDIR/SCRIPTPACK.DAT';o,n,d=records[key];s,sz,_=records['/PSP_GAME/USRDIR/START_JP.LZS'];raw=members(lzs_decompress(read_at(a.base,s,sz)))
 with tempfile.TemporaryDirectory() as td:
  t=Path(td);z=zipfile.ZipFile(a.editorial)
  for item in z.infolist():need(not Path(item.filename).is_absolute() and '..' not in Path(item.filename).parts,'Ruta insegura del snapshot')
  z.extractall(t/'editorial');z.close();(t/'src.dat').write_bytes(read_at(a.base,o,n));(t/'font.fnt').write_bytes(raw['fontB.fnt'])
  subprocess.run([sys.executable,str(HERE/'compilar_guion.py'),str(t/'editorial/guion_iso_jp'),str(t/'src.dat'),str(t/'font.fnt'),str(t/'out')],check=True)
  pack=(t/'out/SCRIPTPACK_p29r3.dat').read_bytes();need(H(pack)==PACK_SHA,'SCRIPTPACK destino no coincide')
 tmp=a.output.with_name(a.output.name+'.partial');need(not tmp.exists(),'Destino temporal existe')
 try:
  shutil.copyfile(a.base,tmp)
  with tmp.open('r+b') as f:
   f.seek(0,2);lba=(f.tell()+2047)//2048;f.seek(lba*2048);f.write(pack);f.write(b'\0'*((-len(pack))%2048));sectors=f.tell()//2048
   f.seek(d+2);f.write(struct.pack('<I',lba)+struct.pack('>I',lba));f.seek(d+10);f.write(struct.pack('<I',len(pack))+struct.pack('>I',len(pack)));f.seek(16*2048+80);f.write(struct.pack('<I',sectors)+struct.pack('>I',sectors))
  rr=iso_records(tmp);need(rr[key][:2]==(lba*2048,len(pack)) and read_at(tmp,lba*2048,len(pack))==pack,'relectura SCRIPTPACK');need(all(rr[k]==v for k,v in records.items() if k!=key),'otros archivos cambiados');need(hashfile(tmp)==TARGET_SHA,'ISO destino distinta');tmp.rename(a.output)
 except BaseException:
  if tmp.exists():tmp.unlink()
  raise
 print('P29R3 experimental, SHA-256 '+TARGET_SHA)
if __name__=='__main__':main()
