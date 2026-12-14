"""P32X: laboratory integration of four shared atlases into ISO + four EDAT.
Requires original JP ISO and extracted original DLC. Does not claim cumulative translation."""
import argparse, json, shutil, struct, tempfile, sys
from collections import defaultdict, deque
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'P32V'))
import build_p32v as v
c=v.c
nis_index=getattr(v,'nis_index',None) or c.nis_index
SOURCE={
'DL_JP_00.EDAT':'723720fb885a092d1adb71b7ca24b90b6b03e828460669edb662ae6f38dfef00',
'DL_JP_01.EDAT':'fc2bcc6cdb9ff84d0a365b1f873e12d7d4546b5215a165473eb292a8d72ce17d',
'DL_JP_02.EDAT':'bd88a3409a1d78b810ff1a07f1eb0d4ded05b9056bea874e720dbdca64bc329e',
'DL_JP_03.EDAT':'bb879fc608d42e326f41d1e460f97a6beacf6ead86b5734e2c200e515847175e'}
PBP='25f4966d083bd683cc92f845863ff5f77a1c744349709579db82b2f73dc2a9e1'
def require(ok,msg):
    if not ok:raise ValueError(msg)
def fast_encode(raw,a,z,m):
    raw=bytes(raw);out=bytearray();i=a;pos=defaultdict(deque)
    def push(j):
        if j+2<len(raw):
            q=pos[raw[j:j+3]];q.append(j)
            while q and q[0]<j-254:q.popleft()
    for j in range(max(0,a-254),a):push(j)
    while i<z:
        best=dist=0
        if i+3<=z:
            for j in reversed(pos.get(raw[i:i+3],())):
                d=i-j
                if d>254:break
                if d<3:continue
                k=3;limit=min(d,z-i,255)
                while k<limit and raw[j+k]==raw[i+k]:k+=1
                if k>best:best=k;dist=d
                if best==min(254,z-i):break
        if best>=3:out.extend((m,dist+(dist>=m),best));n=best
        else:
            ch=raw[i];out.append(ch)
            if ch==m:out.append(ch)
            n=1
        for j in range(i,i+n):push(j)
        i+=n
    return out
def build(original,dlc,out,base_bundle,recovery):
    require(not out.exists(),'output exists')
    rec=json.loads(recovery.read_text(encoding='utf8'))
    require(rec['version']=='P32X' and c.filehash(base_bundle)==rec['base_bundle_sha256'],'bundle identity')
    m=json.loads(base_bundle.read_text(encoding='utf8'))
    require(c.filehash(original)==m['original_sha256'],'JP hash')
    for name,q in rec['textures'].items():
        d=m['textures'][name];changes=q['changes']
        require(d['mode']=='regional' and not ({r[0] for r in changes}&{r[0] for r in d['changes']}),'delta overlap')
        d['changes']=sorted(d['changes']+changes)
        d['target_sha256']=q.get('target_sha256',q.get('sha256'))
    c.encode_span=fast_encode
    with original.open('rb') as f:packed=c.member(f,c.records(f)[c.START])
    pbp=(dlc/'PARAM.PBP').read_bytes();require(c.sha(pbp)==PBP,'PBP hash')
    out.parent.mkdir(parents=True,exist_ok=True)
    temp=Path(tempfile.mkdtemp(prefix='P32X-',dir=out.parent))
    try:
        bundle=temp/'bundle.json';bundle.write_text(json.dumps(m,ensure_ascii=False),encoding='utf8')
        qa=v.build(original,original,temp/'P32X_lab.iso',bundle,True)
        qa.update(version='P32X',dlc={},param_pbp_sha256=PBP)
        ddir=temp/'ULJS00244';ddir.mkdir()
        for name,h in SOURCE.items():
            b=(dlc/name).read_bytes();require(c.sha(b)==h,name+' source hash')
            a,l=nis_index(b)['start_jp.lzs']
            require(a+l==len(b) and len(nis_index(b))==1,'EDAT extent')
            new,q=v.patch_start(packed,b[a:a+l],m['textures'])
            bb=bytearray(b[:a]);struct.pack_into('<I',bb,52,len(new));bb.extend(new)
            require(nis_index(bb)=={'start_jp.lzs':(a,len(new))},'EDAT readback')
            require(bb[:52]==b[:52] and bb[56:a]==b[56:a],'EDAT prefix')
            old,*_=c.decode(b[a:]);nr,*_=c.decode(bb[a:]);ix=c.index(old)
            require(ix==c.index(nr),'EDAT index')
            require(all(old[x:y]==nr[x:y] for k,(x,y) in ix.items() if k not in m['textures']),'unrelated member')
            (ddir/name).write_bytes(bb)
            qa['dlc'][name]=dict(source_sha256=h,target_sha256=c.sha(bb),source_size=len(b),target_size=len(bb),textures=q,unrelated_members_identical=len(ix)-len(m['textures']))
        (ddir/'PARAM.PBP').write_bytes(pbp)
        bundle.unlink()
        (temp/'QA.json').write_text(json.dumps(qa,ensure_ascii=False,indent=2),encoding='utf8')
        temp.rename(out);return qa
    finally:
        if temp.exists():shutil.rmtree(temp)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('original',type=Path);p.add_argument('dlc',type=Path);p.add_argument('output',type=Path)
    default=HERE/'deltas_consolidados.json'
    p.add_argument('--bundle',type=Path,default=default if default.exists() else HERE.parent/'P32V'/'deltas_consolidados.json')
    p.add_argument('--recovery',type=Path,default=HERE/'recuperacion_atlas.json')
    a=p.parse_args();print(json.dumps(build(a.original,a.dlc,a.output,a.bundle,a.recovery),ensure_ascii=False,indent=2))
