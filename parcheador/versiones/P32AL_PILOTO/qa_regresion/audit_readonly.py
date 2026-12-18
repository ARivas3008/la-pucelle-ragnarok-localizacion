#!/usr/bin/env python3
"""Read-only regression audit of an authenticated P32AJ image.
No game text, image assets, or ISO bytes are written to the report.
Run from the repository with --repo, supplying the two local ISO paths.
"""
import argparse, collections, hashlib, json, re, sys, unicodedata, gzip, base64, importlib.util
from pathlib import Path
JAPANESE = re.compile(r'[\u3040-\u30ff\u3400-\u9fff]')
KANA = re.compile(r'[\u3041-\u3096\u30a1-\u30fa]')
LATIN = re.compile(r'[A-Za-zÁÉÍÓÚÜÑáéíóúüñ]')
JP_RUN=re.compile(rb'(?:[\x81-\x9f\xe0-\xef][\x40-\x7e\x80-\xfc]){3,}(?=\x00)')
ALL_JP=re.compile(r'[\u3000-\u30ff\u3400-\u9fff\uff00-\uffef]+')
HASHES = {'original':'304b5dc4c51b06abed312c2215215a55ec20326dea4adfd960f913790fd1dfc1','candidate':'14cd96fceb36f90f3341c479d751e2caeed3c2bbecbd52e153bf9235090e2b1e'}
ATLAS_HASHES = {
'item.txp':'5a3eda459d4d3e5bb8e8b960b0ef7c5a33413ed70fc1dc4cf805e4e6e18b088e',
'sys3.txp':'f70e15a82deba34fa52e11a2d221ddcfded53ba84c944f699567159c257ef903',
'sys4.txp':'527bbe052ca292e739d79951b49cadee40476c0c412ec328b90a6bff4566cc7a',
'sys5.txp':'525aab7db73a9f82213976dcea68e27836459b276b932aa5d93ee81253781130',
'sys6.txp':'6ab838d2dc34eddd1cad7f6b348eb2c7fc19bc0a408bc0b92a930b074eb665ec'}
def check(ok,msg):
    if not ok: raise ValueError(msg)
