#!/usr/bin/env python3
"""Create a Japanese-original ISO-only VCDIFF of P32AO, no ISO distribution."""
import sys,bisect,gzip,struct,json,collections
from pathlib import Path
# Avoid ambiguous local 'direct' name (selector imports historical direct.py).
sys.path[:0]=[str(Path(__file__).resolve().parent.parent/'P32AN_SELECTOR')]
import selector as s
b=s.b;d=s.d
V=b.ROOT/'parcheador/versiones'
def overlay_resolved(src,dst,replacements,old_size,new_size):
    rb=gzip.decompress(src.read_bytes());b.require(rb[:8]==b'LPCOPY03','delta signature')
    i=8;p=0;ops=[];starts=[]
    while True:
        op=rb[i];i+=1
        if not op:break
        if op in (1,3):a,n=struct.unpack_from('<QQ',rb,i);i+=16
        elif op==2:n=struct.unpack_from('<Q',rb,i)[0];i+=8;a=i;i+=n
        else:raise ValueError('delta operation')
        b.require(n>0 and (op!=3 or a+n<=p),'operation bounds')
        starts.append(p);ops.append((op,a,n));p+=n
    b.require(p==old_size and i==len(rb),'base extent')
    def resolve(off,n):
        while n:
            j=bisect.bisect_right(starts,off)-1
            op,a,length=ops[j];d0=off-starts[j];k=min(n,length-d0)
            b.require(k>0,'resolve bounds')
            if op==3:yield from resolve(a+d0,k)
            else:yield op,a+d0,k
            off+=k;n-=k
    out=bytearray(b'LPCOPY03')
    def emit(op,a,n):
        if not n:return
        if op==1:out.extend(b'\x01'+struct.pack('<QQ',a,n))
        else:out.extend(b'\x02'+struct.pack('<Q',n)+rb[a:a+n])
    p=0
    for a,z,val in sorted(replacements):
        b.require(p<=a<=z<=old_size,'replacement overlap')
        for op,x,n in resolve(p,a-p):emit(op,x,n)
        out.extend(b'\x02'+struct.pack('<Q',len(val))+val)
        p=z
    for op,x,n in resolve(p,old_size-p):emit(op,x,n)
    b.require(old_size+sum(len(v)-(z-a) for a,z,v in replacements)==new_size,'new size')
    out.append(0);dst.write_bytes(gzip.compress(out,compresslevel=6,mtime=0))
def main(original,aj,ao,delta,patch,qa):
    b.require(b.file_sha(original)==d.JP and b.file_sha(aj)==b.AJ,'original/base')
    info=json.loads(qa.read_text());b.require(b.file_sha(ao)==info['target_sha256'],'AO hash')
    base=b.members_iso(aj);target=b.members_iso(ao)
    st='PSP_GAME/USRDIR/START_JP.LZS';elf='PSP_GAME/SYSDIR/EBOOT.BIN'
    a,oldlen,record=base[st];z=aj.stat().st_size;new_end=ao.stat().st_size
    b.require(a+((oldlen+2047)//2048)*2048==z and target[st][0]==a,'final START extent')
    repl=[]
    with aj.open('rb') as f,ao.open('rb') as g:
        for off,n in ((16*2048+80,8),(record+10,8)):
            g.seek(off);repl.append((off,off+n,g.read(n)))
        f.seek(base[elf][0]);g.seek(base[elf][0]);before=f.read(base[elf][1]);after=g.read(target[elf][1])
        b.require(len(before)==len(after),'EBOOT size')
        changes=[i for i,(x,y) in enumerate(zip(before,after)) if x!=y]
        i=0
        while i<len(changes):
            j=i+1
            while j<len(changes) and changes[j]-changes[j-1]<=8:j+=1
            lo,hi=changes[i],changes[j-1]+1;off=base[elf][0];repl.append((off+lo,off+hi,after[lo:hi]));i=j
        sp='PSP_GAME/USRDIR/SCRIPTPACK.DAT'
        f.seek(base[sp][0]);g.seek(base[sp][0]);p1=f.read(base[sp][1]);p2=g.read(target[sp][1])
        b.require(len(p1)==len(p2),'SCRIPTPACK length')
        hits=[i for i,(x,y) in enumerate(zip(p1,p2)) if x!=y]
        b.require(len(hits)>0 and hits[-1]-hits[0]<18,'script diff extent')
        lo,hi=hits[0],hits[-1]+1;off=base[sp][0];repl.append((off+lo,off+hi,p2[lo:hi]))
        g.seek(a);repl.append((a,z,g.read(new_end-a)))
    out=patch.parent/'ao.delta.gz';decoded=patch.parent/'ao.decoded.iso'
    overlay_resolved(delta,out,repl,z,new_end)
    converter=b.load(V/'P32AI/xdelta/convertir_xdelta.py');converter.convert(out,patch)
    windows=d.decode_vcdiff(original,patch,decoded)
    b.require(b.file_sha(decoded)==info['target_sha256'],'independent decoder hash mismatch')
    info.update(source_sha256=d.JP,patch_sha256=b.file_sha(patch),patch_bytes=patch.stat().st_size,independent_vcdiff_windows=windows,independent_vcdiff_sha_match=True,eboot_delta_bytes=len(changes))
    qa.write_text(json.dumps(info,ensure_ascii=False,indent=2)+'\n')
    decoded.unlink();out.unlink()
    print({k:info[k] for k in ['target_sha256','patch_sha256','patch_bytes','independent_vcdiff_windows','eboot_delta_bytes']})
if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
