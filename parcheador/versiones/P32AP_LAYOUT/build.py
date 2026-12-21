#!/usr/bin/env python3
"""P32AP: measured native title/menu routes and short Japanese labels.
Only exact proven literal sources and confirmed width consumers are modified.
"""
import sys,struct,json,shutil,collections
from pathlib import Path
V=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(V/'P32AN_SELECTOR'))
import selector as s
b=s.b;d=s.d
PIN='8de838249f126e2ab475e515d46ac81baa926f7181498dc04743b0923f050c06'
OLD=s.words([0x0e208b1e])
# (call-site, original literal position, actual renderer/consumer).
SITES=[(260644,769504,'skip-scene dialog box width and centering'),
       (273908,769880,'title box centering by longest visible label'),
       (277544,769936,'save confirmation width and centering'),
       (548956,790028,'range box width'),
       (614556,793360,'story selector heading box and centering'),
       (625908,793776,'map-clear panel width')]
def patch(elf,st):
    out=bytearray(elf);journal=[];short=[]
    def data(a,n,old,new,kind):
        b.require(elf[a:a+n]==old and len(new)<=n,'data preimage '+str(a))
        out[a:a+n]=new.ljust(n,b'\0');short.append(dict(offset=a,capacity=n,kind=kind))
    # Single-character rank labels and ten chapter numerals were missed by the
    # historical detector (>=3 CP932 pairs). Keep fixed three-byte cells.
    for a,jp,es in [(784488,'特','ES'),(784491,'超','SU')]:
        data(a,3,jp.encode('cp932')+b'\0',es.encode('ascii')+b'\0','rank')
    for i,jp in enumerate('一二三四五六七八九十',1):
        val=b.font.wide(str(i)) if i<10 else b'10'
        data(795047+(i-1)*3,3,jp.encode('cp932')+b'\0',val+b'\0','chapter numeral')
    data(783604,8,'決定'.encode('cp932').ljust(8,b'\0'),b'Aceptar','name input')
    for a,jp,es in [(769404,'setenablesave セーブ許可\n','setenablesave permitido\n'),(769432,'setenablesave セーブ禁止\n','setenablesave prohibido\n')]:
        data(a,28,jp.encode('cp932').ljust(28,b'\0'),es.encode('ascii'),'debug log')
    # Normalize actual ASCII '?' to the measured native full-width glyph
    # code on only the three confirmed box routes (all same visible mark).
    for a,n in [(769504,28),(769936,24),(793360,32)]:
        field=elf[a:a+n];old=field.split(b'\0')[0]
        b.require(old.endswith(b'?') and not any(field[len(old):]),'question field')
        new=old[:-1]+b.font.wide('?')
        b.require(len(new)<n,'question field capacity')
        data(a,n,field,new,'native punctuation')
    oldtitle=[elf[a:a+12].split(b'\0')[0] for a in (769856,769868,769880)]
    widths=[s.model(elf,x) for x in oldtitle]
    b.require(all(not y for _,y in widths) and widths[-1][0]==max(x for x,_ in widths),'title maximum')
    width=widths[-1][0]+16
    # The three labels draw at x=s0+8,+8,+6, respectively; align all.
    # Center based on Opciones (longest), use same measured width for frame.
    # Existing code originally measured Jugar.
    ins={273912:(0x2484feec,0x2484ff04,'longest title label'),
         274032:(0x26040006,0x26040008,'left alignment of Opciones'),
         274076:(0x24070058,0x24070000|width,'frame width = longest + 16')}
    for a,(old,new,label) in ins.items():
        b.require(elf[a:a+4]==s.words([old]),'title instruction '+str(a))
        out[a:a+4]=s.words([new]);journal.append(dict(offset=a,kind=label,before=hex(old),after=hex(new)))
    # Reuse existing tested P32AN measurement code. No broad patch to all
    # callers (some have control tokens/font scaling that need separate QA).
    code=elf[s.CAVE:s.CAVE+len(s.routine())];b.require(code==s.routine(),'selector code preimage')
    for a,at,context in SITES:
        raw=bytes(out[at:at+160]).split(b'\0')[0]
        w,f=s.simulate(code,bytes(out),raw);b.require((w,f)==s.model(bytes(out),raw) and not f,'width unsupported '+context)
        b.require(elf[a:a+4]==OLD,'width JAL preimage')
        out[a:a+4]=s.words([s.J(s.CAVE,True)])
        journal.append(dict(offset=a,kind=context,original_width=len(elf[(769856 if a==273908 else at):(769856 if a==273908 else at)+160].split(b'\0')[0])//2*15,new_width=w,source_offset=at,simulation_fallback=f))
    # Audit measured advance against native raster; exact same black/alpha
    # geometry of the existing atlas is preserved, no AI images, no re-scaling.
    fnt,_,_,pix,clut=b.font.prepare(st)
    ink=[]
    for c in 'JugarSeguirOpciones':
        raw=c.encode('ascii');q=fnt[b.font.idx(raw)]
        glyph=b.font.glyph(pix,clut,q);xs=[i%14 for i,x in enumerate(glyph) if x]
        b.require(xs,'title glyph missing')
        ink.append(dict(char=c,first=min(xs),last=max(xs),width=max(xs)-min(xs)+1))
    b.require(len(out)==len(elf),'EBOOT extent')
    return bytes(out),dict(short_labels=short,instruction_changes=journal,title_widths=[x for x,_ in widths],title_frame_width=width,title_x_offsets=[8,8,8],title_ink_bounds=ink,confirmed_width_calls=len(SITES),unclassified_original_measure_calls=53-len(SITES))
def main(ao,ap,report):
    b.require(b.file_sha(ao)==PIN,'AO pin')
    elf=b.font.member(ao,'PSP_GAME/SYSDIR/EBOOT.BIN');st=b.font.extract(ao)
    new,q=patch(elf,st)
    shutil.copyfile(ao,ap);pos,size,_=b.members_iso(ap)['PSP_GAME/SYSDIR/EBOOT.BIN']
    b.require(len(new)==size,'size')
    with ap.open('r+b') as f:f.seek(pos);f.write(new)
    b.require(b.font.member(ap,'PSP_GAME/SYSDIR/EBOOT.BIN')==new and b.members_iso(ap)==b.members_iso(ao),'writeback')
    b.require(all(b.font.member(ao,n)==b.font.member(ap,n) for n in b.members_iso(ap) if n!='PSP_GAME/SYSDIR/EBOOT.BIN'),'unmodified member')
    q.update(version='P32AP experimental',base_sha256=PIN,target_sha256=b.file_sha(ap),runtime_verified=False,release_allowed=False,reference='Disgaea2 rc12u-espaciado-nativo / rc12v-kerning-optico: ink extents, same baseline, preserve glyph height, measure actual strings instead of bytes')
    report.write_text(json.dumps(q,ensure_ascii=False,indent=2)+'\n')
    print({k:v for k,v in q.items() if k not in ('short_labels','instruction_changes','title_ink_bounds')})
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
