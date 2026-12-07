"""P29A: balanced glyphs + proportional TALK. Exact P27G source; no text edits."""
from pathlib import Path
import sys,csv,json,struct,hashlib,collections,shutil,subprocess
import numpy as np
from PIL import Image,ImageDraw,ImageFont
P=Path(__file__).resolve().parent;sys.path[:0]=[str(P/'p27/dependencias'),str(P/'p27')]
import fontb_p11 as m,talk_p15 as t,reflow_safe as rr
import types
b=types.ModuleType("iso_helpers");b.__dict__.update(m=m,r=t,struct=struct,shutil=shutil,hashlib=hashlib)
code=(P/"p27/dependencias/reconstruir_p15.py").read_text();exec(code[code.index("def iso_records("):code.index("if __name__==")],b.__dict__)
manifest=json.load(open(P/'p27/patcher/manifest.json'));base=P/'p27'/manifest[0]['target'];original=P/'original.iso';donor=P/'p22/JP_ES_P22_EXPERIMENTAL.iso'
assert m.filehash(base)==manifest[0]['target_sha256'] and m.filehash(original)==m.JP_SHA and m.filehash(donor)=='94568c9f7413f15e287342a44f17fa8dde260d9247c239f7fbf220c3668bf670'
rows=[r for r in csv.DictReader(open(P.parent/'P29_tipografia/metricas_reales.csv',encoding='utf-8-sig')) if r['package']=='ISO'];assert len(rows)==114
elf=bytearray(m.member(base,'PSP_GAME/SYSDIR/EBOOT.BIN'));oldelf=bytes(elf)
oldmem=m.extract(base);f,ft,raw,pix,clut=m.prepare(oldmem);df,dt,dr,dp,dc=m.prepare(m.extract(donor))
# A conservative policy: restore broad letters from P22 (same native JP font),
# leave punctuation and user masks alone; modestly increase e/o/a, reduce digit widths.
# Space between letters adjusted individually, not arbitrary per-pair byte rewriting.
wide_donor={'m':11,'w':11,'M':11,'W':12}
resize={'a':8,'e':8,'o':8,**{x:9 for x in '023456789'}}
# Native artwork of Spanish glyphs is protected; use the SAME advance for their base vowel where possible.
# Optical target: one pixel between most regular glyphs, two after thin i/l/j and broad letters.
tight=set('abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ')-set('ilIjmwMW')
metric={};newglyphs={};journal=[];origpix=[p[:] for p in pix]
def bounds(g):
 a=np.frombuffer(g,np.uint8).reshape(14,14);ys,xs=np.where(a>0)
 return (int(xs.min()),int(xs.max()-xs.min()+1)) if xs.size else (0,0)
def scale(g,width):
 a=np.frombuffer(g,np.uint8).reshape(14,14);left,w=bounds(g);assert w and width<=14
 im=Image.fromarray(a[:,left:left+w]);a=np.asarray(im.resize((width,14),Image.Resampling.LANCZOS));a=np.array(a);a[a<17]=0
 # quantize to engine's 16 alpha values; x starts at 0 (metric matches)
 lut=np.array(m.ALPHA);a=lut[np.abs(a.astype(int)[...,None]-lut).argmin(-1)].astype('uint8');out=np.zeros((14,14),np.uint8);out[:,:width]=a
 return out.tobytes()
