#!/usr/bin/env python3
"""P32AS experimental corrective build from the exact P32AR ISO.
No original or modified game content is committed. Diagnostic scope is explicit."""
from pathlib import Path
import sys, struct, shutil, subprocess, json, collections, functools, unicodedata as ud, re
V=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(V/'P32AR_NARRATION'))
import build_ar as a
import native_atlas
b=a.b;t=a.t;aq=a.aq;s=a.s;I=a.I;R=a.R;J=a.J
PIN='2661befe0e990db693fbbc2b16b5faff602890e01328d88d2067f4624a9cb58c'
def req(c,m):b.require(c,m)
def wide(x):
 return b''.join(b.font.CODES[c] if c in b.font.CODES else b.font.wide(c) if 32<=ord(c)<=126 else c.encode('cp932') for c in x)
def narrow(x):return b''.join(b.font.CODES.get(c) or c.encode('ascii') for c in x)
def txt(x):return ud.normalize('NFKC',aq.decode(x))
def u32(e,o):return struct.unpack_from('<I',e,o)[0]
def jr(r):return s.REG[r]<<21|8
def li(r,n):return I(9,r,'zero',n)
def build_font(e,st):
 f,_,raw,pix,clut=b.font.prepare(st);q=[];allowed=[set(),set()]
 for c in 'ÁÉÍÓÚÑÜ':
  z=b.font.CODES[c];base=b.font.wide(ud.normalize('NFD',c)[0]);g=f[b.font.idx(z)];g0=f[b.font.idx(base)]
  old=b.font.glyph(pix,clut,g);body=b.font.glyph(pix,clut,g0)
  req(not any(body[168:]),'base has descender '+c)
  vals=bytearray(old[:28]+body[:168]);pg,pp=b.font.loc(g)
  # For I the original accent is to the right of the narrow stem; retain
  # its original marks. Ink width must include the accent, not crop it.
  xs=[i%14 for i,k in enumerate(vals) if k];bearing=min(xs);adv=max(xs)-bearing+2
  for k,v in zip(pp,vals):pix[pg][k]=clut[pg].index(v)
  allowed[pg].update(pp)
  off=3902368+2*(z[1]-64);e[off:off+2]=bytes((bearing,adv))
  off=3900700+2*(z[1]-64);e[off:off+2]=bytes((bearing,adv))
  q.append(dict(char=c,gid=g,body_height=12,accent_rows=2,render_baseline_offset=-2,advance=adv))
 out={}
 for n,r,p,allowed_px in zip(b.font.NAMES[2:],raw,pix,allowed):
  oldp=b.font.unpack(r);req(all(x==y or k in allowed_px for k,(x,y) in enumerate(zip(oldp,p))),'font pixel isolation')
  out[n]=b.font.pack(r,p);req(b.font.unpack(out[n])==p,'font round trip')
 # Pair spacing: enforce the native o+p bounding-box gap for capitals
 # followed by lowercase, on both ASCII and fullwidth paths.
 def info(c,mode):
  z=b.font.CODES.get(c) or (c.encode('ascii') if mode=='ascii' else b.font.wide(c))
  g=b.font.glyph(pix,clut,f[b.font.idx(z)]);xs=[j%14 for j,k in enumerate(g) if k]
  adv,id,_=a.props(e,z)
  return adv,id,max(xs)-min(xs)+1
 def red(i,j):
  v=e[3902756+1536+i*60+j//2];return ((v>>(4*(j%2)))&15)-3
 def put(i,j,r):
  o=3902756+1536+i*60+j//2;shift=4*(j%2);e[o]=(e[o]&~(15<<shift))|((r+3)<<shift)
 op,oi,ow=info('o','wide');_,pi,_=info('p','wide');gap=op-red(oi,pi)-ow
 changes={}
 for mode in ('wide','ascii'):
  for c in 'ABCDEFGHIJKLMNOPQRSTUVWXYZÁÉÍÓÚÑÜ':
   ad,i,w=info(c,mode)
   for mode2 in ('wide','ascii'):
    for d in 'abcdefghijklmnopqrstuvwxyzáéíóúñü':
     _,j,_=info(d,mode2)
     if not i or not j:continue
     r=ad-w-gap
     if -3<=r<=12 and ad-r>=2:
      before=red(i,j)
      if before!=r:put(i,j,r);changes[f'{i}:{j}']=r
 return out,dict(glyphs=q,reference_gap_px=gap,changed_pairs=len(changes))

def elf_build(old,st):
 e=bytearray(old);journal=[];added=bytearray();shoff=u32(e,32)
 def code(words):
  off=shoff+len(added);added.extend(s.words(words));return off
 def data(x):
  off=shoff+len(added);added.extend(x);added.extend(b'\0'*(-len(added)%4));return off
 def patch(o,w,why,oldw=None):
  prev=u32(e,o)
  if oldw is not None:req(prev==oldw,why+' preimage')
  struct.pack_into('<I',e,o,w);journal.append(dict(offset=o,old=hex(prev),new=hex(w),kind=why))
 def slot(o,x,n,why):
  req(len(x)<n and e[o+n-1]==0,why+' slot');oldv=bytes(e[o:o+n]);e[o:o+n]=x.ljust(n,b'\0');journal.append(dict(offset=o,old=oldv.split(b'\0')[0].hex(),new=x.hex(),kind=why))
 font,fqa=build_font(e,st)
 hud=native_atlas.hud(e)
 tex,tqa=native_atlas.textures(st);font.update(tex)
 font['anm0000.dat'],tqa['anm0000.dat']=native_atlas.ability_titles(st)
 # Glyph struct x at +4, y at +8. Tail call preserves original RA.
 # Only FontB 14px path; keep other scales untouched.
 accent=code([li('t0',8),I(5,'t0','s7',12),li('t0',14),
  I(5,'t0','fp',10),li('t0',240),I(5,'t0','s1',8),I(9,'t0','s0',-69),
  I(11,'t1','t0',9),I(4,'t1','zero',5),li('t1',5),I(4,'t0','t1',3),li('t1',7),
  I(4,'t0','t1',1),0, # FIX branch targets below
  I(35,'t0','a0',8),I(9,'t0','t0',-2),I(43,'t0','a0',8),J(482148),0])
 # rewrite conditional offsets precisely to tail (17); exceptions 0x4a,0x4c.
 aw=list(struct.unpack('<19I',added[:76]))
 for idx,op,rs,rt,target in [(1,5,'s7','t0',17),(3,5,'fp','t0',17),(5,5,'s1','t0',17),(8,4,'t1','zero',17),(10,4,'t0','t1',17),(12,4,'t0','t1',17)]:
  aw[idx]=I(op,rt,rs,target-idx-1)
 added[:76]=s.words(aw)
 patch(361568,J(accent,True),'uppercase accent baseline',J(482148,True))
 # Native ASCII renderer advances by two bytes for '(' and other <46
 # punctuation. Promoting the original parentheses to a fullwidth pair
 # avoids consuming the next visible letter. Retain the original spelling.
 for o,x,n in [(770564,'Nada',12),(784264,'Nada',12),(789844,'Nada',12),(795248,'Nada',12),(770716,'Quitar',12),(790128,'Quitar',12)]:
  req(bytes(e[o:o+n]).startswith(('('+x+')').encode()),'missing first letter source')
  slot(o,'（'.encode('cp932')+x.encode()+ '）'.encode('cp932'),n,'parenthesis initial '+x)
 # Two native text calls; all stack stores above the 16-byte outgoing area.
 wrap=code([I(9,'sp','sp',-48),I(43,'ra','sp',44),I(43,'a1','sp',40),I(43,'a2','sp',36),I(43,'a3','sp',32),I(43,'t1','sp',28),I(43,'t2','sp',24),
  R(33,'t3','t0','zero'),I(36,'t4','t3',0),I(5,'t4','zero',-2),I(9,'t3','t3',1),
  I(43,'t3','sp',20),J(139372,True),0,I(35,'a1','sp',40),I(35,'a2','sp',36),I(35,'a3','sp',32),I(35,'t1','sp',28),I(35,'t2','sp',24),I(35,'t0','sp',20),li('a0',412),J(139372,True),0,I(35,'ra','sp',44),jr('ra'),I(9,'sp','sp',48)])
 calls=[609216,609260,609812,609856,609912,609956,610012,610056,610112,610168,610212,610268,610324,610380,610424]
 geom=[]
 def ptr(call,off):
  addr=a.BASE+off;patch(call-28,I(15,'t0','zero',(addr+0x8000)>>16),'label relocated pointer high',I(15,'t0','zero',0x088c));patch(call-8,I(9,'t0','t0',addr&65535),'label relocated pointer low')
 for call in calls:
  o=0x088c0000-a.BASE+struct.unpack_from('<h',old,call-8)[0];x=old[o:].split(b'\0')[0]
  if b': ' in x:label,val=x.split(b': ',1)
  else:label,val=x.rsplit(b' ',1)
  if label==b'Vel. del texto':label=b'Velocidad del texto'
  val=val[:1].upper()+val[1:]
  off=data(label+b'\0'+val+b'\0');ptr(call,off);patch(call,J(wrap,True),'options split draw',J(139372,True))
  lw=a.measure(e,label,True);vw=a.measure(e,val,True);req(lw<=146 and vw<=55,'options width '+str((label,lw,val,vw)))
  geom.append(dict(call=call,label_hex=label.hex(),value_hex=val.hex(),label_px=lw,value_px=vw))
 for call in calls+[609316,609436,609556,609676]:patch(call-24,li('a0',258),'options left column',li('a0',278))
 for off,reg,p,n in [(609040,'a0',270,250),(609052,'a3',205,225),(609104,'a2',272,252),(609116,'t1',203,223),(610440,'a0',270,250),(609136,'a0',343,(725-a.measure(e,b'Opciones'))//2)]:
  patch(off,li(reg,n),'options frame geometry',li(reg,p))
 for o in (770164,791908):slot(o,b'Humanos',8,'sorting full label')
 # The first character sort window has enough right-side room to grow.
 for off,src,dst in [(301480,770192,791936),(301520,770204,791952)]:
  patch(off,I(9,'t0','t0',(a.BASE+dst)&65535),'full attack sort',I(9,'t0','t0',(a.BASE+src)&65535))
 sort_width=max(a.measure(e,old[o:].split(b'\0')[0],True) for o in (791936,791952))+16
 req(sort_width<=120,'sort menu too wide')
 for off in (301180,301244):patch(off,li('a3',max(91,sort_width)),'sort frame width',li('a3',91))
 fin=data(b'Finalizar turno\0')
 for call in (560716,560760):ptr(call,fin)
 for o in (539552,539596,563380,563428):patch(o,I(9,'t0','t0',0x4bfc),'Purificar full label',I(9,'t0','t0',0x4be4))
 # Rewards are computed Prica amounts, not casualty counts; use
 # separate columns. The native sprintf destination is writable stack
 # memory. Split on a delimiter only in these four proven callers.
 # Restore the delimiter after both draws so the original buffer survives.
 reward=code([I(9,'sp','sp',-56),I(43,'ra','sp',52),I(43,'a1','sp',48),I(43,'a2','sp',44),I(43,'a3','sp',40),I(43,'t1','sp',36),I(43,'t2','sp',32),
  R(33,'t3','t0','zero'),li('t5',124),I(36,'t4','t3',0),I(4,'t4','zero',22),0,I(5,'t4','t5',-4),I(9,'t3','t3',1),
  I(9,'t3','t3',-1),I(43,'t3','sp',28),I(40,'zero','t3',0),J(139372,True),0,
  I(35,'a0','sp',28),I(9,'a0','a0',1),J(3911444,True),0,li('a0',350),R(35,'a0','a0','v0'),
  I(35,'a1','sp',48),I(35,'a2','sp',44),I(35,'a3','sp',40),I(35,'t1','sp',36),I(35,'t2','sp',32),I(35,'t0','sp',28),I(9,'t0','t0',1),
  J(139372,True),0,I(35,'t3','sp',28),li('t5',124),I(40,'t5','t3',0),I(35,'ra','sp',52),jr('ra'),I(9,'sp','sp',56),
  I(35,'ra','sp',52),J(139372),I(9,'sp','sp',56)])
 # Correct no-delimiter branch to the original draw fallback.
 pos=reward-shoff+10*4;struct.pack_into('<I',added,pos,I(4,'zero','t4',40-10-1))
 for site,highsite,lowsite,label in [
  (588192,588144,588152,'Por derrotas'),(588288,588208,588232,'Por purificación'),
  (588372,588320,588328,'Bono de purificación'),(588680,588636,588648,'Prica total')]:
  val=data(narrow(label)+b'|%d\0');addr=a.BASE+val
  patch(highsite,I(15,'a1','zero',(addr+0x8000)>>16),'reward format high',I(15,'a1','zero',0x088c))
  patch(lowsite,I(9,'a1','a1',addr&65535),'reward format low')
  patch(site,J(reward,True),'reward two columns',J(139372,True))
  req(a.measure(e,narrow(label),True)<=158,'reward label too wide')
 # PSP savedata metadata is UTF-8, unlike the normal in-game strings.
 save=b'      Nivel: %d    Partidas completadas: %d\n      Tiempo de juego: %02d:%02d:%02d\n'
 slot(860008,save,96,'savedata metadata Spanish')
 # Center the original action prompt at its actual proportional width.
 x=old[792484:].split(b'\0')[0] # compute from pointer, not guessed offset
 o=0x088c0000-a.BASE+struct.unpack_from('<h',old,588760)[0];x=old[o:].split(b'\0')[0]
 patch(588744,li('a0',(480-a.measure(e,x))//2),'center reward prompt',li('a0',240))
 # Extend only the loaded segment. Old virtual addresses stay unchanged.
 added.extend(b'\0'*(-len(added)%16));n=len(added);ph=u32(e,28);shn=struct.unpack_from('<H',e,48)[0]
 req(ph==52 and struct.unpack_from('<II',e,ph+16)==(shoff-84,shoff-84),'ELF segment layout')
 e=e[:shoff]+added+e[shoff:];struct.pack_into('<I',e,32,shoff+n);struct.pack_into('<II',e,ph+16,shoff-84+n,shoff-84+n)
 for j in range(shn):
  at=shoff+n+40*j;typ,flags,addr,off=struct.unpack_from('<IIII',e,at+4)
  if off>=shoff:req(not flags&2,'loaded section moved');struct.pack_into('<I',e,at+16,off+n)
 return bytes(e),font,dict(elf_patches=journal,font=fqa,options=geom,hud=hud,texture_geometry=tqa,added_elf_bytes=n)

def rows_fit(rows,ctx,width):
 words=[w for row in rows for w in b.split_words(row)]
 if not words:return None
 start=ctx[1]
 if start>2:return None
 caps=aq.budgets(ctx,3-start)
 @functools.lru_cache(None)
 def solve(i,k):
  if i==len(words):return ()
  if k==len(caps):return None
  good=[]
  for j in range(i+1,len(words)+1):
   r=aq.SPACE.join(words[i:j])
   if len(r)>128 or width(r)>caps[k]:break
   good.append((j,r))
  for j,r in reversed(good):
   tail=solve(j,k+1)
   if tail is not None:return (r,)+tail
  return None
 return solve(0,0)

def talk_rewrite(name,raw,width):
 m=b.talk.inspect(raw);g=list(aq.groups(raw,m));edits=[];log=[];i=0
 while i<len(g):
  gg,ctx=g[i];rows=[r['raw'] for r in gg];j=i;new=None;kind='page'
  try:
   ss=' '.join(txt(r) for r in rows)
   if name=='talk01_jp.dat' and gg[0]['offset']==186848:
    rows=[wide('Siempre haces lo mismo, hermana… (murmura, murmura…)')];new=rows_fit(rows,ctx,width);kind='parenthetical';req(new is not None,'murmur fit')
   elif name=='talk01_jp.dat' and gg[0]['offset']==186960:
    rows=[wide('¡¡¡CÁLLATE!!!')];new=rows_fit(rows,ctx,width);kind='English';req(new is not None,'shut up fit')
   else:
    # A lone 0x02 page control with same entry, no event/choice/voice
    # opcode and a clear lowercase continuation. Do not merge sentences.
    while j+1<len(g):
     hh,ctx2=g[j+1];first=txt(hh[0]['raw']);last=txt(rows[-1])
     a0= g[j][0][-1]['end']+1;zz=hh[0]['offset']-1
     if raw[a0:zz]!=b'\x02' or hh[0]['entry']!=gg[0]['entry'] or ctx[0]!=ctx2[0] or not first or not first[0].islower() or last.endswith(('.', '。','!', '?','…','！','？','…',':','：','-','－')):break
     more=[r['raw'] for r in hh]
     if any(not re.fullmatch(r"[\w\sáéíóúñüÁÉÍÓÚÑÜ¿¡«»、。….,;:!?()\-–'\"]+",txt(r)) for r in rows+more):break
     trial=rows_fit(rows+more,ctx,width)
     if trial is None:break
     j+=1;rows+=more;new=trial
    if new is not None:req(aq.SPACE.join(rows)==aq.SPACE.join(new),'text loss')
   if new is not None:
    start=gg[0]['offset']-1;end=g[j][0][-1]['end']+1
    repl=b''.join(b'\x01'+r+b'\0' for r in new)
    edits.append((start,end,repl));log.append(dict(offset=start,entry=gg[0]['entry'],kind=kind,pages_removed=j-i,old_rows=sum(len(g[k][0]) for k in range(i,j+1)),new_rows=len(new),new_widths=[width(r) for r in new],caps=aq.budgets(ctx,len(new))))
  except (ValueError,UnicodeError):
   # Do not swallow failure on the two explicit editorial fixes.
   if name=='talk01_jp.dat' and gg[0]['offset'] in (186848,186960):raise
   j=i
  i=j+1
 out,_=b.talk.replace(raw,edits)
 check=b.talk.inspect(out)
 old_non=[raw[x:z] for x,z,o in m['tokens'] if o not in (1,2)]
 new_non=[out[x:z] for x,z,o in check['tokens'] if o not in (1,2)]
 req(old_non==new_non,'unrelated control changed')
 req(sum(o==2 for _,_,o in m['tokens'])-sum(o==2 for _,_,o in check['tokens'])==sum(x['pages_removed'] for x in log),'page control delta')
 qa,un,over=aq.audit_stream(out,width)
 return out,log,dict(summary=qa,unmeasured=un,overflow=over)

def script_intro(raw,e):
 out=bytearray(raw);log=[]
 lines=['Hace 4 años ingresé al cuerpo de apoyo de la Iglesia con mi','hermana Prier, que aspira a ser la Santa de la Luz. Esta','primavera aprobamos el examen de exorcistas de la Santa','Doncella y entramos en «La Pucelle».']
 for o,tx in zip([3246,3313,3376,3443],lines):
  old=raw[o:].split(b'\0')[0];new=narrow(tx);req(len(new)<=len(old),'intro slot '+str((tx,len(new),len(old))))
  out[o:o+len(old)]=new.ljust(len(old),b' ');req(a.measure(e,new,True)<=464,'intro width')
  log.append(dict(offset=o,new=tx,width=a.measure(e,new,True),slot=len(old)))
 return bytes(out),log

def build(base,out,packer,scratch,report):
 req(b.file_sha(base)==PIN,'P32AR exact ISO');st=b.font.extract(base);oldpack=b.font.member(base,'PSP_GAME/USRDIR/SCRIPTPACK.DAT');sp=t.nis_members(oldpack);oldstart=b.font.member(base,'PSP_GAME/USRDIR/START_JP.LZS')
 newelf,font,diag=elf_build(b.font.member(base,'PSP_GAME/SYSDIR/EBOOT.BIN'),st)
 width=aq.Width(newelf,st|font);changes={};talk={};total=collections.Counter()
 for n,raw in (st|sp).items():
  if not n.startswith('talk'):continue
  new,log,qa=talk_rewrite(n,raw,width);changes[n]=new;talk[n]=dict(changes=log,audit=qa);total['resources']+=1;total['pages_removed']+=sum(x['pages_removed'] for x in log);total['edits']+=len(log);total['rows_measured']+=qa['summary']['measured'];total['rows_unmeasured']+=qa['summary']['unmeasured'];total['rows_overflow']+=qa['summary']['overflows_measured']
  print(n,len(log),sum(x['pages_removed'] for x in log),qa['summary']['overflows_measured'],flush=True)
 changes['script01.dat'],diag['intro']=script_intro(sp['script01.dat'],newelf)
 a0={n:changes[n] for n in st if n in changes}|font
 newraw=t.start_repack(b.font.decompress(oldstart),st,a0);scratch.mkdir(exist_ok=True,parents=True);(scratch/'start.raw').write_bytes(newraw)
 subprocess.run([str(packer.resolve()),str(scratch/'start.raw'),str(scratch/'start.lzs'),oldstart[:4].rstrip(b'\0').decode(),str(oldstart[12])],check=True)
 newstart=(scratch/'start.lzs').read_bytes();req(b.font.decompress(newstart)==newraw,'LZS roundtrip')
 check=t.start_members(newraw);req(all(check[n]==t.padn(a0.get(n,raw),16) for n,raw in st.items()),'START members')
 newpack=t.nis_repack(oldpack,{n:changes[n] for n in sp if n in changes});req(t.nis_members(newpack)=={n:changes.get(n,raw) for n,raw in sp.items()},'script pack roundtrip')
 members=b.members_iso(base);mods={'PSP_GAME/SYSDIR/EBOOT.BIN':newelf,'PSP_GAME/USRDIR/START_JP.LZS':newstart,'PSP_GAME/USRDIR/SCRIPTPACK.DAT':newpack};shutil.copyfile(base,out)
 end=base.stat().st_size
 with out.open('r+b') as f:
  for name,data in mods.items():
   at,size,rec=members[name];alloc=(size+2047)//2048*2048
   if len(data)>alloc:
    # Relocate a growing resource to fresh aligned sectors; old bytes
    # are never used by the ISO directory after relocation.
    at=end;end+=((len(data)+2047)//2048)*2048;f.truncate(end);f.seek(rec+2);f.write(struct.pack('<I',at//2048)+struct.pack('>I',at//2048))
   f.seek(at);f.write(data)
   if len(data)<size:f.write(b'\0'*(size-len(data)))
   f.seek(rec+10);f.write(struct.pack('<I',len(data))+struct.pack('>I',len(data)))
  f.seek(16*2048);req(f.read(7)==b'\x01CD001\x01','PVD');f.seek(16*2048+80);f.write(struct.pack('<I',end//2048)+struct.pack('>I',end//2048))
 now=b.members_iso(out);req(set(now)==set(members),'member set');req(all(b.font.member(out,n)==mods.get(n,b.font.member(base,n)) for n in members),'member reread')
 q=dict(version='P32AS experimental',base_sha256=PIN,target_sha256=b.file_sha(out),diagnostics=diag,talk_total=dict(total),talk_resources=talk,unchanged_iso_members=len(members)-len(mods),modified_members={n:[members[n][0],now[n][0],members[n][1],now[n][1]] for n in mods},runtime_verified=False,release_allowed=False,remaining=['unidentified residual Japanese and English in resources not exhaustively classified','other clipped or abbreviated menu variants','full language and runtime QA'])
 report.write_text(json.dumps(q,indent=2,ensure_ascii=False)+'\n');print(total,q['target_sha256'],flush=True)
if __name__=='__main__':build(*map(Path,sys.argv[1:]))
