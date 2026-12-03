#!/usr/bin/env python3
"""Read-only Japanese text candidate extraction from a user-owned PSP ISO."""
import argparse,bisect,csv,hashlib,json,re,struct,zipfile,io
from pathlib import Path
from collections import Counter,defaultdict
U=lambda d,p:struct.unpack_from('<I',d,p)[0]
JP=re.compile(r'[\u3040-\u30ff\u3400-\u9fff\uff66-\uff9f]')
FULL=re.compile(r'[\u3040-\u30ff\u3400-\u9fff]')
TOKEN=rb'(?:[\x20-\x7e\xa1-\xdf]|[\x81-\x9f\xe0-\xfc][\x40-\x7e\x80-\xfc])'
OP=re.compile(rb'\x01('+TOKEN+rb'+)\x00')
RUN=re.compile(TOKEN+rb'+\x00')
def read_iso(p):
    f=p.open('rb');f.seek(32768);v=f.read(2048);assert v[1:6]==b'CD001';out={}
    def walk(r,path):
        f.seek(U(r,2)*2048);d=f.read(U(r,10));i=0
        while i<len(d):
            n=d[i]
            if not n:i=(i//2048+1)*2048;continue
            r=d[i:i+n];i+=n;name=r[33:33+r[32]].decode('ascii').split(';')[0]
            if name in ('\0','\1'):continue
            key=path+name
            if r[25]&2:walk(r,key+'/')
            elif (key.startswith('PSP_GAME/USRDIR/') and name in ('START_JP.LZS','SCRIPTPACK.DAT','MAPPACK.DAT','BGPACK.DAT','ANMPACK.DAT')) or key=='PSP_GAME/SYSDIR/EBOOT.BIN':
                f.seek(U(r,2)*2048);out[key]=f.read(U(r,10))
    walk(v[156:],'');f.close();return out

def lzs(d):
    assert U(d,8)+4==len(d);o=bytearray();i=16;e=d[12]
    while i<len(d):
        x=d[i];i+=1
        if x!=e:o.append(x);continue
        a=d[i];i+=1
        if a==e:o.append(e);continue
        n=d[i];i+=1;a-=a>e
        assert 0<a<=len(o)
        for _ in range(n):o.append(o[-a])
    assert len(o)==U(d,4);return bytes(o)

def nis(d):
    assert d[:7]==b'NISPACK';n=U(d,12)
    for i in range(n):
        p=16+44*i;k=d[p:p+32].split(b'\0')[0].decode('ascii');a,b=U(d,p+32),U(d,p+36);assert a+b<=len(d);yield k,d[a:a+b]

def start(d):
    d=lzs(d);n=U(d,0);base=16+32*n;a=base
    for i in range(n):
        p=16+32*i;b=base+U(d,p);k=d[p+4:p+32].split(b'\0')[0].decode('ascii');assert a<=b<=len(d);yield k,d[a:b];a=b
    assert a==len(d)

def decode(b):
    try:s=b.decode('cp932')
    except UnicodeDecodeError:return None
    if any('\ue000'<=x<='\uf8ff' for x in s):return None
    return s

def talk(d):
    n=U(d,0);assert n==U(d,4);base=8+n*32;assert base<len(d)
    tab=[(U(d,8+i*32),U(d,12+i*32),i) for i in range(n)];assert all(x[0]<=len(d)-base for x in tab)
    offsets=sorted(set(x[0] for x in tab));by=defaultdict(list)
    for a,e,i in tab:by[a].append((e,i))
    for m in OP.finditer(d,base):
        s=decode(m[1])
        if not s:continue
        a=offsets[max(0,bisect.bisect_right(offsets,m.start()-base)-1)];ev=by[a]
        yield m.start(1),s,','.join(str(x[0]) for x in ev),','.join(str(x[1]) for x in ev),'opcode_01_jp' if FULL.search(s) else 'opcode_01_sin_jp_revisar'

def script(d):
    for m in re.finditer(rb'\x32',d):
        a=m.start()+2
        if a>len(d):continue
        n=d[a-1];b=a+n
        if n<2 or b>len(d) or d[b-1]!=0 or b'\0' in d[a:b-1]:continue
        s=decode(d[a:b-1])
        if s and re.fullmatch(TOKEN+rb'+',d[a:b-1]) and JP.search(s):yield a,s,'','','opcode_32_jp'

def candidates(d):
    for m in RUN.finditer(d):
        s=decode(m[0][:-1])
        if s and FULL.search(s) and not re.search(r'[\uff66-\uff9f]',s) and len(s)<=500:
            yield m.start(),s,'','','tabla_cp932_candidato'

def main():
    p=argparse.ArgumentParser();p.add_argument('iso',type=Path);p.add_argument('out',type=Path);p.add_argument('--corpus',type=Path);a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
    resources={};inventory=[]
    for k,d in read_iso(a.iso).items():
        if k.endswith('START_JP.LZS'):
            for name,b in start(d):resources['ISO_START/'+name]=b
        elif d.startswith(b'NISPACK'):
            for name,b in nis(d):resources['ISO/'+k+'/'+name]=b
        else:resources['ISO/'+k]=d
    rows=[];known={'char.dat','com.dat','kis.dat','magic.dat','mapinfo.dat','name.dat','ritem.dat','skill.dat','attach.dat','takara.dat'}
    for k,d in sorted(resources.items()):
        name=k.rsplit('/',1)[-1];method='inventario_sin_extraccion';r=[]
        if re.fullmatch(r'talk\d+(?:_jp)?\.dat',name):method='talk';r=list(talk(d))
        elif re.fullmatch(r'script\d+\.dat',name):method='script_opcode_32';r=list(script(d))
        elif name in known:method='candidatos';r=list(candidates(d))
        elif name=='EBOOT.BIN':method='ejecutable_no_descifrado' if d.startswith(b'~PSP') else 'ejecutable_candidatos';r=[] if d.startswith(b'~PSP') else list(candidates(d))
        elif name.lower().endswith(('.txp','.km2','.km3')):method='grafico_no_transcrito'
        for off,s,event,idx,typ in r:
            end=d.index(0,off);orig=d[off:end];assert orig.decode('cp932')==s
            rows.append(dict(id=f'{k}@{off:08X}',recurso=k,offset=off,event_id=event,registro=idx,tipo=typ,jp=s,raw_hex=orig.hex(),sha256=hashlib.sha256(orig).hexdigest()))
        inventory.append(dict(recurso=k,bytes=len(d),sha256=hashlib.sha256(d).hexdigest(),metodo=method,textos=len(r)))
    assert len({r['id'] for r in rows})==len(rows)
    def write(name,rs,fields):
        with (a.out/name).open('w',encoding='utf-8-sig',newline='') as f:
            w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rs)
    write('textos_jp.csv',rows,list(rows[0]));write('inventario.csv',inventory,list(inventory[0]))
    groups=defaultdict(list)
    for r in rows:
        if r['tipo']!='opcode_01_sin_jp_revisar':groups[r['recurso']].append(r)
    def order(item):
        k=item[0];n=k.rsplit('/',1)[-1];m=re.fullmatch(r'(talk|script)(\d+)(?:_jp)?\.dat',n)
        return (0,int(m[2]),0 if m[1]=='talk' else 1,k) if m else (1,0,0,k)
    with (a.out/'GAME_SCRIPT_JP.txt').open('w',encoding='utf-8') as f:
        for k,rs in sorted(groups.items(),key=order):
            f.write('\n'+'='*70+'\n'+k+'\n'+'='*70+'\n');prev=None
            if rs[0]['tipo']=='tabla_cp932_candidato':f.write('【未検証・文字列候補】\n')
            for r in rs:
                if r['event_id']!=prev and r['event_id']:f.write('\n【イベント '+r['event_id']+'】\n');prev=r['event_id']
                f.write(f"[{r['offset']:08X}] {r['jp']}\n")
    stats={'iso_sha256':hashlib.sha256(a.iso.read_bytes()).hexdigest(),'resources':len(inventory),'rows':len(rows),'by_type':dict(Counter(r['tipo'] for r in rows)),'by_method':dict(Counter(x['metodo'] for x in inventory))}
    if a.corpus:
        with zipfile.ZipFile(a.corpus) as z:
            name=next(x for x in z.namelist() if x.endswith('/04_MANIFIESTO_INSERCION_26258_CON_DIVISION.csv'))
            old=list(csv.DictReader(io.TextIOWrapper(z.open(name),encoding='utf-8-sig')))
        by=defaultdict(list)
        for x in old:by[(x['recurso'],x['original'])].append(x)
        cross=[]
        for r in rows:
            hits=by[(r['recurso'],r['jp'])];cross.append(dict(id=r['id'],recurso=r['recurso'],offset=r['offset'],jp=r['jp'],estado='exacto_unico' if len(hits)==1 else 'exacto_ambiguo' if hits else 'pendiente_alineacion',unit_ids=';'.join(x['unit_id'] for x in hits),grupo_ids=';'.join(x['grupo_id'] for x in hits),es_referencia=hits[0]['es_unidad_candidata'] if len(hits)==1 else ''))
        write('comparacion_base.csv',cross,list(cross[0]));stats['comparacion']=dict(Counter(x['estado'] for x in cross))
    (a.out/'resumen.json').write_text(json.dumps(stats,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(stats,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
