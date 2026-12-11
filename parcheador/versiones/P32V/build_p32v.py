"""P32V: conservative single-pass graphical consolidation. No game binaries included.
Python 3.11+. Default base exact P32G; JP original allowed only with --laboratorio.
Approved expanded sys3 deliberately excluded until UV/quad changes are verified.
"""
import argparse, hashlib, json, os, shutil, struct, sys, tempfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'P32H'))
import build_p32h as c
from build_combined import nis_index
ANM='PSP_GAME/USRDIR/ANMPACK.DAT'
ELF='PSP_GAME/SYSDIR/EBOOT.BIN'
def require(ok,msg):
    if not ok:raise ValueError(msg)
def patch_texture(original,current,q,name):
    require(c.sha(original)==q['source_sha256'] and len(original)==len(current)==q['size'],name+' source/size')
    require(original[:1040]==current[:1040],name+' header/CLUT incompatible')
    if q.get('header_palette_sha256'):
        require(c.sha(original[:1040])==q['header_palette_sha256'],name+' palette hash')
    target=bytearray(original);out=bytearray(current);seen=set()
    for row in q['changes']:
        o,v=row[0],row[-1]
        require(1040<=o<len(out) and o not in seen and 0<=v<=255 and original[o]!=v,name+' invalid delta')
        if q['mode']=='regional':
            require(len(row)==3 and row[1]==original[o],name+' original preimage')
        else:require(len(row)==2,name+' row')
        require(current[o] in (original[o],v),name+' conflicting byte '+str(o))
        target[o]=v;out[o]=v;seen.add(o)
    if q.get('target_sha256'):require(c.sha(target)==q['target_sha256'],name+' target hash')
    if q['mode']=='exact':
        require(current==original or current==target,name+' unknown full texture revision')
        require(out==target,name+' exact result')
    require(all(x==y or i in seen for i,(x,y) in enumerate(zip(current,out))),name+' outside changes')
    return bytes(out),dict(original_sha256=c.sha(original),before=c.sha(current),after=c.sha(out),changes=sum(x!=y for x,y in zip(current,out)),mode=q['mode'])
def patch_start(orig,packed,plans):
    raw,_,_=c.decode(packed);ref,_,_=c.decode(orig)
    ix=c.index(raw);rx=c.index(ref);out=bytearray(raw);audit={}
    for name,q in plans.items():
        a,z=ix[name];x,y=rx[name]
        v,audit[name]=patch_texture(ref[x:y],raw[a:z],q,name);out[a:z]=v
    changed=[i for i,(x,y) in enumerate(zip(raw,out)) if x!=y]
    if not changed:return packed,audit
    _,left,right=c.decode(packed,min(changed),min(len(raw),max(changed)+255))
    l,a=left;r,z=right
    require(raw[:a]==out[:a] and raw[z:]==out[z:],'compressed splice bounds')
    rebuilt=bytearray(packed[:l])+c.encode_span(out,a,z,packed[12])+packed[r:]
    struct.pack_into('<I',rebuilt,8,len(rebuilt)-4)
    chk,_,_=c.decode(rebuilt)
    require(chk==out and c.index(chk)==ix,'START roundtrip')
    require(all(raw[a:z]==chk[a:z] for k,(a,z) in ix.items() if k not in plans),'unrelated START member')
    return bytes(rebuilt),audit
def patch_locations(raw,m):
    ix=nis_index(raw);out=bytearray(raw);ranges=[]
    for gid,q in m['groups'].items():
        for loc in q['locations']:
            a,n=ix[loc['member']];x=a+loc['offset'];z=x+loc['size']
            require(a<=x<z<=a+n,'location bounds')
            b=raw[x:z];h=c.sha(b)
            require(struct.unpack_from('<H',b,4)[0]==int(gid),'location ID')
            if h==q['target_sha256']:v=b
            else:
                require(h==q['source_sha256'],'location conflict '+gid)
                v=bytearray(b);seen=set()
                for k,t in q['delta']:
                    require(q['pixel_offset']<=k<len(v) and k not in seen and 0<=t<=255 and v[k]!=t,'location delta')
                    v[k]=t;seen.add(k)
                require(c.sha(v)==q['target_sha256'],'location target')
            out[x:z]=v;ranges.append((x,z))
    require(len(ranges)==19 and len(m['groups'])==17,'location count')
    end=0
    for a,z in sorted(ranges):
        require(end<=a and raw[end:a]==out[end:a],'location isolation');end=z
    require(raw[end:]==out[end:] and nis_index(out)==ix,'ANM isolation')
    return bytes(out)
def build(original,base,output,bundle,lab=False):
    m=json.loads(bundle.read_text(encoding='utf8'))
    require(m['version']=='P32V' and m['base_sha256']==c.BASE,'bundle identity')
    require(c.filehash(original)==m['original_sha256'],'original JP hash')
    require(c.filehash(base)==(m['original_sha256'] if lab else c.BASE),'base hash')
    require(not output.exists(),'output exists')
    with original.open('rb') as j,base.open('rb') as f:
        ro=c.records(j);rr=c.records(f)
        if not lab:require(c.sha(c.member(f,rr[ELF]))==c.EBOOT,'EBOOT')
        start,audit=patch_start(c.member(j,ro[c.START]),c.member(f,rr[c.START]),m['textures'])
        anm=patch_locations(c.member(f,rr[ANM]),m['locations'])
        if lab:require(c.sha(anm)==m['locations']['ANMPACK_target_sha256'],'lab ANM hash')
    fd,name=tempfile.mkstemp(prefix=output.name+'.',dir=output.parent);os.close(fd);tmp=Path(name)
    try:
        shutil.copyfile(base,tmp)
        with tmp.open('r+b') as f:
            a,n,_=rr[ANM];require(len(anm)==n,'ANM size');f.seek(a*2048);f.write(anm)
            _,_,rec=rr[c.START];f.seek(0,2);pos=f.tell();require(pos%2048==0,'alignment')
            f.write(start);f.write(bytes((-len(start))%2048));total=f.tell()//2048
            f.seek(rec+2);f.write(struct.pack('<I',pos//2048)+struct.pack('>I',pos//2048)+struct.pack('<I',len(start))+struct.pack('>I',len(start)))
            for sec in range(16,32):
                f.seek(sec*2048);h=f.read(7)
                if h[1:6]!=b'CD001' or h[0]==255:break
                if h[0] in (1,2):f.seek(sec*2048+80);f.write(struct.pack('<I',total)+struct.pack('>I',total))
            chk=c.records(f)
            require(chk.keys()==rr.keys() and c.member(f,chk[ANM])==anm and c.member(f,chk[c.START])==start,'ISO readback')
            with base.open('rb') as g:
                for k in rr:
                    if k not in (ANM,c.START):require(chk[k]==rr[k] and c.member(f,chk[k])==c.member(g,rr[k]),'unrelated ISO member '+k)
        result=dict(version='P32V',lab=lab,base_sha256=c.filehash(base),output_sha256=c.filehash(tmp),output_size=tmp.stat().st_size,textures=audit,locations=17,physical_locations=19,blocked=list(m['blocked']),runtime_verified=False)
        tmp.rename(output);return result
    finally:
        if tmp.exists():tmp.unlink()
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('original',type=Path);p.add_argument('base',type=Path);p.add_argument('output',type=Path);p.add_argument('--bundle',type=Path,default=Path(__file__).with_name('deltas_consolidados.json'));p.add_argument('--laboratorio',action='store_true');a=p.parse_args()
    print(json.dumps(build(a.original,a.base,a.output,a.bundle,a.laboratorio),indent=2))
