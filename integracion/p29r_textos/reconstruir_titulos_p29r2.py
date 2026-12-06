"""Reconstruct P29R2 chapter title candidates, from authenticated JP TXP only.
Uses historical P27G title manifest (read from QA JSON). Requires numpy, Pillow, opencv.
Approximate background inpainting; output is not historical P27G identical.
"""
import argparse, hashlib, json
from pathlib import Path
import numpy as np, cv2
from PIL import Image,ImageDraw,ImageFont
import struct
def sha(b):return hashlib.sha256(b).hexdigest()
def decode(b):
    w,h=struct.unpack_from('<HH',b)
    if (w,h)!=(480,170) or len(b)!=40880:raise ValueError('TXP dimensions')
    pal=np.frombuffer(b[16:80],dtype=np.uint8).reshape(16,4)
    a=np.frombuffer(b[80:],dtype=np.uint8).reshape(h,w//2)
    px=np.empty((h,w),np.uint8);px[:,::2]=a&15;px[:,1::2]=a>>4
    return px,pal
def render(b,heading,text,fontpath):
    a,pal=decode(b);rgb=pal[a][:,:,:3].copy();red=pal[0,0]<70
    mask=np.zeros(a.shape,np.uint8)
    for x1,y1,x2,y2 in [(170,39,310,68),(70,84,410,119)]:
        q=a[y1:y2,x1:x2]
        mask[y1:y2,x1:x2]=np.isin(q,[4,9,15] if red else [0,1,2,3]).astype(np.uint8)*255
    mask=cv2.dilate(mask,np.ones((3,3),np.uint8))
    clean=cv2.inpaint(rgb,mask,3,cv2.INPAINT_TELEA)
    canvas=Image.new('L',(480*3,170*3));draw=ImageDraw.Draw(canvas)
    for txt,cy,sz in [(heading,54,23),('«'+text+'»',101,24)]:
        while True:
            f=ImageFont.truetype(str(fontpath),sz*3);bb=draw.textbbox((0,0),txt,font=f)
            if bb[2]-bb[0]<=400*3 or sz<=12:break
            sz-=1
        draw.text(((480*3-(bb[2]-bb[0]))//2-bb[0],cy*3-(bb[3]-bb[1])//2-bb[1]),txt,font=f,fill=255)
    m=np.asarray(canvas.resize((480,170),Image.Resampling.LANCZOS),np.float32)/255
    if red:
        outline=cv2.dilate(m,np.ones((3,3),np.uint8))
        clean=np.rint(clean*(1-outline[...,None])+pal[15,:3]*outline[...,None]).astype('u1')
    out=np.rint(clean*(1-m[...,None])+pal[4 if red else 0,:3]*m[...,None]).astype('u1')
    changed=(mask>0)|(m>0)
    if red:changed|=outline>0
    idx=np.argmin(np.sum((out[changed,None,:].astype('int32')-pal[None,:,:3].astype('int32'))**2,axis=2),axis=1)
    dst=a.copy();dst[changed]=idx
    return b[:80]+(dst[:,::2]|dst[:,1::2]<<4).tobytes()
def main():
    p=argparse.ArgumentParser()
    p.add_argument('original',type=Path);p.add_argument('out',type=Path);p.add_argument('font',type=Path)
    p.add_argument('--manifest',type=Path,required=True)
    a=p.parse_args();j=json.loads(a.manifest.read_text(encoding='utf8'))
    rows=j.get('P27G_titles',j.get('p27g',{}).get('titles'))
    if not rows:raise ValueError('missing title manifest')
    a.out.mkdir(parents=True,exist_ok=False);qa={}
    for n,r in rows.items():
        q=a.original/n
        if not q.exists():qa[n]={'status':'missing'};continue
        b=q.read_bytes()
        if sha(b)!=r['source_sha256']:raise ValueError('source mismatch '+n)
        z=render(b,r['heading'],r['es'],a.font)
        if len(z)!=len(b) or z[:80]!=b[:80]:raise ValueError('TXP palette regression')
        (a.out/n).write_bytes(z);qa[n]={'source_sha256':sha(b),'target_sha256':sha(z),'static_only':True}
    (a.out/'qa.json').write_text(json.dumps(qa,indent=2),encoding='utf8')
if __name__=='__main__':main()
