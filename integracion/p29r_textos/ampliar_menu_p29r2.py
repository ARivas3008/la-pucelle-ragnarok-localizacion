"""P29R2 incremental changes on authenticated P29R FontB and ELF.
Not a native advance patch; maps previously missing ASCII to existing Latin cells.
"""
import argparse,hashlib,struct,json
from pathlib import Path
def sha(b):return hashlib.sha256(b).hexdigest()
def apply(fnt,ftd,elf,qa):
    f=list(struct.unpack('<11616H',fnt));t=list(struct.unpack('<11616H',ftd))
    if sha(elf)!='c3f67a8118e09e2b76fc3e5d872e54a9473a2d74a9c09f2ed08cfbba7fcb4f2c':raise ValueError('P29R ELF mismatch')
    for c,g,m in qa['menu']['aliases']:
        i=ord(c)-31
        if f[i]!=0 or g not in f[1:]:raise ValueError('alias source mismatch')
        f[i]=g;t[i]=m
    out=bytearray(elf)
    for o,jp,es in qa['menu']['added']:
        old=jp.encode('cp932');new=es.encode('ascii')
        if elf[o:o+len(old)+1]!=old+b'\0' or len(new)>len(old) or not all(f[x-31] for x in new):raise ValueError('menu anchor or capacity')
        out[o:o+len(old)]=new.ljust(len(old),b'\0')
    if sha(out)!=qa['menu']['elf_target']:raise ValueError('ELF target mismatch')
    return struct.pack('<11616H',*f),struct.pack('<11616H',*t),bytes(out)
def main():
    p=argparse.ArgumentParser();p.add_argument('font_dir',type=Path);p.add_argument('elf',type=Path);p.add_argument('out',type=Path)
    a=p.parse_args();qa=json.loads(Path(__file__).with_name('qa_p29r2.json').read_text())
    v=apply((a.font_dir/'fontB.fnt').read_bytes(),(a.font_dir/'fontB.ftd').read_bytes(),a.elf.read_bytes(),qa)
    a.out.mkdir(parents=True,exist_ok=False)
    for n,b in zip(('fontB.fnt','fontB.ftd','EBOOT_P29R2.elf'),v):(a.out/n).write_bytes(b)
if __name__=='__main__':main()
