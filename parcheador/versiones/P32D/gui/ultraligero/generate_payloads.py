"""Build reproducible LPCOPY03 payloads from authenticated source/target files.
Linux build host only; no tools required by Windows end user.
"""
import argparse,gzip,hashlib,json,shutil,subprocess,tempfile
from pathlib import Path
HERE=Path(__file__).resolve().parent
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('original_iso',type=Path);p.add_argument('p32d_iso',type=Path)
    p.add_argument('original_dlc_dir',type=Path);p.add_argument('patched_dlc_dir',type=Path)
    p.add_argument('go_dir',type=Path);a=p.parse_args()
    manifest=json.loads((HERE/'manifest.json').read_text())
    with tempfile.TemporaryDirectory() as temp:
        t=Path(temp);exe=t/'make_unaligned'
        subprocess.run(['g++','-O3','-std=c++17',str(HERE/'make_unaligned.cpp'),'-o',str(exe)],check=True)
        for e in manifest:
            k=e['key'];src=a.original_iso if k=='ISO' else a.original_dlc_dir/e['source'];dst=a.p32d_iso if k=='ISO' else a.patched_dlc_dir/e['target']
            for q,side in ((src,'source'),(dst,'target')):
                assert q.stat().st_size==e[side+'_size'] and sha(q)==e[side+'_sha256'],(q,side)
            raw=t/(k+'.raw');gz=t/(k+'.gz')
            x=subprocess.run([str(exe),str(src),str(dst),str(raw),'64' if k=='ISO' else '16'],capture_output=True,text=True,check=True)
            assert json.loads(x.stderr)==e['stats']
            with raw.open('rb') as f,gz.open('wb') as o,gzip.GzipFile(fileobj=o,mode='wb',compresslevel=9,mtime=0,filename='') as g:shutil.copyfileobj(f,g)
            assert sha(gz)==e['patch_sha256'],(k,'gzip build mismatch')
        (a.go_dir/'payload').mkdir(exist_ok=True)
        for e in manifest:
            k=e['key'];shutil.copyfile(t/(k+'.gz'),a.go_dir/'payload'/(k+'.gz'))
        shutil.copyfile(HERE/'manifest.json',a.go_dir/'manifest.json')
if __name__=='__main__':main()
