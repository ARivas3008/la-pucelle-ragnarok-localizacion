"""P32K: compose independent blank plaques from letter-free native 9420 pieces.
Never uses P32J's Spanish raster or Japanese lettering as the new background.
The complete original blank plaque was not located. Only the documented
clean pieces are used, remapped to each original 16-bank CLUT.
"""
import argparse, hashlib, json, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'P32J'))
import prepare_locations as old
from prepare_locations import pixels, info, encode, tiles, scan, nis_index
core=old.core
JP=old.JP
TEXTS=dict(old.TEXTS)
TEXTS.update({9423:'Estómago del Diablo',9419:'Colina Chou-Fleur',9433:'Halo Angelical'})
CANON={9423:[63382],9419:[63434,63435],9433:[63440],9426:[63405,63438],9411:[63432,63433],9424:[63426],9420:[63393,63396,63397,63398]}
DONOR_SHA='e4deb725820182b6bfd47265ad530fbdac53788f4cb96cdfffebeced319067b5'
TARGET_ANM='982f9e7ed4aa2c0b998c692032c428bba93dbc092ead680ed3d84ecae10265f6'

def nearest(rgb,pal):
    return ((rgb[:,:,:3].astype(np.int32)[:,:,None,:]-pal[None,None,1:,:3].astype(np.int32))**2).sum(-1).argmin(-1).astype(np.uint8)+1

def clean_pieces(donor):
    assert core.sha(donor)==DONOR_SHA
    a,cl=pixels(donor)
    left=cl[0][a[0:45,0:42]].copy()
    right=cl[0][a[58:103,183:231]].copy()
    middle=cl[0][a[58:103,184:195]].copy()
    assert all(np.all(v[:,:,3]==255) for v in [left,right,middle])
    return left,middle,right

