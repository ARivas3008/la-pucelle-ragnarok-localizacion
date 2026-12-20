#!/usr/bin/env python3
"""Build a direct ISO-only VCDIFF; independent verification of emitted subset."""
import argparse, bisect, gzip, hashlib, json, struct, tempfile
from pathlib import Path
from build import ROOT, load, require, file_sha, AJ, build
JP='304b5dc4c51b06abed312c2215215a55ec20326dea4adfd960f913790fd1dfc1'
def changed_bytes(a,b):
    require(a.stat().st_size==b.stat().st_size,'size mismatch')
    hits={};p=0
    with a.open('rb') as f,b.open('rb') as g:
        while x:=f.read(1<<20):
            y=g.read(len(x))
            if x!=y:
                hits.update((p+i,v) for i,(u,v) in enumerate(zip(x,y)) if u!=v)
            p+=len(x)
    return hits
def overlay(src,dst,changes):
    b=gzip.decompress(src.read_bytes());require(b[:8]==b'LPCOPY03','delta header')
    out=bytearray(b[:8]);i=8;p=0;keys=sorted(changes);seen=0
    while True:
        op=b[i];i+=1
        if op==0:break
        if op in (1,3):
            a,n=struct.unpack_from('<QQ',b,i);i+=16
            if op==3:
                k=bisect.bisect_left(keys,a)
                require(k==len(keys) or keys[k]>=a+n,'output copy reads changed bytes')
        elif op==2:
            n=struct.unpack_from('<Q',b,i)[0];i+=8;a=i;i+=n
        else:raise ValueError('unknown operation')
        first=bisect.bisect_left(keys,p);last=bisect.bisect_left(keys,p+n);prev=0
        def emit(d,l):
            if l<=0:return
            if op in (1,3):out.extend(bytes([op])+struct.pack('<QQ',a+d,l))
            else:out.extend(b'\x02'+struct.pack('<Q',l)+b[a+d:a+d+l])
        for h in keys[first:last]:
            d=h-p;emit(prev,d-prev);out.extend(b'\x02'+struct.pack('<Q',1)+bytes([changes[h]]));prev=d+1;seen+=1
        emit(prev,n-prev);p+=n
    require(i==len(b) and p==716703744 and seen==len(changes),'overlay scope')
    out.append(0);dst.write_bytes(gzip.compress(out,compresslevel=9,mtime=0))
def decode_vcdiff(original,patch,dst):
    # Independent decoder for the emitted RFC3284 subset: source windows,
    # default table RUN, ADD, COPY mode SELF, no secondary compressor.
    raw=patch.read_bytes();require(raw[:5]==b'\xd6\xc3\xc4\0\0','VCDIFF header')
    def vi(data,i):
        v=0
        for _ in range(10):
            c=data[i];i+=1;v=(v<<7)|(c&127)
            if c<128:return v,i
        raise ValueError('varint overflow')
    pos=5;windows=0
    with original.open('rb') as f,dst.open('wb') as g:
        while pos<len(raw):
            flag=raw[pos];pos+=1;require(flag in (0,1),'window indicator')
            if flag:
                length,pos=vi(raw,pos);base,pos=vi(raw,pos);f.seek(base);buffer=f.read(length);require(len(buffer)==length,'source window')
            else:buffer=b''
            size,pos=vi(raw,pos);end=pos+size;target,pos=vi(raw,pos)
            require(raw[pos]==0,'delta indicator');pos+=1
            nd,pos=vi(raw,pos);ni,pos=vi(raw,pos);na,pos=vi(raw,pos)
            data=raw[pos:pos+nd];inst=raw[pos+nd:pos+nd+ni];addr=raw[pos+nd+ni:pos+nd+ni+na]
            require(pos+nd+ni+na==end,'window length')
            x=y=z=0;out=bytearray()
            while x<len(inst):
                op=inst[x];x+=1;n,x=vi(inst,x);require(n>0,'instruction length')
                if op==0:require(y<len(data),'RUN data');out.extend(data[y:y+1]*n);y+=1
                elif op==1:require(y+n<=len(data),'ADD data');out.extend(data[y:y+n]);y+=n
                elif op==19:
                    off,z=vi(addr,z);require(off+n<=len(buffer),'COPY source');out.extend(buffer[off:off+n])
                else:raise ValueError('unsupported instruction')
            require(len(out)==target and y==len(data) and z==len(addr),'decoder window result')
            g.write(out);pos=end;windows+=1
    return windows
def main(original,patch,report):
    require(file_sha(original)==JP and not patch.exists() and not report.exists(),'sha/output pin')
    v=ROOT/'parcheador/versiones';fix=load(v/'P32AJ/fix.py');install=load(v/'P32AI/instalar.py');converter=load(v/'P32AI/xdelta/convertir_xdelta.py')
    manifest=json.loads((v/'P32AI/manifest.json').read_text())['entries'][0]
    with tempfile.TemporaryDirectory(dir=patch.parent) as tmp:
        p=Path(tmp);delta=p/'aj.gz';base=p/'aj.iso';candidate=p/'am.iso';q=p/'qa.json'
        fix.fix(v/'P32AI/payload/ISO.gz',delta)
        manifest.update(target_sha256=AJ,patch_sha256=file_sha(delta));install.replay(original,base,delta,manifest)
        build(base,candidate,q,None);changes=changed_bytes(base,candidate);overlay(delta,p/'am.gz',changes)
        converter.convert(p/'am.gz',p/'am.xdelta')
        n=decode_vcdiff(original,p/'am.xdelta',p/'decoded.iso')
        require(file_sha(p/'decoded.iso')==file_sha(candidate),'independent VCDIFF decode mismatch')
        info=json.loads(q.read_text());info.update(source_sha256=JP,changed_iso_bytes=len(changes),patch_sha256=file_sha(p/'am.xdelta'),patch_bytes=(p/'am.xdelta').stat().st_size,independent_vcdiff_windows=n,independent_vcdiff_sha_match=True)
        (p/'am.xdelta').rename(patch);report.write_text(json.dumps(info,ensure_ascii=False,indent=2)+'\n')
        print({k:info[k] for k in ('target_sha256','patch_sha256','patch_bytes','changed_iso_bytes','independent_vcdiff_windows')})
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('original',type=Path);p.add_argument('patch',type=Path);p.add_argument('report',type=Path);a=p.parse_args();main(a.original,a.patch,a.report)
