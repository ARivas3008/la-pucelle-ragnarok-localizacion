"""P02: piloto de reinserción del maestro JP→ES, sin tocar contenedores.
Solo texto de grupos completos; mantiene todos los cambios de página originales.
Capacidad RC041 provisional (28 pares, 3 filas), NO perfil proporcional medido.
Entradas locales autenticadas. Nunca escribe sobre un TALK original.
"""
import argparse,csv,hashlib,json,struct,math
from pathlib import Path
from collections import defaultdict
from formato_talk import inspect,replace
from dialogos_p01 import layout

def sha(b):return hashlib.sha256(b).hexdigest()

EXTRAS=''.join(dict.fromkeys('áéíóúÁÉÍÓÚñÑüÜ¿¡«»'
    'àèìòùÀÈÌÒÙâêîôûÂÊÎÔÛäëïöÄËÏÖŸ'
    'çÇōūŌŪºª©†♀♂–—‘’“”'))
CODE={c:bytes((0xf0,i)) for c,i in zip(EXTRAS,list(range(0x40,0x7f))+list(range(0x80,0xfd)))}
REV={v:k for k,v in CODE.items()}

def encode(s):
    out=bytearray()
    for c in s:
        if c in CODE:out+=CODE[c];continue
        d='　' if c==' ' else '、' if c==',' else '。' if c=='.' else chr(ord(c)+0xfee0) if 0x21<=ord(c)<=0x7e else c
        out+=d.encode('cp932')
    if len(out)!=2*len(s):raise ValueError('codec no bifijo')
    return bytes(out)

def decode(s):
    r=[]
    for i in range(0,len(s),2):
        p=s[i:i+2]
        if p in REV:r.append(REV[p]);continue
        c=p.decode('cp932')
        r.append({'　':' ','、':',','。':'.'}.get(c,chr(ord(c)-0xfee0) if 0xff01<=ord(c)<=0xff5e else c))
    return ''.join(r)

def reflow(s,cap=28):
    e=encode(s)
    adv={e[i:i+2]:15 for i in range(0,len(e),2)}
    return layout(e,adv,cap*15,3,cap*2)

def load_rows(editorial,resource,first,last):
    """Usa revisión literaria explícita, no inglés ni propuestas ambiguas.
    El caller autentica el CSV con su commit de procedencia.
    """
    rows={}
    with editorial.open(encoding='utf-8-sig',newline='') as f:
        for r in csv.DictReader(f):
            if r['recurso']!=resource:continue
            l=int(r['linea_canonica'])
            if not first<=l<=last:continue
            if r['estado'] not in ('corregido_literariamente_no_insertar','conservado_tras_cotejo_no_insertar'):continue
            off=int(r['offset_hex'],16)
            v=(l,int(r['evento']),r['es_revisado'])
            if off in rows and rows[off]!=v:raise ValueError('offset editorial ambiguo')
            rows[off]=v
    return rows

