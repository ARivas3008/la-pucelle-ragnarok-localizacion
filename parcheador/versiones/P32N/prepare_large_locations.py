"""P32N: regenerate the larger uniform-font plaques from exact original JP.
Usage: python prepare_large_locations.py original.iso NotoSerif-Bold.ttf delta.json
Requires P32J helpers. No commercial assets distributed.
"""
import argparse,hashlib,json,sys
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'P32J'))
import prepare_locations as j
TEXTS=dict(j.TEXTS)
TEXTS.update({9423:'Estómago del Diablo',9419:'Colina Chou-Fleur',9433:'Halo Angelical'})
CANON={9423:[63382],9419:[63434,63435],9433:[63440],9426:[63405,63438],9411:[63432,63433],9424:[63426],9420:[63393,63396,63397,63398]}
SOURCE='bf407acc05a543a506c59292af7fdbbfd81caaebd81e8f1a8aaae55f38de8f57'
TARGET='f57006a6d76a92fb042b5cef85d46ff6a5335e74cde66d5c8d9d88fc23f2b3f6'
sha=lambda b:hashlib.sha256(b).hexdigest()
def nearest(rgb,pal):
    return ((rgb[:,:,:3].astype(np.int32)[:,:,None,:]-pal[None,None,1:,:3].astype(np.int32))**2).sum(-1).argmin(-1).astype(np.uint8)+1
def glyph(t,font):
    f=ImageFont.truetype(str(font),104)
    b=f.getbbox(t)
    im=Image.new('L',(b[2]-b[0]+16,b[3]-b[1]+16))
    ImageDraw.Draw(im).text((8-b[0],8-b[1]),t,font=f,fill=255)
    im=im.crop(im.getbbox())
    return im.resize((round(im.width/4),round(im.height/4)),Image.Resampling.LANCZOS)
def render(b,t,font,left,mid,right):
    a,cl=j.pixels(b);pal,po,aw,ah=j.info(b);ts=j.tiles(b)
    assert j.encode(a)==b[po:]
    old=np.concatenate([a[y:y+h,x:x+w] for x,y,w,h in ts],axis=1)
    h,w=old.shape
    ink=glyph(t,font);width=36+3+ink.width+3+35
    assert h==45 and width<=w
    x0=(w-width)//2
    midw=width-71
    period=np.concatenate([mid,mid[:,::-1]],axis=1)
    support=np.concatenate([left,np.tile(period,(1,(midw+21)//22,1))[:,:midw],right],axis=1)
    blank=np.zeros((45,w),np.uint8)
    blank[:,x0:x0+width]=nearest(support,cl[0])
    f=ImageFont.truetype(str(font),104)
    box=f.getbbox(t,anchor='ls')
    hi=Image.new('L',(box[2]-box[0]+16,box[3]-box[1]+16))
    baseline=8-box[1]
    ImageDraw.Draw(hi).text((8-box[0],baseline),t,font=f,fill=255,anchor='ls')
    bounds=hi.getbbox()
    mask=Image.new('L',(w,45))
    mask.paste(ink,(x0+39,30-round((baseline-bounds[1])/4)))
    fill=np.asarray(mask);stroke=np.asarray(mask.filter(ImageFilter.MaxFilter(3)))
    shadow=np.zeros_like(stroke);shadow[1:,1:]=stroke[:-1,:-1]
    inkregion=(stroke>12)|(shadow>12)|(fill>12)
    allowed=np.zeros_like(blank,dtype=bool);allowed[3:40,x0+36:x0+width-35]=True
    assert not np.any(inkregion&~allowed)
    rgb=cl[0][blank][:,:,:3].astype(float)
    for layer,k in [(shadow,5),(stroke,1),(fill,15)]:
        f=layer[:,:,None].astype(float)/255
        rgb=rgb*(1-f)+cl[0,k,:3]*f
    v=blank.copy();q=nearest(rgb,cl[0]);v[inkregion]=q[inkregion]
    out=a.copy();region=np.zeros_like(a,dtype=bool);i=0
    for x,y,tw,th in ts:
        out[y:y+th,x:x+tw]=v[:,i:i+tw];region[y:y+th,x:x+tw]=True;i+=tw
    assert np.array_equal(out[~region],a[~region])
    nb=b[:po]+j.encode(out)
    assert len(nb)==len(b) and np.array_equal(j.pixels(nb)[0],out)
    return nb,dict(font_size=26,baseline=30,plaque_visible_width=width,native_max_width=w,plaque_start_x=x0,changed_pixels=int(np.sum(a!=out)),pixel_offset=po,tiles=ts)
def main():
    if not __debug__:raise RuntimeError('Do not use -O')
    p=argparse.ArgumentParser();p.add_argument('jp',type=Path);p.add_argument('font',type=Path);p.add_argument('out',type=Path);a=p.parse_args()
    assert j.core.filehash(a.jp)==j.JP and not a.out.exists()
    with a.jp.open('rb') as f:raw=j.core.member(f,j.core.records(f)[j.ANM])
    assert sha(raw)==SOURCE
    groups=j.scan(raw);idx=j.nis_index(raw);d,cl=j.pixels(groups[9420][0][3])
    left=cl[0][d[:45,:36]];mid=cl[0][d[58:103,184:195]];right=cl[0][d[58:103,196:231]]
    out=bytearray(raw);ranges=[];rows={}
    for g,t in TEXTS.items():
        b=groups[g][0][3];nb,q=render(b,t,a.font,left,mid,right);locs=[]
        for nm,o,z,src in groups[g]:
            assert src==b
            x=idx[nm][0]+o;out[x:x+z]=nb;ranges.append((x,x+z));locs.append(dict(member=nm,offset=o,size=z))
        rows[str(g)]=dict(text=t,canonical_lines=CANON.get(g,[]),term_status='canonical_supported' if g in CANON else 'historical_provisional',source_sha256=sha(b),target_sha256=sha(nb),locations=locs,delta=[[i,c] for i,c in enumerate(nb) if c!=b[i]],**q)
    last=0
    for x,z in sorted(ranges):
        assert last<=x and raw[last:x]==out[last:x];last=z
    assert raw[last:]==out[last:] and j.nis_index(out)==idx and len(ranges)==19 and sha(out)==TARGET
    a.out.write_text(json.dumps(dict(version='P32N',source_iso_sha256=j.JP,shared_font_size=26,baseline=30,groups=rows,ANMPACK_source_sha256=SOURCE,ANMPACK_target_sha256=TARGET,physical_occurrences=19,runtime_verified=False),ensure_ascii=False,separators=(',',':')),encoding='utf8')
if __name__=='__main__':main()
