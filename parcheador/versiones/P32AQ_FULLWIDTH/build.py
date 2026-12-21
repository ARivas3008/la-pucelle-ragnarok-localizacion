#!/usr/bin/env python3
"""P32AQ: native TALK row capacity and pixel-aware paragraph wrapping.

Source AP is pinned. Ordinary rows retain two-byte units. No new page/choice
controls, no changed dialogue wording, no reordering or cross-page joins.
"""
from pathlib import Path
import sys,struct,json,collections,shutil,subprocess,math,functools,re
V=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(V/'P32AN_SELECTOR'))
import selector as s
b=s.b
t=b.load(V/'P29A/p27/dependencias/talk_p15.py')
PIN='00e5c0bacedeecf4ee1c8c41da526d31df20aa46c229a84337cab0e49e87fd94'
ELF_PIN='3faf9b8a5eb3195410acfe046e9291a230c4d2adb626d713a13348232979592c'
SPACE=b'\x81\x40';OLD_STRIDE=65;STRIDE=129;ROW_BYTES=128
# Fully opened native frame x=18, width=444, right edge=462.
# Text starts x=90 portrait / x=26 no portrait. Eight-pixel inner margin.
# Continue glyph x=420, reserve additional 4px on last displayed row.
RIGHT=454;ARROW_RIGHT=416
CUSTOM={v:k for k,v in b.font.CODES.items()}
# Render path (261908..261964); interpreter row clearing, end, variable and
# character pair stores (264628..264928). Selection and scrolling narration
# use DIFFERENT arrays and must retain original strides.
PATCHES={
261952:(0x26b50041,0x26b50081,'draw stride'),
264644:(0x00052180,0x000521c0,'row terminator stride'),
264776:(0x00041980,0x000419c0,'variable copy stride'),
264844:(0x00052180,0x000521c0,'first byte stride'),
264876:(0x00052180,0x000521c0,'second byte stride'),
264908:(0x00052180,0x000521c0,'NUL stride'),
264628:(0xa2000fe9,0xa2001029,'clear row 1'),
264632:(0xa200102a,0xa20010aa,'clear row 2'),
}
def patch_elf(elf):
    b.require(b.sha(elf)==ELF_PIN,'EBOOT pin')
    out=bytearray(elf)
    for at,(old,new,label) in PATCHES.items():
        b.require(struct.unpack_from('<I',elf,at)[0]==old,'preimage '+label)
        struct.pack_into('<I',out,at,new)
    # Original ordinary region: 4008..6087 = 32*65; next state at 6090.
    # 16*129=2064 occupies 4008..6071, no neighbouring field overlap.
    b.require(4008+16*STRIDE<=6090 and STRIDE==ROW_BYTES+1,'row storage')
    b.require(len(out)==len(elf),'ELF length')
    return bytes(out)
def decode(row):
    return ''.join(CUSTOM.get(row[i:i+2]) or row[i:i+2].decode('cp932') for i in range(0,len(row),2))
class Width:
    def __init__(self,elf,st):
        self.m=b.Metrics(elf,st)
    @functools.lru_cache(maxsize=200000)
    def __call__(self,row):return self.m.width(row)
    def bound(self,row):
        # Strict proportional upper bound for measured sequences; for
        # unmeasured native symbols/variables, conservatively mark separately
        # (not certified as a measured line). Variables are 32-byte slots.
        try:return self(row),True
        except ValueError:
            if len(row)%2:return 0,False
            w=0
            for i in range(0,len(row),2):
                q=row[i:i+2]
                if q[:1]==b'A' and q[1:2] in tuple(bytes([i]) for i in range(48,58)):
                    w+=16*18
                else:w+=self.m.adv.get(q,18)+3
            return w,False
def groups(raw,meta):
    # inspect() returns selector child tokens before outer token
    choices={r['offset']-1 for r in meta['strings'] if r.get('choice')}
    rows={r['offset']-1:r for r in meta['strings'] if not r.get('choice')}
    entries={meta['base']+o for o in meta['offsets']}
    g=[];state=None;idx=0;reliable=False;context=None
    for a,z,op in sorted(meta['tokens']):
        if a in entries:
            if g:yield g,context;g=[]
            state=None;idx=0;reliable=False
        if a in choices:continue
        if op==1 and a in rows:
            r=rows[a]
            if g and (g[-1]['entry']!=r['entry'] or g[-1]['end']+2!=r['offset']):
                yield g,context;g=[]
            if not g:context=(state,idx,reliable)
            g.append(r);idx+=1
        else:
            if g:yield g,context;g=[]
            if op==5:state='no_portrait' if raw[a+1:z]==b'\xff\xff' else 'portrait_or_unknown'
            elif op in (2,3):idx=0;reliable=True
            elif op in (0x14,0xff,0xfe,0x0c):
                idx=0;reliable=False
                if op in (0x14,0xff,0xfe,0x0c):state=None
    if g:yield g,context
