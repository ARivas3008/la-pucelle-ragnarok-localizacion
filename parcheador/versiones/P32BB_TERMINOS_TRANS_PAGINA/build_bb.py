#!/usr/bin/env python3
"""Close source-anchored aliases split by a plain continuation page (02).
Run BA build with this additional pass, then apply BA cursor.py.
No text may move through a portrait, action, branch or other control."""
import sys,collections,functools,json
from pathlib import Path
V=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(V/'P32BA_TERMINOLOGIA'))
import build_ba as B
old=B.rewrite
def wrap(rows,contexts,modified,changes,width,e):
    caps=[];boundary=len(rows[0])
    for r,c in zip(rows,contexts):caps.extend(B.aq.budgets(c,len(r)))
    words=modified.split(B.SPACE)
    if any(not x for x in words):return None
    # No canonical expression can end on the next page. Ordinary line wrapping
    # inside one page remains legal. Restrict the one page-boundary position.
    forbidden=set()
    for _,_,canon,_ in changes:
        term=B.wide(canon)
        pos=0
        while True:
            k=modified.find(term,pos)
            if k<0:break
            forbidden.update(i for i in range(k+2,k+len(term),2))
            pos=k+len(term)
    cut_offsets=[0]
    for w in words:cut_offsets.append(cut_offsets[-1]+len(w)+2)
    @functools.lru_cache(None)
    def solve(i,k):
        if k==len(caps):return () if i==len(words) else None
        cand=[]
        for z in range(i+1,len(words)-(len(caps)-k-1)+1):
            q=B.SPACE.join(words[i:z])
            if len(q)>128 or B.native_width(q,width,e)>caps[k]:break
            if k+1==boundary and cut_offsets[z]-2 in forbidden:continue
            cand.append((z,q))
        for z,q in reversed(cand):
            t=solve(z,k+1)
            if t is not None:return (q,)+t
        return None
    return solve(0,0)
def rewrite(name,raw,jraw,width,e):
    r,app,un,unk=old(name,raw,jraw,width,e)
    m=B.X.b.talk.inspect(r);jm=B.X.b.talk.inspect(jraw)
    jp=collections.defaultdict(list)
    for s in jm['strings']:jp[s['entry']].append(B.jtxt(s['raw']))
    pages=list(B.aq.groups(r,m));edits=[];i=0
    while i+1<len(pages):
        g,c=pages[i];h,d=pages[i+1]
        if g[0]['entry']!=h[0]['entry'] or c[0]!=d[0] or c[1]!=0 or d[1]!=0 or not d[2] or r[g[-1]['end']+1:h[0]['offset']-1]!=b'\x02':
            i+=1;continue
        a=[s['raw'] for s in g];b=[s['raw'] for s in h]
        if any(len(z)%2 for z in a+b):i+=1;continue
        p=B.SPACE.join(a+b);n,ch,unknown=B.apply_terms(p,''.join(jp[g[0]['entry']]))
        # Both pages already passed the single-page alias check. Only change
        # an alias with an exact span reaching across the plain page break.
        if not ch:i+=1;continue
        assert not unknown
        v=wrap([a,b],[c,d],n,ch,width,e)
        if v is None:
            un.append(dict(resource=name,entry=g[0]['entry'],kind='cross_page_fit',changes=ch));i+=1;continue
        assert B.SPACE.join(v)==n
        for s,w in zip(g+h,v):
            if s['raw']!=w:edits.append((s['offset']-1,s['end']+1,b'\x01'+w+b'\0'))
        app.append(dict(resource=name,entry=g[0]['entry'],offset=g[0]['offset'],kind='cross_page',changes=ch,jp_event_header_sha256=B.X.sha(B.Y.identity(jraw,jm)[g[0]['entry']])))
        i+=2
    if edits:
        n,_=B.X.b.talk.replace(r,edits);nm=B.X.b.talk.inspect(n)
        assert B.Y.identity(r,m)==B.Y.identity(n,nm)==B.Y.identity(jraw,jm)
        assert B.X.A.control_projection(r,m)==B.X.A.control_projection(n,nm)
        r=n
    return r,app,un,unk
if __name__=='__main__':
    B.rewrite=rewrite
    p=list(map(Path,sys.argv[1:]));B.main(*p)
    q=json.loads(p[-2].read_text());q['version']='P32BB experimental'
    p[-2].write_text(json.dumps(q,ensure_ascii=False,indent=2)+'\n')
