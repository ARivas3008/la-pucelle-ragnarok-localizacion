#!/usr/bin/env python3
"""Read-only regression of the actual AR ISO. No commercial text exported."""
import sys,json,collections
from pathlib import Path
import build_ar as a
b=a.b;t=a.t
def main(iso,report):
 q=json.loads(report.read_text());b.require(b.file_sha(iso)==q['target_sha256'],'AR hash')
 e=b.font.member(iso,'PSP_GAME/SYSDIR/EBOOT.BIN');st=b.font.extract(iso);sp=t.nis_members(b.font.member(iso,'PSP_GAME/USRDIR/SCRIPTPACK.DAT'))
 custom={v:k for k,v in b.font.CODES.items()};counts=collections.Counter();issues=[];allscript=0
 for n,raw in (st|sp).items():
  if n.startswith('talk'):
   m=b.talk.inspect(raw);b.require(not m['unknown'],'unknown TALK opcode')
   for r in m['strings']:
    x=r['raw'];txt,codes,err=a.prior.decode_units(x,custom,single=x.startswith(b'\x1b'))
    k=a.prior.classify(txt);counts['records']+=1;counts[k]+=1;counts['decode_anomalies']+=bool(err)
    if k in ('jp','mixed'):issues.append(dict(resource=n,offset=r['offset']))
  if n.startswith('script'):
   c,loc=a.prior.script_candidates(raw,custom);allscript+=c.get('candidate_records',0)
   issues.extend(dict(resource=n,offset=x['offset']) for x in loc)
 fixed={n:len(a.prior.jp_runs(st[n])) for n in ('attach.dat','char.dat','com.dat','kis.dat','magic.dat','mapinfo.dat','name.dat','ritem.dat','skill.dat','takara.dat')}
 # Original prior audit intentionally excludes name-entry kana/kanji grids.
 # The alphabet is still present, since it is character selection data.
 eh=a.prior.jp_runs(e,700604,894708)
 grids=[h for h in eh if 768676<=h['offset']<=780730]
 other=[h for h in eh if h not in grids]
 q['japanese_regression']={'talk':dict(counts),'script_0x32_candidate_records':allscript,'detected_japanese_or_mixed_talk_script':len(issues),'locations':issues,'fixed_table_heuristic_3_pairs':fixed,'other_eboot_heuristic':other,'intentional_name_entry_alphabet_runs':len(grids),'scope':'documented text sources only, excludes graphic text, unparsed opcodes, short ambiguous binary text and input alphabets'}
 b.require(counts['records']==41005 and not issues,'TALK/SCRIPT regression')
 q['remaining_legacy_classification']=[{'offset':549036,'reason':'range/item object field +52; separate icon/name compositor; runtime generated item names and bounds not certified'},{'offset':629648,'reason':'runtime item descriptor field +52; separate icon/name compositor; generated names not certified'}]
 report.write_text(json.dumps(q,indent=2)+'\n')
 print(q['japanese_regression'])
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