def budgets(ctx,n):
    portrait,start,reliable=ctx
    x=26 if portrait=='no_portrait' else 90
    if not reliable:
        # Event entry or choice/jump may inherit row state. All rows reserve
        # the continue-icon area in these cases.
        return [ARROW_RIGHT-x]*n
    return [RIGHT-x if start+i<2 else ARROW_RIGHT-x for i in range(n)]
def plan(rows,ctx,width):
    if len(rows)<2 or len(rows)>3:return None,'single_or_special'
    if any(len(r)%2 or len(r)>64 or r.startswith(b'\x1b') for r in rows):return None,'special'
    try:
        tx=[decode(r) for r in rows]
        # Prose only. Do not merge deliberate lists, decorated titles,
        # variable output, or hard hyphen breaks. Keep original spacing,
        # word and punctuation bytes identical.
        if any(len(r)<40 for r in rows[:-1]):return None,'short_manual_break'
        if any(x.endswith(('－','ー','‐','-','：',':')) for x in tx[:-1]):return None,'manual_break'
        if any(any(c in x for c in ('♪','□','△','○','×','†','￥','\u3000\u3000')) for x in tx):return None,'control_or_manual'
        if any(not any(c.isalpha() for c in x) for x in tx):return None,'not_prose'
        words=[w for row in rows for w in b.split_words(row)]
        if len(words)<4:return None,'short'
        oldw=[width(r) for r in rows]
        caps=budgets(ctx,len(rows))
        # Fill each row greedily by pixel width, but if the last row has
        # a smaller cap, backtrack to a complete no-overflow partition.
        @functools.lru_cache(None)
        def solve(i,k,limit):
            if i==len(words):return ()
            if k==limit:return None
            good=[]
            for j in range(i+1,len(words)+1):
                r=SPACE.join(words[i:j])
                if len(r)>ROW_BYTES or width(r)>caps[k]:break
                good.append((j,r))
            for j,r in reversed(good):
                tail=solve(j,k+1,limit)
                if tail is not None:return (r,)+tail
            return None
        new=None
        for count in range(1,len(rows)+1):
            new=solve(0,0,count)
            if new is not None:break
        if new is None:return None,'no_fit'
        new=list(new);neww=[width(r) for r in new]
        if new==rows:return None,'already_filled'
        if len(new)==len(rows) and not any(len(a)>len(z) for a,z in zip(new[:-1],rows[:-1])):return None,'no_gain'
        # Avoid a very short residual final word where original line count
        # would be unchanged. Otherwise preserve minimum row count.
        if len(new)==len(rows) and len(new[-1])<8:return None,'orphan'
        b.require(SPACE.join(rows)==SPACE.join(new),'visible text loss')
        b.require(len(new)<=len(rows) and all(len(r)<=ROW_BYTES and width(r)<=caps[i] for i,r in enumerate(new)),'row fit')
        return (new,oldw,neww,caps),'reflowed'
    except (ValueError,UnicodeError):return None,'unmeasured_or_variable'
def audit_stream(raw,width):
    m=b.talk.inspect(raw);b.require(not m['unknown'],'unknown TALK opcode')
    cnt=collections.Counter();unmeasured=[];over=[];util=[]
    for g,ctx in groups(raw,m):
        caps=budgets(ctx,len(g));cnt['groups']+=1
        for i,r in enumerate(g):
            row=r['raw'];w,measured=width.bound(row)
            cnt['rows']+=1;cnt['max_bytes']=max(cnt['max_bytes'],len(row))
            if measured:
                cnt['measured']+=1;cnt['max_measured_width']=max(cnt['max_measured_width'],w)
                if w>caps[i]:over.append(dict(offset=r['offset'],width=w,budget=caps[i]))
                if i<len(g)-1:util.append((w,caps[i]))
            else:unmeasured.append(dict(offset=r['offset'],bound=w,budget=caps[i],may_overflow=w>caps[i]))
            b.require(len(row)<=ROW_BYTES,'row storage size')
    # Static linear row counter from the parser. Original permits max 16
    # in the revised region; audited AP and AQ pages are <=3.
    counter=0;mx=0;entries={m['base']+o for o in m['offsets']}
    selects={r['offset']-1 for r in m['strings'] if r.get('choice')}
    for a,z,op in sorted(m['tokens']):
        if a in entries or op in (2,3,0x14,0xff,0xfe):counter=0
        if op==1 and a not in selects:counter+=1;mx=max(mx,counter)
    cnt['max_linear_rows']=mx
    b.require(mx<=3,'unexpected page row count')
    cnt['choice_records']=sum(bool(r.get('choice')) for r in m['strings'])
    cnt['unmeasured']=len(unmeasured);cnt['overflows_measured']=len(over)
    cnt['nonfinal_width_sum']=sum(w for w,c in util);cnt['nonfinal_budget_sum']=sum(c for w,c in util)
    return dict(cnt),unmeasured,over
