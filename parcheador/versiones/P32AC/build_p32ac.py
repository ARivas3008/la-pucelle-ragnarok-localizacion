"""P32AC: rebuild from authenticated P32AB. No commercial binaries bundled."""
import argparse, json, os, shutil, struct, sys, tempfile
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE.parent/'P32V'),str(HERE.parent/'P32X')]
import build_p32v as v
import build_p32x as x
c=v.c
ELF=v.ELF
def need(ok,msg):
    if not ok:raise ValueError(msg)
def build(original,base,dlc,output):
    uv=json.loads((HERE/'sys3_uv_delta.json').read_text(encoding='utf8'))
    prior=json.loads((HERE.parent/'P32AB'/'manifest.json').read_text(encoding='utf8'))
    expected=json.loads((HERE/'manifest.json').read_text(encoding='utf8'))
    pp={q['key']:q for q in prior['entries']};ee={q['key']:q for q in expected['entries']}
    need(c.filehash(original)==pp['ISO']['source_sha256'],'JP original')
    need(c.filehash(base)==pp['ISO']['target_sha256']==uv['base_iso_sha256'],'P32AB base')
    need(c.filehash(dlc/'PARAM.PBP')==x.PBP,'PARAM.PBP')
    for i in range(4):need(c.filehash(dlc/f'DL_JP_{i:02}.EDAT')==pp[f'DLC{i}']['target_sha256'],'DLC base')
    need(not output.exists(),'output exists')
    m=json.loads((HERE.parent/'P32R'/'P32R_sys3_ampliado_candidato.json').read_text(encoding='utf8'))
    need(m['source_sha256']==uv['atlas_source_sha256'] and m['target_sha256']==uv['atlas_target_sha256'],'art identity')
    plans={'sys3.txp':dict(source_sha256=m['source_sha256'],size=m['source_size'],mode='exact',changes=m['changes'],target_sha256=m['target_sha256'])}
    c.encode_span=x.fast_encode
    with original.open('rb') as f:orig=c.member(f,c.records(f)[c.START])
    with base.open('rb') as f:
        rr=c.records(f);eb=c.member(f,rr[ELF]);packed,q=v.patch_start(orig,c.member(f,rr[c.START]),plans)
    need(c.sha(eb)==uv['source_eboot_sha256'],'EBOOT source')
    nb=bytearray(eb);seen=set();start=uv['table_offset']
    for i,row in enumerate(uv['original_rows']):need(list(struct.unpack_from('<4H',eb,start+i*8))==row,'UV original row')
    for o,a,b in uv['changes']:
        need(start<=o<start+96 and o not in seen and nb[o]==a and a!=b and 0<=b<=255,'UV preimage')
        nb[o]=b;seen.add(o)
    need(c.sha(nb)==uv['target_eboot_sha256'],'EBOOT target')
    for i,row in enumerate(uv['target_rows']):need(list(struct.unpack_from('<4H',nb,start+i*8))==row,'UV target row')
    output.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='.p32ac-',dir=output.parent) as td:
        stage=Path(td)/'result';stage.mkdir();iso=stage/'P32AC.iso';dd=stage/'ULJS00244';dd.mkdir()
        shutil.copyfile(base,iso)
        with iso.open('r+b') as f:
            l,n,_=rr[ELF];need(n==len(nb),'EBOOT size');f.seek(l*2048);f.write(nb)
            _,_,rec=rr[c.START];f.seek(0,2);pos=f.tell();need(pos%2048==0,'alignment');f.write(packed);f.write(bytes((-len(packed))%2048));total=f.tell()//2048
            f.seek(rec+2);f.write(struct.pack('<I',pos//2048)+struct.pack('>I',pos//2048)+struct.pack('<I',len(packed))+struct.pack('>I',len(packed)))
            for sec in range(16,32):
                f.seek(sec*2048);h=f.read(7)
                if h[1:6]!=b'CD001' or h[0]==255:break
                if h[0] in (1,2):f.seek(sec*2048+80);f.write(struct.pack('<I',total)+struct.pack('>I',total))
            chk=c.records(f);need(chk.keys()==rr.keys() and c.member(f,chk[c.START])==packed and c.member(f,chk[ELF])==nb,'ISO readback')
            with base.open('rb') as g:
                for k in rr:
                    if k not in (c.START,ELF):need(chk[k]==rr[k] and c.member(f,chk[k])==c.member(g,rr[k]),'unrelated member '+k)
        need(c.filehash(iso)==ee['ISO']['target_sha256'],'ISO final hash')
        for i in range(4):
            name=f'DL_JP_{i:02}.EDAT';old=(dlc/name).read_bytes()
            idx=v.nis_index(old);a,l=idx['start_jp.lzs'];need(len(idx)==1 and a+l==len(old),'EDAT extent')
            new,_=v.patch_start(orig,old[a:a+l],plans);bb=bytearray(old[:a]);struct.pack_into('<I',bb,52,len(new));bb.extend(new)
            need(v.nis_index(bb)=={'start_jp.lzs':(a,len(new))},'EDAT index')
            need(bb[:52]==old[:52] and bb[56:a]==old[56:a],'EDAT prefix')
            need(c.sha(bb)==ee[f'DLC{i}']['target_sha256'],'EDAT final hash')
            (dd/name).write_bytes(bb)
        shutil.copyfile(dlc/'PARAM.PBP',dd/'PARAM.PBP')
        need(not output.exists(),'output appeared');stage.rename(output)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('original','base','dlc','output'):p.add_argument(k,type=Path)
    a=p.parse_args();build(a.original,a.base,a.dlc,a.output)
