#!/usr/bin/env python3
"""P32AY: conservative follow-up to P32AX, not a final release."""
import collections,json,shutil,struct,sys,unicodedata
from pathlib import Path
V=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(V/'P32AX_CORRECTIVA'))
import build_ax as X
from shop_guard import regression
PIN='82b78b45933863796b10c8e1e9e8cfbff75a63997bd7bb617f93a6f759a5c474'
F=X.F; W=X.W;t=X.t
def identity(raw,m):
    return [raw[12+32*i:40+32*i] for i in range(m['n'])]
def decode(r):return unicodedata.normalize('NFKC',X.aq.decode(r))
def fix_variable(raw,jp):
    m=X.b.talk.inspect(raw);j=X.b.talk.inspect(jp)
    assert m['n']==j['n'] and identity(raw,m)==identity(jp,j)
    matches={g[0]['entry'] for g,c in X.aq.groups(jp,j) if g[0]['raw'].decode('cp932','replace')=='ご紹介いただいた『A1』ですが'}
    edits=[];audit=[]
    for g,c in X.aq.groups(raw,m):
        rows=[r['raw'] for r in g]
        if len(rows)!=3 or rows[1]!=bytes.fromhex('f0504131f051814181408281'):continue
        if decode(rows[0])!='En cuanto a' or decode(rows[2])!='quien usted nos recomendó、':continue
        assert g[0]['entry'] in matches, 'unmatched JP source identity'
        new=[rows[0],bytes.fromhex('f0504131f0518141'),X.A.A.wide('que usted nos recomendó:')]
        assert all(v.count(b'A1')==w.count(b'A1') for v,w in zip(rows,new))
        for r,n in zip(g,new):
            if r['raw']!=n:edits.append((r['offset']-1,r['end']+1,b'\x01'+n+b'\0'))
        audit.append({'entry':g[0]['entry'],'offset':g[0]['offset'],'jp_event_identity_sha256':X.sha(identity(jp,j)[g[0]['entry']]),'before':[decode(r) for r in rows],'after':[decode(r) for r in new]})
    if not edits:return raw,audit
    new,_=X.b.talk.replace(raw,edits);n=X.b.talk.inspect(new)
    assert identity(raw,m)==identity(new,n)
    assert [raw[a:z] for a,z,o in m['tokens'] if o!=1]==[new[a:z] for a,z,o in n['tokens'] if o!=1]
    return new,audit
def upper_bound(row,width,e):
    try:return width(row),'measured'
    except ValueError:
        if len(row)%2:return None,'unresolved'
        qs=[row[i:i+2] for i in range(0,len(row),2)];total=0;variable=False
        for q in qs:
            if q[:1]==b'A' and q[1] in range(48,58):total+=16*18;variable=True
            elif q==b'\x84\x9f':total+=14
            else:total+=width.m.adv.get(q,18)+3
        return total,'variable_upper_bound' if variable else 'static_upper_bound'
def audit_resources(resources,width,e):
    count=collections.Counter();suspects=[]
    for name,raw in resources.items():
        if not name.startswith('talk'):continue
        m=X.b.talk.inspect(raw)
        for g,c in X.aq.groups(raw,m):
            for r,cap in zip(g,X.aq.budgets(c,len(g))):
                w,kind=upper_bound(r['raw'],width,e);count[kind]+=1
                if w is None or w>cap:suspects.append({'resource':name,'entry':r['entry'],'offset':r['offset'],'kind':kind,'bound_px':w,'capacity_px':cap})
    return {'rows_by_class':dict(count),'possible_overflow':suspects}
def overlay(p):
    return t.start_members(F.decompress(t.nis_members(p.read_bytes())['start_jp.lzs']))
def main(base,jp,jpelf,jpdlc,axdlc,out,work,rar,qa,packer):
    assert X.b.file_sha(base)==PIN and X.b.file_sha(jp)==X.JP
    work.mkdir(parents=True,exist_ok=True);s=F.extract(base);j=F.extract(jp);e=F.member(base,X.EB)
    new,edits=fix_variable(s['talk00.dat'],j['talk00.dat']);assert len(edits)==35,len(edits)
    assert new!=s['talk00.dat']
    mods={'talk00.dat':new};st=W.start_pack(F.member(base,X.ST),mods,work,'ay',packer)
    assert t.start_members(F.decompress(st))==s|{"talk00.dat":t.padn(new,16)}
    members=X.b.members_iso(base);end=base.stat().st_size;shutil.copyfile(base,out)
    with out.open('r+b') as f:
        at,size,rec=members[X.ST]
        if len(st)>((size+2047)//2048)*2048:
            at=end;end+=((len(st)+2047)//2048)*2048;f.truncate(end);f.seek(rec+2);f.write(struct.pack('<I',at//2048)+struct.pack('>I',at//2048))
        f.seek(at);f.write(st)
        if len(st)<size:f.write(bytes(size-len(st)))
        f.seek(rec+10);f.write(struct.pack('<I',len(st))+struct.pack('>I',len(st)))
        f.seek(16*2048+80);f.write(struct.pack('<I',end//2048)+struct.pack('>I',end//2048))
    assert set(X.b.members_iso(out))==set(members)
    assert all(F.member(out,n)==(st if n==X.ST else F.member(base,n)) for n in members)
    dest=work/'ULJS00244';dest.mkdir(exist_ok=True);dlog=[];pairs=[('ISO/kis.dat',j['kis.dat'],s['kis.dat'])]
    for i in range(4):
        n=f'DL_JP_{i:02}.EDAT';q=overlay(jpdlc/n);a=overlay(axdlc/n);p=(axdlc/n).read_bytes()
        # Do not alter distinct DLC events: inspect their actual source and target.
        v,log=fix_variable(a['talk00.dat'],q['talk00.dat'])
        if log:
            olz=t.nis_members(p)['start_jp.lzs'];lz=W.start_pack(olz,{'talk00.dat':v},work,f'ay{i}',packer)
            p=t.nis_repack(p,{'start_jp.lzs':lz})
        (dest/n).write_bytes(p);d=overlay(dest/n)
        assert d==a|{'talk00.dat':t.padn(v,16)};pairs.append((n,q['kis.dat'],d['kis.dat']))
        dlog.append({'file':n,'base_sha256':X.b.file_sha(axdlc/n),'target_sha256':X.sha(p),'variable_dialogues_changed':len(log)})
    shutil.copyfile(axdlc/'PARAM.PBP',dest/'PARAM.PBP')
    W.rar4([(f'ULJS00244/{p.name}',p) for p in sorted(dest.iterdir())],rar)
    shop=regression(jpelf.read_bytes(),F.member(out,X.EB),pairs,X.a.BASE)
    talk=audit_resources((s|mods)|t.nis_members(F.member(out,X.SP)),X.aq.Width(e,s|mods),e)
    report={'version':'P32AY experimental','base_sha256':PIN,'source_sha256':X.JP,'target_sha256':X.b.file_sha(out),'target_bytes':out.stat().st_size,
      'iso_members_unchanged':len(members)-1,'start_resource_changed':'talk00.dat','variable_dialogue_corrections':edits,'talk_audit':talk,'shop_guard':shop,'dlc':dlog,
      'rar_sha256':X.b.file_sha(rar),'rar_bytes':rar.stat().st_size,'runtime_verified':False,'release_allowed':False}
    qa.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n');print('READY',report['target_sha256'],len(edits),talk['rows_by_class'],len(talk['possible_overflow']),shop['synthetic_price_execution_cases'],flush=True)
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