def rewrite(raw,width):
    m=b.talk.inspect(raw);b.require(not m['unknown'],'unparsed TALK')
    edits=[];stats=collections.Counter();journ=[]
    for g,ctx in groups(raw,m):
        rows=[r['raw'] for r in g];stats['groups']+=1
        res,reason=plan(rows,ctx,width);stats[reason]+=1
        if res is None:continue
        new,oldw,neww,caps=res
        a,z=g[0]['offset']-1,g[-1]['end']+1
        repl=b''.join(b'\x01'+r+b'\0' for r in new)
        edits.append((a,z,repl))
        stats['rows_saved']+=len(rows)-len(new);stats['input_rows_changed']+=len(rows)
        stats['output_rows_changed']+=len(new)
        stats['width_gains_first_rows']+=neww[0]-oldw[0]
        stats['old_first_width_changed']+=oldw[0];stats['new_first_width_changed']+=neww[0]
        stats['max_new_bytes']=max(stats['max_new_bytes'],max(map(len,new)))
        stats['wider_than_old_buffer']+=sum(len(r)>64 for r in new)
        journ.append(dict(offset=a,entry=g[0]['entry'],old_rows=len(rows),new_rows=len(new),before_px=oldw,after_px=neww,budgets=caps,portrait=ctx[0],row_start=ctx[1],reset_verified=ctx[2]))
    out,j=b.talk.replace(raw,edits)
    after=b.talk.inspect(out)
    # Every token except ordinary 0x01 rows, including WHOLE selector
    # bodies, must be byte-identical. Reflow cannot alter event metadata.
    def other(x,meta):return [x[a:z] for a,z,op in meta['tokens'] if op!=1]
    b.require(other(raw,m)==other(out,after),'nontext/selector token regression')
    b.require([r['raw'] for r in m['strings'] if r.get('choice')]==[r['raw'] for r in after['strings'] if r.get('choice')],'choice changes')
    b.require(len(m['strings'])-len(after['strings'])==stats['rows_saved'],'row count regression')
    oldaudit,_,_=audit_stream(raw,width);audit,unmeasured,over=audit_stream(out,width)
    b.require(audit['overflows_measured']<=oldaudit['overflows_measured'],'new measured overflow')
    return out,dict(stats),dict(before=oldaudit,after=audit,unmeasured=unmeasured,overflows=over),journ

