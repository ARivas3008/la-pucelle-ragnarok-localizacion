#!/usr/bin/env python3
"""Static remaining-risk inventory. No text or texture data in output."""
import argparse,collections,json,re,struct
from pathlib import Path
from build import ROOT,require,file_sha,load,font,talk,AJ
BASE='f5951451a5f09a098e8bf1aed7f5d4fc007216f603c20a9b60b8dcfcd78cfb2b'
JP='304b5dc4c51b06abed312c2215215a55ec20326dea4adfd960f913790fd1dfc1'
def audit(original,previous,candidate):
    require(file_sha(original)==JP and file_sha(previous)==AJ and file_sha(candidate)==BASE,'wrong image')
    prior=load(ROOT/'parcheador/versiones/P32AL_PILOTO/qa_regresion/audit_readonly.py')
    t=load(ROOT/'parcheador/versiones/P29A/p27/dependencias/talk_p15.py')
    a=font.extract(previous);b=font.extract(candidate);j=font.extract(original)
    p=t.nis_members(font.member(candidate,'PSP_GAME/USRDIR/SCRIPTPACK.DAT'))
    old=font.member(previous,'PSP_GAME/SYSDIR/EBOOT.BIN');new=font.member(candidate,'PSP_GAME/SYSDIR/EBOOT.BIN')
    ph=struct.unpack_from('<I',old,32)[0];size,num,idx=struct.unpack_from('<HHH',old,46)
    hdr=[struct.unpack_from('<10I',old,ph+i*size) for i in range(num)];st=old[hdr[idx][4]:hdr[idx][4]+hdr[idx][5]]
    d=next(h for h in hdr if st[h[0]:].split(b'\0')[0]==b'.data');lo,hi=d[4],d[4]+d[5]
    def hits(e):
        return prior.jp_runs(e,lo,hi)
    before,after=hits(old),hits(new)
    def bucket(h):
        at=h['offset']
        if 768676<=at<=783541:return 'name_input_alphabet_or_label'
        if 764558<=at<=765878:return 'world_map_slot'
        if 709232<=at<=709347:return 'movement_slot'
        return 'other_data_candidate'
    fixed={};script={};talks={};custom={v:k for k,v in font.CODES.items()}
    for name,raw in sorted((b|p).items()):
        if name.startswith('talk'):
            m=talk.inspect(raw);require(not m['unknown'],'TALK parsing')
            rows=m['strings']
            talks[name]=dict(records=len(rows),events=m['n'],choices=sum(bool(x.get('choice')) for x in rows),special_1b=[dict(offset=x['offset'],bytes=len(x['raw']),event=x['entry'],choice=bool(x.get('choice'))) for x in rows if x['raw'].startswith(b'\x1b')],max_ordinary_bytes=max(len(x['raw']) for x in rows if not x['raw'].startswith(b'\x1b')))
        elif name.startswith('script'):
            c,locations=prior.script_candidates(raw,custom)
            script[name]=dict(counts=c,locations=locations)
        elif name in ('attach.dat','char.dat','com.dat','kis.dat','magic.dat','mapinfo.dat','name.dat','ritem.dat','skill.dat','takara.dat'):
            fixed[name]=[dict(x,exact_original_sequence=raw[x['offset']:x['offset']+x['bytes']] in j[name]) for x in prior.jp_runs(raw)]
    slots=[]
    for i in range(34):
        at=764558+40*i;data=new[at:at+30].split(b'\0')[0]
        tx,_codes,errors=prior.decode_units(data,custom,single=True)
        slots.append(dict(offset=at,index=i,debug=i>=31,japanese=prior.classify(tx) in ('jp','mixed'),decode_anomaly=bool(errors)))
    return dict(schema=1,base_sha256=AJ,candidate_sha256=BASE,scope='heuristic .data CP932 runs >=3 pairs, 17 TALK, 17 SCRIPT anchors, 10 fixed tables; not full visibility',eboot_data_region=[lo,hi],eboot_candidates_before=dict(collections.Counter(map(bucket,before))),eboot_candidates_after=dict(collections.Counter(map(bucket,after))),eboot_candidates_after_offsets=[dict(h,category=bucket(h)) for h in after],map_slots=slots,talk=talks,script=script,fixed=fixed,runtime_verified=False,release_allowed=False)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('original',type=Path);p.add_argument('previous',type=Path);p.add_argument('candidate',type=Path);p.add_argument('report',type=Path);a=p.parse_args()
    require(not a.report.exists(),'output exists');q=audit(a.original,a.previous,a.candidate);a.report.write_text(json.dumps(q,ensure_ascii=False,indent=2)+'\n')
    print('EBOOT data before/after',q['eboot_candidates_before'],q['eboot_candidates_after'])
    print('TALK',len(q['talk']),sum(x['records'] for x in q['talk'].values()),'special',sum(len(x['special_1b']) for x in q['talk'].values()))
    print('SCRIPT',len(q['script']),sum(x['counts'].get('candidate_records',0) for x in q['script'].values()))
    print('FIXED',len(q['fixed']),sum(len(x) for x in q['fixed'].values()))
    print('MAP non-debug remaining',sum(x['japanese'] and not x['debug'] for x in q['map_slots']))