for row in rows:
 code=bytes.fromhex(row['code']);c=row['char'];gid=f[m.idx(code)];off=int(row['offset']);assert gid==int(row['gid']);old=m.glyph(pix,clut,gid);left,w=bounds(old);assert (left,w)==(int(row['ink_left']),int(row['ink_width']));assert elf[off:off+2]==bytes((int(row['metric_left']),int(row['advance'])))
 new=old
 if c in wide_donor:new=scale(m.glyph(dp,dc,df[m.idx(code)]),wide_donor[c])
 elif c in resize:new=scale(old,resize[c])
 nl,nw=bounds(new)
 advance=int(row['advance'])
 if c in wide_donor:advance=nw+1
 elif c in resize or c in tight:advance=nw+1
 # Match manual accent advance to corresponding base; only if safe (no negative clearance).
 if c in 'áéóúñüÁÉÓÚÑÜ':
  import unicodedata
  bc=unicodedata.normalize('NFD',c)[0];adv=next((x['after'][1] for x in journal if x['char']==bc),advance);advance=max(nw+1,adv)
 # Preserve punctuation, special glyphs, thin letters and space exactly.
 if new!=old:
  assert gid not in newglyphs or newglyphs[gid]==new
  newglyphs[gid]=new
 elf[off:off+2]=bytes((nl,advance));metric[code]=advance
 journal.append(dict(char=c,code=code.hex(),gid=gid,offset=off,before=[left,int(row['advance'])],after=[nl,advance],ink_before=w,ink_after=nw,old_sha=m.sha(old),new_sha=m.sha(new)))
assert all(elf[i]==v or i in {j['offset']+k for j in journal for k in (0,1)} for i,v in enumerate(oldelf))
# If any glyph has alternate code, ensure any explicit metric is coherent.
for j in journal:
 if j['gid'] in newglyphs:assert j['new_sha']==m.sha(newglyphs[j['gid']])
# Preflight reflow for ALL 21 TALK resources; permit only safe P23-style reductions.
stats={};orig_lz=m.member(original,'PSP_GAME/USRDIR/START_JP.LZS');orig_sp=t.nis_members(m.member(original,'PSP_GAME/USRDIR/SCRIPTPACK.DAT'))
errors=[]
def talk(label,raw,orig):
 new,q,ex=rr.reflow(raw,orig,metric,320);q['normal']=q['choices']=q['plain']=q['over320']=q['over64']=0
 for a,z,e,c in t.parse_talk(new)[3]:
  q['choices' if c else 'normal']+=1
  if not c and rr.plain(new[a:z]):
   q['plain']+=1;w=rr.width(new[a:z],metric);q['over320']+=w>320;q['over64']+=z-a>64
   if w>320 or z-a>64:errors.append([label,e,w,z-a,new[a:z].hex()])
 stats[label]=q;assert len(new)<=286072 or label.startswith('DLC');return new
# Font patch for five exact sources, preserve all non-target pixels, palette and tables.
def font_change(mem):
 ff,tt,rrr,pp,cc=m.prepare(mem);assert ff==f
 allowed=[set(),set()]
 for gid,ng in newglyphs.items():
  assert m.glyph(pp,cc,gid)==m.glyph(origpix,clut,gid)
  pg,pos=m.loc(gid);allowed[pg].update(pos)
  for k,v in zip(pos,ng):pp[pg][k]=cc[pg].index(v)
 out={}
 for i,n in enumerate(m.NAMES[2:]):
  nraw=m.pack(rrr[i],pp[i]);assert nraw[:1040]==rrr[i][:1040] and m.unpack(nraw)==pp[i]
  old=m.unpack(rrr[i]);assert all(x==y or k in allowed[i] for k,(x,y) in enumerate(zip(old,pp[i])))
  if nraw!=rrr[i]:out[n]=nraw
 return out
subprocess.run(['g++','-O3','-std=c++17',str(P/'p27/dependencias/pack.cpp'),'-o',str(P/'pack')],check=True)
def start(label,lz,olz):
 raw=m.decompress(lz);mem=t.start_members(raw);om=t.start_members(m.decompress(olz));ch=font_change(mem)
 for n,v in mem.items():
  if n.startswith('talk'):ch[n]=talk(label+'/'+n,v,om[n])
 out=t.pack_start(label,mem,raw,lz,ch,P);assert t.start_members(m.decompress(out))=={k:t.padn(ch.get(k,v),16) for k,v in mem.items()};return out