def build(base,out,packer,scratch,report):
    b.require(b.file_sha(base)==PIN,'AP exact ISO')
    elf=b.font.member(base,'PSP_GAME/SYSDIR/EBOOT.BIN');newelf=patch_elf(elf)
    st=b.font.extract(base);oldstart=b.font.member(base,'PSP_GAME/USRDIR/START_JP.LZS');oldpack=b.font.member(base,'PSP_GAME/USRDIR/SCRIPTPACK.DAT');sp=t.nis_members(oldpack)
    width=Width(elf,st);changes={};detail={};total=collections.Counter();before=collections.Counter();after=collections.Counter()
    for n,raw in (st|sp).items():
        if not n.startswith('talk'):continue
        result,stat,qa,journal=rewrite(raw,width);changes[n]=result
        total.update({k:v for k,v in stat.items() if k!='max_new_bytes'});total['max_new_bytes']=max(total['max_new_bytes'],stat.get('max_new_bytes',0))
        for key,acc in [('before',before),('after',after)]:
            for k,v in qa[key].items():
                if k.startswith('max_'):acc[k]=max(acc[k],v)
                else:acc[k]+=v
        detail[n]=dict(stats=stat,audit=qa,changes=journal)
        print(n,stat.get('reflowed',0),stat.get('rows_saved',0),stat.get('wider_than_old_buffer',0),flush=True)
    b.require(len(detail)==17 and total['wider_than_old_buffer']>0,'no full-width gain')
    # Repack existing padded START; preserve other resources exactly.
    raw=b.font.decompress(oldstart);newraw=t.start_repack(raw,st,{'talk00.dat':changes['talk00.dat']})
    scratch.mkdir(parents=True,exist_ok=True)
    (scratch/'start.raw').write_bytes(newraw)
    subprocess.run([str(packer.resolve()),str(scratch/'start.raw'),str(scratch/'start.lzs'),oldstart[:4].rstrip(b'\0').decode(),str(oldstart[12])],check=True)
    newstart=(scratch/'start.lzs').read_bytes()
    b.require(b.font.decompress(newstart)==newraw,'LZS roundtrip')
    check=t.start_members(newraw)
    b.require(all(check[n]==raw for n,raw in st.items() if n!='talk00.dat'),'unchanged START members')
    # Talk START uses 16-byte alignment (parser accepts zero padding).
    b.require(check['talk00.dat']==t.padn(changes['talk00.dat'],16),'START TALK padding')
    newpack=t.nis_repack(oldpack,{n:changes[n] for n in sp if n.startswith('talk')})
    b.require(t.nis_members(newpack)=={n:changes.get(n,raw) for n,raw in sp.items()},'SCRIPTPACK reread')
    members=b.members_iso(base);mods={'PSP_GAME/SYSDIR/EBOOT.BIN':newelf,'PSP_GAME/USRDIR/START_JP.LZS':newstart,'PSP_GAME/USRDIR/SCRIPTPACK.DAT':newpack}
    shutil.copyfile(base,out)
    with out.open('r+b') as f:
        for name,data in mods.items():
            at,size,rec=members[name];alloc=(size+2047)//2048*2048
            if len(data)>alloc:
                b.require(name.endswith('/START_JP.LZS') and at+alloc==base.stat().st_size,'only final ISO member may grow')
                new_end=at+((len(data)+2047)//2048)*2048
                f.seek(16*2048);pvd=f.read(2048);f.seek(17*2048)
                b.require(pvd[:7]==b'\x01CD001\x01' and f.read(7)==b'\xffCD001\x01','PVD')
                b.require(struct.unpack_from('<I',pvd,80)[0]==base.stat().st_size//2048 and struct.unpack_from('>I',pvd,84)[0]==base.stat().st_size//2048,'volume')
                f.truncate(new_end);f.seek(16*2048+80);f.write(struct.pack('<I',new_end//2048)+struct.pack('>I',new_end//2048))
            f.seek(at);f.write(data)
            if len(data)<size:f.write(b'\0'*(size-len(data)))
            if len(data)!=size:f.seek(rec+10);f.write(struct.pack('<I',len(data))+struct.pack('>I',len(data)))
    now=b.members_iso(out)
    b.require(set(now)==set(members) and all(now[n][0]==members[n][0] for n in members),'ISO LBA changed')
    b.require(all(b.font.member(out,n)==mods.get(n,b.font.member(base,n)) for n in members),'ISO contents mismatch')
    # Re-audit actual repacked TALK, including padding and indices.
    reread=b.font.extract(out)|t.nis_members(b.font.member(out,'PSP_GAME/USRDIR/SCRIPTPACK.DAT'))
    for n in changes:
        qa,_,_=audit_stream(reread[n],width)
        b.require(qa==detail[n]['audit']['after'],'repacked audit mismatch '+n)
    q=dict(version='P32AQ experimental',base_sha256=PIN,target_sha256=b.file_sha(out),patches=[dict(offset=a,old=hex(x),new=hex(y),kind=z) for a,(x,y,z) in PATCHES.items()],memory=dict(original_stride=65,new_stride=129,original_max_pairs=32,new_max_pairs=64,region_start=4008,region_end=6088,next_state=6090,new_max_rows=16,static_max_display_rows=after['max_linear_rows']),geometry=dict(frame_left=18,frame_right=462,text_x_portrait=90,text_x_no_portrait=26,inner_right=RIGHT,continue_icon_x=420,last_row_right=ARROW_RIGHT,budgets_px={'portrait':[364,364,326],'no_portrait':[428,428,390]},conservative_for_unproven_row_state=True),totals=dict(total),before=dict(before),after=dict(after),resources=detail,members={n:[members[n][1],now[n][1]] for n in mods},unchanged_iso_members=len(members)-len(mods),runtime_verified=False,release_allowed=False)
    report.write_text(json.dumps(q,indent=2)+'\n');print({k:v for k,v in q.items() if k not in ('resources','patches')})
if __name__=='__main__':build(*map(Path,sys.argv[1:]))
