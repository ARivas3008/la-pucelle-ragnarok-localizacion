import ctypes as C, ctypes.util, pathlib, sys
p=pathlib.Path(sys.argv[2]);p.mkdir(exist_ok=True,parents=True)
l=C.CDLL(ctypes.util.find_library('archive'))
def f(n,args,ret):
 x=getattr(l,n);x.argtypes=args;x.restype=ret;return x
v=C.c_void_p;i=C.c_int;s=C.c_char_p;z=C.c_size_t
new=f('archive_read_new',[],v);sup=f('archive_read_support_filter_all',[v],i);fmt=f('archive_read_support_format_all',[v],i)
op=f('archive_read_open_filename',[v,s,z],i);next_=f('archive_read_next_header',[v,C.POINTER(v)],i)
name=f('archive_entry_pathname',[v],s);ft=f('archive_entry_filetype',[v],i);read=f('archive_read_data',[v,v,z],C.c_ssize_t)
err=f('archive_error_string',[v],s);free=f('archive_read_free',[v],i)
a=new();sup(a);fmt(a);assert op(a,sys.argv[1].encode(),10240)==0,err(a)
en=v();buf=C.create_string_buffer(1024*1024)
while True:
 rc=next_(a,C.byref(en))
 if rc==1:break
 assert rc>=0,err(a)
 n=name(en).decode();target=(p/n).resolve();assert target.is_relative_to(p.resolve())
 if ft(en)==0o040000:target.mkdir(exist_ok=True,parents=True);continue
 assert ft(en)==0o100000,(n,ft(en));target.parent.mkdir(exist_ok=True,parents=True)
 with target.open('wb') as q:
  while True:
   b=read(a,buf,len(buf))
   assert b>=0,err(a)
   if not b:break
   q.write(buf.raw[:b])
 print(target,target.stat().st_size,flush=True)
free(a)
