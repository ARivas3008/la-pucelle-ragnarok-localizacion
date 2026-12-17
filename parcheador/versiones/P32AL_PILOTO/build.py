#!/usr/bin/env python3
"""P32AL pilot: six fixed movement labels. Not a certified game release."""
import argparse, hashlib, importlib.util, json, shutil, struct, subprocess, tempfile
from pathlib import Path

JP = '304b5dc4c51b06abed312c2215215a55ec20326dea4adfd960f913790fd1dfc1'
AJ = '14cd96fceb36f90f3341c479d751e2caeed3c2bbecbd52e153bf9235090e2b1e'
AJ_EBOOT = '86f0ae3713933cc64fe43564944cba5d4bbe763124c12047962c6858a6a83a0d'
LBA, TABLE, STRIDE = 345527, 709232, 23
ROWS = (
    ('大通りへ', 'Calle principal'),
    ('孤児院へ', 'Orfanato'),
    ('聖女会大聖堂前へ', 'Frente a la catedral'),
    ('うどん屋やませみへ', 'Udon Yamasemi'),
    ('ローゼンクイーン商会へ', 'Comercio Rosenqueen'),
    ('ワールドマップへ', 'Mapa del mundo'),
)

def require(ok, why):
    if not ok: raise ValueError(why)

def sha(path):
    with path.open('rb') as f: return hashlib.file_digest(f, 'sha256').hexdigest()

def slot(s, encoding):
    raw = s.encode(encoding)
    require(b'\0' not in raw and 0 < len(raw) < STRIDE, 'invalid slot size')
    return raw.ljust(STRIDE, b'\0')

def patch_table(data):
    require(len(data) == len(ROWS)*STRIDE, 'table size')
    expected = b''.join(slot(jp,'cp932') for jp,_ in ROWS)
    require(data == expected, 'P32AJ Japanese preimage mismatch')
    return b''.join(slot(es,'ascii') for _,es in ROWS)

def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    return mod

def member(path, wanted):
    with path.open('rb') as f:
        f.seek(16*2048); pvd=f.read(2048)
        require(pvd[:7]==b'\x01CD001\x01','ISO9660')
        def walk(lba,size,parts):
            f.seek(lba*2048); data=f.read(size); i=0
            while i<len(data):
                n=data[i]
                if not n: i=(i//2048+1)*2048; continue
                r=data[i:i+n]; i+=n
                name=r[33:33+r[32]]
                if name in (b'\0',b'\1'): continue
                if name.decode('ascii').split(';')[0]!=parts[0]: continue
                a,s=struct.unpack_from('<I',r,2)[0],struct.unpack_from('<I',r,10)[0]
                if len(parts)>1: return walk(a,s,parts[1:])
                return a,s
            raise ValueError('missing ISO member')
        return walk(struct.unpack_from('<I',pvd,158)[0],struct.unpack_from('<I',pvd,166)[0],wanted.split('/'))

def build(original, output, versions):
    require(original.stat().st_size==596967424 and sha(original)==JP,'wrong original JP ISO')
    require(not output.exists(),'output exists')
    require(shutil.which('xdelta3') is not None,'xdelta3 required for independent encode/decode')
    ai=versions/'P32AI'; aj=versions/'P32AJ'
    fix=module('aj_fix',aj/'fix.py'); install=module('ai_install',ai/'instalar.py')
    manifest=json.loads((ai/'manifest.json').read_text())
    entry=dict(next(e for e in manifest['entries'] if e['key']=='ISO'))
    with tempfile.TemporaryDirectory(dir=output.parent) as tmp:
        t=Path(tmp); delta=t/'aj.gz'; base=t/'aj.iso'; candidate=t/'pilot.iso'; patch=t/'pilot.xdelta'; restored=t/'decoded.iso'
        fix.fix(ai/'payload'/'ISO.gz',delta)
        entry.update(target_sha256=AJ,patch_sha256=sha(delta))
        install.replay(original,base,delta,entry)
        require(sha(base)==AJ,'wrong reconstructed AJ')
        lba,size=member(base,'PSP_GAME/SYSDIR/EBOOT.BIN')
        require(lba==LBA and size>762458,'wrong EBOOT extent')
        with base.open('rb') as f: f.seek(lba*2048); elf=f.read(size)
        require(hashlib.sha256(elf).hexdigest()==AJ_EBOOT,'wrong AJ EBOOT')
        for at in (762392,762424,762456): require(elf[at:at+2]==b'ES','AJ DLC guard missing')
        old=elf[TABLE:TABLE+STRIDE*len(ROWS)]; new=patch_table(old)
        shutil.copyfile(base,candidate)
        with candidate.open('r+b') as f: f.seek(lba*2048+TABLE); f.write(new)
        with candidate.open('rb') as f: f.seek(lba*2048); actual=f.read(size)
        require(actual==elf[:TABLE]+new+elf[TABLE+len(new):],'unexpected EBOOT difference')
        subprocess.run(['xdelta3','-e','-s',str(original),str(candidate),str(patch)],check=True)
        subprocess.run(['xdelta3','-d','-s',str(original),str(patch),str(restored)],check=True)
        target=sha(candidate); require(sha(restored)==target,'independent decode mismatch')
        report=dict(scope='six labels only',source_sha256=JP,base_sha256=AJ,target_sha256=target,patch_sha256=sha(patch),eboot_sha256=hashlib.sha256(actual).hexdigest(),rows=[dict(offset=TABLE+i*STRIDE,jp=jp,es=es) for i,(jp,es) in enumerate(ROWS)],runtime_verified=False,release_allowed=False)
        shutil.copyfile(patch,output)
        print(json.dumps(report,ensure_ascii=False,indent=2))

def selftest():
    old=b''.join(slot(jp,'cp932') for jp,_ in ROWS); new=patch_table(old)
    require(len(new)==138,'size'); require(all(new[i*STRIDE:(i+1)*STRIDE].rstrip(b'\0').decode('ascii')==es for i,(_,es) in enumerate(ROWS)),'roundtrip')
    for bad in (old[:-1],b'X'+old[1:],old[:-1]+b'X'):
        try: patch_table(bad)
        except ValueError: continue
        raise AssertionError('accepted invalid preimage')
    print('PASS: 6 records, 138 bytes, 3 rejected invalid preimages')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('original',nargs='?',type=Path); p.add_argument('output',nargs='?',type=Path); p.add_argument('--versions',type=Path,default=Path(__file__).resolve().parent.parent); p.add_argument('--selftest',action='store_true'); a=p.parse_args()
    if a.selftest: selftest()
    else:
        require(a.original is not None and a.output is not None,'original and output required')
        build(a.original.resolve(),a.output.resolve(),a.versions.resolve())
