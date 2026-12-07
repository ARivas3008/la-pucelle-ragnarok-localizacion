from pathlib import Path
import sys, csv, json, struct, hashlib, shutil, collections, subprocess, unicodedata
import numpy as np
from PIL import Image

ROOT=Path('/mnt/data/p29a_recovered/fuentes_recuperadas')
P=Path('/mnt/data/p30b')
BASE=Path('/mnt/data/p29a_recovered/JP_ES_P29A_EXPERIMENTAL.iso')
OUT=P/'P30B.iso'
sys.path[:0]=[str(ROOT/'p27/dependencias'), str(ROOT/'p27')]
import fontb_p11 as m, talk_p15 as t, reflow_safe as rr
import types
b=types.ModuleType('iso_helpers'); b.__dict__.update(m=m,r=t,struct=struct,shutil=shutil,hashlib=hashlib)
code=(ROOT/'p27/dependencias/reconstruir_p15.py').read_text()
exec(code[code.index('def iso_records('):code.index('if __name__==')], b.__dict__)

if not (P/'pack').exists():
    subprocess.run(['g++','-O3','-std=c++17',str(ROOT/'p27/dependencias/pack.cpp'),'-o',str(P/'pack')],check=True)

rows=[r for r in csv.DictReader(open(ROOT/'P29_tipografia/metricas_reales.csv',encoding='utf-8-sig')) if r['package']=='ISO']
bychar={r['char']:r for r in rows}

elf=bytearray(m.member(BASE,'PSP_GAME/SYSDIR/EBOOT.BIN'))
oldelf=bytes(elf)
ff,ft,raw,pix,clut=m.prepare(m.extract(BASE))
origpix=[p[:] for p in pix]

def bounds(g):
    a=np.frombuffer(g,np.uint8).reshape(14,14)
    ys,xs=np.where(a>0)
    return (int(xs.min()), int(xs.max()-xs.min()+1)) if xs.size else (0,0)

def shift_left(g):
    a=np.frombuffer(g,np.uint8).reshape(14,14)
    left,width=bounds(g)
    if width==0:
        return g, left, width
    out=np.zeros((14,14),dtype=np.uint8)
    out[:,:width]=a[:,left:left+width]
    return out.tobytes(), 0, width

def scale_to(g,target_width):
    a=np.frombuffer(g,np.uint8).reshape(14,14)
    left,width=bounds(g)
    if width==0 or width==target_width:
        return shift_left(g)[0]
    im=Image.fromarray(a[:,left:left+width])
    a=np.array(im.resize((target_width,14), Image.Resampling.LANCZOS))
    a[a<17]=0
    lut=np.array(m.ALPHA)
    a=lut[np.abs(a.astype(int)[...,None]-lut).argmin(-1)].astype('uint8')
    out=np.zeros((14,14),np.uint8)
    out[:,:target_width]=a
    return out.tobytes()

def metric_of(ch):
    r=bychar[ch]
    off=int(r['offset'])
    code=bytes.fromhex(r['code'])
    gid=ff[m.idx(code)]
    g=m.glyph(pix,clut,gid)
    l,w=bounds(g)
    return {'off':off,'code':code,'gid':gid,'glyph':g,'left':l,'width':w,'ml':elf[off],'adv':elf[off+1]}

# Reference gap = visual gap between 'o' and 'p' in P29A.
mo=metric_of('o'); mp=metric_of('p')
op_gap = mo['adv'] - (mo['ml'] + mo['width']) + mp['ml']
# Word characters to normalize (letters only; punctuation kept)
letters = 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZáéíóúÁÉÍÓÚñÑüÜ'
# Patch policy: constant 1-pixel word gap like o-p, crop left blank columns.
# The user requested a smaller m; approximate the English look by narrowing m to 10 px.
scale_override={'m':7}
EN=Path('/mnt/data/p30_recovery/english.iso')
assert m.filehash(EN)==m.EN_SHA
ef,et,er,ep,ec=m.prepare(m.extract(EN))
english_m=m.glyph(ep,ec,ef[m.idx(m.wide('m'))])
native_m=m.glyph(pix,clut,ff[m.idx(b'm')])
assert native_m==english_m and bounds(native_m)==(0,7)
newglyphs={}
metric={}
journal=[]
for r in rows:
    ch=r['char']
    code=bytes.fromhex(r['code'])
    gid=ff[m.idx(code)]
    off=int(r['offset'])
    old=m.glyph(pix,clut,gid)
    left,width=bounds(old)
    ml,adv=elf[off],elf[off+1]
    new=old; nleft=ml; nadv=adv
    if ch in letters:
        if ch in scale_override:
            new=native_m
        else:
            new,_,_ = shift_left(old)
        nleft, nwidth = bounds(new)
        # Uniform intra-word gap based on o-p.
        nadv = nwidth + op_gap
        # keep accented advances at least as wide as base if needed
        if ch in 'áéíóúÁÉÍÓÚñÑüÜ':
            base=unicodedata.normalize('NFD', ch)[0]
            # use already-patched base if available
            base_j=next((x for x in journal if x['char']==base), None)
            if base_j is not None:
                nadv=max(nadv, base_j['after'][1])
        if new!=old:
            newglyphs[gid]=new
        elf[off:off+2]=bytes((nleft,nadv))
        metric[code]=nadv
    else:
        metric[code]=adv
        nleft,nwidth=left,width
    journal.append({
        'char':ch,'code':code.hex(),'gid':gid,'offset':off,
        'before':[ml,adv],'after':[nleft,nadv],'ink_before':[left,width],'ink_after':[nleft,nwidth]
    })
