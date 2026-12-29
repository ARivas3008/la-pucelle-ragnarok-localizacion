#!/usr/bin/env python3
"""Translate just the Japanese text on the user's 256 x 256 SYS6 image.
Native FontB and SYS6 palette from user's JP ISO. No source assets bundled.
Run with fontb_p11.py from P29A/p27/dependencias on PYTHONPATH.
Uses lossless PNG; source WebP may already be lossy.
"""
from pathlib import Path
import hashlib, json, sys
import numpy as np
from PIL import Image
import fontb_p11 as F

# Rectangles are half-open; leave the frames, icons, stats and HP unchanged.
# White strings have individual UV slots with blank positions in between
# for numeric values, and are not joined or moved across each other.
LABELS=[
 ("属性効果","Ef. atrib.",(7,67,58,82),"dark",9),
 ("向き変更","Orientar",(201,30,251,45),"dark",202),
 ("地場の長さ：","Longitud:",(44,140,109,155),"white",46),
 ("マス","cas.",(117,140,141,155),"white",119),
 ("不浄点","Portal",(160,140,199,155),"white",162),
 ("あと","En",(44,156,68,170),"white",46),
 ("ターンで出現","turnos sale",(76,156,158,170),"white",78),
 ("闇の地場","Corr. osc.",(160,156,212,170),"white",162),
 ("少しこちらに興味を持っている","Tiene algo de interés",(5,172,160,187),"dark",6),
 ("仲間になるか迷っている","Duda si unirse al grupo",(5,190,160,205),"dark",6),
 ("仲間になりたそうだ","Parece querer unirse",(5,208,160,223),"dark",6),
 ("いやでも仲間になる気らしい","Quiere unirse sí o sí",(5,226,160,241),"dark",6),
]
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def bbox(a):
 ys,xs=np.where(a>0)
 return (int(xs.min()),int(ys.min()),int(xs.max()+1),int(ys.max()+1))
def native_chars(m):
 f,_,_,pix,c=F.prepare(m)
 def get(ch):
  if ch in F.MASKS:
   rows=F.MASKS[ch].split('/')
   a=np.array([[F.ALPHA[int(q,16)] for q in row.ljust(14,'0')] for row in rows],np.uint8)
  elif ch=='q':
   a=np.array(list(F.glyph(pix,c,f[F.idx(b'p')])),np.uint8).reshape(14,14)[:,::-1]
  else:
   a=np.array(list(F.glyph(pix,c,f[F.idx(ch.encode('ascii'))])),np.uint8).reshape(14,14)
   if not np.any(a):
    a=np.array(list(F.glyph(pix,c,f[F.idx(F.wide(ch))])),np.uint8).reshape(14,14)
    # Wide fallback has its normal baseline 1px below the narrow group.
    a=np.concatenate([a[1:],np.zeros((1,14),np.uint8)],axis=0)
  assert np.any(a),ch
  l,_,r,_=bbox(a)
  return a[:,l:r]
 return get
def line(s,get):
 parts=[]
 for i,ch in enumerate(s):
  if ch==' ':
   parts.append(np.zeros((14,3),np.uint8));continue
  if i and s[i-1]!=' ':parts.append(np.zeros((14,1),np.uint8))
  parts.append(get(ch))
 a=np.concatenate(parts,axis=1);x,y,r,b=bbox(a)
 return a[y:b,x:r]
def palette_render(g,pal,used,mode,bg):
 if mode=='white':
  # Palette entries used by Japanese white source only. Match alpha.
  # Break ties in favor of the brightest native shade.
  choices=pal[used];res=np.zeros(g.shape+(4,),np.uint8)
  for a in np.unique(g):
   if not a:continue
   ranks=np.abs(choices[:,3].astype(int)-int(a))*1000-choices[:,:3].astype(int).sum(1)
   res[g==a]=choices[int(np.argmin(ranks))]
  return res
 bg=bg.astype(np.float32);ink=np.array([41,33,17],np.float32)
 choices=pal[used];choices=choices[choices[:,3]==255]
 res=np.repeat(bg[:,None,:],g.shape[1],axis=1).copy()
 for yy in range(g.shape[0]):
  for xx in range(g.shape[1]):
   a=int(g[yy,xx])
   if a:
    target=bg[yy,:3]*(1-a/255)+ink*(a/255)
    e=np.sum((choices[:,:3].astype(np.float32)-target)**2,axis=1)
    res[yy,xx]=choices[np.argmin(e)]
 return res.astype(np.uint8)
