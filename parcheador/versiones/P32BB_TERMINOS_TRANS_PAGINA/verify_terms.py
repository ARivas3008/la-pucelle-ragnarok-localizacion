#!/usr/bin/env python3
"""Re-audit canonical aliases across all physical lines/pages of each event."""
from pathlib import Path
import sys,collections,json
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'P32BA_TERMINOLOGIA'))
import build_ba as B
def audit(label,s,j):
    n=collections.Counter();events=0
    for name,raw in s.items():
        if not name.startswith('talk'):continue
        m=B.X.b.talk.inspect(raw);jm=B.X.b.talk.inspect(j[name])
        assert B.Y.identity(raw,m)==B.Y.identity(j[name],jm)
        by=collections.defaultdict(list);jpby=collections.defaultdict(list)
        for r in m['strings']:by[r['entry']].append(r['raw'])
        for r in jm['strings']:jpby[r['entry']].append(B.jtxt(r['raw']))
        for i,rows in by.items():
            events+=1
            _,changes,_=B.apply_terms(B.SPACE.join(rows),''.join(jpby[i]))
            for x in changes:n[(x[0],x[1])]+=x[3]
    return dict(dataset=label,events=events,residual=[dict(entity=a,alias=b,count=k) for (a,b),k in n.items()])
def main(es,jp,esdlc,jpdlc):
    s=B.F.extract(es)|B.t.nis_members(B.F.member(es,B.X.SP))
    j=B.F.extract(jp)|B.t.nis_members(B.F.member(jp,B.X.SP))
    a=[audit('ISO',s,j)]
    for i in range(4):
        p=f'DL_JP_{i:02}.EDAT';a.append(audit(p,B.Y.overlay(esdlc/p),B.Y.overlay(jpdlc/p)))
    print(json.dumps(a,ensure_ascii=False,indent=2))
    assert all(not x['residual'] for x in a),'aliases remain'
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