def render(b,t,pieces,font):
    left,middle,right=pieces
    a,cl=pixels(b);pal,po,ww,hh=info(b);ts=tiles(b);assert encode(a)==b[po:]
    orig=np.concatenate([a[y:y+h,x:x+w] for x,y,w,h in ts],axis=1)
    h,w=orig.shape
    assert h==45 and w>=left.shape[1]+right.shape[1]
    mwidth=w-left.shape[1]-right.shape[1]
    period=np.concatenate([middle,middle[:,::-1]],axis=1)
    mid=np.tile(period,(1,(mwidth+period.shape[1]-1)//period.shape[1],1))[:,:mwidth]
    support=np.concatenate([left,mid,right],axis=1)
    blank=nearest(support,cl[0]);blank[orig==0]=0
    for fs in range(36,9,-1):
        f=ImageFont.truetype(str(font),fs*4);bb=f.getbbox(t)
        g=Image.new('L',(bb[2]-bb[0]+16,bb[3]-bb[1]+16))
        ImageDraw.Draw(g).text((8-bb[0],8-bb[1]),t,font=f,fill=255)
        g=g.crop(g.getbbox());g=g.resize((max(1,round(g.width/4)),max(1,round(g.height/4))),Image.Resampling.LANCZOS)
        if g.width<=w-104 and g.height<=25:break
    else:raise ValueError(t)
    ink=Image.new('L',(w,h));ink.paste(g,(42+(w-42-48-g.width)//2,(h-g.height)//2-1))
    m=np.array(ink);stroke=np.array(ink.filter(ImageFilter.MaxFilter(5)))
    sh=np.zeros_like(m);sh[1:,1:]=stroke[:-1,:-1]
    region=(stroke>0)|(sh>0)
    assert not np.any(region & (blank==0))
    assert not np.any(region[:6]) and not np.any(region[39:])
    assert not np.any(region[:,:42]) and not np.any(region[:,w-48:])
    rgb=cl[0][blank][:,:,:3].astype(float)
    for alpha,k in [(sh,5),(stroke,1),(m,15)]:
        f=alpha[:,:,None].astype(float)/255
        rgb=rgb*(1-f)+cl[0,k,:3]*f
    v=blank.copy();q=nearest(rgb,cl[0]);v[region]=q[region]
    out=a.copy();allowed=np.zeros_like(a,dtype=bool);i=0
    for x,y,tw,th in ts:
        out[y:y+th,x:x+tw]=v[:,i:i+tw];allowed[y:y+th,x:x+tw]=True;i+=tw
    assert np.array_equal(out==0,a==0) and np.array_equal(out[~allowed],a[~allowed])
    nb=b[:po]+encode(out);assert len(nb)==len(b) and np.array_equal(pixels(nb)[0],out)
    return nb,cl[0][orig],cl[0][blank],cl[0][v],dict(tiles=ts,pixel_offset=po,atlas=[ww,hh],font_size=fs,changed_pixels=int(np.sum(a!=out)),preserved_palette_banks=16,plaque_width=w,blank_index_sha256=core.sha(blank.tobytes()))

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('jp',type=Path);p.add_argument('font',type=Path);p.add_argument('output',type=Path)
    p.add_argument('--preview',type=Path);a=p.parse_args()
    if not __debug__:raise RuntimeError('Do not run with -O')
    core.need(core.filehash(a.jp)==JP,'Exact original JP required')
    core.need(not a.output.exists(),'Output exists')
    if a.preview:core.need(not a.preview.exists(),'Preview exists')
    with a.jp.open('rb') as f:
        rr=core.records(f);raw=core.member(f,rr[old.ANM])
    idx=nis_index(raw);groups=scan(raw);pieces=clean_pieces(groups[9420][0][3])
    patched=bytearray(raw);ranges=[];res={}
    man=dict(version='P32K',source_iso_sha256=JP,background_method='independent blank support assembled only from original 9420 letter-free pieces; full native empty plaque not located',source_pieces=dict(group=9420,block_sha256=DONOR_SHA,left_xyxy=[0,0,42,45],center_xyxy=[184,58,195,103],right_xyxy=[183,58,231,103]),groups={},runtime_verified=False)
    for g,t in TEXTS.items():
        b=groups[g][0][3];nb,o,blank,v,q=render(b,t,pieces,a.font);res[g]=(o,blank,v)
        locs=[]
        for nm,off,z,src in groups[g]:
            assert src==b
            k=idx[nm][0]+off;patched[k:k+z]=nb;ranges.append((k,k+z));locs.append(dict(member=nm,offset=off,size=z))
        man['groups'][str(g)]=dict(text=t,canonical_lines=CANON.get(g,[]),term_status='canonical_supported' if g in CANON else 'historical_provisional',source_sha256=core.sha(b),target_sha256=core.sha(nb),locations=locs,delta=[[i,c] for i,c in enumerate(nb) if c!=b[i]],**q)
    last=0
    for k,z in sorted(ranges):
        assert last<=k and raw[last:k]==patched[last:k];last=z
    assert raw[last:]==patched[last:] and nis_index(patched)==idx and len(ranges)==19
    man.update(ANMPACK_source_sha256=core.sha(raw),ANMPACK_target_sha256=core.sha(patched),physical_occurrences=len(ranges))
    core.need(man['ANMPACK_target_sha256']==TARGET_ANM,'Render differs from audited P32K; check font and library versions')
    a.output.write_text(json.dumps(man,ensure_ascii=False,separators=(',',':')),encoding='utf8')
    if a.preview:
        sheet=Image.new('RGB',(1920,17*72),(36,36,40));d=ImageDraw.Draw(sheet)
        for i,(g,imgs) in enumerate(res.items()):
            for j,im in enumerate(imgs):
                x=j*640;y=i*72
                d.text((x+6,y+2),f'{g} '+['JP original','BASE VACIA P32K',TEXTS[g]][j],fill='white')
                im=Image.fromarray(im,'RGBA');sheet.paste(im,(x+6,y+19),im)
        sheet.save(a.preview)
    print(json.dumps({k:v for k,v in man.items() if k!='groups'},indent=2))
if __name__=='__main__':main()
