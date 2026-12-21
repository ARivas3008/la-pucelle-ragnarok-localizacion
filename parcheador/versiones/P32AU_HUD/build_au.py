#!/usr/bin/env python3
"""P32AU: verified atlas UV/destination geometry, terminology and selectors.
Only authenticated user-provided JP and P32AT inputs. No game assets shipped in code."""
from pathlib import Path
import sys,struct,json,collections,shutil,subprocess,re
import numpy as np
from PIL import Image
V=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(V/'P32AT_NATIVE'))
import native_restore as N
A=N.A;b=A.b;F=b.font;a=A.a;aq=A.aq;t=A.t;I=A.I
AT='b9b16c183986f9aeac1939e9d0c49104727230369e0754179161bf0e3afaa293'
JP='304b5dc4c51b06abed312c2215215a55ec20326dea4adfd960f913790fd1dfc1'
def req(x,msg):b.require(x,msg)
def u32(e,o):return struct.unpack_from('<I',e,o)[0]
def li(r,n):return I(9,r,'zero',n)
# call, actual source constants x/y/w/h, destination width/height, target box
# Each instruction preimage verified; t3 is UV X, stack words 0/4/8
# are UV Y/W/H, and t1/t2 are the screen W/H. No unrelated calls touched.
# Columns: call, y immediate site, w site, h site, dw site, dh site,
# source x,y,w,h; old dw,dh; row x,y,w,h; corrected dw,dh.
ROWS=[
(148268,148200,148208,148216,148260,148264,-1,129,36,12,22,10,0,130,25,10,22,10),
(148344,148276,148284,148292,148336,148340,-1,189,43,12,26,10,0,190,34,10,26,10),
(302188,302120,302128,302136,302180,302184,-1,129,25,11,12,10,0,130,25,10,12,10),
(302296,302228,302236,302244,302288,302292,-1,139,26,11,12,10,0,140,25,10,12,10),
(303564,303496,303504,303512,303556,303560,-1,129,36,12,22,10,0,130,25,10,17,10),
(303672,303604,303612,303620,303664,303668,-1,139,26,12,15,10,0,140,25,10,15,10),
(304412,304344,304352,304360,304404,304408,-1,129,36,12,22,10,0,130,25,10,17,10),
(304520,304452,304460,304468,304512,304516,-1,139,26,12,15,10,0,140,25,10,15,10),
(308492,308424,308432,308440,308484,308488,-1,189,36,12,20,10,0,190,34,10,20,10),
(308568,308500,308508,308516,308560,308564,-1,129,36,12,22,10,0,130,25,10,19,10),
(308644,308576,308584,308592,308636,308640,-1,149,26,12,15,10,0,150,21,10,15,10),
(329224,329156,329164,329172,329216,329220,-1,129,36,12,22,10,0,130,25,10,22,10),
(329712,329640,329648,329656,329704,329708,-1,129,36,21,22,19,0,130,25,20,22,19),
(329792,329720,329728,329736,329784,329788,-1,159,38,32,23,30,0,160,30,30,24,30),
(329872,329800,329808,329816,329864,329868,47,129,36,11,20,9,48,130,27,9,22,9),
(329952,329880,329888,329896,329944,329948,-1,148,26,12,16,10,0,150,21,10,17,10),
(330032,329960,329968,329976,330024,330028,47,159,36,32,20,30,48,160,30,30,23,30),
(334904,334832,334840,334848,334896,334900,-1,139,44,21,27,19,0,140,25,20,24,19),
(335748,335676,335684,335692,335740,335744,-1,139,44,21,27,19,0,140,25,20,24,19),
(337296,337224,337232,337240,337288,337292,-1,129,44,82,27,80,0,130,34,80,27,80),
(337372,337304,337312,337320,337364,337368,47,159,36,32,20,30,48,160,30,30,23,30),
(337536,337468,337476,337484,337528,337532,47,129,36,11,20,9,48,130,27,9,21,9),
(337660,337592,337600,337608,337652,337656,47,139,23,11,17,9,48,140,23,9,18,9),
(339304,339236,339244,339252,339296,339300,-1,129,36,12,22,10,0,130,25,10,22,10),
(339380,339312,339320,339328,339372,339376,-1,189,43,12,26,10,0,190,34,10,26,10),
(516176,516108,516116,516124,516168,516172,-1,139,26,12,15,10,0,140,25,10,15,10),
(540372,540304,540312,540320,540364,540368,-1,148,27,12,17,10,0,150,21,10,17,10),
(567612,567540,567548,567556,567604,567608,-1,189,36,12,20,10,0,190,34,10,20,10),
(567692,567620,567628,567636,567684,567688,-1,129,36,12,22,10,0,130,25,10,22,10),
(567772,567700,567708,567716,567764,567768,-1,149,26,12,15,10,0,150,21,10,15,10),
(576960,576892,576900,576908,576952,576956,-1,129,36,12,22,10,0,130,25,10,22,10),
]
# Specific horizontal placement within the existing panel. Left numeric
# anchor +72/66 (last digit 8 px); right label starts at +82/+76.
# Six ordinary digits in right column start at +106/+100 respectively.
X=[(337344,'s3',84,82),(330008 and 330004,'s5',78,76),(337508,'s3',76,74)]
# Correct the exact x instruction at 330004 after validating disassembly.
X[1]=(330004,'s5',78,76)
def hud(e):
 orig=bytes(e);j=[];geo=[];at=860756
 tex=N.N.unpack(orig[at:at+32848],256,256,80)
 def write(p,old,new,why):
  req(u32(e,p)==old,f'preimage {p} {why} {u32(e,p):08x} != {old:08x}')
  if old!=new:struct.pack_into('<I',e,p,new);j.append(dict(offset=p,old=f'{old:08x}',new=f'{new:08x}',kind=why))
 for call,yp,wp,hp,dwp,dhp,x,y,w,h,dw,dh,nx,ny,nw,nh,ndw,ndh in ROWS:
  req(u32(e,call)==A.J(102420,True),'draw call')
  for p,r,old,new in ((call+4,'t3',x,nx),(yp,'v0',y,ny),(wp,'v0',w,nw),(hp,'v0',h,nh),(dwp,'t1',dw,ndw),(dhp,'t2',dh,ndh)):
   if p==308484:
    req(old==new==20 and u32(e,p)==0x00e04821,'dynamic width preimage');continue
   write(p,li(r,old),li(r,new),'HUD UV and destination')
  region=tex[ny:ny+nh,nx:nx+nw]
  # All intended native label cells inside fixed crop. Ignore decorative
  # neighboring rows outside requested stat sequence.
  req(region.size and np.any(region),'empty label')
  fw=max(np.where(region!=0)[1])+1
  req(fw<=nw,'ink outside crop')
  # For each included 9-row label validate the entire original row.
  for yy in range(ny,ny+nh,10):
   # no graphic edits: bounds derived from actual indexed atlas cells
   r=tex[yy:yy+9,nx:48 if nx==0 else 88]
   req(not np.any(r[:,nw:]),f'cropped HUD glyph {call} y{yy}')
  geo.append(dict(call=call,before_uv=[x,y,w,h],after_uv=[nx,ny,nw,nh],before_dest=[dw,dh],after_dest=[ndw,ndh],
      old_horizontal_scale=round(dw/w,4),new_horizontal_scale=round(ndw/nw,4),source_ink_width=int(fw)))
 for off,r,old,new in X:
  write(off,I(9,'a2',r,old),I(9,'a2',r,new),'HUD alignment with numeric anchors')
 # Neither original atlas pixels nor palette are rewritten for this fix;
 # the native label shapes from P32AT are rendered at their proper aspect.
 req(bytes(e[at:at+32848])==orig[at:at+32848],'atlas changed')
 return dict(patch_sites=j,draw_routes=geo,atlas_unchanged=True,render_scope='proven static 102420 -> 433620 arguments; actual hardware rendering not yet verified')
