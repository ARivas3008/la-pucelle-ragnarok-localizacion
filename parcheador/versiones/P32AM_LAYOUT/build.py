#!/usr/bin/env python3
"""Experimental P32AM, ISO-only; no runtime validation or full-game release.
Input is the authenticated P32AJ image reconstructed by the historical builder.
No original game assets are redistributed. All changes are derived locally.
"""
import argparse, collections, hashlib, importlib.util, json, shutil, struct, subprocess, sys, tempfile
from pathlib import Path

AJ='14cd96fceb36f90f3341c479d751e2caeed3c2bbecbd52e153bf9235090e2b1e'
ELF='86f0ae3713933cc64fe43564944cba5d4bbe763124c12047962c6858a6a83a0d'
ROOT=Path(__file__).resolve().parents[3]
sys.path[:0]=[str(ROOT/'parcheador/versiones/P29A/p27/dependencias'),str(ROOT/'parcheador/app/scripts')]
import fontb_p11 as font
import formato_talk as talk
SPACE=b'\x81\x40'
MAX_BYTES=64
# Provisional full-dialogue budget at native PSP resolution; NOT a measured
# universal window size. No scaled/tutorial/choice routes are reflowed.
MAX_PIXELS=280

def require(ok,msg):
    if not ok: raise ValueError(msg)