def compile_talk(raw,rows):
    m=inspect(raw)
    if m['unknown']:raise ValueError('opcodes no conocidos')
    groups=[]
    for t in m['strings']:
        if groups and not t.get('choice') and not groups[-1][-1].get('choice') and t['entry']==groups[-1][-1]['entry'] and t['offset']-1==groups[-1][-1]['end']+1:
            groups[-1].append(t)
        else:groups.append([t])
    edits=[];stats=[];blocked=[];seen=set()
    for g in groups:
        hits=[t for t in g if t['offset'] in rows]
        if not hits:continue
        offsets=[t['offset'] for t in hits];seen.update(offsets)
        def skip(reason):blocked.append(dict(offsets=[hex(x) for x in offsets],reason=reason))
        for t in hits:
            if struct.unpack_from('<I',raw,12+32*t['entry'])[0]!=rows[t['offset']][1]:
                raise ValueError('ID evento distinto')
        if g[0].get('choice') or len(hits)!=len(g):
            skip('selector' if g[0].get('choice') else 'partial group');continue
        text=' '.join(rows[t['offset']][2] for t in g)
        a=g[0]['offset']-1;b=g[-1]['end']+1
        if any(t['raw'][i]<0x80 for t in g for i in range(0,len(t['raw']),2)):
            skip('control');continue
        if any(t['entry']==g[0]['entry'] and t['end']<a for t in m['strings']) and raw[a-1]!=2:
            skip('previous state');continue
        try:
            pages=reflow(text)
            naive=sum(sum(len(p) for p in reflow(rows[t['offset']][2])) for t in g)
            if ' '.join(decode(l) for p in pages for l in p)!=text:raise ValueError('texto no reversible')
            # Mantener símbolos funcionales explícitos y su orden.
            markers='￥□△○×♪†'
            old=''.join(t['raw'].decode('cp932') for t in g)
            if [c for c in old if c in markers]!=[c for c in text if c in markers]:raise ValueError('marcador distinto')
        except (UnicodeError,ValueError) as e:
            skip(str(e));continue
        if len(pages)>1 and (b>=len(raw) or raw[b] not in (2,3)):
            skip('terminal');continue
        new=b'\x02'.join(b''.join(b'\x01'+l+b'\0' for l in p) for p in pages)
        edits.append((a,b,new))
        stats.append(dict(event=rows[g[0]['offset']][1],source_offsets=[hex(x) for x in offsets],source_records=len(g),rows_before=len(g),rows_naive=naive,rows_after=sum(map(len,pages)),pages_before=1,pages_after=len(pages),text_sha256=sha(text.encode())))
    for off in rows.keys()-seen:blocked.append(dict(offsets=[hex(off)],reason='offset not found'))
    out,journal=replace(raw,edits)
    after=inspect(out)
    def controls(buf,meta):return [buf[a:b] for a,b,op in meta['tokens'] if op not in (1,2)]
    if controls(raw,m)!=controls(out,after):raise ValueError('controles cambiados')
    inverse=[(j['offset_nuevo'],j['offset_nuevo']+len(bytes.fromhex(j['despues_hex'])),bytes.fromhex(j['antes_hex'])) for j in journal]
    if replace(out,inverse)[0]!=raw:raise ValueError('reversión distinta')
    return out,dict(original_sha256=sha(raw),patched_sha256=sha(out),source_records_examined=len(rows),source_records_inserted=sum(d['source_records'] for d in stats),source_records_blocked=sum(len(b['offsets']) for b in blocked),groups_inserted=len(stats),rows_original=sum(d['rows_before'] for d in stats),rows_naive=sum(d['rows_naive'] for d in stats),rows_reflow=sum(d['rows_after'] for d in stats),pages_original=len(stats),pages_naive=sum(math.ceil(d['rows_naive']/3) for d in stats),pages_reflow=sum(d['pages_after'] for d in stats),event_count=m['n'],reverse_exact=True,runtime_verified=False,groups=stats,blocked=blocked),journal

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('talk',type=Path);p.add_argument('editorial',type=Path)
    p.add_argument('out',type=Path);p.add_argument('--resource',required=True)
    p.add_argument('--source-sha256',required=True);p.add_argument('--editorial-sha256',required=True)
    p.add_argument('--first',type=int,default=7);p.add_argument('--last',type=int,default=188)
    a=p.parse_args()
    raw=a.talk.read_bytes()
    if sha(raw)!=a.source_sha256 or sha(a.editorial.read_bytes())!=a.editorial_sha256:raise ValueError('input hash mismatch')
    rows=load_rows(a.editorial,a.resource,a.first,a.last)
    if not rows:raise ValueError('sin filas editoriales seleccionadas')
    out,qa,journal=compile_talk(raw,rows)
    a.out.mkdir(parents=True,exist_ok=False)
    (a.out/'talk_p02.dat').write_bytes(out)
    (a.out/'QA_P02.json').write_text(json.dumps(qa,ensure_ascii=False,indent=2),encoding='utf8')
    (a.out/'delta_P02.json').write_text(json.dumps(dict(before_sha256=sha(raw),after_sha256=sha(out),journal=journal),indent=2),encoding='utf8')
if __name__=='__main__':main()
