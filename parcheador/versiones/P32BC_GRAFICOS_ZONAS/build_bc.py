#!/usr/bin/env python3
"""P32BC, source-anchored zone terminology and native graphic improvements.
Requires exact BB and JP inputs and user's D2 patch. No game data bundled."""
from pathlib import Path
import sys,struct,shutil,json,collections,re
V=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(V/'P32BB_TERMINOS_TRANS_PAGINA'))
import build_bb as BB
B=BB.B
import graphics as G
PIN='35db140f91cc69be0cac43f711635d9cd5393bf0bde0b1d578908f982b532041'
JP=B.X.JP
AP='2a5caf752de0c59e9d6f208dd01847e9e4e1cc472eeab72756939cafb041753e'
B.TERMS[:]=[
 ('zone_casa',r'アンジェリカ','Angélique',[(x,'Angélique') for x in ('Angélica','Angelica','Angelique')]),
 ('zone_city',r'うつせみ','Ciudad de Utsusemi',[(x,'Ciudad de Utsusemi') for x in ('Ciudad deshabitada','ciudad deshabitada','Ciudad Utsusemi')]),
 ('zone_champ',r'グランドシャンピニオン','Grand Champignon',[(x,'Grand Champignon') for x in ('Monte Champignon','Gran Champiñón','Gran Champignon','Grand Champiñón')]),
 ('zone_patio',r'クレソン城中庭','Patio de Cresson',[(x,'Patio de Cresson') for x in ('Patio del castillo de Cresson','Patio del Castillo de Cresson','Jardín del Castillo')]),
 ('zone_castle',r'クレソン城','Castillo de Cresson',[(x,'Castillo de Cresson') for x in ('Castillo Cresson','castillo Cresson','castillo de Cresson')]),
 ('zone_bosque',r'ムニエール','Bosque Meuniere',[(x,'Bosque Meuniere') for x in ('Bosque de Meuniere','bosque Meuniere')]),
 ('zone_fort',r'地下城塞モンブラン|モンブラン','Fortaleza de Montblanc',[(x,'Fortaleza de Montblanc') for x in ('Fortaleza subterránea de Montblanc','Fortaleza Montblanc','fortaleza de Montblanc','fortaleza Montblanc')]),
 ('zone_bib',r'王家の書庫','Biblioteca Real',[('Biblioteca real','Biblioteca Real'),('biblioteca real','Biblioteca Real')]),
]
# Existing glossary from BB is retained in its own earlier pass; BC only changes exact new aliases.
B.MAP.clear();B.MAP.update({27:('クレソン城中庭','Patio de Cresson')})
B.CHAR.clear();B.KIS.clear();B.ELF.clear();B.ELF.update({
 (764678,30):('地下城塞モンブラン','Fortaleza de Montblanc'),
 (764798,30):('ムニエールの森','Bosque Meuniere'),
 (764878,30):('グランドシャンピニオン','Grand Champignon'),
 (764918,30):('クレソン城','Castillo de Cresson'),
 (765078,30):('うつせみの街','Ciudad de Utsusemi'),
 (765238,30):('王家の書庫','Biblioteca Real'),
 (765278,30):('アンジェリカの家','Casa de Angélique'),
})
def donor(p):
 # Only ADD windows containing the user-supplied D2 loading texture.
 sys.path.insert(0,str(V/'P32AQ_FULLWIDTH'));from emit_direct import vi
 assert B.X.b.file_sha(p)=='8c9bc985e3264ab41508b83f3395ce1f13258b923c2b18d71302bdfa87fc44c7'
 raw=p.read_bytes();assert raw[:5]==b'\xd6\xc3\xc4\0\0';off=0;i=5;blocks=[]
 while i<len(raw):
  flag=raw[i];i+=1
  if flag&3:_,i=vi(raw,i);_,i=vi(raw,i)
  span,i=vi(raw,i);end=i+span;n,i=vi(raw,i);d=raw[i];i+=1;nd,i=vi(raw,i);ni,i=vi(raw,i);na,i=vi(raw,i)
  if flag&4:i+=4
  if off in (855638016,859832320):
   assert flag==0 and d==0 and nd==n==4194304 and na==0
   ins=raw[i+nd:i+nd+ni];pos=total=0
   while pos<len(ins):
    assert ins[pos]==1;z,pos=vi(ins,pos+1);total+=z
   assert total==n;blocks.append(raw[i:i+nd])
  off+=n;i=end
 assert len(blocks)==2;v=b''.join(blocks);assert v[3414016:3414020]==b'\x7fELF'
 return v
def exact_event_rewrite(name,raw,jraw,width,e):
 # Event 966 has a one-line fixed page. The literal long renaming overflowed
 # in twelve chapter variants. Compare the exact JP first two source rows.
 m=B.X.b.talk.inspect(raw);jm=B.X.b.talk.inspect(jraw);edits=[];log=[]
 src=[B.jtxt(z['raw']) for z in jm['strings'] if z['entry']==966]
 target=B.wide('Angélique parece muy bondadosa。')
 if src[:2]==['アンジェリカさんって、','とてもやさしそうなかたですよね。']:
  for rows,c in B.aq.groups(raw,m):
   if rows[0]['entry']!=966 or len(rows)!=1:continue
   z=rows[0];old=z['raw']
   if old not in [B.wide(v+' parece una persona muy bondadosa。') for v in ('Angélica','Angelica')]:continue
   assert B.native_width(target,width,e)<=B.aq.budgets(c,1)[0]
   edits.append((z['offset']-1,z['end']+1,b'\x01'+target+b'\0'))
   log.append(dict(resource=name,entry=966,offset=z['offset'],kind='JP-verified concise equivalent',changes=[['zone_casa',B.txt(old),B.txt(target),1]],jp_event_header_sha256=B.X.sha(B.Y.identity(jraw,jm)[966])))
 if edits:
  new,_=B.X.b.talk.replace(raw,edits);nm=B.X.b.talk.inspect(new)
  assert B.Y.identity(raw,m)==B.Y.identity(new,nm)==B.Y.identity(jraw,jm)
  assert B.X.A.control_projection(raw,m)==B.X.A.control_projection(new,nm);raw=new
 new,ap,un,unk=ORIG_REWRITE(name,raw,jraw,width,e)
 return new,log+ap,un,unk
