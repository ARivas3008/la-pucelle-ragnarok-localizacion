"""P29R4: restore donor Latin shapes without resampling; experimental per-glyph advance.
Uses the user's exact P29R3 and EN 1.1.2 ISO. No game data bundled.
"""
import argparse, hashlib, json, struct, string, shutil, subprocess, tempfile
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent / "p29r3"))
import numpy as np
from aplicar_p29r3 import iso_records,read_at,lzs_decompress,members,hashfile
def replace_start(raw,changes):
 old=members(raw);n=len(old);base=16+32*n;head=bytearray(raw[:base]);body=bytearray()
 for i,(k,b) in enumerate(old.items()):
  body.extend(changes.get(k,b));struct.pack_into('<I',head,16+32*i,len(body))
 result=bytes(head+body);need(all(members(result)[k]==changes.get(k,v) for k,v in old.items()),'START reread');return result
H=lambda b:hashlib.sha256(b).hexdigest()
BASE='f4c9e5507083f51517913ecf162698568c17cf846922d175c4e0c601c99e5cda'
EN_START='22be383708fe5520cf9da7efa302a2502a9fca82727874b644ab64ad2d72620a'
START='/PSP_GAME/USRDIR/START_JP.LZS'; ELF='/PSP_GAME/SYSDIR/EBOOT.BIN'; NAMES=('FontB0000.txp','FontB0001.txp')
def need(ok,msg):
 if not ok:raise ValueError(msg)
def index(p):
 if len(p)==1:return p[0]-31
 a,b=p;return 96+(a-0x81 if a<=0x9f else 31+a-0xe0)*192+b-0x40
def wide(c):return chr(ord(c)+0xfee0).encode('cp932')
def unpack(raw):
 data=np.frombuffer(raw[1040:],dtype=np.uint8).reshape(64,16,8,16).transpose(0,2,1,3).reshape(512,256)
 p=np.empty((512,512),dtype=np.uint8);p[:,::2]=data&15;p[:,1::2]=data>>4
 return p
def palette(raw):return np.array([raw[19+4*i] for i in range(16)],dtype=np.uint8)
def atlases(m):return [palette(m[n])[unpack(m[n])] for n in NAMES]
def loc(g):pg,s=divmod(g,1296);return pg,s//36*14,s%36*14
def tile(a,g):pg,y,x=loc(g);return a[pg][y:y+14,x:x+14]
def box(t):
 y,x=np.where(t>0);return (int(x.min()),int(x.max())+1) if x.size else (0,0)
def crop(t):l,r=box(t);return t[:,l:r]
def pack(raw,alpha):
 pal=palette(raw);need(len(set(pal))==16,'palette collision');lut=np.zeros(256,np.uint8)
 for i,x in enumerate(pal):lut[x]=i
 p=lut[alpha];need(np.array_equal(pal[p],alpha),'alpha not present')
 b=p[:,::2]|(p[:,1::2]<<4);out=raw[:1040]+b.reshape(64,8,16,16).transpose(0,2,1,3).tobytes()
 need(np.array_equal(palette(out)[unpack(out)],alpha),'atlas roundtrip');return out