# preserve space metrics and others

# For codes not in csv but used in text, fall back to old metrics from EBOOT where possible.
for r in rows:
    code=bytes.fromhex(r['code'])
    if code not in metric:
        off=int(r['offset']); metric[code]=elf[off+1]

# Slightly larger visual width allowance for line wrapping.
PX_LIMIT=352

def reflow_custom(data):
    new,q,ex=rr.reflow(data,data,metric,PX_LIMIT)
    return new,q,ex

def font_change(mem):
    ff2,tt2,rrr,pp,cc=m.prepare(mem); assert ff2==ff
    allowed=[set(),set()]
    for gid,ng in newglyphs.items():
        assert m.glyph(pp,cc,gid)==m.glyph(origpix,clut,gid)
        pg,pos=m.loc(gid)
        allowed[pg].update(pos)
        for k,v in zip(pos,ng):
            pp[pg][k]=cc[pg].index(v)
    out={}
    for i,name in enumerate(m.NAMES[2:]):
        nraw=m.pack(rrr[i],pp[i])
        old=m.unpack(rrr[i])
        assert all(x==y or k in allowed[i] for k,(x,y) in enumerate(zip(old,pp[i])))
        if nraw!=rrr[i]: out[name]=nraw
    return out

def start_patch(lz):
    raw=m.decompress(lz)
    mem=t.start_members(raw)
    ch=font_change(mem)
    stats={}
    examples={}
    for n,v in mem.items():
        if n.startswith('talk'):
            nv,q,ex=reflow_custom(v)
            ch[n]=nv; stats[n]=q; examples[n]=ex[:5]
    out=t.pack_start('P30B',mem,raw,lz,ch,P)
    return out,stats,examples

# Build START and SCRIPTPACK from P29A base.
start_lz=m.member(BASE,'PSP_GAME/USRDIR/START_JP.LZS')
new_start,stats_start,examples_start=start_patch(start_lz)
sp=m.member(BASE,'PSP_GAME/USRDIR/SCRIPTPACK.DAT')
sm=t.nis_members(sp)
sp_changes={}
stats_sp={}; examples_sp={}
for n,v in sm.items():
    if n.startswith('talk'):
        nv,q,ex=reflow_custom(v)
        sp_changes[n]=nv; stats_sp[n]=q; examples_sp[n]=ex[:5]
new_sp=t.nis_repack(sp, sp_changes)

stage=P/'stage.iso'; shutil.copyfile(BASE, stage); d=b.iso_records(stage)
with stage.open('r+b') as g:
    a,n,_=d['PSP_GAME/SYSDIR/EBOOT.BIN']; assert n==len(elf); g.seek(a*2048); g.write(elf)
result=b.build_iso(stage, OUT, {'START_JP.LZS':new_start,'SCRIPTPACK.DAT':new_sp}); stage.unlink()

# Build report
rep={
    'base_iso': str(BASE),
    'base_sha256': m.filehash(BASE),
    'output_sha256': m.filehash(OUT),
    'op_gap_reference': op_gap,
    'policy': {
        'uniform_word_gap': op_gap,
        'crop_left_blank_columns': True,
        'm_target_width': scale_override['m'],
        'm_source': 'native narrow m byte-identical to verified English atlas',
        'm_alpha_sha256': m.sha(native_m),
        'wrap_px_limit': PX_LIMIT,
        'notes': [
            'Se elimina el diagnóstico anterior sobre el signo ¡; no se marca como error.',
            'La normalización se aplica solo a letras dentro de palabra; puntuación intacta.'
        ]
    },
    'journal': journal,
    'stats_start': stats_start,
    'stats_scriptpack': stats_sp,
}
(P/'QA_P30B.json').write_text(json.dumps(rep, ensure_ascii=False, indent=2))
print('P30B built', result)
print('output sha256', rep['output_sha256'])
print('op gap', op_gap)