ORIG_REWRITE=BB.old
BB.old=exact_event_rewrite
def main(base,jp,jpelf,jpdlc,bbdlc,donorpatch,metadata,out,work,rar,qa,packer):
 assert B.X.b.file_sha(base)==PIN and B.X.b.file_sha(jp)==JP
 work.mkdir(parents=True,exist_ok=True);s=B.F.extract(base);j=B.F.extract(jp);eb=B.F.member(base,B.X.EB);je=jpelf.read_bytes()
 e,ej=B.elf(eb,je);e,gfx=G.hud(e,je,j,donor(donorpatch),work)
 sp=B.t.nis_members(B.F.member(base,B.X.SP));jsp=B.t.nis_members(B.F.member(jp,B.X.SP))
 # Use source-anchored single-page rewrite and BB's continuation checks.
 B.rewrite=BB.rewrite
 mods,q=B.data(s|sp,j|jsp,e)
 print('ISO terminology',len(q['fixed']),len(q['talk']),len(q['unresolved']),len(q['source_unmatched']),flush=True)
 mods['sys7.txp'],gfx['reaction']=G.reaction(s['sys7.txp'],j['sys7.txp'],work)
 anm='PSP_GAME/USRDIR/ANMPACK.DAT'
 a,gfx['zones']=G.zones(B.F.member(base,anm),B.F.member(jp,anm),metadata,work)
 gfx['donor_patch_sha256']=B.X.b.file_sha(donorpatch)
 partitions={B.X.ST:B.W.start_pack(B.F.member(base,B.X.ST),{n:v for n,v in mods.items() if n in s},work,'bc',packer),B.X.SP:B.t.nis_repack(B.F.member(base,B.X.SP),{n:v for n,v in mods.items() if n in sp}),B.X.EB:e,anm:a}
 assert B.t.nis_members(partitions[B.X.SP])==sp|{n:v for n,v in mods.items() if n in sp}
 assert B.t.start_members(B.F.decompress(partitions[B.X.ST]))==s|{n:B.t.padn(v,16) for n,v in mods.items() if n in s}
 members=B.X.b.members_iso(base);end=base.stat().st_size;shutil.copyfile(base,out)
 with out.open('r+b') as f:
  for n,v in partitions.items():
   at,size,rec=members[n]
   if len(v)>((size+2047)//2048)*2048:
    at=end;end+=((len(v)+2047)//2048)*2048;f.truncate(end);f.seek(rec+2);f.write(struct.pack('<I',at//2048)+struct.pack('>I',at//2048))
   f.seek(at);f.write(v)
   if len(v)<size:f.write(bytes(size-len(v)))
   f.seek(rec+10);f.write(struct.pack('<I',len(v))+struct.pack('>I',len(v)))
  f.seek(16*2048+80);f.write(struct.pack('<I',end//2048)+struct.pack('>I',end//2048))
 assert set(B.X.b.members_iso(out))==set(members)
 assert all(B.F.member(out,n)==(partitions[n] if n in partitions else B.F.member(base,n)) for n in members)
 dest=work/'ULJS00244';dest.mkdir(exist_ok=True);dl=[];pairs=[('ISO/kis.dat',j['kis.dat'],s['kis.dat'])]
 for i in range(4):
  n=f'DL_JP_{i:02}.EDAT';orig=B.Y.overlay(jpdlc/n);current=B.Y.overlay(bbdlc/n)
  d,q1=B.data(current,orig,e);p=(bbdlc/n).read_bytes()
  # Apply identical term fixes only, never touch gameplay records.
  if d:
   newlz=B.W.start_pack(B.t.nis_members(p)['start_jp.lzs'],d,work,f'bc{i}',packer);p=B.t.nis_repack(p,{'start_jp.lzs':newlz})
  (dest/n).write_bytes(p);check=B.Y.overlay(dest/n);assert check==current|{n:B.t.padn(v,16) for n,v in d.items()}
  pairs.append((n,orig['kis.dat'],check['kis.dat']));q1['file']=n;q1['layout']=B.Z.audit(check,orig,e);q1['sha256']=B.X.sha(p);dl.append(q1)
  print('DLC',i,len(q1['fixed']),len(q1['talk']),len(q1['unresolved']),len(q1['source_unmatched']),flush=True)
 shutil.copyfile(bbdlc/'PARAM.PBP',dest/'PARAM.PBP')
 B.W.rar4([(f'ULJS00244/{p.name}',p) for p in sorted(dest.iterdir())],rar)
 q.update(version='P32BC experimental',base_sha256=PIN,source_sha256=JP,target_sha256=B.X.b.file_sha(out),target_bytes=out.stat().st_size,elf=ej,graphics=gfx,layout=B.Z.audit((s|sp)|mods,j|jsp,e),shop=B.Y.regression(je,e,pairs,B.a.BASE),dlc=dl,rar_sha256=B.X.b.file_sha(rar),runtime_verified=False,release_allowed=False)
 qa.write_text(json.dumps(q,ensure_ascii=False,indent=2)+'\n')
 print('READY',q['target_sha256'],flush=True)
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
