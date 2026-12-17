#!/usr/bin/env python3
"""Rebase authenticated P32AI LPCOPY03 ISO delta to P32AJ, without needing game bytes."""
import gzip,struct,hashlib,sys
from pathlib import Path
SRC='6e4ec59e9e0ebb57c4b5f53ffec40268774a84fc8f86c8d03c3ef87023219861'
# ISO EBOOT offset (LBA 345527), three paths DL_JP_ => DL_ES_.
changes={345527*2048+i+j:v for i in (762392,762424,762456) for j,v in enumerate(b'ES')}
def fix(src,dst):
 b=Path(src).read_bytes();assert hashlib.sha256(b).hexdigest()==SRC
 b=gzip.decompress(b);assert b[:8]==b'LPCOPY03';o=bytearray(b[:8]);i=8;p=0;seen=set()
 while True:
  op=b[i];i+=1
  if op==0:break
  if op in (1,3):a,n=struct.unpack_from('<QQ',b,i);i+=16
  elif op==2:n=struct.unpack_from('<Q',b,i)[0];i+=8;a=i;i+=n
  else:raise ValueError('opcode')
  if op==3:assert not any(a<=x<a+n for x in changes),'copy from modified data'
  hits=sorted(x for x in changes if p<=x<p+n);last=0
  def emit(d,l):
   if l<=0:return
   if op in (1,3):o.extend(bytes([op])+struct.pack('<QQ',a+d,l))
   else:o.extend(b'\x02'+struct.pack('<Q',l)+b[a+d:a+d+l])
  for h in hits:
   d=h-p;emit(last,d-last);o.extend(b'\x02'+struct.pack('<Q',1)+bytes([changes[h]]));last=d+1;seen.add(h)
  emit(last,n-last);p+=n
 assert i==len(b) and p==716703744 and seen==set(changes)
 o.append(0);Path(dst).write_bytes(gzip.compress(o,compresslevel=9,mtime=0))
if __name__=='__main__':fix(sys.argv[1],sys.argv[2])
