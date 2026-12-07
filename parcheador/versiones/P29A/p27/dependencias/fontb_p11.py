"""P11: auditoría y extensión FontB JP, sin modificar ISO ni importar recursos EN.
Python 3.9+. Uso: python fontb_p11.py JP.iso EN.iso salida
El resultado contiene recursos locales; no publicar los binarios del juego.
"""
import argparse, hashlib, json, string, struct, unicodedata
from pathlib import Path

NAMES=('fontB.fnt','fontB.ftd','FontB0000.txp','FontB0001.txp')
JP_SHA='304b5dc4c51b06abed312c2215215a55ec20326dea4adfd960f913790fd1dfc1'
EN_SHA='4360707b251a0f7776a222512926f1f58fb47bda0060b667168de8a1e122e9f5'
HASHES=('fbabe00c74f29115491b4683f721eaad5d9c839c9d9d5e7cbc9ccf13b956ed08','08040642d7f85e752a97cfe85acb5d84b1a44c600ca97d6d1088e4fd9c5a2a95','b56b6af03bbbf9ccf888726565b0b9260945087c5081ea79f644719cb9e22589','a94498c1a2527150dabceee18beb258918d45d56580ae0e14f9fd2212bddf8c3')
EXTRAS='áéíóúÁÉÍÓÚñÑüÜ¿¡«»'
CODES={c:bytes((0xf0,0x40+i)) for i,c in enumerate(EXTRAS)}
ALPHA=(0,17,34,51,68,85,102,119,135,153,170,187,204,221,238,255)
# RC041 manual masks, unchanged. Uppercase accents without a manual mask
# are derived from JP native letters, not claimed as recovered assets.
MASKS={
'á':'00008e/0008e3/000f8/00262/07fff9/0e908f/1438ef/09fd8f/3f704f/6f54df/1dffcf5/0042142//',
'é':'00008e/0008e3/000f8/00152/08eef8/2f909f3/6f989f4/7f87872/5f20283/2f918f2/06eff8/00041//',
'í':'0027f/004f//0028/004f/004f/004f/004f/004f/004f/004f/0014//',
'ó':'00008e/0008e3/000f8/00161/08ffe8/5f808f3/7f000f8/8f000f7/7f000f8/5f808f3/08efe8/0014//',
'ú':'00008e/0008e3/000f8/2800272/4f004f4/4f004f4/4f004f4/4f004f4/4f005f4/4f22bf4/0efeaf4/0041141//',
'Í':'00007f/0000f/002f2/004f4/004f4/004f4/004f4/004f4/004f4/004f4/004f4/0004//001',
'ñ':'00df006/0f24df/040004/28026/4fbffd/4fd24f3/4f600f4/4f100f4/4f000f4/4f000f4/4f000f4/1400041//',
'ü':'0fa00fa/40004//2800272/4f004f4/4f004f4/4f004f4/4f004f4/4f005f4/4f22bf4/0efeaf4/0041141//',
'¿':'/000db6/000ff7/000442/0006b3/0008f4/000fe1/004f3/06ff0044/3fe00061/7f7444dc/5ffffff9/09b9774/',
'¡':'/00bb3/00ff4/00441/0068/00af/00bf/00bf/00bf/00bf/00bf/00bf/0067/',
'«':'////000000900009/00000e0000f/0000e0000e/000f0000f/00e0000e/000f0000f/0000e0000e/00000e0000f/000000900009/',
'»':'////00900009/000e0000e/0000e0000e/00000f0000f/000000e0000e/00000f0000f/0000e0000e/000e0000e/00900009/'
}
def require(ok,msg):
    if not ok: raise ValueError(msg)
def sha(b):return hashlib.sha256(b).hexdigest()
def filehash(p):
    h=hashlib.sha256()
    with open(p,'rb') as f:
        for chunk in iter(lambda:f.read(2**20),b''):h.update(chunk)
    return h.hexdigest()
