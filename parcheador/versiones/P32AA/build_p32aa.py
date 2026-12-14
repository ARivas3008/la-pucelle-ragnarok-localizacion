"""P32AA: append authenticated P32H closures to a fresh P32Y build.
P32Y laboratory mode is explicit. Cumulative mode still requires P32G + P32D DLC.
No full translation or runtime certification is implied.
"""
import argparse, hashlib, json, shutil, sys, tempfile
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE.parent/'P32Y'),str(HERE.parent/'P32H')]
import build_p32y as y
import build_combined as h
c=h.core
DELTA_SHA='a8a386e71f572277b44e3ea4c72c69882d472ecaf2e194f0695f98ad166e76d5'
LAB_Y='44e869a8cfe24adb4542e3512bdba9e3b7152bd9eb1069527a1d7cadaba18cd4'
LAB_ANM='cfc2286e39ddd3ca1d1f60b82e60e513ec4e86c613a1ec984e5f6134bf7a6f60'

def need(ok,msg):
    if not ok:raise ValueError(msg)

def add_closures(iso,qa):
    # Operates ONLY on a private staging copy, not on the user's input.
    delta=Path(h.__file__).with_name('closures_delta.json')
    need(c.filehash(delta)==DELTA_SHA,'closure delta identity')
    need(qa['version']=='P32Y' and c.filehash(iso)==qa['output_sha256'],'P32Y identity')
    lab=qa['mode']=='laboratory'
    need(lab or qa['mode']=='cumulative_partial','mode')
    if lab:need(c.filehash(iso)==LAB_Y,'P32Y laboratory hash')
    with iso.open('rb') as f:
        before=c.records(f)
        raw=c.member(f,before[h.ANM])
        other={n:c.sha(c.member(f,r)) for n,r in before.items() if n!=h.ANM}
    new,q=h.patch_anm(raw)
    need(len(new)==len(raw) and q['groups']==14 and q['occurrences']==22,'closure count')
    if lab:need(c.sha(new)==LAB_ANM,'combined ANM laboratory hash')
    # Independently verify existing localization plaques after the change.
    m=json.loads((Path(y.__file__).with_name('P32Y_deltas.json')).read_text(encoding='utf8'))
    ix=h.nis_index(new)
    count=0
    for gid,g in m['bundle']['locations']['groups'].items():
        for loc in g['locations']:
            a,n=ix[loc['member']];s=a+loc['offset'];e=s+loc['size']
            need(a<=s<e<=a+n and c.sha(new[s:e])==g['target_sha256'],'location regression '+gid)
            count+=1
    need(count==19,'location count')
    with iso.open('r+b') as f:
        l,n,_=before[h.ANM];need(n==len(new),'ANM extent')
        f.seek(l*2048);f.write(new);f.flush()
        after=c.records(f)
        need(after==before and c.member(f,after[h.ANM])==new,'ISO readback')
        need(all(c.sha(c.member(f,after[n]))==digest for n,digest in other.items()),'unrelated member changed')
    qa=dict(qa)
    qa.update(version='P32AA',complete=False,previous_iso_sha256=qa['output_sha256'],
              output_sha256=c.filehash(iso),closures=q,locations_verified_after_closures=count,
              unchanged_iso_members=len(other),runtime_verified=False)
    qa['unavailable']=dict(qa['unavailable'])
    qa['unavailable'].pop('closures_delta.json',None)
    return qa

def build(original,original_dlc,out,base=None,translated_dlc=None,lab=False):
    need(not out.exists(),'output exists')
    out.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='.p32aa-',dir=out.parent) as t:
        stage=Path(t)/'result'
        qa=y.build(original,original_dlc,stage,base,translated_dlc,lab)
        iso=stage/'P32Y.iso'
        qa=add_closures(iso,qa)
        iso.rename(stage/'P32AA.iso')
        (stage/'QA.json').write_text(json.dumps(qa,ensure_ascii=False,indent=2),encoding='utf8')
        need(not out.exists(),'output appeared')
        stage.rename(out)
        return qa

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('original',type=Path);p.add_argument('original_dlc',type=Path);p.add_argument('output',type=Path)
    p.add_argument('--base',type=Path);p.add_argument('--dlc-base',type=Path);p.add_argument('--laboratorio',action='store_true')
    a=p.parse_args()
    print(json.dumps(build(a.original,a.original_dlc,a.output,a.base,a.dlc_base,a.laboratorio),ensure_ascii=False,indent=2))