def build(source,iso,out,report):
 m=F.extract(iso)
 assert tuple(F.sha(m[n]) for n in F.NAMES)==F.HASHES,'native FontB input hash'
 original=np.array(Image.open(source).convert('RGBA'));assert original.shape==(256,256,4)
 raw=m['sys6.txp'];assert len(raw)==66576
 ind=np.frombuffer(raw[1040:],np.uint8).reshape(32,16,8,16).transpose(0,2,1,3).reshape(256,256)
 pal=np.frombuffer(raw[16:1040],np.uint8).reshape(256,4)
 native=pal[ind];output=original.copy();allowed=np.zeros(original.shape[:2],bool)
 get=native_chars(m);rows=[]
 for jp,es,rect,mode,xstart in LABELS:
  x,y,r,b=rect;w=r-x;h=b-y
  g=line(es,get);old=ind[y:b,x:r];used=np.unique(old)
  # Keep native letter sizes when possible. If required, choose one
  # uniform proportional scale for the whole label (never stretch axes
  # independently). The slot's maximum width excludes numeric gaps.
  render_h=12 if mode=="white" else h
  scale=min(1,(r-xstart)/g.shape[1],render_h/g.shape[0])
  if scale<1:
   g=np.asarray(Image.fromarray(g).resize((max(1,int(g.shape[1]*scale)),max(1,int(g.shape[0]*scale))),Image.Resampling.LANCZOS))
  assert g.shape[1]<=r-xstart and g.shape[0]<=h
  if mode=="white":
   # Preserve the native alpha palette, with a mild contrast curve for
   # anti-aliased narrow Latin strokes at PSP texture resolution.
   g=np.where(g>=8,np.rint(255*(g.astype(np.float32)/255)**.72),0).astype(np.uint8)
  # Replace the background only in those pixels containing old lettering
  # or its lossy-WebP edge. Fill from blank user pixels within the same row.
  bg=[]
  if mode=='dark':
   for yy in range(y,b):
    if x>=200: xs=np.arange(202,252)
    else:xs=np.arange(6,160)
    mask=(native[yy,xs,:3].mean(1)>220)&(native[yy,xs,3]==255)
    vals=original[yy,xs[mask]]
    # only use pale clean pixel samples, avoiding compressed glyph edges
    vals=vals[(vals[:,:3].mean(1)>210)&(vals[:,3]==255)]
    if len(vals):bg.append(np.median(vals,axis=0).round().astype(np.uint8))
    else:bg.append(np.array([235,224,217,255],np.uint8))
   bg=np.array(bg)
   area=output[y:b,x:r]
   oldink=native[y:b,x:r,:3].mean(2)<220
   # 1 px around old ink is inside the JP-only editable rectangle.
   erase=oldink.copy()
   for dy in (-1,0,1):
    for dx in (-1,0,1):
     padded=np.pad(oldink,1)
     erase|=padded[1+dy:1+dy+h,1+dx:1+dx+w]
   area[erase]=np.repeat(bg[:,None,:],w,axis=1)[erase]
  else:
   area=output[y:b,x:r]
   area[area[:,:,3]!=0]=0
  yy=(142 if y==140 else 157)+(12-g.shape[0])//2 if mode=="white" else y+(h-g.shape[0])//2
  color=palette_render(g,pal,used,mode,bg[yy-y:yy-y+g.shape[0]] if mode=='dark' else None)
  dest=output[yy:yy+g.shape[0],xstart:xstart+g.shape[1]]
  dest[g>0]=color[g>0]
  allowed[y:b,x:r]=True
  rows.append(dict(jp=jp,es=es,rect=list(rect),ink=[xstart,yy,g.shape[1],g.shape[0]],scale=round(scale,4),native_palette_for_new_ink=True))
 diff=np.any(original!=output,axis=2)
 assert np.array_equal(original[~allowed],output[~allowed])
 assert np.array_equal(original[:30],output[:30]),"controller prompt"
 assert np.array_equal(original[37:67,:180],output[37:67,:180]),'statistics'
 assert np.array_equal(original[244:,:],output[244:,:]),'HP preserved per request'
 Image.fromarray(output,'RGBA').save(out)
 assert np.array_equal(np.asarray(Image.open(out).convert('RGBA')),output)
 q=dict(source_sha256=sha(source),output_sha256=sha(out),dimensions=[256,256],translated=rows,changed_pixels=int(diff.sum()),outside_rectangles_changed=int((diff&~allowed).sum()),alpha_and_rgba_preserved_outside=True,native_font_hashes=list(F.HASHES),output_is_rgba_png_not_indexed_txp=True,integration='not integrated; edited user image only')
 Path(report).write_text(json.dumps(q,ensure_ascii=False,indent=2)+'\n')
 print(json.dumps(q,ensure_ascii=False,indent=2))
if __name__=='__main__':build(*sys.argv[1:])
