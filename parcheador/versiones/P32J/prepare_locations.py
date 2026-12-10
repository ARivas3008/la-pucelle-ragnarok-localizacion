"""P32J: generate 17 native 4bpp location plaques from the authentic JP ISO.
Requires NumPy/Pillow and NotoSerif-Bold.ttf. Run without -O.
Does not distribute original texture data. Apply via apply_locations.py.
"""
import argparse
import hashlib
import json
import struct as s
import sys
from pathlib import Path
from collections import defaultdict
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'P32H'))
import build_p32h as core
from build_combined import nis_index
JP='304b5dc4c51b06abed312c2215215a55ec20326dea4adfd960f913790fd1dfc1'
ANM='PSP_GAME/USRDIR/ANMPACK.DAT'
TEXTS={9401:'Casa de Angélique',9402:'Ciudad deshabitada',9404:'Las tinieblas del corazón de Éclair',9408:'Habitación de Hermes',9411:'Aldea Cuscús',9412:'Monte Champignon',9413:'Castillo de Cresson',9415:'Patio del castillo de Cresson',9419:'Colina Choux-Fleurs',9420:'Monte Tarte',9422:'Bosque Meunière',9423:'Panza del Diablo',9424:'Cueva de las Ruinas',9425:'Biblioteca Real',9426:'Puerto Mayonesa',9432:'Fortaleza subterránea de Montblanc',9433:'Puerta Angelical'}

def info(b):
    pal=s.unpack_from('<I',b,56)[0];desc=s.unpack_from('<I',b,40)[0];po,w,h=s.unpack_from('<IHH',b,desc)
    assert w>0 and h>0 and w%32==0 and h%8==0 and po+w*h//2==len(b) and pal+1024==po
    return pal,po,w,h

