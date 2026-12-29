#!/usr/bin/env python3
"""P32AX: cumulative source-identity, economy, glyph metrics and TALK layout.
Only user-provided input images; game assets are never bundled in source.
"""
import collections,functools,hashlib,json,re,shutil,struct,sys,unicodedata,string
from pathlib import Path
V=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(V/'P32AW_INTEGRAL'))
import build_aw as W
A=W.A;F=A.F;b=A.b;t=A.t;aq=A.aq;a=A.a;I=A.I
PIN='12f9ff3f247526cc92586047db8d5251f0fe2d6beff5007e62f3188862cd2efd'
JP=A.JP
SP='PSP_GAME/USRDIR/SCRIPTPACK.DAT'
ST='PSP_GAME/USRDIR/START_JP.LZS'
EB='PSP_GAME/SYSDIR/EBOOT.BIN'
def sha(x):return hashlib.sha256(x).hexdigest()
def text(x):
    return unicodedata.normalize('NFKC',aq.decode(x))
def put(buf,o,n,val):
    assert len(val)<n and b'\0' not in val
    buf[o:o+n]=val.ljust(n,b'\0')
def term(x):return A.encode_mixed(x)
def metrics(st,e):
    f,ft,raw,pix,cl=F.prepare(st);oldft=ft[:];oldpix=[p[:] for p in pix]
    allowed=[set(),set()];pairs={};log=[]
    # FTD holds the native left/right blank columns. Old wide substitutions
    # and private accents kept the earlier, often incompatible FTD values.
    # Recompute from the actual bitmap, not from the nominal cell.
    codes=[(c,q) for c in string.ascii_letters+string.digits for q in [c.encode(),F.wide(c)]]
    codes += [(c,q) for c,q in F.CODES.items()]
    for c,q in codes:
        idx=F.idx(q);g=f[idx];z=F.glyph(pix,cl,g)
        xs=[k%14 for k,v in enumerate(z) if v]
        if not xs:continue
        left,right=min(xs),max(xs);w=right-left+1
        old=ft[idx];ft[idx]=left|((13-right)<<8)
        if len(q)==1 and c in string.ascii_letters:off=3900896+2*(q[0]-65)
        elif q[0]==130:off=3901856+2*(q[1]-64)
        elif q[0]==240:off=3902368+2*(q[1]-64)
        else:off=None
        adv,k,_=a.props(e,q)
        if off is not None:
            # ASCII digits are converted to full-width by the renderer.
            # Use the native width and at least one ink-free pixel.
            target=w+1
            if c.isdigit():target=max(target,adv)
            e[off:off+2]=bytes((left,target))
            if q[0]==240:e[3900700+2*(q[1]-64):3900702+2*(q[1]-64)]=bytes((left,target))
            if k and c.isalpha():pairs[k]=(q,w,target)
        log.append(dict(char=c,code=q.hex(),gid=g,bounds=[left,right],ftd_before=old,ftd_after=ft[idx],advance=a.props(e,q)[0]))
    # 1px minimum physical gap. Keep all non-Latin pairs unchanged.
    changes=0
    for k,(q,w,adv) in pairs.items():
        for j in pairs:
            off=3902756+1536+k*60+j//2;sh=4*(j%2)
            reduction=adv-w-1;val=reduction+3;assert 0<=val<=15
            n=(e[off]&~(15<<sh))|(val<<sh)
            changes+=n!=e[off];e[off]=n
            assert adv-(((e[off]>>sh)&15)-3)-w==1
    # Check actual digit bitmap baseline on the path used at draw time.
    digits={}
    for c in string.digits:
        q=F.wide(c);g=F.glyph(pix,cl,f[F.idx(q)]);ys=[k//14 for k,v in enumerate(g) if v]
        digits[c]=[min(ys),max(ys)]
    assert len(set(x[1] for x in digits.values()))==1
    for p,old in zip(pix,oldpix):assert p==old
    return {'fontB.ftd':struct.pack('<11616H',*ft)},dict(glyphs=log,ftd_changed=sum(x!=y for x,y in zip(ft,oldft)),pairs=len(pairs)**2,changed_pairs=changes,minimum_gap_px=1,wide_digit_baselines=digits,bitmap_pixels_unchanged=True)
def fixed(st,j):
    out={};report={}
    for name,stride,newstride,parts in [('kis.dat',148,148,[(78,148)]),('mapinfo.dat',96,128,[(0,12),(40,96)]),('ritem.dat',92,92,[(0,4),(60,92)]),('char.dat',200,200,[(24,200)]),('takara.dat',8,8,[(0,8)]),('magic.dat',116,256,[(0,18)]),('skill.dat',94,128,[(0,16)]),('com.dat',92,256,[(80,92)]),('attach.dat',46,128,[(0,3)])]:
        old=st[name];ori=j[name];new=bytearray(old);assert (len(ori)-8)//stride==(len(old)-8)//newstride
        n=(len(ori)-8)//stride;changes=[]
        for k in range(n):
            x=8+k*stride;y=8+k*newstride
            for lo,hi in parts:
                p=old[y+lo:y+hi];q=ori[x+lo:x+hi]
                if p!=q:
                    changes.append(dict(record=k,field=[lo,hi],changed_bytes=sum(u!=v for u,v in zip(p,q)),price_before=struct.unpack_from('<I',old,y+80)[0] if name=='kis.dat' else None,price_original=struct.unpack_from('<I',ori,x+80)[0] if name=='kis.dat' else None))
                    new[y+lo:y+hi]=q
        for k in range(n):
            x=8+k*stride;y=8+k*newstride
            assert all(new[y+lo:y+hi]==ori[x+lo:x+hi] for lo,hi in parts)
        report[name]=dict(records=n,metadata_fields=parts,changes=changes)
        if bytes(new)!=old:out[name]=bytes(new)
    k=bytearray(out['kis.dat'])
    for i in (0,2,4,11):
        at=8+i*148;assert k[at+21]==0 and k[at+22]!=0
        desc=bytes(k[at+22:at+78]).split(b'\0')[0]
        if i==4:desc=term('Aumenta aún más la fuerza de agarre.')
        put(k,at+21,57,desc)
    assert all(k[8+i*148+78:8+(i+1)*148]==j['kis.dat'][8+i*148+78:8+(i+1)*148] for i in range(253))
    out['kis.dat']=bytes(k);report['kis.dat']['corrected_description_offsets']=[0,2,4,11]
    # Character/location prompts use this exact record name, distinct from travel.
    c=bytearray(st['char.dat'])
    for i,needle,new in [(152,b'Tienda de udon','Udon Yamasemi'),(153,b'Compa','Compañía Rosenqueen')]:
        o=8+i*200;assert c[o:o+24].startswith(needle)
        put(c,o,24,term(new));assert c[o+24:o+200]==j['char.dat'][o+24:o+200]
        report['char.dat'].setdefault('place_names',[]).append(dict(record=i,new=new))
    out['char.dat']=bytes(c)
    return out,report
def elf(e):
    log=[];added=bytearray();shoff=struct.unpack_from('<I',e,32)[0]
    def w(o):return struct.unpack_from('<I',e,o)[0]
    def patch(o,old,new,kind):
        assert w(o)==old,(o,hex(w(o)),hex(old))
        struct.pack_into('<I',e,o,new);log.append(dict(offset=o,before=hex(old),after=hex(new),kind=kind))
    def imm(o,r,s,old,new,kind):patch(o,I(9,r,s,old),I(9,r,s,new),kind)
    def dat(z):
        o=shoff+len(added);added.extend(z+b'\0');added.extend(b'\0'*(-len(added)%4));return o
    def ptr(hi,lo,r,o,kind):
        ad=a.BASE+o
        patch(hi,w(hi),I(15,r,'zero',(ad+32768)>>16),kind+' high')
        patch(lo,w(lo),I(9,r,r,ad&65535),kind+' low')
    for p in [260748,260788]:imm(p,'a0','s1',8,43,'skip choices clear cursor')
    for o,v in [(769532,'Sí'),(769540,'No')]:put(e,o,8,term(v))
    # title source is original English text, not a graphic
    assert bytes(e[792348:792370])==A.A.wide('MAP CLEAR!!')
    title=term('¡Fase superada!');put(e,792348,24,title)
    imm(588008,'a0','zero',157,(480-a.measure(e,title))//2,'center results title')
    x=dat(term('Por vencer enemigos')+b'|%d');ptr(588144,588152,'a1',x,'result reward source')
    # Reuse full names in both travel and shop headers. 23-byte native slot.
    for o in (709324,784816):
        assert bytes(e[o:o+19])==b'Comercio Rosenqueen'
        put(e,o,23,term('Compañía Rosenqueen'))
    # Japanese source original merchant location is the Yamasemi udon shop.
    # UI names are all full words where byte slots permit.
    # Battle panel: label spans x+8..32 and numeric text begins x+24.
    # Move label to +4, digits to +32, bars to +34; fixed right edge +133.
    for o,r in [(334876,'s3'),(335720,'s2')]:
        imm(o,'a2',r,8,4,'battle PV PE label clearance')
    for o,r in [(335072,'s3'),(335120,'s3'),(335224,'s3'),(335916,'s2'),(335964,'s2'),(336068,'s2')]:
        imm(o,'a0',r,27,34,'battle PV PE bar start')
        imm(o+24,'a3','zero',106,99,'battle PV PE bar width')
    for o,r in [(335172,'s3'),(335276,'s3'),(336016,'s2'),(336116,'s2')]:
        imm(o,'v1',r,24,32,'battle PV PE numeric anchor')
    # Full armor category; both callers reference the same original slot.
    assert bytes(e[785924:785930])==b'Armad.'
    armor=term('Armaduras');o=dat(armor)
    ptr(387680,387700,'t0',o,'full armor category')
    ptr(388184,388188,'s1',o,'full armor category')
    need=a.measure(e,armor,True)+16
    if need>91:imm(387616,'a3','zero',91,need,'armor category box')
    # Append only new format string; preserve all existing virtual addresses.
    added.extend(b'\0'*(-len(added)%16));n=len(added);ph=struct.unpack_from('<I',e,28)[0];shn=struct.unpack_from('<H',e,48)[0]
    assert ph==52 and struct.unpack_from('<II',e,ph+16)==(shoff-84,shoff-84)
    e=e[:shoff]+added+e[shoff:];struct.pack_into('<I',e,32,shoff+n);struct.pack_into('<II',e,ph+16,shoff-84+n,shoff-84+n)
    for i in range(shn):
        o=shoff+n+40*i;typ,flags,addr,off=struct.unpack_from('<IIII',e,o+4)
        if off>=shoff:assert not flags&2;struct.pack_into('<I',e,o+16,off+n)
    return bytes(e),log
def rewrite(name,raw,source,width,e):
    m=b.talk.inspect(raw);jm=b.talk.inspect(source)
    assert m['n']==jm['n'] and [raw[12+32*i:40+32*i] for i in range(m['n'])]==[source[12+32*i:40+32*i] for i in range(jm['n'])]
    jpby=collections.defaultdict(str)
    for r in jm['strings']:jpby[r['entry']]+=' '+r['raw'].decode('cp932','replace')
    pages=list(aq.groups(raw,m));edits=[];log=[];i=0
    # Symbols verified in the same native font draw path, not text substitutions.
    def measure(row):
        try:return width(row)
        except ValueError:
            if len(row)%2:raise
            # Native button glyphs have the proven 18px fixed width.
            qs=[row[k:k+2] for k in range(0,len(row),2)]
            if all(q in width.m.adv or q in (b'\x81\x9b',b'\x81\x7e',b'\x81\xa2',b'\x81\xa0',b'\x84\x9f',b'\x87\x40',b'\x87\x41',b'\x87\x42') for q in qs):
                return a.measure(e,row,True)
            raise
    def plain(rows):
        if any(len(r)%2 or r.startswith(b'\x1b') or aq.SPACE*2 in r for r in rows):return False
        try:
            for row in rows:
                measure(row);s=text(row)
                if not any(c.isalpha() for c in s) or '\u3000\u3000' in s or any(c in s for c in '♪¥'):return False
            return True
        except (ValueError,UnicodeError):return False
    def fit(joined,ctx):
        if ctx[1]>2:return None
        words=b.split_words(joined);caps=aq.budgets(ctx,3-ctx[1])
        @functools.lru_cache(None)
        def solve(i,k):
            if i==len(words):return ()
            if k>=len(caps):return None
            candidates=[]
            for n in range(i+1,len(words)+1):
                r=aq.SPACE.join(words[i:n])
                if len(r)>128 or measure(r)>caps[k]:break
                candidates.append((n,r))
            for n,r in reversed(candidates):
                tail=solve(n,k+1)
                if tail is not None:return (r,)+tail
            return None
        return solve(0,0)
    while i<len(pages):
        g,ctx=pages[i];j=i;entry=g[0]['entry'];rows=[r['raw'] for r in g]
        if not plain(rows):i+=1;continue
        if any(text(r).endswith((':','-','—','－')) for r in rows[:-1]):i+=1;continue
        # No page merge across speaker/voice/choice/action changes:
        # only a lone page opcode within one confirmed JP event.
        while j+1<len(pages):
            h,ctx2=pages[j+1];more=[r['raw'] for r in h]
            last=text(rows[-1]);first=text(more[0])
            if raw[pages[j][0][-1]['end']+1:h[0]['offset']-1]!=b'\x02' or h[0]['entry']!=entry or ctx[0]!=ctx2[0] or ctx2[1]!=0:break
            if not plain(more) or not first or last.endswith(('.', '。','!','?','…','！','？',':','：','-','－')):break
            if not(first[0].islower() or first.startswith(('Madre','Luz','Oscuro','Rosenqueen','Rosen Queen','Prier','Culotte','Alouette','Demonios','Eringa','Eringya'))):break
            try:trial=fit(aq.SPACE.join(rows+more),ctx)
            except (ValueError,SystemExit):break
            if trial is None:break
            rows+=more;j+=1
        joined=aq.SPACE.join(rows);modified=joined;termcount=0
        # Only when the same JP event actually names Rosenqueen's company.
        if 'ローゼンクイーン' in jpby[entry]:
            for x in ('Compañía Rosen Queen','compañía Rosen Queen','compañía Rosenqueen','Comercio Rosenqueen'):
                q=A.A.wide(x);z=A.A.wide('Compañía Rosenqueen')
                cnt=modified.count(q);modified=modified.replace(q,z);termcount+=cnt
        try:new=fit(modified,ctx)
        except (ValueError,SystemExit):new=None
        if new is not None:
            # Prevent new rows if original group did not have sufficient
            # proven row state; known ordinary pages can use all 3 rows.
            if len(new)>len(g) and not ctx[2] and j==i and all(measure(r)<=c for r,c in zip(rows,aq.budgets(ctx,len(rows)))):new=None
        if new is not None and (j!=i or list(new)!=[r['raw'] for r in g]):
            assert aq.SPACE.join(new)==modified
            o=g[0]['offset']-1;z=pages[j][0][-1]['end']+1
            edits.append((o,z,b''.join(b'\x01'+r+b'\0' for r in new)))
            log.append(dict(entry=entry,offset=o,pages_removed=j-i,rows_before=len(rows),rows_after=len(new),term_changes=termcount,widths=[measure(r) for r in new],budgets=aq.budgets(ctx,len(new)),source_jp_event_sha256=sha(jpby[entry].encode())))
        else:j=i
        i=j+1
    result,_=b.talk.replace(raw,edits);check=b.talk.inspect(result)
    # A content-independent nontext projection prevents copying text from
    # a different event or silently changing branch/portrait/speaker controls.
    assert [raw[x:z] for x,z,o in m['tokens'] if o not in (1,2)]==[result[x:z] for x,z,o in check['tokens'] if o not in (1,2)]
    assert sum(o==2 for _,_,o in m['tokens'])-sum(o==2 for _,_,o in check['tokens'])==sum(x['pages_removed'] for x in log)
    assert [raw[12+32*i:40+32*i] for i in range(m['n'])]==[result[12+32*i:40+32*i] for i in range(check['n'])]
    qa,un,over=aq.audit_stream(result,width)
    return result,log,dict(summary=qa,overflow=over,unmeasured_possible_overflow=[x for x in un if x['may_overflow']])
def build(base,jp,out,packer,work,qa,map_donor):
    assert b.file_sha(base)==PIN and b.file_sha(jp)==JP
    work.mkdir(parents=True,exist_ok=True)
    st=F.extract(base);j=F.extract(jp);e=bytearray(F.member(base,EB))
    changes,report=fixed(st,j);font,fq=metrics(st,e);changes.update(font)
    e,eq=elf(e);width=aq.Width(e,st|changes)
    oldpack=F.member(base,SP);sp=t.nis_members(oldpack);jsp=t.nis_members(F.member(jp,SP));talklog={};pc={};tot=collections.Counter()
    for name,raw in (st|sp).items():
        if not name.startswith('talk'):continue
        new,log,r=rewrite(name,raw,(j|jsp)[name],width,e)
        if new!=raw:(changes if name in st else pc)[name]=new
        r['edits']=log;talklog[name]=r
        tot.update(resources=1,edits=len(log),pages_removed=sum(x['pages_removed'] for x in log),term_changes=sum(x['term_changes'] for x in log),rows=r['summary']['rows'],measured=r['summary']['measured'],overflow=len(r['overflow']),unmeasured=r['summary']['unmeasured'])
        print(name,'edits',len(log),'pages',sum(x['pages_removed'] for x in log),'overflow',len(r['overflow']),flush=True)
    modfiles={EB:e,ST:W.start_pack(F.member(base,ST),changes,work,'ax',packer),SP:t.nis_repack(oldpack,pc)}
    assert t.nis_members(modfiles[SP])==sp|pc
    bgname='PSP_GAME/USRDIR/BGPACK.DAT';bg=F.member(base,bgname);bgm=t.nis_members(bg)
    original=bgm['wmap_03.txp'];donor=map_donor.read_bytes()
    assert sha(original)=='e1bbff94bdb7cea95e401bb51671cecea25870912527be36072493e98e1ccc50'
    assert sha(donor)=='3ec3374a867ef2193fe5f907f427b83d9c0361c7a299b66db3d080e09dcc4b21'
    assert donor[:1040]==original[:1040] and len(donor)==len(original)
    import numpy as np
    pix0=W.U(original,512,256,1040,8);pix1=W.U(donor,512,256,1040,8)
    ys,xs=np.where(pix0!=pix1)
    assert (int(xs.min()),int(ys.min()),int(xs.max()),int(ys.max()))==(73,153,237,190)
    assert bg.count(original)==1;newbg=bg.replace(original,donor,1)
    assert t.nis_members(newbg)==bgm|{'wmap_03.txp':donor}
    modfiles[bgname]=newbg
    mapreport=dict(source_library_name=map_donor.name,original_sha256=sha(original),donor_sha256=sha(donor),modified_pixels=len(xs),bbox=[73,153,237,190],palette_and_header_unchanged=True,other_bgpack_members_unchanged=len(bgm)-1)

    members=b.members_iso(base);end=base.stat().st_size;shutil.copyfile(base,out)
    with out.open('r+b') as f:
        for name,data in modfiles.items():
            at,size,rec=members[name]
            if len(data)>((size+2047)//2048)*2048:
                at=end;end+=((len(data)+2047)//2048)*2048;f.truncate(end);f.seek(rec+2);f.write(struct.pack('<I',at//2048)+struct.pack('>I',at//2048))
            f.seek(at);f.write(data)
            if len(data)<size:f.write(bytes(size-len(data)))
            f.seek(rec+10);f.write(struct.pack('<I',len(data))+struct.pack('>I',len(data)))
        f.seek(16*2048+80);f.write(struct.pack('<I',end//2048)+struct.pack('>I',end//2048))
    assert set(b.members_iso(out))==set(members)
    assert all(F.member(out,n)==modfiles.get(n,F.member(base,n)) for n in members)
    info=dict(version='P32AX experimental',base_sha256=PIN,source_sha256=JP,target_sha256=b.file_sha(out),target_bytes=out.stat().st_size,fixed_tables=report,font=fq,map_graphic=mapreport,elf_changes=eq,talk_summary=dict(tot),talk=talklog,unchanged_iso_members=len(members)-len(modfiles),runtime_verified=False,release_allowed=False)
    qa.write_text(json.dumps(info,ensure_ascii=False,indent=2)+'\n');print('READY',info['target_sha256'],dict(tot),flush=True)
if __name__=='__main__':build(*map(Path,sys.argv[1:]))
