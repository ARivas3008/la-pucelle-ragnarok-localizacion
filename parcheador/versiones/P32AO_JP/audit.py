#!/usr/bin/env python3
"""Post-insertion structural audit. Japanese glyph grids are not prose."""
import sys,collections,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'P32AN_SELECTOR'))
import selector as s
b=s.b
v=b.ROOT/'parcheador/versiones'
prior=b.load(v/'P32AL_PILOTO/qa_regresion/audit_readonly.py')
def audit(iso,base,qa):
    q=json.loads(qa.read_text())
    b.require(b.file_sha(iso)==q['target_sha256'],'target pin')
    e=b.font.member(iso,'PSP_GAME/SYSDIR/EBOOT.BIN');old=b.font.member(base,'PSP_GAME/SYSDIR/EBOOT.BIN')
    st=b.font.extract(iso);t=b.load(v/'P29A/p27/dependencias/talk_p15.py')
    pack=t.nis_members(b.font.member(iso,'PSP_GAME/USRDIR/SCRIPTPACK.DAT'))
    oldpack=t.nis_members(b.font.member(base,'PSP_GAME/USRDIR/SCRIPTPACK.DAT'))
    custom={v:k for k,v in b.font.CODES.items()}
    talk={};script={}
    for n,raw in (st|pack).items():
        if n.startswith('talk'):
            m=b.talk.inspect(raw);rows=m['strings'];hits=0
            for r in rows:
                txt,_,_=prior.decode_units(r['raw'],custom,single=r['raw'].startswith(b'\x1b'))
                hits+=prior.classify(txt) in ('jp','mixed')
            talk[n]={'records':len(rows),'japanese_or_mixed':hits,'unknown_opcodes':len(m['unknown'])}
        if n.startswith('script'):
            c,loc=prior.script_candidates(raw,custom);script[n]={'counts':c,'japanese_or_mixed':len(loc)}
    fixed={n:len(prior.jp_runs(st[n])) for n in ('attach.dat','char.dat','com.dat','kis.dat','magic.dat','mapinfo.dat','name.dat','ritem.dat','skill.dat','takara.dat')}
    eh=prior.jp_runs(e,700604,894708)
    alphabet=[h for h in eh if 768676<=h['offset']<=780730]
    other=[h for h in eh if h not in alphabet]
    b.require(len(talk)==17 and sum(x['records'] for x in talk.values())==53313 and all(x['unknown_opcodes']==x['japanese_or_mixed']==0 for x in talk.values()),'TALK regression')
    b.require(len(script)==17 and all(x['japanese_or_mixed']==0 for x in script.values()),'SCRIPT 0x32 heuristic regression')
    b.require(all(x==0 for x in fixed.values()) and not other and len(alphabet)==54,'remaining heuristic Japanese')
    # The region also contains unrelated menu literals. Compare the actual
    # alphabet runs and their terminators, not the whole mixed region.
    old_alphabet=[h for h in prior.jp_runs(old,700604,894708) if 768676<=h['offset']<=780730]
    b.require(alphabet==old_alphabet and all(e[h['offset']:h['offset']+h['bytes']+1]==old[h['offset']:h['offset']+h['bytes']+1] for h in alphabet),'intentional input alphabet changed')
    b.require(all(raw==oldpack[n] for n,raw in pack.items() if n!='script12.dat'),'other SCRIPTPACK member regression')
    b.require(e[s.CAVE:s.END]==old[s.CAVE:s.END] and e[s.SITE:s.SITE+4]==old[s.SITE:s.SITE+4] and e[s.SCALE:s.SCALE+4]==old[s.SCALE:s.SCALE+4],'P32AN selector regression')
    q.update(post_audit=dict(talk=talk,script_0x32=script,fixed_table_heuristic=fixed,eboot_prose_heuristic=len(other),name_input_alphabet_runs=len(alphabet),name_input_data_preserved=True,selector_P32AN_preserved=True,scope='structural TALK, documented SCRIPT anchor, ten fixed tables heuristic >=3 CP932 pairs, .data heuristic; not full game, graphics or runtime',remaining_risks=['unclassified SCRIPT opcodes','short/encrypted/compressed graphical text beyond inspected fields','other width and scale call sites','live PSP/PPSSPP validation','optional Japanese input glyph grids']))
    qa.write_text(json.dumps(q,ensure_ascii=False,indent=2)+'\n')
    print('TALK',sum(x['records'] for x in talk.values()),'JP',sum(x['japanese_or_mixed'] for x in talk.values()))
    print('SCRIPT anchors',sum(x['counts'].get('candidate_records',0) for x in script.values()),'JP',sum(x['japanese_or_mixed'] for x in script.values()))
    print('FIXED',fixed,'EBOOT prose',len(other),'alphabet grids',len(alphabet))
if __name__=='__main__':audit(*map(Path,sys.argv[1:]))
