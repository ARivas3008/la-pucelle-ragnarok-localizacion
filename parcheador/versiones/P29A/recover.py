import pathlib as p,hashlib,json,zlib,gzip,struct,ctypes as C
P=p.Path(__file__).parent
sha=lambda b:hashlib.sha256(b).hexdigest()
# extract original EDAT with libarchive
lib=C.CDLL('libarchive.so.13')
for n,args,ret in [('archive_read_new',[],C.c_void_p),('archive_read_support_filter_all',[C.c_void_p],C.c_int),('archive_read_support_format_all',[C.c_void_p],C.c_int),('archive_read_open_filename',[C.c_void_p,C.c_char_p,C.c_size_t],C.c_int),('archive_read_next_header',[C.c_void_p,C.POINTER(C.c_void_p)],C.c_int),('archive_entry_pathname',[C.c_void_p],C.c_char_p),('archive_read_data',[C.c_void_p,C.c_void_p,C.c_size_t],C.c_ssize_t),('archive_read_free',[C.c_void_p],C.c_int)]:
 f=getattr(lib,n);f.argtypes=args;f.restype=ret
out=P/'original_dlc';out.mkdir(exist_ok=True);a=lib.archive_read_new();lib.archive_read_support_filter_all(a);lib.archive_read_support_format_all(a);assert lib.archive_read_open_filename(a,str(P.parent/'ULJS00244 (1).7z').encode(),10240)==0
entry=C.c_void_p();buf=C.create_string_buffer(1048576)
while lib.archive_read_next_header(a,C.byref(entry))==0:
 name=p.Path(lib.archive_entry_pathname(entry).decode()).name
 if name not in ['PARAM.PBP']+[f'DL_JP_{i:02}.EDAT' for i in range(4)]:continue
 with (out/name).open('wb') as f:
  while (n:=lib.archive_read_data(a,buf,len(buf)))>0:f.write(buf.raw[:n])
  assert n==0
 print(name,sha((out/name).read_bytes()),flush=True)
lib.archive_read_free(a)
def recover(ver,iso_only=False):
 d=P/ver;exe=next(d.glob('*.exe')).read_bytes();manifest=json.load(open(d/('patcher/manifest.json' if ver=='p27' else 'fuente/manifest.json')));wanted={e['patch_sha256']:e for e in manifest};payload=d/'payload';payload.mkdir(exist_ok=True)
 # compressed stream signatures, verify by hash
 i=0
 while (i:=exe.find(b'\x1f\x8b\x08',i))>=0:
  try:
   z=zlib.decompressobj(31);head=z.decompress(exe[i:i+65536],8)
   if head!=b'LPCOPY02':i+=1;continue
   z=zlib.decompressobj(31);z.decompress(exe[i:]);n=len(exe)-i-len(z.unused_data);blob=exe[i:i+n];h=sha(blob)
   if h in wanted:(payload/(wanted.pop(h)['key']+'.gz')).write_bytes(blob)
  except zlib.error:pass
  i+=1
 assert not wanted,wanted
 for e in manifest:
  if iso_only and e['key']!='ISO':continue
  src=P/'original.iso' if e['key']=='ISO' else out/e['source'];dest=d/e['target'];assert sha(src.read_bytes())==e['source_sha256']
  with src.open('rb') as f,dest.open('wb') as g,gzip.open(payload/(e['key']+'.gz'),'rb') as r:
   assert r.read(8)==b'LPCOPY02'
   while (op:=r.read(1))!=b'\0':
    if op==b'\1':a,n=struct.unpack('<QQ',r.read(16));f.seek(a);g.write(f.read(n))
    elif op==b'\2':n=struct.unpack('<Q',r.read(8))[0];g.write(r.read(n))
    else:raise ValueError(op)
  assert sha(dest.read_bytes())==e['target_sha256'];print(ver,e['key'],'OK',flush=True)
recover('p27');recover('p22',True)