# Source-confirmed short labels in normal font instead of the 1b small route.
CHOICES={
20352:'Medidor tras derrotar enemigos',
20833:'Ataques en grupo',
21254:'Atacar al purificar',
26970:'Índice y puertas del Mundo Oscuro',
61159:'Buena calidad, aunque sea cara',
61207:'Objetos malos, pero baratos',
61677:'Triple EXP en el próximo combate',
61729:'Triple EXP en la próxima purificación',
61861:'Triple mejora de potencial al entrenar',
63668:'Ver registro de colección',
}
TERMS={'HP':'PV','SP':'PE','ATK':'ATQ','SPD':'VEL','HIT':'PRE'}
# Recursively remove visible string content only; retain all selector
# bytes, branches and control tokens verbatim.
def control_projection(raw,m):
 out=[];p=m['base']
 for row in sorted(m['strings'],key=lambda r:r['offset']):
  out.append(raw[p:row['offset']]);p=row['end']
 out.append(raw[p:]);return b''.join(out)
def talk_edit(name,raw,jp,e,width):
 m=b.talk.inspect(raw);jm=b.talk.inspect(jp);by=collections.defaultdict(list)
 for r in jm['strings']:by[r['entry']].append(r)
 edits=[];journal=[]
 for r in m['strings']:
  old=r['raw'];new=old;kind=[]
  jrows=by[r['entry']]
  if name=='talk00.dat' and r['offset'] in CHOICES:
   req(old.startswith(b'\x1b') and r.get('choice'),'choice preimage')
   new=A.wide(CHOICES[r['offset']]);kind.append('normal font')
  elif not old.startswith(b'\x1b'):
   if A.wide('Re-Action') in old:
    req(any('リアクション' in q['raw'].decode('cp932','ignore') for q in jrows),'Japanese reaction source')
    new=new.replace(A.wide('Re-Action'),A.wide('Reacción'));kind.append('reaction JP')
   for src,dst in TERMS.items():
    # Literal uppercase whole word, only where the corresponding Japanese
    # event contains the same stat notation. All replacement lengths equal.
    z=A.wide(src);z2=A.wide(dst)
    if z not in new:continue
    textj=' '.join(q['raw'].decode('cp932','ignore') for q in jrows)
    import unicodedata
    if not re.search(r'(?<![A-Z])'+src+r'(?![A-Z])',unicodedata.normalize('NFKC',textj)):continue
    # prevent SP->PE in SPD
    units=[new[i:i+2] for i in range(0,len(new),2)]
    for i in range(len(units)-len(src)+1):
     if b''.join(units[i:i+len(src)])!=z:continue
     if i and units[i-1] in [A.wide(c) for c in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ']:continue
     if i+len(src)<len(units) and units[i+len(src)] in [A.wide(c) for c in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ']:continue
     units[i:i+len(src)]=[z2[k:k+2] for k in range(0,len(z2),2)]
    v=b''.join(units)
    if v!=new:kind.append('stat JP '+src);new=v
  if new!=old:
   if r.get('choice'):
    px=a.measure(e,new,True);req(px<=384,'choice bound '+str(px))
   else:
    px=width(new);req(px<=width(old),'dialogue expansion')
   edits.append((r['offset']-1,r['end']+1,b'\x01'+new+b'\0'))
   journal.append(dict(entry=r['entry'],offset=r['offset'],kind=kind,choice=bool(r.get('choice')),width=px))
 out,_=b.talk.replace(raw,edits)
 check=b.talk.inspect(out)
 req(control_projection(raw,m)==control_projection(out,check),'nontext control projection')
 q,un,over=aq.audit_stream(out,width);req(not over,'row overflow')
 return out,journal,q
def encode_mixed(text):
 # Existing renderer has a special legacy ASCII handling for q/y. Use wide
 # versions for those and private FontB accents; preserve byte-safe text.
 return b''.join(F.CODES[c] if c in F.CODES else F.wide(c) if c in 'qQyY¡¿.,;:!?()' else c.encode('ascii') for c in text)
def fixed_tables(st,jp,e):
 out={};journal=[]
 raw=st['kis.dat'];orig=jp['kis.dat'];req(len(raw)==len(orig)==37456,'kis size')
 q=bytearray(raw)
 def put(name,buf,offset,cap,text,source,why):
  old=bytes(buf[offset:offset+cap]);new=encode_mixed(text);req(len(new)<cap,'fixed field overflow '+text)
  req(b'\0' in old,'missing terminator')
  buf[offset:offset+cap]=new.ljust(cap,b'\0');journal.append(dict(resource=name,offset=offset,capacity=cap,source=source,kind=why,bytes=len(new),width=a.measure(e,new,True)))
 # Name has 22-byte slot; description begins at +22 and has 54 bytes.
 for o,n,desc in [
  (8,'Muñequera','Aumenta el ataque y te hace lucir mejor.'),
  (304,'Guantes de patitas','Tienen unas almohadillas muy suaves.'),
  (600,'Garras de hierro',None),
  (1636,'Mano venenosa','Mano tóxica. No te hurgues la nariz.')]:
  jname=orig[o:o+22].split(b'\0')[0].decode('cp932');jdesc=orig[o+22:o+76].split(b'\0')[0].decode('cp932')
  req(jname in ('リストバンド','肉球グローブ','アイアンクロー','毒手'),'JP item preimage')
  put('kis.dat',q,o,22,n,jname,'JP name')
  if desc:put('kis.dat',q,o+22,54,desc,jdesc,'JP description')
 # 253 physical 148-byte records in both sources. Replace only full
 # standalone stat abbreviations whose source name/description confirms it.
 for o in range(8,len(raw)-147,148):
  for off,cap in ((o,22),(o+22,54)):
   src=orig[off:off+cap].split(b'\0')[0]
   import unicodedata
   jtext=unicodedata.normalize('NFKC',src.decode('cp932','ignore'))
   v=bytes(q[off:off+cap]);z=v.split(b'\0')[0];new=z
   for x,y in TERMS.items():
    if re.search(r'(?<![A-Z])'+x+r'(?![A-Z])',jtext):new=re.sub(rb'(?<![A-Za-z])'+x.encode()+rb'(?![A-Za-z])',y.encode(),new)
   if new!=z:
    req(len(new)==len(z),'equal length');q[off:off+len(new)]=new;journal.append(dict(resource='kis.dat',offset=off,kind='stat glossary JP',source=jtext))
 out['kis.dat']=bytes(q)
 # Native magic record stride 116 vs relocated 256 in AT. Four text
 # fields replicated by prior builder are independently checked.
 raw=st['magic.dat'];orig=jp['magic.dat'];req(len(raw)==81168 and len(orig)==36784,'magic format')
 q=bytearray(raw)
 for k in range(317):
  jo=8+116*k;po=8+256*k
  jtext=unicodedata.normalize('NFKC',' '.join(orig[jo+x:jo+z].split(b'\0')[0].decode('cp932','ignore') for x,z in ((18,41),(41,116))))
  for x,z in ((18,41),(41,116),(116,220),(220,256)):
   off=po+x;v=raw[off:po+z].split(b'\0')[0];nv=v
   for src,dst in TERMS.items():
    if re.search(r'(?<![A-Z])'+src+r'(?![A-Z])',jtext):
     nv=re.sub(rb'(?<![A-Za-z])'+src.encode()+rb'(?![A-Za-z])',dst.encode(),nv)
   if nv!=v:
    req(len(nv)==len(v),'magic stat length');q[off:off+len(nv)]=nv;journal.append(dict(resource='magic.dat',offset=off,kind='stat glossary JP'))
 out['magic.dat']=bytes(q)
 return out,journal
def build(base,jp,out,packer,scratch,report):
 for path,pin in ((base,AT),(jp,JP)):req(b.file_sha(path)==pin,'source SHA')
 st=F.extract(base);jst=F.extract(jp);oldstart=F.member(base,'PSP_GAME/USRDIR/START_JP.LZS')
 oldpack=F.member(base,'PSP_GAME/USRDIR/SCRIPTPACK.DAT');sp=t.nis_members(oldpack);jsp=t.nis_members(F.member(jp,'PSP_GAME/USRDIR/SCRIPTPACK.DAT'))
 e=bytearray(F.member(base,'PSP_GAME/SYSDIR/EBOOT.BIN'));geo=hud(e)
 width=aq.Width(e,st);changes,journal=fixed_tables(st,jst,e);tot=collections.Counter();qres={}
 for name,raw in (st|sp).items():
  if not name.startswith('talk'):continue
  new,log,q=talk_edit(name,raw,(jst|jsp)[name],e,width);changes[name]=new;qres[name]=dict(edits=log,summary=q);tot['resources']+=1;tot['edits']+=len(log);tot['choices_normal_font']+=sum('normal font' in x['kind'] for x in log);tot['rows_measured']+=q['measured'];tot['rows_unmeasured']+=q['unmeasured'];tot['overflow']+=q['overflows_measured']
  print(name,len(log),flush=True)
 req(tot['choices_normal_font']==10 and tot['overflow']==0,'normal-font selectors/overflow')
 a0={n:changes[n] for n in st if n in changes}
 scratch.mkdir(exist_ok=True,parents=True);newraw=t.start_repack(F.decompress(oldstart),st,a0);(scratch/'start.raw').write_bytes(newraw)
 subprocess.run([str(packer.resolve()),str(scratch/'start.raw'),str(scratch/'start.lzs'),oldstart[:4].rstrip(b'\0').decode(),str(oldstart[12])],check=True)
 newstart=(scratch/'start.lzs').read_bytes();req(F.decompress(newstart)==newraw,'LZS roundtrip')
 check=t.start_members(newraw);req(all(check[n]==t.padn(a0.get(n,raw),16) for n,raw in st.items()),'START member verification')
 newpack=t.nis_repack(oldpack,{n:changes[n] for n in sp if n in changes});req(t.nis_members(newpack)=={n:changes.get(n,raw) for n,raw in sp.items()},'SCRIPTPACK verification')
 members=b.members_iso(base);mods={'PSP_GAME/SYSDIR/EBOOT.BIN':bytes(e),'PSP_GAME/USRDIR/START_JP.LZS':newstart,'PSP_GAME/USRDIR/SCRIPTPACK.DAT':newpack};shutil.copyfile(base,out);end=base.stat().st_size
 with out.open('r+b') as f:
  for name,data in mods.items():
   at,size,rec=members[name];alloc=(size+2047)//2048*2048
   if len(data)>alloc:
    at=end;end+=((len(data)+2047)//2048)*2048;f.truncate(end);f.seek(rec+2);f.write(struct.pack('<I',at//2048)+struct.pack('>I',at//2048))
   f.seek(at);f.write(data)
   if len(data)<size:f.write(b'\0'*(size-len(data)))
   f.seek(rec+10);f.write(struct.pack('<I',len(data))+struct.pack('>I',len(data)))
  f.seek(16*2048);req(f.read(7)==b'\x01CD001\x01','PVD');f.seek(16*2048+80);f.write(struct.pack('<I',end//2048)+struct.pack('>I',end//2048))
 now=b.members_iso(out);req(set(now)==set(members),'member set')
 req(all(F.member(out,n)==mods.get(n,F.member(base,n)) for n in members),'ISO reread')
 report.write_text(json.dumps(dict(version='P32AU experimental',base_sha256=AT,target_sha256=b.file_sha(out),hud=geo,fixed_edits=journal,talk_total=dict(tot),talk_resources=qres,unchanged_iso_members=len(members)-len(mods),runtime_verified=False,release_allowed=False),ensure_ascii=False,indent=2)+'\n')
 print(tot,len(journal),b.file_sha(out),flush=True)
if __name__=='__main__':build(*map(Path,sys.argv[1:]))