def member(p, target):
    with open(p,'rb') as f:
        f.seek(16*2048);pvd=f.read(2048)
        require(pvd[:7]==b'\x01CD001\x01','ISO9660')
        def walk(lba,size,prefix):
            f.seek(lba*2048);data=f.read(size);i=0
            while i<len(data):
                n=data[i]
                if not n:i=(i//2048+1)*2048;continue
                r=data[i:i+n];i+=n
                name=r[33:33+r[32]]
                if name in (b'\0',b'\1'):continue
                name=prefix+name.decode().split(';')[0]
                l=struct.unpack_from('<I',r,2)[0];s=struct.unpack_from('<I',r,10)[0]
                if r[25]&2:yield from walk(l,s,name+'/')
                else:yield name,(l,s)
        d=dict(walk(struct.unpack_from('<I',pvd,158)[0],struct.unpack_from('<I',pvd,166)[0],''))
        l,s=d[target];f.seek(l*2048);b=f.read(s);require(len(b)==s,'ISO truncada');return b
def decompress(b):
    _,n,sz,m=struct.unpack_from('<4sIIB',b)
    require(sz+4==len(b),'LZS size');out=bytearray();i=16
    while i<len(b):
        c=b[i];i+=1
        if c!=m:out.append(c);continue
        d=b[i];i+=1
        if d==m:out.append(m);continue
        d-=d>m;k=b[i];i+=1
        require(0<d<=len(out) and len(out)+k<=n,'LZS backreference')
        if k<=d:out.extend(out[len(out)-d:len(out)-d+k])
        else:
            for _ in range(k):out.append(out[-d])
    require(len(out)==n,'LZS output');return bytes(out)
def extract(p):
    b=decompress(member(p,'PSP_GAME/USRDIR/START_JP.LZS'))
    n=struct.unpack_from('<I',b)[0];base=16+32*n;prev=0;out={}
    for i in range(n):
        end,name=struct.unpack_from('<I28s',b,16+32*i)
        name=name.split(b'\0')[0].decode()
        require(prev<=end<=len(b)-base and name not in out,'START index')
        out[name]=b[base+prev:base+end];prev=end
    require(base+prev==len(b),'START trailing bytes');return out
def idx(p):
    if len(p)==1:
        i=p[0]-31;require(1<=i<96,'ASCII index');return i
    require(len(p)==2,'not a CP932 pair');a,b=p
    require((0x81<=a<=0x9f or 0xe0<=a<=0xfc) and 0x40<=b<=0xfc and b!=0x7f,'CP932 pair')
    return 96+(a-0x81 if a<=0x9f else 31+a-0xe0)*192+b-0x40
def wide(c):
    return ('　' if c==' ' else '、' if c==',' else '。' if c=='.' else chr(ord(c)+0xfee0)).encode('cp932')
def tables(m):return [list(struct.unpack('<11616H',m[n])) for n in NAMES[:2]]
def unpack(raw):
    require(len(raw)==132112 and raw[:4]==b'\0\x02\0\x02','TXP')
    out=bytearray(512*512)
    for by in range(64):
        for bx in range(16):
            for y in range(8):
                off=1040+(by*16+bx)*128+y*16;a=(by*8+y)*512+bx*32
                for x in range(16):
                    b=raw[off+x];out[a+2*x]=b&15;out[a+2*x+1]=b>>4
    return out
def pack(raw,p):
    out=bytearray(raw)
    for by in range(64):
        for bx in range(16):
            for y in range(8):
                off=1040+(by*16+bx)*128+y*16;a=(by*8+y)*512+bx*32
                for x in range(16):out[off+x]=p[a+2*x]|p[a+2*x+1]<<4
    return bytes(out)
def loc(g):
    require(0<=g<2592,'GID');pg,s=divmod(g,1296)
    return pg,[(s//36*14+y)*512+s%36*14+x for y in range(14) for x in range(14)]
def alpha(raw):
    a=[raw[19+4*i] for i in range(16)]
    require(sorted(a)==list(ALPHA),'CLUT');return a
def glyph(pix,clut,g):
    pg,pos=loc(g);return bytes(clut[pg][pix[pg][i]] for i in pos)
def prepare(m):
    f,t=tables(m);raw=[m[n] for n in NAMES[2:]]
    require(f[0]==t[0]==11615,'font header')
    return f,t,raw,[unpack(x) for x in raw],[alpha(x) for x in raw]
def missing(text,f):
    """Reject uncovered P02 text before encoding/reflow. Unknown extras fail closed."""
    result=[]
    for c in dict.fromkeys(text):
        try:
            p=CODES[c] if c in CODES else wide(c) if 0x20<=ord(c)<=0x7e else c.encode('cp932')
            if len(p)!=2 or not f[idx(p)]:result.append(c)
        except (ValueError,UnicodeError,IndexError):result.append(c)
    return result
def extend(m):
    require(tuple(sha(m[n]) for n in NAMES)==HASHES,'JP exact FontB required')
    f,t,raw,pix,clut=prepare(m);oldf=f[:];oldt=t[:];oldpix=[p[:] for p in pix]
    allowed=[set(),set()];indices=set();journal=[]
    for c,p in CODES.items():
        i=idx(p);g=2417+EXTRAS.index(c);pg,pos=loc(g)
        require(not f[i] and g not in f[1:] and not any(clut[pg][pix[pg][k]] for k in pos),'occupied slot')
        if c in MASKS:
            rows=MASKS[c].split('/')
            require(len(rows)==14 and all(len(r)<=14 for r in rows),'mask')
            vals=[ALPHA[int(v,16)] for r in rows for v in r.ljust(14,'0')]
            source='RC041 manual'
        else:
            base=unicodedata.normalize('NFD',c)[0]
            vals=list(glyph(pix,clut,f[idx(base.encode('ascii'))]))
            require(not any(vals[-28:]),'accent would crop native letter')
            vals=[0]*28+vals[:-28]
            points=[(3,2),(4,1),(5,0)] if c in 'ÁÉÓÚ' else [(1,1),(2,0),(3,0),(4,1),(5,1),(6,0)] if c=='Ñ' else [(1,0),(2,0),(5,0),(6,0)]
            for x,y in points:vals[y*14+x]=255
            source='JP native uppercase candidate'
        require(any(vals),'blank glyph')
        for k,v in zip(pos,vals):pix[pg][k]=clut[pg].index(v)
        f[i]=g;indices.add(i);allowed[pg].update(pos)
        base=unicodedata.normalize('NFD',c)[0]
        t[i]=t[idx(base.encode('ascii'))] if base in string.ascii_letters else 0x0101 if c in '«»' else t[idx(('？' if c=='¿' else '！').encode('cp932'))]
        journal.append(dict(char=c,code=p.hex(),gid=g,ftd=t[i],source=source,ink=sum(v!=0 for v in vals)))
    out={NAMES[0]:struct.pack('<11616H',*f),NAMES[1]:struct.pack('<11616H',*t)}
    for n,r,p,old,ok in zip(NAMES[2:],raw,pix,oldpix,allowed):
        b=pack(r,p);require(b[:1040]==r[:1040] and unpack(b)==p,'TXP regression')
        require(all(a==v or j in ok for j,(a,v) in enumerate(zip(old,p))),'pixel isolation')
        out[n]=b
    require(all((a==b and c==d) or i in indices for i,(a,b,c,d) in enumerate(zip(oldf,f,oldt,t))),'table isolation')
    require(not missing(EXTRAS,f),'incomplete Spanish alphabet')
    return out,journal
def audit(j,e):
    jf,jt,jr,jp,jc=prepare(j);ef,et,er,ep,ec=prepare(e)
    same=[];different=[];absent=[]
    for c in string.ascii_letters+string.digits:
        a=jf[idx(c.encode())];b=ef[idx(wide(c))]
        if not a:absent.append(c)
        elif glyph(jp,jc,a)==glyph(ep,ec,b):same.append(c)
        else:different.append(c)
    return dict(fnt_differences=sum(a!=b for a,b in zip(jf,ef)),ftd_differences=sum(a!=b for a,b in zip(jt,et)),
                same_native_narrow=''.join(same),different_native_narrow=''.join(different),absent_native_narrow=''.join(absent),
                p02_punctuation_missing=missing(string.punctuation,jf),runtime_verified=False)
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('jp',type=Path);p.add_argument('en',type=Path);p.add_argument('out',type=Path);a=p.parse_args()
    require(filehash(a.jp)==JP_SHA and filehash(a.en)==EN_SHA,'ISO hash mismatch')
    j,e=extract(a.jp),extract(a.en);report=audit(j,e);out,journal=extend(j)
    report.update(glyphs=journal,output_hashes={n:sha(b) for n,b in out.items()},
                  all_18=True,original_glyphs_preserved=True,iso_modified=False)
    a.out.mkdir(parents=True,exist_ok=False)
    for n,b in out.items():(a.out/n).write_bytes(b)
    (a.out/'QA_P11.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
    print(json.dumps(report,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
