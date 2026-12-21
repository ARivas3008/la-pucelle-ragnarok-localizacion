#!/usr/bin/env python3
"""Diagnostic of exact UV rectangles and destination dimensions, not PPSSPP."""
from pathlib import Path
import sys,json
import numpy as np
from PIL import Image,ImageDraw
import build_au as B
base,qa,out=map(Path,sys.argv[1:])
elf=B.F.member(base,'PSP_GAME/SYSDIR/EBOOT.BIN')
# Native palette and pixels. Compare geometry only; game tint and
# interpolation are not simulated.
tex=B.N.N.unpack(elf[860756:860756+32848],256,256,80)
pal=np.frombuffer(elf[860756+16:860756+80],np.uint8).reshape(16,4)
src=Image.fromarray(pal[tex], 'RGBA')
q=json.loads(qa.read_text());rs={r['call']:r for r in q['hud']['draw_routes']}
canvas=Image.new('RGB',(930,690),'#10131a');d=ImageDraw.Draw(canvas)
d.text((24,15),'P32AT / P32AU - diagnostico UV (no es una captura PPSSPP)',fill='white')
d.text((250,56),'P32AT',fill='white');d.text((565,56),'P32AU',fill='white')
for i,(call,label) in enumerate([(337296,'Bloque izquierdo'),(337372,'Bloque derecho'),(337536,'Movimiento'),(337660,'Salto')]):
 r=rs[call]; y=[85,425,565,625][i]; d.text((24,y+5),label,fill='white')
 for col,key in [(250,'before'),(565,'after')]:
  x0,y0,w,h=r[key+'_uv'];dw,dh=r[key+'_dest']
  mask=src.crop((x0,y0,x0+w,y0+h)).resize((dw,dh),Image.Resampling.NEAREST).resize((dw*4,dh*4),Image.Resampling.NEAREST)
  d.rectangle((col-4,y-4,col+dw*4+3,y+dh*4+3),fill='#252c37')
  canvas.paste(mask,(col,y),mask)
  d.text((col+dw*4+12,y+4),f'{w} -> {dw} px',fill='white')
canvas.save(out)