def reconstruct(m,en):
 f=list(struct.unpack('<11616H',m['fontB.fnt']));ef=struct.unpack('<11616H',en['fontB.fnt']);t=bytearray(m['fontB.ftd']);a=atlases(m);donor=atlases(en);dst=[p.copy() for p in a];report=[];changed={};allowed=[np.zeros((512,512),bool) for _ in a];codes={}
 # Use the exact visible donor glyph. Translate horizontally only, never resample.
 for c in string.ascii_letters+string.digits:
  p=wide(c);g=f[index(p)];src=tile(donor,ef[index(p)] if c.isalpha() else ef[index(c.encode('ascii'))]);old=tile(a,g);ink=crop(src);w=ink.shape[1];need(0<w<=12,'donor bounds')
  new=np.zeros((14,14),np.uint8);new[:,2:2+w]=ink
  if g in changed:need(np.array_equal(changed[g],new),'alias bitmap mismatch '+c)
  else:
   changed[g]=new;pg,y,x=loc(g);dst[pg][y:y+14,x:x+14]=new;allowed[pg][y:y+14,x:x+14]=True
  # ASCII and fullwidth use the same verified cell; no changes to other codepoints.
  for p2 in (p,c.encode('ascii')):
   i=index(p2);f[i]=g;advance=w+(4 if len(p2)==2 else 2);t[2*i:2*i+2]=bytes((2,advance));codes[p2.hex()]=advance
  need(np.array_equal(crop(new),ink),'donor stroke changed')
  report.append(dict(char=c,code=p.hex(),gid=g,old_ink=box(old)[1]-box(old)[0],donor_ink=w,new_ink=w,left=2,right=2,advance=w+4,ascii_advance=w+2,donor_crop_sha256=H(ink.tobytes()),new_crop_sha256=H(crop(new).tobytes()),origin='EN donor, translated without resampling'))
 # Preserve custom Spanish glyph shapes and signs; move only their ink horizontally when it fits.
 chars='áéíóúÁÉÍÓÚñÑüÜ¿¡«»'
 for i,c in enumerate(chars):
  p=bytes((0xf0,0x40+i));g=f[index(p)];old=tile(a,g);ink=crop(old);w=ink.shape[1];need(0<w<=14,'special bounds');left=min(2,14-w);new=np.zeros((14,14),np.uint8);new[:,left:left+w]=ink
  need(g not in changed,'special alias');changed[g]=new;pg,y,x=loc(g);dst[pg][y:y+14,x:x+14]=new;allowed[pg][y:y+14,x:x+14]=True;t[2*index(p):2*index(p)+2]=bytes((left,w+left+2));codes[p.hex()]=w+left+2
  report.append(dict(char=c,code=p.hex(),gid=g,old_ink=w,donor_ink=None,new_ink=w,left=left,right=2,advance=w+left+2,donor_crop_sha256=H(ink.tobytes()),new_crop_sha256=H(crop(new).tobytes()),origin='P29R3 special; shape preserved'))
 # Punctuation from manual masks is kept pixel-identical; evaluate its actual advance separately.
 for c,p in [(' ',b'\x81\x40'),(',',b'\x81\x41'),('.',b'\x81\x42'),('.',b'\x81\x44'),('…',b'\x81\x63'),('?',b'\x81\x48'),('!',b'\x81\x49'),('(',b'\x81\x69'),(')',b'\x81\x6a'),('-',b'\x81\x7c'),(':',b'\x81\x46'),(';',b'\x81\x47')]:
  g=f[index(p)];l,r=box(tile(a,g));w=r-l;adv=6 if c==' ' else max(4,r+2);t[2*index(p):2*index(p)+2]=bytes((l,adv));codes[p.hex()]=adv
  report.append(dict(char=c,code=p.hex(),gid=g,old_ink=w,new_ink=w,left=l,right=adv-r,advance=adv,origin='manual/native unchanged; space special' if c==' ' else 'manual/native unchanged'))
 for i in range(2):need(np.array_equal(a[i][~allowed[i]],dst[i][~allowed[i]]),'outside cells changed')
 out={'fontB.fnt':struct.pack('<11616H',*f),'fontB.ftd':bytes(t),**{n:pack(m[n],dst[i]) for i,n in enumerate(NAMES)}}
 return out,report,codes

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('base',type=Path);p.add_argument('en',type=Path);p.add_argument('output',type=Path);p.add_argument('--packer',type=Path,required=True);p.add_argument('--report',type=Path,required=True);a=p.parse_args()
 need(hashfile(a.base)==BASE,'not P29R3');need(not a.output.exists(),'output exists');rr=iso_records(a.base);er=iso_records(a.en);o,n,d=rr[START];eo,es,_=er[START];enc=read_at(a.en,eo,es);need(H(enc)==EN_START,'EN donor mismatch');raw=lzs_decompress(read_at(a.base,o,n));m=members(raw);en=members(lzs_decompress(enc));out,report,codes=reconstruct(m,en)
 newraw=replace_start(raw,out);need(all(members(newraw)[k]==v for k,v in m.items() if k not in out),'unrelated START changed')
 with tempfile.TemporaryDirectory() as td:
  r=Path(td)/'raw';b=Path(td)/'packed';r.write_bytes(newraw);subprocess.run([str(a.packer.resolve()),str(r),str(b),'dat','213'],check=True);packed=b.read_bytes();need(lzs_decompress(packed)==newraw,'compression mismatch')
 shutil.copyfile(a.base,a.output)
 with a.output.open('r+b') as f:
  f.seek(0,2);lba=(f.tell()+2047)//2048;f.seek(lba*2048);f.write(packed);f.write(b'\0'*((-len(packed))%2048));sectors=f.tell()//2048
  f.seek(d+2);f.write(struct.pack('<I',lba)+struct.pack('>I',lba));f.seek(d+10);f.write(struct.pack('<I',len(packed))+struct.pack('>I',len(packed)));f.seek(16*2048+80);f.write(struct.pack('<I',sectors)+struct.pack('>I',sectors))
 newrr=iso_records(a.output);need(all(rr[k]==newrr[k] for k in rr if k!=START),'other extents changed');need(read_at(a.output,lba*2048,len(packed))==packed,'reread mismatch')
 q=dict(base_sha256=BASE,en_start_sha256=EN_START,target_sha256=hashfile(a.output),target_bytes=a.output.stat().st_size,start_sha256=H(packed),font_hashes={k:H(v) for k,v in out.items()},glyphs=report,advance_by_code=codes,other_start_members_preserved=len(m)-len(out),other_iso_files_preserved=len(rr)-1,runtime_verified=False,native_advance_hook=False,notes='Two margins of 2px on double-byte Latin; ASCII menu uses 2px total to avoid overflow. No script modification. MIPS hook separately required.')
 a.report.write_text(json.dumps(q,ensure_ascii=False,indent=2),encoding='utf8');print(q['target_sha256'],len(report),flush=True)
if __name__=='__main__':main()
