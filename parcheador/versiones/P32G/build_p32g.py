"""P32G: complete shop controls; preserve P32F and all game resources."""
import argparse,hashlib,json,shutil,struct,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'P32E'))
import build_p32e as prev
BASE='863321fa9ca44f0912e9fe014785403e3d9daf6a58a78e5042f447c456601969'
ELF='ce170516e816716545d0d89efb08007ffa1587ef98b98b94557e5bab31fe62b1'
PRIOR=(0x08858c68,0x08858c90,0x08858f24,0x08858f4c)
ADD=(0x088586ac,0x088586d4,0x088586fc,0x08858774)
BANK=(784936,785008)
ROWS=[(784936,b'\x81\x9bCompra/\x81\xa2Pr.',b'\x81\x9bComprar/\x81\xa2Probar',0x08858398),(784952,b'Prueba',b'Prueba',0x0885869c),(784960,b'\x81\x9bEquip.+comp.',b'\x81\x9bEquipar y comprar',0x088586c4),(784976,b'\x81\x7eCancelar',b'\x81\x7eCancelar',0x088586ec),(784988,b'L1',b'L1',0x08858714),(784992,b'R1',b'R1',0x0885873c),(784996,b'Elegir',b'Elegir',0x08858764)]
# Keep trial panel x188 width110; extend height by 16 px to fit a second line.
WORDS={0x08858374:(0x24070095,0x240700a6),0x08858680:(0x2408005e,0x2408006e),0x088586e0:(0x24050036,0x24050046),0x08858708:(0x24050047,0x24050057),0x08858730:(0x24050058,0x24050068),0x08858758:(0x2405004f,0x2405005f)}
WRAP=0x08bbc160
# The specific space before "comprar" is a visual line break, with the stored text unchanged.

def patch(e,m,iso):
 assert prev.sha(e)==ELF
 n=bytearray(e);allowed=set();journal=[]
 def write(o,b):
  assert not allowed.intersection(range(o,o+len(b)));n[o:o+len(b)]=b;allowed.update(range(o,o+len(b)))
 def word(a,b,c):
  o=prev.off(a);assert struct.unpack_from('<I',e,o)[0]==b;write(o,struct.pack('<I',c))
 bank=bytearray()
 for i,(old,b,c,ref) in enumerate(ROWS):
  end=ROWS[i+1][0] if i+1<len(ROWS) else BANK[1];assert e[old:end]==(b+b'\0').ljust(end-old,b'\0')
  dst=BANK[0]+len(bank);bank.extend(c+b'\0');assert (prev.VMA+dst)>>16==0x088c
  w=0x25080000|((prev.VMA+old)&65535)
  refs=[prev.VMA+j for j in range(84,784936,4) if struct.unpack_from('<I',e,j)[0]==w]
  assert refs==[ref] and struct.pack('<I',prev.VMA+old) not in e
  word(ref,w,0x25080000|((prev.VMA+dst)&65535));journal.append(dict(old=old,new=dst,ref=hex(ref),bytes=len(c)))
 assert len(bank)<=BANK[1]-BANK[0];write(BANK[0],bank.ljust(BANK[1]-BANK[0],b'\0'))
 for a,(b,c) in WORDS.items():word(a,b,c)
 prev.CALLERS+=PRIOR;old=prev.assemble();o=prev.off(prev.CAVE)
 assert e[o:o+len(old)]==old and not any(e[o+len(old):o+prev.CAPACITY])
 for a in ADD:assert struct.unpack_from('<I',e,prev.off(a-8))[0]==0x0e209806
 prev.CALLERS+=ADD;new=bytearray(prev.assemble());assert len(new)==336
 # the last two words are the space-route jump and nop. At entry $9 is relative RA, $18 points after space.
 assert struct.unpack_from('<II',new,len(new)-8)==(prev.jump(prev.SUCCESS[1]),0)
 struct.pack_into('<I',new,len(new)-8,prev.jump(WRAP))
 write(o,new)
 assert not any(e[prev.off(WRAP):prev.off(WRAP)+64])
 # Only this exact caller and this exact space may wrap. Others return to ordinary P32E advance.
 wrap_ptr=prev.VMA+journal[2]['new']+ROWS[2][2].rindex(b' ')+1
 I=prev.ins;J=prev.jump
 w=[I(13,0,8,0x86d4),I(5,9,8,8),I(15,0,8,wrap_ptr>>16),I(13,8,8,wrap_ptr&65535),I(5,18,8,5),0,I(9,0,21,214),I(9,20,20,14),J(0x0885c10c),0,J(prev.SUCCESS[1]),0]
 assert len(w)*4<=64
 wrap=struct.pack('<12I',*w);write(prev.off(WRAP),wrap)
 assert all(x==y or i in allowed for i,(x,y) in enumerate(zip(e,n)))
 return bytes(n),dict(bank_used=len(bank),bank_capacity=BANK[1]-BANK[0],journal=journal,stub_bytes=len(new),stub_sha256=prev.sha(new),wrap_sha256=prev.sha(wrap),wrap_bytes=len(wrap),wrap_pointer=hex(wrap_ptr),changed_bytes=sum(a!=b for a,b in zip(e,n)))
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('base',type=Path);p.add_argument('output',type=Path);p.add_argument('--helpers',type=Path,required=True);a=p.parse_args();sys.path.insert(0,str(a.helpers));import fontb_p11 as m
 assert m.filehash(a.base)==BASE and not a.output.exists();name='PSP_GAME/SYSDIR/EBOOT.BIN';e=m.member(a.base,name);n,q=patch(e,m,a.base);l,s=prev.locate(a.base,name);assert s==len(n)==len(e)
 shutil.copyfile(a.base,a.output)
 with a.output.open('r+b') as f:f.seek(l*2048);f.write(n)
 assert m.member(a.output,name)==n
 with a.base.open('rb') as f,a.output.open('rb') as g:
  for start,length in [(0,l*2048),(l*2048+s,a.base.stat().st_size-l*2048-s)]:
   f.seek(start);g.seek(start)
   while length:
    k=min(length,1048576);assert f.read(k)==g.read(k);length-=k
 q.update(base_sha256=BASE,output_sha256=m.filehash(a.output),eboot_sha256=prev.sha(n),other_iso_bytes_identical=True);print(json.dumps(q,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
