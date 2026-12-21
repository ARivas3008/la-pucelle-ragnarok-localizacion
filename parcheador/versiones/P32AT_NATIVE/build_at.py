#!/usr/bin/env python3
"""Accumulative JP->ES P32AT. Source pins, native pixel edits and structural QA."""
from pathlib import Path
import sys,struct,json,collections,shutil,subprocess,re,string
import native_restore as N
A=N.A;b=A.b;a=A.a;aq=A.aq;t=A.t;s=A.s;F=b.font;I=A.I;R=A.R;J=A.J
AS='970ea83dd80cea8560c7d36e09b916027a4f425786f833109ac3dcdb9f589669'
JP='304b5dc4c51b06abed312c2215215a55ec20326dea4adfd960f913790fd1dfc1'
EN='4360707b251a0f7776a222512926f1f58fb47bda0060b667168de8a1e122e9f5'
req=A.req
# Selected original Japanese events were compared directly, not through English.
EDITORIAL={
('talk00.dat',15): [('«Cambiar orientación»','«Orientación»')],
('talk00.dat',17): [('«Purificación»','«Purificar»'),('tienen HP','tienen PV')],
('talk00.dat',22): [('el portal al Mundo Oscuro','la puerta al Mundo Oscuro')],
('talk00.dat',24): [('«Terminar turno»','«Finalizar turno»')],
('talk01_jp.dat',1009): [
 ('¡¿Y quién se hace cargo si ensucio la ropa recién lavada?!','¡¿Y qué vas a hacer si se me ensucia la ropa recién lavada?!'),
 ('hermana. tenemos','hermana. Tenemos'),
 ('¡Oh, diosa! ¡Soy una pecadora, dadme un golpe!','¡Oh, diosa! ¡Pégame por portarme tan mal!'),
 ('¡¡¿PERO QUÉ HACES?!!','¡¿PERO QUÉ HACES?!'),
 ('(¡Tch!)','(¡Bah!)')],
('talk01_jp.dat',1022): [('«Purificación»','«Purificar»')]
}
def metrics(e,st):
 f,_,_,pix,cl=F.prepare(st);rows={}
 for c in string.ascii_letters+'ÁÉÍÓÚÑÜáéíóúñü':
  for q in dict.fromkeys([F.CODES[c]] if c in F.CODES else [c.encode(),F.wide(c)]):
   gl=F.glyph(pix,cl,f[F.idx(q)]);xs=[k%14 for k,v in enumerate(gl) if v];w=max(xs)-min(xs)+1
   adv,k,_=a.props(e,q);req(k and k not in rows,'distinct glyph ID')
   if len(q)==1: at=3900896+2*(q[0]-65)
   elif q[0]==130:at=3901856+2*(q[1]-64)
   else:at=3902368+2*(q[1]-64)
   req(e[at]==min(xs),'bearing mismatch '+c)
   rows[k]=(q,c,w,adv,at)
 def red(i,j):
  v=e[3902756+1536+i*60+j//2];return ((v>>(4*(j%2)))&15)-3
 oi=a.props(e,F.wide('o'))[1];pi=a.props(e,F.wide('p'))[1]
 gap=rows[oi][3]-red(oi,pi)-rows[oi][2];req(gap==0,'reference gap')
 advlog=[];changes=0
 for k,(q,c,w,adv,at) in rows.items():
  target=w+1
  if adv!=target:
   advlog.append(dict(char=c,code=q.hex(),before=adv,after=target));e[at+1]=target
   if q[0]==240:e[3900700+2*(q[1]-64)+1]=target
  for j in rows:
   r=target-w-gap;off=3902756+1536+k*60+j//2;shift=4*(j%2)
   if red(k,j)!=r:
    e[off]=(e[off]&~(15<<shift))|((r+3)<<shift);changes+=1
 req(all(a.props(e,q)[0]-red(k,j)-w==gap for k,(q,c,w,adv,at) in rows.items() for j in rows),'pair metric audit')
 return rows,dict(distinct_glyph_ids=len(rows),ordered_pairs=len(rows)**2,changed_pairs=changes,reference_bbox_gap_px=gap,advances=advlog)
def center(e,rows):
 shoff=A.u32(e,32);parts,l=a.routine()
 site=3901320;part=3901216;pos=site-part
 req(bytes(e[part:part+len(parts[part])])==parts[part],'center preimage')
 # Selector must continue returning conservative width. Center uses true
 # last visible ink edge, not cursor advance; previous non-letter paths unchanged.
 tail=shoff+5*4
 helper=s.words([I(5,'zero','a1',4),0,I(4,'zero','t4',2),0,I(9,'v1','v1',-1),J(l['loop']),0])
 struct.pack_into('<I',e,site,J(shoff))
 parts[part]=bytes(e[part:part+len(parts[part])]);parts[shoff]=helper
 def ink(x):
  units=[q for q in a.units(x.lstrip(b'\x1b')) if q not in (b' ',aq.SPACE)]
  return a.measure(e,x)-(1 if units and a.props(e,units[-1])[1] in rows else 0)
 cases=0
 for i,(q,c,w,adv,at) in enumerate(rows.values()):
  for r,_,_,_,_ in [list(rows.values())[i],list(rows.values())[(i+31)%len(rows)],list(rows.values())[(i+79)%len(rows)]]:
   for x in (q+r,q+r+b' ',q+r+b'.'):
    req(a.simulate(parts,e,x,l['center'])==ink(x),'MIPS center '+x.hex());req(a.simulate(parts,e,x,l['selector'])==a.measure(e,x,True),'selector regression');cases+=2
 # These title options share a fixed left x; do not re-center each row.
 widths=[a.measure(e,bytes(e[o:]).split(b'\0')[0],True) for o in (769856,769868,769880)]
 old=A.u32(e,274076);req(old>>16==0x2407,'title immediate')
 struct.pack_into('<I',e,274076,I(9,'a3','zero',max(widths)+16))
 old=A.u32(e,609136);req(old>>16==0x2404,'options header immediate')
 struct.pack_into('<I',e,609136,I(9,'a0','zero',(725-ink(b'Opciones'))//2))
 # Append to loadable segment, retaining all existing virtual addresses.
 added=helper+b'\0'*(-len(helper)%16);n=len(added);ph=A.u32(e,28);shn=struct.unpack_from('<H',e,48)[0]
 req(ph==52 and struct.unpack_from('<II',e,ph+16)==(shoff-84,shoff-84),'ELF segment layout')
 e=e[:shoff]+added+e[shoff:];struct.pack_into('<I',e,32,shoff+n);struct.pack_into('<II',e,ph+16,shoff-84+n,shoff-84+n)
 for j in range(shn):
  at=shoff+n+40*j;typ,flags,addr,off=struct.unpack_from('<IIII',e,at+4)
  if off>=shoff:req(not flags&2,'loaded section moved');struct.pack_into('<I',e,at+16,off+n)
 return bytes(e),dict(cpu_cases=cases,helper_offset=shoff,selector_unchanged=True,title_widths=widths,title_frame=max(widths)+16,options_header_x=(725-ink(b'Opciones'))//2)
def plain(rows):
 return all(re.fullmatch(r"[\w\sáéíóúñüÁÉÍÓÚÑÜ¿¡«»、。….,;:!?()\-–'\"]+",A.txt(r)) and not r.startswith(b'\x1b') for r in rows)
def rewrite(name,raw,width):
 m=b.talk.inspect(raw);g=list(aq.groups(raw,m));edits=[];log=[];i=0;applied=collections.Counter()
 while i<len(g):
  gg,ctx=g[i];rows=[r['raw'] for r in gg];j=i;new=None;kind='layout';entry=gg[0]['entry'];edkeys=[]
  try:
   if not plain(rows):i+=1;continue
   # Reflow ordinary pages, retaining manual short breaks outside tutorials.
   tutorial=name=='talk00.dat' and 13<=entry<=27
   plan,why=aq.plan(rows,ctx,width)
   if plan:new=plan[0]
   if tutorial:
    fit=A.rows_fit(rows,ctx,width)
    if fit is not None and len(fit)<=len(rows):new=fit
   while j+1<len(g):
    hh,ctx2=g[j+1];first=A.txt(hh[0]['raw']);last=A.txt(rows[-1])
    if raw[g[j][0][-1]['end']+1:hh[0]['offset']-1]!=b'\x02' or hh[0]['entry']!=entry or ctx[0]!=ctx2[0] or ctx2[1]!=0 or not first:break
    if not tutorial and (last.endswith(('.', '。','!','?','…','！','？',':','：','-','－')) or not (first[0].islower() or (first[0].isupper() and first.split()[0] in ('Prier','Culotte','Alouette','Croix','La','Luz','Oscuro')))):break
    if last.endswith(('…','...','！','？','!','?','：',':')) or not plain([r['raw'] for r in hh]):break
    # No merge across actual dialogue/voice/choice opcodes, nor intentional ellipses.
    more=[r['raw'] for r in hh];trial=A.rows_fit(rows+more,ctx,width)
    if trial is None:break
    j+=1;rows+=more;new=trial
   joined=aq.SPACE.join(rows);modified=joined
   for n,(src,dst) in enumerate(EDITORIAL.get((name,entry),[])):
    old=A.wide(src);rep=A.wide(dst)
    if old in modified:modified=modified.replace(old,rep);edkeys.append(n)
   if edkeys:
    fit=A.rows_fit([modified],ctx,width)
    if fit is not None:new=fit;kind='JP_cotejo';applied.update(edkeys)
    else:edkeys=[];modified=joined
   if new is not None and (j!=i or list(new)!=[r['raw'] for r in gg]):
    req(aq.SPACE.join(new)==modified,'content loss')
    start=gg[0]['offset']-1;end=g[j][0][-1]['end']+1
    repl=b''.join(b'\x01'+r+b'\0' for r in new)
    edits.append((start,end,repl));log.append(dict(offset=start,entry=entry,kind=kind,pages_removed=j-i,new_rows=len(new),new_widths=[width(r) for r in new],caps=aq.budgets(ctx,len(new)),editorial_indices=edkeys))
  except (ValueError,UnicodeError):j=i
  i=j+1
 out,_=b.talk.replace(raw,edits);check=b.talk.inspect(out)
 req([raw[x:z] for x,z,o in m['tokens'] if o not in (1,2)]==[out[x:z] for x,z,o in check['tokens'] if o not in (1,2)],'nontext changed')
 req(sum(o==2 for _,_,o in m['tokens'])-sum(o==2 for _,_,o in check['tokens'])==sum(x['pages_removed'] for x in log),'page delta')
 qa,un,over=aq.audit_stream(out,width)
 return out,log,dict(summary=qa,unmeasured=un,overflow=over)
def build(base,jp,en,out,packer,scratch,report):
 for path,pin in ((base,AS),(jp,JP),(en,EN)):req(b.file_sha(path)==pin,'source pin '+str(path))
 st=F.extract(base);oldstart=F.member(base,'PSP_GAME/USRDIR/START_JP.LZS');oldpack=F.member(base,'PSP_GAME/USRDIR/SCRIPTPACK.DAT');sp=t.nis_members(oldpack)
 e=bytearray(F.member(base,'PSP_GAME/SYSDIR/EBOOT.BIN'));ref=F.member(en,'PSP_GAME/SYSDIR/EBOOT.BIN')
 oldqa=json.loads((N.V/'P32AS_CORRECTIVE/QA.json').read_text())
 hud=N.hud(e,ref,st,oldqa);tex,tqa=N.other_textures(st,F.extract(jp),oldqa);rows,mqa=metrics(e,st);e,cqa=center(e,rows)
 width=aq.Width(e,st);changes={};talk={};total=collections.Counter()
 for name,raw in (st|sp).items():
  if not name.startswith('talk'):continue
  new,log,qa=rewrite(name,raw,width);changes[name]=new;talk[name]=dict(changes=log,audit=qa)
  total['resources']+=1;total['pages_removed']+=sum(x['pages_removed'] for x in log);total['edits']+=len(log);total['editorial_replacements']+=sum(len(x['editorial_indices']) for x in log);total['rows_measured']+=qa['summary']['measured'];total['rows_unmeasured']+=qa['summary']['unmeasured'];total['rows_overflow']+=qa['summary']['overflows_measured']
  print(name,len(log),sum(x['pages_removed'] for x in log),qa['summary']['overflows_measured'],flush=True)
 req(total['rows_overflow']==0,'ordinary measured overflow')
 a0={n:changes[n] for n in st if n in changes}|tex
 newraw=t.start_repack(F.decompress(oldstart),st,a0);scratch.mkdir(exist_ok=True,parents=True);(scratch/'start.raw').write_bytes(newraw)
 subprocess.run([str(packer.resolve()),str(scratch/'start.raw'),str(scratch/'start.lzs'),oldstart[:4].rstrip(b'\0').decode(),str(oldstart[12])],check=True)
 newstart=(scratch/'start.lzs').read_bytes();req(F.decompress(newstart)==newraw,'LZS roundtrip')
 check=t.start_members(newraw);req(all(check[n]==t.padn(a0.get(n,raw),16) for n,raw in st.items()),'START members')
 newpack=t.nis_repack(oldpack,{n:changes[n] for n in sp if n in changes});req(t.nis_members(newpack)=={n:changes.get(n,raw) for n,raw in sp.items()},'script pack roundtrip')
 members=b.members_iso(base);mods={'PSP_GAME/SYSDIR/EBOOT.BIN':e,'PSP_GAME/USRDIR/START_JP.LZS':newstart,'PSP_GAME/USRDIR/SCRIPTPACK.DAT':newpack};shutil.copyfile(base,out);end=base.stat().st_size
 with out.open('r+b') as f:
  for name,data in mods.items():
   at,size,rec=members[name];alloc=(size+2047)//2048*2048
   if len(data)>alloc:
    at=end;end+=((len(data)+2047)//2048)*2048;f.truncate(end);f.seek(rec+2);f.write(struct.pack('<I',at//2048)+struct.pack('>I',at//2048))
   f.seek(at);f.write(data)
   if len(data)<size:f.write(b'\0'*(size-len(data)))
   f.seek(rec+10);f.write(struct.pack('<I',len(data))+struct.pack('>I',len(data)))
  f.seek(16*2048);req(f.read(7)==b'\x01CD001\x01','PVD');f.seek(16*2048+80);f.write(struct.pack('<I',end//2048)+struct.pack('>I',end//2048))
 now=b.members_iso(out);req(set(now)==set(members),'member set');req(all(F.member(out,n)==mods.get(n,F.member(base,n)) for n in members),'member reread')
 q=dict(version='P32AT experimental',base_sha256=AS,target_sha256=b.file_sha(out),metrics=mqa,center=cqa,hud=hud,texture_geometry=tqa,talk_total=dict(total),talk_resources=talk,unchanged_iso_members=len(members)-len(mods),modified_members={n:[members[n][0],now[n][0],members[n][1],now[n][1]] for n in mods},runtime_verified=False,release_allowed=False,editorial_review_scope=['talk00.dat entries 13–27','talk01_jp.dat entries 1009 and 1022'],remaining=['Remaining graphic atlas typography outside reviewed slots','unmeasured and dynamic text, all gameplay routes in PPSSPP','complete JP-ES editorial review, other graphic centering'])
 report.write_text(json.dumps(q,indent=2,ensure_ascii=False)+'\n');print(total,q['target_sha256'],flush=True)
if __name__=='__main__':build(*map(Path,sys.argv[1:]))