def pixels(b):
    pal,po,w,h=info(b)
    d=np.frombuffer(b[po:],np.uint8).reshape(h//8,w//32,8,16).transpose(0,2,1,3).reshape(h,w//2)
    return np.stack((d&15,d>>4),axis=-1).reshape(h,w),np.frombuffer(b[pal:pal+1024],np.uint8).reshape(16,16,4)

def encode(a):
    h,w=a.shape
    return (a[:,::2]|(a[:,1::2]<<4)).reshape(h//8,8,w//32,16).transpose(0,2,1,3).tobytes()

def scan(raw):
    groups=defaultdict(list)
    for nm,(base,length) in nis_index(raw).items():
        r=raw[base:base+length];ar=np.frombuffer(r[:len(r)//4*4],dtype='<u4')
        for j in np.where(((ar[1::4]&65535)>=9400)&((ar[1::4]&65535)<=9439))[0]:
            o=int(j)*16;z,g=s.unpack_from('<IH',r,o)
            if z<1000 or o+z>len(r):continue
            b=r[o:o+z]
            try:info(b)
            except (AssertionError,s.error):continue
            groups[g].append((nm,o,z,b))
    assert set(groups)==set(TEXTS) and sum(map(len,groups.values()))==19
    return groups

def tiles(b):
    p,q=s.unpack_from('<II',b,44)
    cs=[s.unpack_from('<4H',b,i+8) for i in range(p,q,16)]
    cs=[c for c in cs if c[2] and c[3]==45]
    left=next(c for c in cs if c[:2]==(0,0))
    ts=list(reversed(cs[:cs.index(left)+1]));a,_=pixels(b)
    assert len(ts) in (2,3)
    for x,y,w,h in ts:assert x+w<=a.shape[1] and y+h<=a.shape[0]
    return ts

def render(b,t,donor,font):
    a,cl=pixels(b);pal,po,_,_=info(b);ts=tiles(b);assert encode(a)==b[po:]
    old=np.concatenate([a[y:y+h,x:x+w] for x,y,w,h in ts],axis=1);h,w=old.shape
    mask=np.zeros_like(old,dtype=bool)
    mask[7:38,19:w-19]=True;mask[7:9,:36]=False;mask[35:38,w-36:]=False
    mask &= old!=0
    colors=cl[0].astype(np.int32)
    donor_indices=((donor[:,:,:3].astype(np.int32)[:,:,None,:]-colors[None,None,1:,:3])**2).sum(-1).argmin(-1).astype(np.uint8)+1
    tile=np.concatenate((donor_indices,donor_indices[:,::-1]),axis=1)
    pattern=np.tile(tile,(1,(w+tile.shape[1]-1)//tile.shape[1]))[:,:w]
    clean=old.copy();clean[7:38,19:w-19]=pattern[:,19:w-19];clean[~mask]=old[~mask]
    for fs in range(33,9,-1):
        f=ImageFont.truetype(str(font),fs*4);bb=f.getbbox(t)
        ink=Image.new('L',(bb[2]-bb[0]+16,bb[3]-bb[1]+16))
        ImageDraw.Draw(ink).text((8-bb[0],8-bb[1]),t,font=f,fill=255)
        ink=ink.crop(ink.getbbox());ink=ink.resize((max(1,round(ink.width/4)),max(1,round(ink.height/4))),Image.Resampling.LANCZOS)
        if ink.width<=w-86 and ink.height<=23:break
    else:raise ValueError(t)
    layer=Image.new('L',(w,h));layer.paste(ink,((w-ink.width)//2,(h-ink.height)//2))
    m=np.array(layer);stroke=np.array(layer.filter(ImageFilter.MaxFilter(5)))
    shadow=np.zeros_like(m);shadow[1:,1:]=stroke[:-1,:-1]
    assert not np.any((stroke>0)&~mask) and not np.any((shadow>0)&~mask)
    rgb=colors[clean][:,:,:3].astype(float)
    for alpha,k in [(shadow,5),(stroke,1),(m,15)]:
        f=alpha[:,:,None].astype(float)/255;rgb=rgb*(1-f)+colors[k,:3]*f
    q=((rgb[:,:,None,:]-colors[None,None,1:,:3])**2).sum(-1).argmin(-1).astype(np.uint8)+1
    v=clean.copy();v[mask]=q[mask];out=a.copy();allowed=np.zeros_like(a,dtype=bool);i=0
    for x,y,ww,hh in ts:
        out[y:y+hh,x:x+ww]=v[:,i:i+ww];allowed[y:y+hh,x:x+ww]=mask[:,i:i+ww];i+=ww
    assert np.array_equal(out[~allowed],a[~allowed])
    nb=b[:po]+encode(out);assert len(nb)==len(b) and np.array_equal(pixels(nb)[0],out)
    return nb,cl[0][old],cl[0][v],dict(tiles=ts,pixel_offset=po,atlas=list(a.shape[::-1]),font_size=fs,changed_pixels=int(np.sum(a!=out)),preserved_palette_banks=16,plaque_width=w)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('jp',type=Path);p.add_argument('font',type=Path);p.add_argument('output',type=Path)
    p.add_argument('--preview',type=Path)
    args=p.parse_args()
    if not __debug__:raise RuntimeError('Do not run with -O')
    core.need(core.filehash(args.jp)==JP,'Exact JP original required')
    core.need(not args.output.exists(),'Output exists')
    with args.jp.open('rb') as f:
        rr=core.records(f);raw=core.member(f,rr[ANM])
    idx=nis_index(raw);groups=scan(raw)
    don,dp=pixels(groups[9420][0][3]);donor=dp[0][don[65:96,186:195]]
    res={};patched=bytearray(raw);ranges=[]
    man=dict(scope='17 location plaques, lab candidate; no runtime verification',source_iso_sha256=JP,groups={},background_method='native strip 9420; mirrored repeat, palette remap; not recovered full clean template')
    for g,t in TEXTS.items():
        b=groups[g][0][3];nb,o,v,q=render(b,t,donor,args.font);res[g]=(o,v);locs=[]
        for nm,off,z,src in groups[g]:
            assert src==b
            a=idx[nm][0]+off;patched[a:a+z]=nb;ranges.append((a,a+z));locs.append(dict(member=nm,offset=off,size=z))
        man['groups'][str(g)]=dict(text=t,source_sha256=core.sha(b),target_sha256=core.sha(nb),locations=locs,delta=[[i,c] for i,c in enumerate(nb) if c!=b[i]],**q)
    last=0
    for a,z in sorted(ranges):
        assert last<=a and raw[last:a]==patched[last:a];last=z
    assert raw[last:]==patched[last:] and nis_index(patched)==idx
    man.update(ANMPACK_source_sha256=core.sha(raw),ANMPACK_target_sha256=core.sha(patched),physical_occurrences=len(ranges))
    args.output.write_text(json.dumps(man,ensure_ascii=False,separators=(',',':')),encoding='utf8')
    if args.preview:
        sheet=Image.new('RGB',(1500,17*78),(34,34,38));d=ImageDraw.Draw(sheet)
        for i,(g,(o,v)) in enumerate(res.items()):
            d.text((8,i*78+3),f'{g} JP',fill='white');d.text((755,i*78+3),f'{g} ES — {TEXTS[g]}',fill='white')
            for x,img in [(8,o),(755,v)]:
                im=Image.fromarray(img,'RGBA');sheet.paste(im,(x,i*78+20),im)
        sheet.save(args.preview)
    print(json.dumps({k:v for k,v in man.items() if k!='groups'},indent=2))
if __name__=='__main__':main()
