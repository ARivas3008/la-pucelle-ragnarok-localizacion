"""P32A: repack the existing 412-byte options bank, widen panel only.
Usage: python build_p32a.py P31E.iso P32A.iso --helpers path/to/P29A/p27/dependencias
"""
import argparse,hashlib,json,shutil,struct,sys
from pathlib import Path
BASE='13f016416b03db88338d0b5fdef5ec8376bc831301333a8ab10b5f3f1ec50172'
ELF='4f3dde7a14504c57ded76363016d5d361476cb30708d56faff9d23ded07b140d'
BANK_START=792632;BANK_END=793044;VMA=0x08804000-84
# original offsets, proven direct reference, Spanish string
ROWS=(
(792632,0x08898b2c,'Opciones'),
(792644,0x08898b64,'Modo del cursor A'),
(792668,0x08898b90,'Modo del cursor B'),
(792692,0x08898bc8,'Música'),
(792700,0x08898c40,'Voces de escenas'),
(792712,0x08898cb8,'Voces de combate'),
(792724,0x08898d30,'Efectos sonoros'),
(792732,0x08898db8,'Animación aliada: Sí'),
(792756,0x08898de4,'Animación aliada: No'),
(792780,0x08898e1c,'Animación enemiga: Sí'),
(792804,0x08898e48,'Animación enemiga: No'),
(792828,0x08898e80,'Anim. sist.: normal'),
(792852,0x08898eac,'Anim. sist.: rápida'),
(792876,0x08898ee4,'Movimiento: normal'),
(792900,0x08898f1c,'Movimiento: rápido'),
(792924,0x08898f48,'Movimiento: máximo'),
(792948,0x08898f80,'Vel. del texto: lenta'),
(792972,0x08898fb8,'Vel. del texto: normal'),
(792996,0x08898ff0,'Vel. del texto: rápida'),
(793020,0x0889901c,'Vel. del texto: máxima'),
)
# only direct coordinates in options rendering function
GEOMETRY={0x08898abc:(0x24040136,0x2404010e),0x08898ac8:(0x240700a5,0x240700cd),0x08898afc:(0x24060138,0x24060110),0x08898b08:(0x240900a3,0x240900cb),0x08898b1c:(0x2404016b,0x24040157),0x08899034:(0x24040136,0x2404010e)}
# all non-title label x coordinates; shift 40 px left, sliders remain fixed
LABEL_X=(0x08898b54,0x08898b80,0x08898bb8,0x08898c30,0x08898ca8,0x08898d20,0x08898da8,0x08898dd4,0x08898e0c,0x08898e38,0x08898e70,0x08898e9c,0x08898ed4,0x08898f0c,0x08898f38,0x08898f70,0x08898fa8,0x08898fe0,0x0889900c)
GEOMETRY.update({a:(0x2404013e,0x24040116) for a in LABEL_X})
def sha(b):return hashlib.sha256(b).hexdigest()
def locate(p,target):
 with p.open('rb') as f:
  f.seek(16*2048);d=f.read(2048);assert d[:7]==b'\x01CD001\x01'
  def walk(lba,size,prefix):
   f.seek(lba*2048);b=f.read(size);i=0
   while i<len(b):
    n=b[i]
    if not n:i=(i//2048+1)*2048;continue
    r=b[i:i+n];i+=n;name=r[33:33+r[32]]
    if name in (b'\0',b'\1'):continue
    name=prefix+name.decode().split(';')[0];l,s=struct.unpack_from('<I',r,2)[0],struct.unpack_from('<I',r,10)[0]
    if r[25]&2:yield from walk(l,s,name+'/')
    else:yield name,(l,s)
  return dict(walk(struct.unpack_from('<I',d,158)[0],struct.unpack_from('<I',d,166)[0],''))[target]
def patch(e,m,iso):
 assert sha(e)==ELF
 n=bytearray(e);bank=bytearray();journal=[];allowed=set(range(BANK_START,BANK_END))
 ff,ft,raw,pix,clut=m.prepare(m.extract(iso))
 for i,(old,ref,s) in enumerate(ROWS):
  end=ROWS[i+1][0] if i+1<len(ROWS) else BANK_END
  existing=e[old:end];assert b'\0' in existing and not any(existing[existing.index(0):])
  v=b''.join(m.CODES[c] if c in m.CODES else c.encode('cp932') for c in s)
  assert all(c==' ' or ff[m.idx(m.CODES[c] if c in m.CODES else c.encode('cp932'))] for c in s)
  dest=BANK_START+len(bank);assert dest%4==0;bank.extend(v+b'\0');bank.extend(b'\0'*(-len(bank)%4))
  # all original pointers are direct ADDIU $8,$8,low with same high half
  assert (VMA+old)>>16==(VMA+dest)>>16==0x088c
  o=ref-VMA;w=struct.unpack_from('<I',e,o)[0];assert w==0x25080000|((VMA+old)&65535)
  # check no aligned raw absolute pointers anywhere; indirect references not proven exhaustive
  assert not any(struct.unpack_from('<I',e,k)[0]==VMA+old for k in range(0,len(e),4))
  struct.pack_into('<I',n,o,0x25080000|((VMA+dest)&65535));allowed.update(range(o,o+4))
  journal.append(dict(old_offset=old,new_offset=dest,reference=hex(ref),es=s,encoded_bytes=len(v)))
 assert len(bank)<=BANK_END-BANK_START
 n[BANK_START:BANK_END]=bank.ljust(BANK_END-BANK_START,b'\0')
 for a,(before,after) in GEOMETRY.items():
  o=a-VMA;assert struct.unpack_from('<I',e,o)[0]==before
  struct.pack_into('<I',n,o,after);allowed.update(range(o,o+4))
 assert all(x==y or i in allowed for i,(x,y) in enumerate(zip(e,n)))
 for row in journal:
  o=row['new_offset'];s=row['es'];v=b''.join(m.CODES[c] if c in m.CODES else c.encode('cp932') for c in s);assert n[o:o+len(v)+1]==v+b'\0'
 return bytes(n),dict(bank_used=len(bank),bank_capacity=BANK_END-BANK_START,journal=journal,geometry_changes=len(GEOMETRY),changed_bytes=sum(x!=y for x,y in zip(e,n)))
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('base',type=Path);p.add_argument('output',type=Path);p.add_argument('--helpers',type=Path,required=True);a=p.parse_args();sys.path.insert(0,str(a.helpers));import fontb_p11 as m
 assert m.filehash(a.base)==BASE and not a.output.exists()
 name='PSP_GAME/SYSDIR/EBOOT.BIN';e=m.member(a.base,name);n,report=patch(e,m,a.base);l,s=locate(a.base,name);assert s==len(n)==len(e)
 shutil.copyfile(a.base,a.output)
 with a.output.open('r+b') as f:f.seek(l*2048);f.write(n)
 assert m.member(a.output,name)==n
 with a.base.open('rb') as f,a.output.open('rb') as g:
  for start,length in [(0,l*2048),(l*2048+s,a.base.stat().st_size-l*2048-s)]:
   f.seek(start);g.seek(start)
   while length:
    k=min(length,1048576);assert f.read(k)==g.read(k);length-=k
 report.update(base_sha256=BASE,output_sha256=m.filehash(a.output),eboot_sha256=sha(n),other_iso_bytes_identical=True,runtime_verified=False)
 print(json.dumps(report,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
