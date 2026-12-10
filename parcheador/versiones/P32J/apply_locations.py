"""P32J: apply only authenticated location-plaque deltas to a pinned ISO.
No Pillow/NumPy required. Preserves size, every unmodified file and every
byte outside the authenticated ANMPACK blocks. No changes to chapter graphics.
"""
import argparse,json,os,shutil,struct,sys,tempfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'P32H'))
import build_p32h as core
from build_combined import nis_index
JP='304b5dc4c51b06abed312c2215215a55ec20326dea4adfd960f913790fd1dfc1'
P32G='928c8385e6c74268fc4752275556c1237ecba3375308f6033c5add585bdcde09'
P32H_LAB='aff3d200a9f7a85ba532fdea1d46b00c7c51e65ff123aa8459b7607adc669ba3'
LAB_TARGET='a76706aeac98af382b2f9397596b90c3b78d28b998bd284ad8a08e1b4c67a259'
TARGET_ANM='a9d0126298613080a000e63dcd5e4764db16ee94c456a1e4bfd3be40af933cbb'
SOURCE_ANM='bf407acc05a543a506c59292af7fdbbfd81caaebd81e8f1a8aaae55f38de8f57'
GROUPS={9401,9402,9404,9408,9411,9412,9413,9415,9419,9420,9422,9423,9424,9425,9426,9432,9433}
ANM='PSP_GAME/USRDIR/ANMPACK.DAT'
need=core.need
def apply(raw,manifest):
    need(manifest['source_iso_sha256']==JP,'Wrong manifest source')
    need(manifest['ANMPACK_source_sha256']==SOURCE_ANM and manifest['ANMPACK_target_sha256']==TARGET_ANM,'Unexpected manifest revision')
    need(set(map(int,manifest['groups']))==GROUPS,'Unexpected groups')
    idx=nis_index(raw);out=bytearray(raw);ranges=[]
    for g,q in manifest['groups'].items():
        for loc in q['locations']:
            o,n=idx[loc['member']];a=o+loc['offset'];z=a+loc['size']
            need(0<=loc['offset'] and a<z<=o+n,'Block bounds')
            b=raw[a:z];need(core.sha(b)==q['source_sha256'] and struct.unpack_from('<H',b,4)[0]==int(g),'Source mismatch: '+g+' '+loc['member'])
            desc=struct.unpack_from('<I',b,40)[0];po,w,h=struct.unpack_from('<IHH',b,desc)
            need(po==q['pixel_offset'] and po+w*h//2==len(b),'Pixel bounds')
            v=bytearray(b);seen=set()
            for k,c in q['delta']:
                need(po<=k<len(v) and k not in seen and 0<=c<=255 and v[k]!=c,'Invalid delta')
                v[k]=c;seen.add(k)
            need(core.sha(v)==q['target_sha256'],'Target mismatch')
            out[a:z]=v;ranges.append((a,z))
    need(len(ranges)==19,'Occurrence count')
    end=0
    for a,z in sorted(ranges):
        need(end<=a and raw[end:a]==out[end:a],'Outside target changed')
        end=z
    need(raw[end:]==out[end:] and nis_index(out)==idx,'ANMPACK isolation')
    return bytes(out)
def build(base,out,manifest,expected,lab):
    need(core.filehash(base)==expected,'ISO hash mismatch')
    need((lab and expected in (JP,P32H_LAB)) or (not lab and expected not in (JP,P32H_LAB)),'Explicit lab mode required')
    need(not out.exists(),'Output exists')
    with base.open('rb') as f:
        rr=core.records(f);o,n,_=rr[ANM];raw=core.member(f,rr[ANM]);patched=apply(raw,manifest)
    need(len(patched)==n,'Size mismatch')
    if expected==JP:need(core.sha(raw)==SOURCE_ANM and core.sha(patched)==TARGET_ANM,'Laboratory ANMPACK hash')
    fd,tmp=tempfile.mkstemp(prefix=out.name+'.',dir=out.parent);os.close(fd);t=Path(tmp)
    try:
        shutil.copyfile(base,t)
        with t.open('r+b') as f:
            f.seek(o*2048);f.write(patched)
            check=core.records(f)
            need(check==rr and core.member(f,check[ANM])==patched,'ISO readback')
        with base.open('rb') as f,t.open('rb') as g:
            for start,length in [(0,o*2048),(o*2048+n,base.stat().st_size-o*2048-n)]:
                f.seek(start);g.seek(start)
                while length:
                    k=min(length,1048576);need(f.read(k)==g.read(k),'Unexpected ISO bytes');length-=k
        result=core.filehash(t)
        if expected==JP:need(result==LAB_TARGET,'Laboratory target hash mismatch')
        q=dict(base_sha256=expected,output_sha256=result,output_size=t.stat().st_size,lab=lab,groups=17,occurrences=19,unchanged_iso_bytes_outside_anmpack=True,runtime_verified=False)
        t.rename(out);return q
    finally:
        if t.exists():t.unlink()
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('base',type=Path);p.add_argument('output',type=Path);p.add_argument('delta',type=Path)
    p.add_argument('--expected-sha256',default=P32G);p.add_argument('--laboratorio',action='store_true')
    a=p.parse_args();expected=a.expected_sha256.lower()
    if a.laboratorio and expected==P32G:expected=JP
    need(len(expected)==64 and all(c in '0123456789abcdef' for c in expected),'Invalid SHA256')
    print(json.dumps(build(a.base,a.output,json.loads(a.delta.read_text(encoding='utf8')),expected,a.laboratorio),indent=2))