def sha(b):return hashlib.sha256(b).hexdigest()
def filehash(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def decode_units(raw, custom, single=False):
    out=[]; codes=[]; i=0; errors=0
    while i<len(raw):
        b=raw[i]; q=raw[i:i+2]
        if single and b==0x1b:
            i+=1;continue
        if not single and len(q)==2 and q[:1]==b'A' and q[1:2] in tuple(bytes([k]) for k in range(48,58)):
            out.append(' ');codes.append(None);i+=2;continue
        if (0x81<=b<=0x9f or 0xe0<=b<=0xfc) and len(q)==2:
            v=q;i+=2
        elif single and 0x20<=b<=0x7e:
            v=raw[i:i+1];i+=1
        else:
            errors+=1;i+=1;continue
        try:c=custom[v] if v in custom else v.decode('cp932')
        except UnicodeDecodeError:errors+=1;continue
        out.append(c);codes.append(v)
    return ''.join(out),codes,errors
def classify(s):
    j=bool(JAPANESE.search(s));l=bool(LATIN.search(unicodedata.normalize('NFKC',s)))
    return 'mixed' if j and l else 'jp' if j else 'latin' if l else 'other'
def fontid(code,maps):
    if code is None:return 0
    if len(code)==1:return maps[0][code[0]]
    if code[0]==0x82:return maps[1][code[1]]
    if code[0]==0xf0:return maps[2][code[1]]
    return 0
def audit_talk(raw, src, inspect, custom, maps):
    m=inspect(raw);old=inspect(src);c=collections.Counter();issues=[]
    check(not m['unknown'] and not old['unknown'],'unknown TALK opcode')
    n=m['n']; check(n==old['n'],'event count')
    meta_equal=all(raw[12+32*i:40+32*i]==src[12+32*i:40+32*i] for i in range(n))
    c['events']=n;c['records']=len(m['strings']);c['original_records']=len(old['strings'])
    c['event_metadata_equal']=meta_equal
    for r in m['strings']:
        b=r['raw']; choice=bool(r.get('choice'));special=b.startswith(b'\x1b')
        text,codes,errors=decode_units(b,custom,single=special)
        k=classify(text);c[k]+=1;c['choices']+=choice
        loc={'offset':r['offset'],'event_index':r['entry'],'choice':choice,'record_bytes':len(b)}
        for condition,name in [(errors>0,'decode_anomaly'),(k in ('jp','mixed'),'japanese_candidate'),(special,'marker_1b'),(not special and len(b)>64,'over_64_bytes'),(bool(text) and text.endswith((' ','\u3000')),'trailing_space'),(bool(text) and text.startswith((' ','\u3000')),'leading_space')]:
            if condition:
                c[name]+=1
                if name!='trailing_space' and name!='leading_space':issues.append(dict(loc,reason=name))
        for a,z in zip(codes,codes[1:]):
            if a is None or z is None:continue
            # Only alphanumeric/punctuation pairs on the Latin route; a space is a word separator.
            a1=custom.get(a) or a.decode('cp932',errors='replace');z1=custom.get(z) or z.decode('cp932',errors='replace')
            a1=unicodedata.normalize('NFKC',a1);z1=unicodedata.normalize('NFKC',z1)
            if k!='latin' or a1.isspace() or z1.isspace():continue
            c['adjacent_nonspace_latin_pairs']+=1
            if not(fontid(a,maps) and fontid(z,maps)):
                c['pairs_outside_kerning_map']+=1
    return dict(c),issues
def jp_runs(raw,lo=0,hi=None):
    hits=[]
    for f in JP_RUN.finditer(raw[lo:hi]):
        try:s=f.group().decode('cp932')
        except UnicodeDecodeError:continue
        if KANA.search(s) and ALL_JP.fullmatch(s):
            hits.append({'offset':lo+f.start(),'bytes':len(f.group())})
    return hits
def script_candidates(raw,custom):
    c=collections.Counter();issues=[]
    # Only documented 00 32 length string NUL anchors; not full script grammar.
    for f in re.finditer(rb'\x00\x32',raw):
        a=f.end()+1
        if a>len(raw):continue
        n=raw[a-1]
        if n<3 or a+n>len(raw) or raw[a+n-1]!=0 or b'\0' in raw[a:a+n-1]:continue
        txt,codes,errors=decode_units(raw[a:a+n-1],custom,single=True)
        if errors:continue
        k=classify(txt)
        if k=='other':continue
        c['candidate_records']+=1;c[k]+=1;c['trailing_space']+=txt.endswith((' ','\u3000'))
        if k in ('jp','mixed'):issues.append({'offset':a,'bytes':n-1,'class':k})
    return dict(c),issues
def run(original,candidate,repo,standalone=False):
    deps=repo/'parcheador/versiones/P29A/p27/dependencias'
    app=repo/'parcheador/app/scripts'
    sys.path[:0]=[str(deps),str(app)]
    import fontb_p11 as f,talk_p15 as t,formato_talk as talk
    paths={'original':original,'candidate':candidate}
    for k,v in paths.items():check(filehash(v)==HASHES[k],f'{k}: wrong SHA')
    src=f.extract(original);dst=f.extract(candidate)
    srcsp=t.nis_members(f.member(original,'PSP_GAME/USRDIR/SCRIPTPACK.DAT'))
    dstsp=t.nis_members(f.member(candidate,'PSP_GAME/USRDIR/SCRIPTPACK.DAT'))
    old=src|srcsp;new=dst|dstsp
    elf=f.member(candidate,'PSP_GAME/SYSDIR/EBOOT.BIN')
    check(sha(elf)=='86f0ae3713933cc64fe43564944cba5d4bbe763124c12047962c6858a6a83a0d','EBOOT SHA')
    d=repo/'parcheador/versiones/P32AH/delta_tipografia.json.gz.b64'
    if standalone:d=repo/'P32AH_delta_tipografia.json.gz.b64'
    h=json.loads(gzip.decompress(base64.b64decode(d.read_text())))['eboot']
    payload=gzip.decompress(base64.b64decode(h['payload_gzip_base64']))
    at=h['insert_offset'];check(elf[at:at+len(payload)]==payload,'historic kerning payload changed')
    maps=[payload[h['code_bytes']+256*i:h['code_bytes']+256*(i+1)] for i in range(3)]
    ids=set().union(*[set(m) for m in maps])-{0}
    custom={v:k for k,v in f.CODES.items()}
    pilot_path=repo/('P32AL_PILOTO/build.py' if standalone else 'parcheador/versiones/P32AL_PILOTO/build.py')
    spec=importlib.util.spec_from_file_location('p32al_audit',pilot_path)
    pilot=importlib.util.module_from_spec(spec);spec.loader.exec_module(pilot)
    pilot.selftest()
    start=pilot.TABLE;end=start+pilot.STRIDE*len(pilot.ROWS)
    patched_table=pilot.patch_table(elf[start:end])
    check(len(patched_table)==end-start,'pilot table size')
    check((pilot.member(candidate,'PSP_GAME/SYSDIR/EBOOT.BIN'))==(pilot.LBA,len(elf)),'pilot extent')
    pilot_bytes=sum(a!=b for a,b in zip(elf[start:end],patched_table))
    after=elf[:start]+patched_table+elf[end:]
    check(len(after)==len(elf) and after[:start]==elf[:start] and after[end:]==elf[end:],'out of scope mutation')
    info={'schema':2,'sha256':HASHES,'eboot_sha256':sha(elf),'runtime_verified':False,'release_allowed':False,
        'kerning':{'payload_equal':True,'ids':len(ids),'pairs':len(ids)**2,'digit_ascii_ids':[maps[0][ord(c)] for c in '0123456789'],'digit_wide_ids':[fontid(f.wide(c),maps) for c in '0123456789'],'punctuation_ascii_ids':{c:maps[0][ord(c)] for c in '!?.,:;()'},'punctuation_wide_ids':{c:fontid(f.wide(c),maps) for c in '!?.,:;()'}},
        'pilot_P32AL_in_memory':{'actual_preimage_accepted':True,'records':len(pilot.ROWS),'table_bytes':end-start,'changed_bytes':pilot_bytes,'outside_table_unchanged':True,'runtime_verified':False},
        'font_atlas_hash_verification':{k:sha(next(b for n,b in dst.items() if n.lower()==k.lower()))==v for k,v in {'FontB0000.txp':'fb759c580d5a49c22ed4738971844b3fff2ff791c0451c12808774722a009293','FontB0001.txp':'164046742cd522c1ac13a5812b47c3232d31caf61022fb04ac7603b2fae0f96e'}.items()},
        'atlas_hash_verification':{k:sha(dst[k])==v for k,v in ATLAS_HASHES.items()},
        'dlc_name_guards':all(elf[i:i+2]==b'ES' for i in (762392,762424,762456)),
        'talk':{},'script_0x32_heuristic':{},'fixed_table_heuristic':{},'menu_eboot_heuristic':{},'issues':[]}
    total=collections.Counter()
    for n,b in sorted(new.items()):
        if n.startswith('talk'):
            c,issues=audit_talk(b,old[n],talk.inspect,custom,maps);info['talk'][n]=c;total.update({k:v for k,v in c.items() if k!='event_metadata_equal'})
            info['issues'].extend(dict(x,resource=n) for x in issues)
        elif n.startswith('script'):
            c,issues=script_candidates(b,custom);info['script_0x32_heuristic'][n]=c
            info['issues'].extend(dict(x,resource=n,reason='script_0x32_candidate',original_match=b[x['offset']:x['offset']+x['bytes']] in old[n]) for x in issues)
        elif n in ('attach.dat','char.dat','com.dat','kis.dat','magic.dat','mapinfo.dat','name.dat','ritem.dat','skill.dat','takara.dat'):
            hits=jp_runs(b);info['fixed_table_heuristic'][n]=len(hits)
            info['issues'].extend(dict(x,resource=n,reason='fixed_table_japanese_candidate',original_match=b[x['offset']:x['offset']+x['bytes']] in old[n]) for x in hits)
    info['talk_total']=dict(total)
    for lo,hi in ((708000,710000),(762000,796000)):
        hits=jp_runs(elf,lo,hi);info['menu_eboot_heuristic'][str(lo)+'-'+str(hi)]=len(hits)
        info['issues'].extend(dict(x,resource='EBOOT.BIN',reason='menu_japanese_candidate') for x in hits)
    info['fixed_table_original_matches']=sum(x.get('original_match',False) for x in info['issues'] if x['reason']=='fixed_table_japanese_candidate')
    info['all_talk_event_metadata_equal']=all(x['event_metadata_equal'] for x in info['talk'].values())
    info['menu_candidates_after_virtual_pilot']={str(lo)+'-'+str(hi):len(jp_runs(after,lo,hi)) for lo,hi in ((708000,710000),(762000,796000))}
    return info
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('original',type=Path);a.add_argument('candidate',type=Path);a.add_argument('--repo',type=Path,default=Path('.'));a.add_argument('--standalone',action='store_true');a.add_argument('--out',type=Path,required=True);q=a.parse_args()
    result=run(q.original,q.candidate,q.repo.resolve(),q.standalone)
    q.out.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
