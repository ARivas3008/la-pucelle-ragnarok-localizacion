#!/usr/bin/env python3
"""Synchronize only proven shared Japanese resource/event identities."""
import sys,json,shutil
from pathlib import Path
import build_ax as X
W=X.W;F=X.F;t=X.t
def run(jp,aw,ax,jpdlc,awdlc,work,rar,qa,packer):
    assert X.b.file_sha(jp)==X.JP and X.b.file_sha(aw)==X.PIN
    assert X.b.file_sha(ax)=='82b78b45933863796b10c8e1e9e8cfbff75a63997bd7bb617f93a6f759a5c474'
    j=F.extract(jp);a=F.extract(aw);z=F.extract(ax)
    e=F.member(ax,X.EB);width=X.aq.Width(e,z);dest=work/'ULJS00244';dest.mkdir(parents=True,exist_ok=True)
    log=[]
    for i in range(4):
        n=f'DL_JP_{i:02}.EDAT';ori=(jpdlc/n).read_bytes();old=(awdlc/n).read_bytes()
        olz=t.nis_members(old)['start_jp.lzs']
        d=t.start_members(F.decompress(t.nis_members(ori)['start_jp.lzs']));o=t.start_members(F.decompress(olz))
        mods={k:z[k] for k in d if d[k]==j[k] and z[k]!=a[k]};shared=list(mods)
        stats={}
        if 'char.dat' not in mods and z['char.dat']!=a['char.dat']:
            try:mods['char.dat'],stats['shared_char_records']=W.sync_records(j['char.dat'],z['char.dat'],d['char.dat'],o['char.dat'],200,200)
            except AssertionError:stats['distinct_char_preserved']=True
        mods['talk00.dat'],stats['talk_common']=W.sync_talk(j['talk00.dat'],z['talk00.dat'],d['talk00.dat'],o['talk00.dat'])
        # Reflow remaining distinct events using their own JP header, never using unrelated text.
        try:
            new,ed,q=X.rewrite('talk00.dat',mods['talk00.dat'],d['talk00.dat'],width,e)
            mods['talk00.dat']=new;stats['talk_reflow_edits']=len(ed);stats['pages_removed']=sum(x['pages_removed'] for x in ed);stats['talk_audit']=q['summary']
        except (AssertionError,ValueError,SystemExit) as exc:stats['distinct_reflow_blocked']=str(exc)
        assert mods.get('fontB.ftd',o['fontB.ftd'])==z['fontB.ftd']
        # If original prices shared, final prices must match the JP source.
        kval=mods.get('kis.dat',o['kis.dat']);ranges=[(8+k*148+78,8+(k+1)*148) for k in range(253)]
        assert all(kval[l:r]==d['kis.dat'][l:r] for l,r in ranges)
        newlz=W.start_pack(olz,mods,work,f'dlc{i}',packer)
        v=t.nis_repack(old,{'start_jp.lzs':newlz});assert t.nis_members(v)=={'start_jp.lzs':newlz}
        (dest/n).write_bytes(v)
        rec=dict(name=n,target_sha256=X.sha(v),source_sha256=X.sha(ori),base_sha256=X.sha(old),shared_resources=shared,verified_original_item_metadata=253,verified_font=True,**stats)
        log.append(rec);print(n,rec,flush=True)
    shutil.copyfile(awdlc/'PARAM.PBP',dest/'PARAM.PBP')
    W.rar4([(f'ULJS00244/{p.name}',p) for p in sorted(dest.iterdir())],rar)
    qa.write_text(json.dumps(dict(version='P32AX DLC experimental',dlc=log,rar_sha256=X.b.file_sha(rar),rar_bytes=rar.stat().st_size,runtime_verified=False),ensure_ascii=False,indent=2)+'\n')
if __name__=='__main__':run(*map(Path,sys.argv[1:]))
