#!/usr/bin/env python3
"""P32AZ: byte-safe exterior names and source-locked native layout audit."""
import collections,json,shutil,struct,sys,unicodedata
from pathlib import Path
V=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(V/'P32AY_REGRESION'))
import build_ay as Y
X=Y.X;F=Y.F;W=Y.W;t=Y.t;a=X.a
PIN='c09ca35729c375aa3b9d2f72c2c9921fcadb63c2ce799901e07f0c0c0620b5bd'
def decode_mixed(row):
    return unicodedata.normalize("NFKC","".join(X.aq.CUSTOM.get(q) or q.decode("cp932") for q in a.units(row)))
def names(s,j,e):
    old=s['char.dat'];new=bytearray(old);o=8+153*200
    before=old[o:o+24].split(b'\0')[0]
    assert before==X.term('Compañía Rosenqueen')
    assert j['char.dat'][o:o+24].split(b'\0')[0].decode('cp932')=='ローゼンクイーン商会'
    # The field prompt cut the 22-byte form after the 21st byte in AX.
    # The single-byte q maps to the exact same native bitmap as wide q.
    q=b'q';wide=F.wide('q')
    f,ft,raw,pix,cl=F.prepare(s)
    assert f[F.idx(q)]==f[F.idx(wide)]
    assert ft[F.idx(q)]==ft[F.idx(wide)]
    assert a.props(e,q)[0]==a.props(e,wide)[0]
    after=before.replace(wide,q)
    assert len(after)==21 and len(before)==22
    assert decode_mixed(after)==decode_mixed(before)=='Compañía Rosenqueen'
    new[o:o+24]=after.ljust(24,b'\0')
    assert new[:o]==old[:o] and new[o+24:]==old[o+24:]
    assert new[o+24:o+200]==j['char.dat'][o+24:o+200]
    return bytes(new),{'record':153,'before_bytes':len(before),'after_bytes':len(after),'font_glyph_id':f[F.idx(q)],'before_width':a.measure(e,before,True),'after_width':a.measure(e,after,True),'name':decode_mixed(after),'source_name':j['char.dat'][o:o+24].split(b'\0')[0].decode('cp932'),'field_runtime_tested':False}
def audit(resources,source,e):
    width=X.aq.Width(e,resources);parts,lab=a.routine()
    # AT changed a single tail jump to the ink-edge helper; execute the actual
    # installed code, not the earlier AR routine in isolation.
    parts={k:e[k:k+len(v)] for k,v in parts.items()}
    at=3901320;word=struct.unpack_from('<I',e,at)[0]
    assert word>>26==2
    helper=((word&0x3ffffff)<<2)-a.BASE
    parts[helper]=e[helper:helper+28]
    total=collections.Counter();suspects=[];differences=[];identity={}
    for name,raw in resources.items():
        if not name.startswith('talk'):continue
        m=X.b.talk.inspect(raw);j=X.b.talk.inspect(source[name])
        assert m['n']==j['n'] and Y.identity(raw,m)==Y.identity(source[name],j),name
        identity[name]=m['n']
        for g,c in X.aq.groups(raw,m):
            for r,cap in zip(g,X.aq.budgets(c,len(g))):
                row=r['raw'];kind='native_metric'
                try:w=width(row)
                except ValueError:
                    if len(row)%2:w=None;kind='unresolved'
                    elif any(q[:1]==b'A' and q[1] in range(48,58) for q in [row[i:i+2] for i in range(0,len(row),2)]):
                        w,kind=Y.upper_bound(row,width,e)
                    else:
                        kind='native_symbol'
                        model=a.measure(e,row,True)
                        machine=a.simulate(parts,e,row,lab['selector'])
                        w=max(model,machine)
                        if model!=machine:differences.append({'resource':name,'entry':r['entry'],'offset':r['offset'],'model':model,'machine':machine})
                total[kind]+=1
                if w is None or w>cap:suspects.append({'resource':name,'entry':r['entry'],'offset':r['offset'],'kind':kind,'bound_px':w,'capacity_px':cap})
    assert not suspects, f'Unresolved or overflowing TALK rows: {suspects[:5]}'
    return {'rows_by_class':dict(total),'possible_overflow':suspects,'machine_model_differences':differences,'source_event_identity_counts':identity}
def main(base,jp,jpelf,jpdlc,aydlc,out,work,rar,qa,packer):
    assert X.b.file_sha(base)==PIN and X.b.file_sha(jp)==X.JP
    work.mkdir(parents=True,exist_ok=True);s=F.extract(base);j=F.extract(jp);e=F.member(base,X.EB)
    new,nameslog=names(s,j,e);mods={'char.dat':new}
    st=W.start_pack(F.member(base,X.ST),mods,work,'az',packer)
    assert t.start_members(F.decompress(st))==s|{"char.dat":t.padn(new,16)}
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
        n=f'DL_JP_{i:02}.EDAT';q=Y.overlay(jpdlc/n);r=Y.overlay(aydlc/n);p=(aydlc/n).read_bytes()
        assert 'char.dat' in r and 'char.dat' in q
        v,log=names(r,q,e)
        if v!=r['char.dat']:
            olz=t.nis_members(p)['start_jp.lzs'];lz=W.start_pack(olz,{'char.dat':v},work,f'az{i}',packer)
            p=t.nis_repack(p,{'start_jp.lzs':lz})
        (dest/n).write_bytes(p);d=Y.overlay(dest/n)
        assert d==r|{'char.dat':t.padn(v,16)};pairs.append((n,q['kis.dat'],d['kis.dat']))
        dlog.append({'file':n,'base_sha256':X.b.file_sha(aydlc/n),'target_sha256':X.sha(p),'name':log,'talk':audit(d,q,e)})
    shutil.copyfile(aydlc/'PARAM.PBP',dest/'PARAM.PBP')
    W.rar4([(f'ULJS00244/{p.name}',p) for p in sorted(dest.iterdir())],rar)
    shop=Y.regression(jpelf.read_bytes(),F.member(out,X.EB),pairs,a.BASE)
    talk=audit((s|mods)|t.nis_members(F.member(out,X.SP)),j|t.nis_members(F.member(jp,X.SP)),e)
    report={'version':'P32AZ experimental','base_sha256':PIN,'source_sha256':X.JP,'target_sha256':X.b.file_sha(out),'target_bytes':out.stat().st_size,'iso_members_unchanged':len(members)-1,'start_resource_changed':'char.dat','exterior_name':nameslog,'talk_audit':talk,'shop_guard':shop,'dlc':dlog,'rar_sha256':X.b.file_sha(rar),'rar_bytes':rar.stat().st_size,'runtime_verified':False,'release_allowed':False}
    qa.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    print('READY',report['target_sha256'],talk['rows_by_class'],len(talk['possible_overflow']),shop['synthetic_price_execution_cases'],flush=True)
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