def sha(b):return hashlib.sha256(b).hexdigest()
def file_sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def load(path):
    s=importlib.util.spec_from_file_location(path.stem,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def jump(offset):
    va=0x08804000-84+offset
    return struct.pack('<I',0x08000000|(va>>2&0x3ffffff))
# Only the guarded native 14px route: existing non-native scale fallback,
# special control tests, earlier caller-specific positioning and other gates remain.
PATCHES=(
    (3900084,bytes.fromhex('40f12e0a'),jump(3900816),'fallback ASCII metrics'),
    (3900212,bytes.fromhex('00f12e0a'),jump(3900536),'fallback ASCII space (4 px)'),
    (3903376,bytes.fromhex('22000010'),struct.pack('<I',0x10000001),'fallback ASCII kerning after existing map/control checks'),
)
# Exact JP duplicates from original mapinfo.dat; Spanish from the existing
# canonical editorial records (still pending visual/terminology validation).
MAP_SLOTS=(
    (764598,'dcb704a8c981586b93c2b3f26df3229a952caf75b76cfcd5b8ae2b0d896dc7d3','Puerto Mayonesa',(63405,63438)),
    (764638,'79e604f7fa55da6581ffd7c8749a43197cb99f8f2d0b6c0b5645ef027c376683','Estómago del Diablo',(63382,)),
    (764998,'ee9f5bb0edbd98c3c6c7b453fcf716e33864939e01cd22e59cca45a3b5322a72','Cueva de las Ruinas',(63426,)),
    (765038,'ef3cfac335030d3d1ab6d36c36e67c1bfd70e257135ffaa31c4da15cdcca98a0','Aldea Cuscús',(63432,63433)),
    (765158,'e061c045559e4d88e89cd1bd8590c2506c9543d6ce5b0adae9d974a727f0ae3d','Halo Angelical',(63440,)),
    (765398,'0aa5a19b10d262e99fc73b0d65474f65552a108a75098aa11233e760d1a4b158','Santuario Oscuro',(63457,)),
    (765638,'e061c045559e4d88e89cd1bd8590c2506c9543d6ce5b0adae9d974a727f0ae3d','Halo Angelical',(63440,)),
)
def ascii_private(text):
    return b''.join(font.CODES[c] if c in font.CODES else c.encode('ascii') for c in text)
def patch_elf(elf):
    require(sha(elf)==ELF,'unexpected P32AJ EBOOT')
    out=bytearray(elf); changed=[]
    for at,old,new,label in PATCHES:
        require(elf[at:at+4]==old and elf[at+4:at+8]==b'\0'*4,'instruction/delay preimage')
        out[at:at+4]=new;changed.append(dict(offset=at,old=old.hex(),new=new.hex(),kind=label))
    pilot=load(ROOT/'parcheador/versiones/P32AL_PILOTO/build.py')
    at=pilot.TABLE;n=len(pilot.ROWS)*pilot.STRIDE
    out[at:at+n]=pilot.patch_table(elf[at:at+n])
    require(all(out[k:k+2]==b'ES' for k in (762392,762424,762456)),'DLC guards')
    require(len(out)==len(elf),'EBOOT length')
    allowed=set(range(at,at+n))
    for offset,h,label,rows in MAP_SLOTS:
        original=elf[offset:offset+30]
        require(sha(original)==h,'map slot preimage')
        val=ascii_private(label);require(len(val)<30 and b'\0' not in val,'map slot length')
        out[offset:offset+30]=val.ljust(30,b'\0')
        allowed.update(range(offset,offset+30))
    require(sha(elf[784312:784320])=='8f81bf99bafd35802dac14cb06450598945d9ab7ba1ad15b9bc3e51ccdbbe1b8' and elf[784320:784323]==b'No\0','yes/no preimage')
    out[784312:784320]=ascii_private('Sí').ljust(8,b'\0')
    allowed.update(range(784312,784320))
    for off,_,_,_ in PATCHES:allowed.update(range(off,off+4))
    require(all(x==y or i in allowed for i,(x,y) in enumerate(zip(elf,out))),'unexpected EBOOT mutation')
    return bytes(out),changed
class Metrics:
    def __init__(self,elf,start):
        fnt,_,_,pix,clut=font.prepare(start)
        # Actual fallback metric tables (81,82,F0), measured native FontB.
        self.adv={};self.ink={}
        for page,lead in enumerate((0x81,0x82,0xf0)):
            for lo in range(0x40,0xfd):
                if lo==0x7f:continue
                q=bytes([lead,lo]);at=3901344+512*page+2*lo-128
                bearing,advance=elf[at:at+2]
                if not advance:continue
                try:g=font.glyph(pix,clut,fnt[font.idx(q)])
                except (ValueError,IndexError):continue
                xs=[i%14 for i,x in enumerate(g) if x]
                if not xs and q!=SPACE:continue
                if xs and bearing!=min(xs):
                    # The legacy metric may compensate a distinct route.
                    # Reject rather than infer the rendering offset.
                    continue
                self.adv[q]=advance;self.ink[q]=(min(xs),max(xs)) if xs else None
        self.adv[SPACE]=elf[3901345]
        self.map=[elf[3902756+768+256*i:3902756+768+256*(i+1)] for i in range(3)]
        self.matrix=elf[3902756+1536:3902756+8688]
    def id(self,q):
        return self.map[1][q[1]] if q[0]==0x82 else self.map[2][q[1]] if q[0]==0xf0 else 0
    def width(self,row):
        if len(row)%2:raise ValueError('odd row')
        units=[row[i:i+2] for i in range(0,len(row),2)]
        if not units or any(q not in self.adv for q in units):raise ValueError('unmeasured glyph/control')
        # Upper bound over signed kerning: count positive expansion, never
        # rely on an optional reduction from a caller-specific hook.
        w=sum(self.adv[q] for q in units)
        for q,r in zip(units,units[1:]):
            a,b=self.id(q),self.id(r)
            if a and b:
                v=self.matrix[a*60+b//2]
                red=((v>>(4*(b%2)))&15)-3
                w+=max(0,-red)
        return w
def split_words(row):
    require(len(row)%2==0,'odd text')
    out=[];word=bytearray()
    for i in range(0,len(row),2):
        q=row[i:i+2]
        if q==SPACE:
            require(bool(word),'leading/consecutive whitespace')
            out.append(bytes(word));word.clear()
        else:word+=q
    require(bool(word),'trailing whitespace');out.append(bytes(word))
    return out
def reflow(rows,metrics):
    # Only plain prose spanning contiguous lines; no new controls, no new
    # characters, and no cross-page merging. Keep short/manual lines intact.
    if len(rows) not in (2,3):return None
    if any(len(r)<2 or len(r)>MAX_BYTES for r in rows):return None
    if any(len(r)<46 for r in rows[:-1]):return None
    if any(r.startswith(b'\x1b') for r in rows):return None
    custom={v:k for k,v in font.CODES.items()}
    def decode(q):return ''.join(custom.get(q[i:i+2]) or q[i:i+2].decode('cp932') for i in range(0,len(q),2))
    try:
        # Reject manual line breaks following a hyphen and all control-like
        # punctuation, numbers/variables, or unusual markers.
        if any(decode(r).endswith(('－','ー','‐','-','：',':')) for r in rows[:-1]):return None
        if any(not any(q.isalpha() for q in decode(r)) for r in rows):return None
        words=[w for row in rows for w in split_words(row)]
        if len(words)<4:return None
        old_width=[metrics.width(r) for r in rows]
        if any(x>MAX_PIXELS for x in old_width):return None
        new=[];line=b''
        for w in words:
            if len(w)>MAX_BYTES or metrics.width(w)>MAX_PIXELS:return None
            candidate=line+SPACE+w if line else w
            if len(candidate)>MAX_BYTES or metrics.width(candidate)>MAX_PIXELS:
                new.append(line);line=w
            else:line=candidate
        if line:new.append(line)
        if len(new)>len(rows) or new==rows:return None
        if len(new)==len(rows):
            # Keep the final line readable, and only accept a strict
            # increase in the utilization of an earlier row.
            if len(new[-1])<12 or not any(len(a)>len(b) for a,b in zip(new[:-1],rows[:-1])):return None
        require(SPACE.join(new)==SPACE.join(rows),'text changes')
        require(sum(len(r)+2 for r in rows)==sum(len(r)+2 for r in new),'byte length changed')
        return new,old_width,[metrics.width(r) for r in new]
    except (ValueError,UnicodeError):return None
def patch_talk(raw,metrics):
    meta=talk.inspect(raw);require(not meta['unknown'],'unknown TALK opcode')
    starts={a:op for a,b,op in meta['tokens']};ends={b:op for a,b,op in meta['tokens']}
    groups=[];group=[]
    for r in meta['strings']:
        if group and (r.get('choice') or group[-1].get('choice') or r['entry']!=group[-1]['entry'] or r['offset']!=group[-1]['end']+2):
            groups.append(group);group=[]
        group.append(r)
    if group:groups.append(group)
    out=bytearray(raw);journal=[];c=collections.Counter()
    for g in groups:
        c['groups']+=1
        if any(r.get('choice') for r in g):c['choice_preserved']+=1;continue
        if any(r['raw'].startswith(b'\x1b') for r in g):c['special_preserved']+=1;continue
        if len(g)<2:continue
        a,b=g[0]['offset']-1,g[-1]['end']+1
        # Explicit reset before and after; no cross-event span.
        if ends.get(a) not in (2,3) or starts.get(b) not in (2,3):
            c['no_explicit_reset']+=1;continue
        c['candidate_groups']+=1
        result=reflow([r['raw'] for r in g],metrics)
        if result is None:continue
        rows,oldw,neww=result
        new=b''.join(b'\x01'+r+b'\0' for r in rows)
        require(len(new)==b-a,'reflow span')
        out[a:b]=new
        journal.append(dict(offset=a,entry=g[0]['entry'],old_rows=len(g),new_rows=len(rows),old_widths=oldw,new_widths=neww,length=b-a))
        c['reflowed_groups']+=1;c['rows_saved']+=len(g)-len(rows)
    d=talk.inspect(out);require(not d['unknown'] and d['offsets']==meta['offsets'] and out[:meta['base']]==raw[:meta['base']],'TALK header regression')
    # Every non-text token, every selector (its full record), and every
    # non-edited byte must be preserved; compare token stream outside text.
    def nontext(m,r):return [bytes(r[a:b]) for a,b,op in m['tokens'] if op!=1]
    require(nontext(d,out)==nontext(meta,raw),'non-text opcode regression')
    require([r['raw'] for r in d['strings'] if r.get('choice')]==[r['raw'] for r in meta['strings'] if r.get('choice')],'choice regression')
    require(len(out)==len(raw),'TALK resource length')
    require(len(meta['strings'])-len(d['strings'])==c['rows_saved'],'row count regression')
    return bytes(out),dict(c),journal
def members_iso(path):
    with path.open('rb') as f:
        f.seek(16*2048);p=f.read(2048);require(p[:7]==b'\x01CD001\x01','ISO9660')
        def walk(lba,size,prefix):
            f.seek(lba*2048);raw=f.read(size);i=0
            while i<len(raw):
                n=raw[i]
                if not n:i=(i//2048+1)*2048;continue
                at=lba*2048+i;r=raw[i:i+n];i+=n
                nm=r[33:33+r[32]]
                if nm in (b'\0',b'\1'):continue
                nm=prefix+nm.decode().split(';')[0];l,s=struct.unpack_from('<I',r,2)[0],struct.unpack_from('<I',r,10)[0]
                if r[25]&2:yield from walk(l,s,nm+'/')
                else:yield nm,(l*2048,s,at)
        return dict(walk(struct.unpack_from('<I',p,158)[0],struct.unpack_from('<I',p,166)[0],''))
def build(base,out,report,packer):
    require(file_sha(base)==AJ and not out.exists() and not report.exists(),'input/output pin')
    iso=members_iso(base);root='PSP_GAME/USRDIR/'
    elf=font.member(base,'PSP_GAME/SYSDIR/EBOOT.BIN')
    start=font.extract(base);metrics=Metrics(elf,start)
    newelf,patches=patch_elf(elf)
    modifications={};result={}
    path=root+'SCRIPTPACK.DAT';pack=font.member(base,path);np=bytearray(pack)
    n=struct.unpack_from('<I',pack,12)[0]
    for i in range(n):
        name,off,size,_=struct.unpack_from('<32sIII',pack,16+44*i)
        name=name.split(b'\0')[0].decode()
        if not name.startswith('talk'):continue
        data=pack[off:off+size]
        new,counts,journal=patch_talk(data,metrics);np[off:off+size]=new
        result[name]=dict(counts=counts,applied=True,edits=journal)
    if bytes(np)!=pack:modifications[path]=bytes(np)
    path=root+'START_JP.LZS';packed=font.member(base,path);dec=font.decompress(packed)
    new,counts,journal=patch_talk(start['talk00.dat'],metrics)
    result['talk00.dat']=dict(counts=counts,applied=new==start['talk00.dat'],edits=journal)
    if new!=start['talk00.dat'] and packer:
        n=struct.unpack_from('<I',dec)[0];off=16+32*n;prev=0;updated=bytearray(dec)
        for i in range(n):
            end,name=struct.unpack_from('<I28s',dec,16+32*i)
            if name.split(b'\0')[0]==b'talk00.dat':
                require(dec[off+prev:off+end]==start['talk00.dat'],'START talk00 extent')
                updated[off+prev:off+end]=new
            prev=end
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp);(p/'raw').write_bytes(updated)
            subprocess.run([str(packer.resolve()),str(p/'raw'),str(p/'lzs'),packed[:4].rstrip(b'\0').decode(),str(packed[12])],check=True)
            newpack=(p/'lzs').read_bytes()
        require(font.decompress(newpack)==bytes(updated),'LZS round trip')
        if len(newpack)<=((len(packed)+2047)//2048)*2048:
            modifications[path]=newpack;result['talk00.dat']['applied']=True
        else:result['talk00.dat']['reason']='repacked START exceeds allocated sectors; original preserved'
    modifications['PSP_GAME/SYSDIR/EBOOT.BIN']=newelf
    shutil.copyfile(base,out)
    spans=[]
    with out.open('r+b') as f:
        for name,value in modifications.items():
            at,size,record=iso[name]
            require(len(value)<=((size+2047)//2048)*2048,'member exceeds extent')
            f.seek(at);f.write(value);spans.append([at,len(value),name])
            if len(value)!=size:
                f.seek(record+10);f.write(struct.pack('<I',len(value))+struct.pack('>I',len(value)));spans.append([record+10,8,'directory size'])
    require(out.stat().st_size==base.stat().st_size,'ISO size regression')
    check=members_iso(out);require(set(check)==set(iso),'member set regression')
    with base.open('rb') as a,out.open('rb') as b:
        untouched=0
        for name,(at,size,rec) in iso.items():
            at2,size2,rec2=check[name];require(at==at2 and rec==rec2,'ISO relocation regression')
            if name in modifications:
                b.seek(at2);require(b.read(size2)==modifications[name],'member writeback')
            else:
                require(size==size2,'member size changed');a.seek(at);b.seek(at2)
                require(hashlib.sha256(a.read(size)).digest()==hashlib.sha256(b.read(size2)).digest(),'untouched member changed');untouched+=1
    if result['talk00.dat']['applied']:
        after=font.extract(out);require(after['talk00.dat']==new,'START talk00 check')
        require(all(after[k]==v for k,v in start.items() if k!='talk00.dat'),'START unrelated asset regression')
    totals=collections.Counter()
    for r in result.values():
        if r['applied']:totals.update(r['counts'])
    q=dict(actual_modified_members=list(modifications),version='P32AM experimental',base_sha256=AJ,target_sha256=file_sha(out),eboot_sha256=sha(newelf),instruction_changes=patches,pilot_labels=6,map_labels=len(MAP_SLOTS),confirmation_labels=1,metric_codes=len(metrics.adv),max_pixels_provisional=MAX_PIXELS,max_row_bytes=MAX_BYTES,original_iso_members_unchanged=untouched,changes=spans,totals=dict(totals),talk=result,runtime_verified=False,release_allowed=False)
    report.write_text(json.dumps(q,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({k:v for k,v in q.items() if k not in ('talk','changes')},indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('base',type=Path);p.add_argument('out',type=Path);p.add_argument('report',type=Path);p.add_argument('--packer',type=Path);a=p.parse_args();build(a.base,a.out,a.report,a.packer)
