from pathlib import Path
import hashlib,struct,gzip,json
P=Path(__file__).resolve().parent; O=P; B=P/'patcher'; sha=lambda p:hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
def delta(src,dst,out):
 off=start=n=0;literal=bytearray();copied=lit=0
 with src.open('rb') as a,dst.open('rb') as b,out.open('wb') as q,gzip.GzipFile(fileobj=q,mode='wb',compresslevel=5,mtime=0) as g:
  g.write(b'LPCOPY02')
  def flush_copy():
   nonlocal n,copied
   if n:g.write(b'\1'+struct.pack('<QQ',start,n));copied+=n;n=0
  def flush_lit():
   nonlocal lit
   if literal:g.write(b'\2'+struct.pack('<Q',len(literal)));g.write(literal);lit+=len(literal);literal.clear()
  while y:=b.read(2048):
   x=a.read(len(y))
   if x==y:
    flush_lit()
    if not n:start=off
    n+=len(y)
   else:
    flush_copy();literal.extend(y)
    if len(literal)>=4*1024*1024:flush_lit()
   off+=len(y)
  flush_copy();flush_lit();g.write(b'\0')
 assert copied+lit==dst.stat().st_size
 return dict(copy_bytes=copied,literal_bytes=lit)
entries=[]
for key,src,dst,target in [('ISO',O/'original.iso',P/'P29A.iso','JP_ES_P29A_EXPERIMENTAL.iso')]+[(f'DLC{i}',O/'original_dlc'/f'DL_JP_{i:02}.EDAT',P/'DLC'/f'DL_JP_{i:02}.EDAT',f'DL_JP_{i:02}.EDAT') for i in range(4)]:
 out=B/'payload'/f'{key}.gz';stats=delta(src,dst,out);entry=dict(key=key,source=src.name,target=target,source_size=src.stat().st_size,target_size=dst.stat().st_size,source_sha256=sha(src),target_sha256=sha(dst),patch_sha256=sha(out),stats=stats);entries.append(entry);print(key,entry['target_sha256'],flush=True)
(B/'manifest.json').write_text(json.dumps(entries,indent=2))