newlz=start('ISO_START',m.member(base,'PSP_GAME/USRDIR/START_JP.LZS'),orig_lz)
sp=m.member(base,'PSP_GAME/USRDIR/SCRIPTPACK.DAT');sm=t.nis_members(sp);ch={n:talk('ISO/'+n,v,orig_sp[n]) for n,v in sm.items() if n.startswith('talk')};newsp=t.nis_repack(sp,ch);assert t.nis_members(newsp)=={**sm,**ch}
(P/'DLC').mkdir(exist_ok=True)
for i in range(4):
 n=f'DL_JP_{i:02}.EDAT';ed=(P/'p27'/n).read_bytes();assert m.sha(ed)==manifest[i+1]['target_sha256'];oed=(P/'original_dlc'/n).read_bytes();mm=t.nis_members(ed);om=t.nis_members(oed);k,lz=next(iter(mm.items()));new=start(f'DLC{i}',lz,om[k]);out=t.nis_repack(ed,{k:new});assert t.nis_members(out)=={k:new};(P/'DLC'/n).write_bytes(out)
print('reflow',len(stats),'over',len(errors),flush=True);(P/'overflow.json').write_text(json.dumps(errors));assert not errors,'new layout overflow'
stage=P/'stage.iso';shutil.copyfile(base,stage);d=b.iso_records(stage)
with stage.open('r+b') as g:
 a,n,_=d['PSP_GAME/SYSDIR/EBOOT.BIN'];assert n==len(elf);g.seek(a*2048);g.write(elf)
iso=P/'P29A.iso';result=b.build_iso(stage,iso,{'START_JP.LZS':newlz,'SCRIPTPACK.DAT':newsp});stage.unlink()
for n in d:
 if n not in ('PSP_GAME/SYSDIR/EBOOT.BIN','PSP_GAME/USRDIR/START_JP.LZS','PSP_GAME/USRDIR/SCRIPTPACK.DAT'):assert m.member(iso,n)==m.member(base,n)
assert m.member(iso,'PSP_GAME/SYSDIR/EBOOT.BIN')==elf
# render actual pixel tiles at 4x, not a screenshot of the game
actual=m.extract(iso);nf,nt,nr,npix,ncl=m.prepare(actual);assert nf==f and nt==ft
words=['remedio','peleles','miedo','dijo','momento','iglesia','W M w m','0123456789','¡Qué rabia!','... , .']
canvas=Image.new('RGB',(1100,100+len(words)*92),'#f1e9db');draw=ImageDraw.Draw(canvas);font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',20)
draw.text((15,10),'Comparación a 4× · glifos y avances reales (simulación de composición)',font=font,fill='black');draw.text((15,48),'P27G',font=font,fill='black');draw.text((560,48),'P29A',font=font,fill='black')
oldmetric={j['char']:j['before'][1] for j in journal};newmetric={j['char']:j['after'][1] for j in journal};mapping={j['char']:j for j in journal};mapping[' ']=mapping['espacio'];oldmetric[' ']=6;newmetric[' ']=6
for i,w in enumerate(words):
 for x,px,cl,metrics in [(15,origpix,clut,oldmetric),(560,npix,ncl,newmetric)]:
  for c in w:
   if c not in mapping:continue
   g=m.glyph(px,cl,mapping[c]['gid']);l,ww=bounds(g);a=np.frombuffer(g,np.uint8).reshape(14,14)
   if ww:
    mask=Image.fromarray(a[:,l:l+ww]).resize((ww*4,56),Image.Resampling.NEAREST);canvas.paste((20,20,20),(x,85+i*92),mask)
   x+=metrics[c]*4
canvas.save(P/'P29A_comparacion_glifos.png')
q=dict(base_sha256=manifest[0]['target_sha256'],iso=result,dlc={p.name:m.filehash(p) for p in (P/'DLC').glob('*.EDAT')},glyphs_changed=len(newglyphs),metrics_changed=sum(x['before']!=x['after'] for x in journal),journal=journal,talk=stats,totals=dict(sum((collections.Counter(x) for x in stats.values()),collections.Counter())),runtime_verified=False,limits=['Sin kerning contextual: ajustes por glifo, no parejas.','No corrige SCRIPT ni otras rutas de renderizado.','Se preserva texto, controles, signos manuales y fuentes especiales.'])
(P/'QA_P29A.json').write_text(json.dumps(q,ensure_ascii=False,indent=2));print('OK',result, q['totals'],flush=True)
