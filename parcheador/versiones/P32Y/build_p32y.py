"""P32Y: one patch for available graphical deltas, preserves authenticated cumulative inputs.
Python 3.11+. Laboratory mode is explicit; it does not translate the entire game.
"""
import argparse, json, shutil, struct, tempfile, sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE.parent/'P32V'),str(HERE.parent/'P32X')]
import build_p32v as v
import build_p32x as x
c=v.c
nis_index=getattr(v,'nis_index',None) or c.nis_index
def build(original,original_dlc,out,base=None,translated_dlc=None,lab=False):
    c.need(not out.exists(),"output already exists")
    m=json.loads((HERE/'P32Y_deltas.json').read_text(encoding='utf8'))
    c.need(m['version']=='P32Y','manifest version')
    bundle=m['bundle']
    c.need(c.filehash(original)==bundle['original_sha256'],'original JP mismatch')
    if lab:
        c.need(base is None and translated_dlc is None,'lab does not accept translated base')
        base=original; translated_dlc=original_dlc; expected=x.SOURCE
    else:
        c.need(base is not None and translated_dlc is not None,'provide exact P32G and translated P32D DLC, or explicitly select laboratory mode')
        c.need(c.filehash(base)==bundle['base_sha256'],'P32G hash mismatch')
        expected=m['cumulative_dlc_sha256']
    for name,h in x.SOURCE.items():
        c.need(c.filehash(original_dlc/name)==h,name+' original hash mismatch')
        c.need(c.filehash(translated_dlc/name)==expected[name],name+' base hash mismatch')
    for folder in (original_dlc,translated_dlc):
        c.need(c.filehash(folder/'PARAM.PBP')==x.PBP,'PARAM.PBP hash mismatch')
    c.encode_span=x.fast_encode
    with original.open('rb') as f:
        packed=c.member(f,c.records(f)[c.START])
    out.parent.mkdir(parents=True,exist_ok=True)
    temp=Path(tempfile.mkdtemp(prefix='P32Y-',dir=out.parent))
    try:
        bp=temp/'bundle.json'
        bp.write_text(json.dumps(bundle,ensure_ascii=False),encoding='utf8')
        qa=v.build(original,base,temp/'P32Y.iso',bp,lab)
        qa.update(version='P32Y',complete=False,mode='laboratory' if lab else 'cumulative_partial',dlc={},param_pbp_sha256=x.PBP,unavailable=m['unavailable'])
        dd=temp/'ULJS00244';dd.mkdir()
        for name,h in expected.items():
            b=(translated_dlc/name).read_bytes()
            ix=nis_index(b);a,l=ix['start_jp.lzs']
            c.need(len(ix)==1 and a+l==len(b),'EDAT extent')
            new,report=v.patch_start(packed,b[a:a+l],bundle['textures'])
            bb=bytearray(b[:a]);struct.pack_into('<I',bb,52,len(new));bb.extend(new)
            c.need(nis_index(bb)=={'start_jp.lzs':(a,len(new))},'EDAT readback')
            c.need(bb[:52]==b[:52] and bb[56:a]==b[56:a],'EDAT prefix')
            old,*_=c.decode(b[a:]);nr,*_=c.decode(bb[a:]);idx=c.index(old)
            c.need(idx==c.index(nr),'EDAT index')
            c.need(all(old[s:e]==nr[s:e] for k,(s,e) in idx.items() if k not in bundle['textures']),'unrelated member')
            (dd/name).write_bytes(bb)
            qa['dlc'][name]=dict(source_sha256=h,target_sha256=c.sha(bb),textures=report,unrelated_members_identical=len(idx)-len(bundle['textures']))
        shutil.copyfile(translated_dlc/'PARAM.PBP',dd/'PARAM.PBP')
        bp.unlink()
        (temp/'QA.json').write_text(json.dumps(qa,ensure_ascii=False,indent=2),encoding='utf8')
        temp.rename(out)
        return qa
    finally:
        if temp.exists():shutil.rmtree(temp)
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('original',type=Path);a.add_argument('original_dlc',type=Path);a.add_argument('output',type=Path)
    a.add_argument('--base',type=Path);a.add_argument('--dlc-base',type=Path);a.add_argument('--laboratorio',action='store_true')
    p=a.parse_args()
    print(json.dumps(build(p.original,p.original_dlc,p.output,p.base,p.dlc_base,p.laboratorio),ensure_ascii=False,indent=2))
