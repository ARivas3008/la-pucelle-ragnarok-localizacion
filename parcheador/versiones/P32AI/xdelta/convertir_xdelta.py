#!/usr/bin/env python3
"""Convert LPCOPY03 gzip to RFC 3284 VCDIFF (default table, no compression).
No original ROM needed for conversion. Usage: python convertir_xdelta.py input.gz output.xdelta
Only source windows (no VCD_TARGET); resolve earlier-output COPY recursively.
"""
import bisect, gzip, struct, sys
from pathlib import Path

def vi(n):
    assert n>=0
    b=bytearray([n&127]);n>>=7
    while n:b.append((n&127)|128);n>>=7
    return bytes(reversed(b))

def convert(src,dst):
    b=gzip.decompress(Path(src).read_bytes());assert b[:8]==b'LPCOPY03'
    i=8;pos=0;ops=[];starts=[]
    while True:
        op=b[i];i+=1
        if op==0:break
        if op in (1,3):
            off,n=struct.unpack_from('<QQ',b,i);i+=16
            assert op!=3 or off+n<=pos
        elif op==2:
            n=struct.unpack_from('<Q',b,i)[0];i+=8;off=i;i+=n
        else:raise ValueError('invalid opcode')
        assert n>0
        starts.append(pos);ops.append((op,off,n));pos+=n
    assert i==len(b)
    def resolve(off,n):
        while n:
            j=bisect.bisect_right(starts,off)-1
            op,a,l=ops[j];d=off-starts[j];k=min(n,l-d)
            assert k>0
            if op==3:yield from resolve(a+d,k)
            else:yield op,a+d,k
            n-=k;off+=k
    # VCDIFF window source span <= 32 MiB, target <= 4 MiB.
    limit=4<<20;span=32<<20
    out=Path(dst).open('wb');out.write(b'\xd6\xc3\xc4\x00\x00')
    win=[];total=0;lo=None;hi=None
    def flush():
        nonlocal win,total,lo,hi
        if not win:return
        data=bytearray();inst=bytearray();addr=bytearray();written=0
        for op,a,n in win:
            if op==1:
                inst.extend(b'\x13'+vi(n));addr.extend(vi(a-lo))
            else:
                v=b[a:a+n]
                if n>=4 and v.count(v[:1])==n:inst.extend(b'\x00'+vi(n));data.extend(v[:1])
                else:inst.extend(b'\x01'+vi(n));data.extend(v)
            written+=n
        assert written==total
        body=vi(total)+b'\x00'+vi(len(data))+vi(len(inst))+vi(len(addr))+data+inst+addr
        out.write((b'\x01'+vi(hi-lo)+vi(lo) if lo is not None else b'\x00')+vi(len(body))+body)
        win=[];total=0;lo=hi=None
    for op,a,n in ops:
        seq=resolve(a,n) if op==3 else [(op,a,n)]
        for op,a,n in seq:
            while n:
                k=min(n,limit-total)
                if op==1 and lo is not None and max(hi,a+k)-min(lo,a)>span:
                    flush();continue
                if op==1:
                    lo=a if lo is None else min(lo,a);hi=a+k if hi is None else max(hi,a+k)
                if win and win[-1][0]==op and win[-1][1]+win[-1][2]==a:
                    old=win.pop();win.append((op,old[1],old[2]+k))
                else:win.append((op,a,k))
                total+=k;a+=k;n-=k
                if total==limit:flush()
    flush();out.close()

if __name__=='__main__':convert(sys.argv[1],sys.argv[2])
