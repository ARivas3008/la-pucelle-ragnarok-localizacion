
from pathlib import Path
import sys,hashlib,gzip,struct,mmap,json,collections
def make(src,dst,out,block=2048):
    counts=collections.Counter()
    with src.open('rb') as sf,dst.open('rb') as tf,mmap.mmap(sf.fileno(),0,access=mmap.ACCESS_READ) as a,mmap.mmap(tf.fileno(),0,access=mmap.ACCESS_READ) as b,out.open('wb') as f,gzip.GzipFile(fileobj=f,mode='wb',compresslevel=6,mtime=0,filename='') as g:
        index={};past={}
        def key(x):return hashlib.blake2s(x,digest_size=16).digest()
        for i in range(0,len(a),block):
            index.setdefault(key(a[i:i+block]),i)
        op=0;start=n=0;lit=bytearray()
        def flush():
            nonlocal n,lit
            if not n:return
            if op==2:
                g.write(b'\2'+struct.pack('<Q',n));g.write(lit);lit.clear()
            else:g.write(bytes([op])+struct.pack('<QQ',start,n))
            counts[str(op)]+=n;n=0
        g.write(b'LPCOPY03')
        for pos in range(0,len(b),block):
            v=b[pos:pos+block];k=key(v)
            # source contiguous first; target backref cannot include not-yet-written bytes
            if n and op==1 and a[start+n:start+n+len(v)]==v:
                choice=1;off=start+n
            elif n and op==3 and start+n+len(v)<=pos and b[start+n:start+n+len(v)]==v:
                choice=3;off=start+n
            else:
                off=index.get(k,-1)
                if off>=0 and a[off:off+len(v)]==v:choice=1
                else:
                    off=past.get(k,-1)
                    if off>=0 and off+len(v)<=pos and b[off:off+len(v)]==v:choice=3
                    else:choice=2;off=0
            if n and (choice!=op or (choice!=2 and off!=start+n) or (choice==3 and start+n+len(v)>pos-n) or (choice==2 and n>=4*1024*1024)):flush()
            if not n:op=choice;start=off
            if choice==2:lit.extend(v)
            n+=len(v)
            past.setdefault(k,pos)
        flush();g.write(b'\0')
    assert sum(counts.values())==dst.stat().st_size
    return dict(counts=counts,compressed=out.stat().st_size)
if __name__=='__main__':
    print(json.dumps(make(*map(Path,sys.argv[1:4])),indent=2))
