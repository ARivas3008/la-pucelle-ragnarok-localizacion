"""BETA04-B: medición nativa y metadatos, no certificación de ejecución."""
import hashlib, re, struct
BASE_EBOOT_SHA='2b9a1a9864f3b236e83a2848f839023e92dcb7a5272bcb430cef527eafb563f6'
TITLES=(
 (858312,52,'Chapter 1 - On the Job Training',1,'Aprender el oficio'),
 (858364,40,'Chapter 2 - A Promise of a Child',2,'La promesa de un niño'),
 (858404,48,'Chapter 3 - Prier and Alouette',3,'Prier y Alouette'),
 (858452,36,'Chapter 4 - A Gigantic Problem',4,'Un problema gigantesco'),
 (858488,40,'Chapter 5 - A Hairy Situation',5,'Un asunto peliagudo'),
 (858528,28,'Chapter 6 - The Journey',6,'El viaje'),
 (858556,40,'Chapter 7 - A Dance in the Sky',7,'Un baile en el cielo'),
 (858596,48,'Chapter 8 - To an Undiscovered Land',8,'Hacia una tierra inexplorada'),
 (858644,44,'Chapter 9 - Memories of Fatima',9,'Recuerdos de Fátima'),
 (858688,32,'Chapter 10 - Prince of Darkness',10,'El príncipe de las tinieblas'),
 (858720,32,'Chapter 11 - Maiden of Light',11,'La Doncella de la Luz'),
 (858752,40,'Chapter 12 - A Legend is Born',12,'Nace una leyenda'),
 (858824,32,'Chapter 1 - Overlord Birth',1,'Nace una Señora Demonio'),
 (858856,40,'Chapter 2 - Demon Overlord',2,'La Señora Demonio'),
 (858896,48,'Chapter 3 - Appearance of Despair',3,'El emperador de la desesperación'),
 (858944,32,'Chapter 4 - Sister of Darkness',4,'El espíritu de las tinieblas'),
)
def metadata_patch(base,candidate):
    if hashlib.sha256(base).hexdigest()!=BASE_EBOOT_SHA or len(base)!=len(candidate):
        raise ValueError('EBOOT no autenticado o layout distinto')
    out=bytearray(candidate);changes=[];blocked=[]
    def apply(off,cap,old,new,ident):
        if len(new)>=cap or base[off:off+cap]!=old.ljust(cap,b'\0') or candidate[off:off+cap]!=base[off:off+cap]:
            blocked.append({'id':ident,'offset':off,'reason':'reserva o ancla no coincide'});return
        out[off:off+cap]=new.ljust(cap,b'\0')
        changes.append({'id':ident,'offset':off,'capacity':cap,'before_bytes':len(old),'after_bytes':len(new),'text':new.decode('utf8')})
    for off,cap,en,num,title in TITLES:
        shorter=title.removeprefix('El ')
        shorter=shorter[:1].upper()+shorter[1:]
        variants=[f'Capítulo {num} - {title}',f'Cap. {num} - {title}',f'{num}. {title}',f'{num}. {shorter}']
        new=next((s.encode('utf8') for s in variants if len(s.encode('utf8'))<cap),None)
        if new is None:blocked.append({'id':'B03-006','offset':off,'reason':'título no cabe'});continue
        apply(off,cap,en.encode(),new,'B03-006')
    old='      Level:　%d \n      Clear Number:　%d\n      Play Time:　%02d:%02d:%02d\n'.encode()
    new='      Nivel:　%d \n      Partidas completadas:　%d\n      Tiempo de juego:　%02d:%02d:%02d\n'.encode()
    fmt=re.compile(rb'%[0-9]*d')
    if fmt.findall(old)!=fmt.findall(new):raise ValueError('variables alteradas')
    apply(859052,96,old,new,'B03-007')
    allowed={i for c in changes for i in range(c['offset'],c['offset']+c['capacity'])}
    if len(out)!=len(candidate) or any(i not in allowed for i,(a,b) in enumerate(zip(candidate,out)) if a!=b):
        raise ValueError('modificación fuera de reserva')
    return bytes(out),changes,blocked

def glyph_metrics(members):
    fnt=struct.unpack('<11616H',members['fontB.fnt']);ftd=struct.unpack('<11616H',members['fontB.ftd'])
    raw=[members[f'FontB{i:04}.txp'] for i in range(2)]
    if fnt[0]!=11615 or ftd[0]!=11615 or any(len(r)!=132112 or r[:4]!=b'\x00\x02\x00\x02' for r in raw):
        raise ValueError('formato desconocido')
    def index(code):
        if len(code)==1:return code[0]-31
        a,b=code;return 96+(a-0x81 if a<=0x9f else 31+a-0xe0)*192+b-0x40
    def alpha(page,x,y):
        r=raw[page];v=r[1040+((y//8)*16+x//32)*128+(y%8)*16+(x%32)//2]
        return r[19+4*((v>>4) if x%2 else (v&15))]
    codes={c:c.encode() for c in dict.fromkeys('CompraVentaLibresDesecharHabilidad?')}
    codes.update({'«':bytes.fromhex('f050'),'»':bytes.fromhex('f051'),'¿':bytes.fromhex('f04e'),'¡':bytes.fromhex('f04f'),'？':bytes.fromhex('8148')})
    result={}
    for char,code in codes.items():
        ix=index(code);gid=fnt[ix]
        if not gid:result[char]={'present':False};continue
        page,slot=divmod(gid,1296);x=slot%36*14;y=slot//36*14
        if page>=len(raw):raise ValueError('GID fuera de atlas')
        pts=[(dx,dy) for dy in range(14) for dx in range(14) if alpha(page,x+dx,y+dy)]
        box=[min(a for a,b in pts),min(b for a,b in pts),max(a for a,b in pts)+1,max(b for a,b in pts)+1] if pts else None
        result[char]={'gid':gid,'ftd_hex':f'{ftd[ix]:04x}','bbox_exclusive':box,'width':box[2]-box[0] if box else 0,'height':box[3]-box[1] if box else 0}
    return result

def validate_layout(boxes,window,margin=1):
    # Orígenes proyectados MEDIDOS, no deducidos de FTD.
    x0,y0,x1,y1=window
    overflow=[i for i,(a,b,c,d) in enumerate(boxes) if a<x0+margin or b<y0+margin or c>x1-margin or d>y1-margin]
    overlaps=[(i,j) for i,(a,b,c,d) in enumerate(boxes) for j,(e,f,g,h) in enumerate(boxes) if j>i and max(a,e)<min(c,g) and max(b,f)<min(d,h)]
    return {'overflow':overflow,'overlaps':overlaps,'pass':not overflow and not overlaps}

QUOTE_ROWS={
 'f050':'////000000900009/00000e0000f/0000e0000e/000f0000f/00e0000e/000f0000f/0000e0000e/00000e0000f/000000900009/',
 'f051':'////00900009/000e0000e/0000e0000e/00000f0000f/000000e0000e/00000f0000f/0000e0000e/000e0000e/00900009/',
}
def compact_quote(code):
    src=[[int(x,16) for x in r.ljust(14,'0')] for r in QUOTE_ROWS[code].split('/')]
    if len(src)!=14:raise ValueError('altura no autenticada')
    dst=[[0]*14 for _ in range(14)]
    for y,row in enumerate(src):
        ink=[(x,v) for x,v in enumerate(row) if v]
        if not ink:continue
        if len(ink)!=2 or ink[1][0]-ink[0][0]!=5:raise ValueError('trazos inesperados')
        for (x,v),delta in zip(ink,(2,4)):dst[y][x-delta]=v
    if sorted(v for r in src for v in r if v)!=sorted(v for r in dst for v in r if v):raise ValueError('tinta alterada')
    return src,dst

def quote_patch(raw,gid,code,measured_advance):
    # Uso experimental sólo con avance real comprobado en PPSSPP.
    if code not in QUOTE_ROWS or gid!={'f050':2433,'f051':2434}[code]:raise ValueError('ancla glifo incorrecta')
    if len(raw)!=132112 or raw[:4]!=b'\x00\x02\x00\x02':raise ValueError('TXP inválido')
    src,dst=compact_quote(code);alpha=(0,17,34,51,68,85,102,119,135,153,170,187,204,221,238,255)
    pal=[raw[19+4*i] for i in range(16)];lookup={a:i for i,a in enumerate(pal)}
    if sorted(pal)!=list(alpha):raise ValueError('CLUT desconocida')
    _,slot=divmod(gid,1296);x0=slot%36*14;y0=slot//36*14
    def addr(x,y):
        x+=x0;y+=y0
        return 1040+((y//8)*16+x//32)*128+(y%8)*16+(x%32)//2,x%2
    out=bytearray(raw);allowed=set()
    for y in range(14):
        for x in range(14):
            p,half=addr(x,y);ix=(raw[p]>>(4*half))&15
            if pal[ix]!=alpha[src[y][x]]:raise ValueError('glifo actual distinto del manual')
    right=max(x for r in dst for x,v in enumerate(r) if v)+1
    if not isinstance(measured_advance,(int,float)) or not measured_advance>=right+1:raise ValueError('avance medido insuficiente')
    for y in range(14):
        for x in range(14):
            p,half=addr(x,y);mask=15<<(4*half)
            out[p]=(out[p]&~mask)|(lookup[alpha[dst[y][x]]]<<(4*half));allowed.add(p)
    if raw[:1040]!=out[:1040] or any(a!=b and i not in allowed for i,(a,b) in enumerate(zip(raw,out))):
        raise ValueError('cambio fuera de celda')
    return bytes(out)


def shift_closing_quote(members, dx):
    """Move the existing closing-quote sprite, without scaling or FTD edits.

    Experimental: dx is an explicit candidate pixel shift, not a measurement.
    Caller must validate the previous glyph and following punctuation in PPSSPP.
    """
    if type(dx) is not int or dx not in (-2,-1,1,2):
        raise ValueError("Desplazamiento candidato: -2, -1, 1 o 2 px")
    fnt=struct.unpack("<11616H",members["fontB.fnt"])
    ftd=struct.unpack("<11616H",members["fontB.ftd"])
    if fnt[0]!=11615 or ftd[0]!=11615:
        raise ValueError("Cabecera FontB inesperada")
    idx=96+(31+0xf0-0xe0)*192+0x51-0x40
    gid=fnt[idx]
    if gid!=2434 or [i for i,v in enumerate(fnt[1:],1) if v==gid]!=[idx]:
        raise ValueError("GID de comilla distinto o compartido")
    page,slot=divmod(gid,1296)
    name=f"FontB{page:04}.txp"
    raw=members[name]
    if len(raw)!=132112 or raw[:4]!=b"\x00\x02\x00\x02":
        raise ValueError("TXP inesperado")
    pal=[raw[19+4*i] for i in range(16)]
    alpha=(0,17,34,51,68,85,102,119,135,153,170,187,204,221,238,255)
    if sorted(pal)!=list(alpha):
        raise ValueError("CLUT no autenticada")
    blank=pal.index(0)
    src,_=compact_quote("f051")
    x0,y0=slot%36*14,slot//36*14
    def addr(x,y):
        x+=x0;y+=y0
        return 1040+((y//8)*16+x//32)*128+(y%8)*16+(x%32)//2,x%2
    old=[[0]*14 for _ in range(14)]
    new=[[blank]*14 for _ in range(14)]
    ink=[]
    for y in range(14):
        for x in range(14):
            p,h=addr(x,y); v=(raw[p]>>(4*h))&15;old[y][x]=v
            if pal[v]!=alpha[src[y][x]]:
                raise ValueError("La comilla efectiva no coincide con el sprite manual")
            if pal[v]:
                nx=x+dx
                if not 0<=nx<14:
                    raise ValueError("Desplazamiento recorta el sprite")
                new[y][nx]=v;ink.append((x,y,v))
    if not ink:
        raise ValueError("Sprite sin tinta")
    out=bytearray(raw);masks={}
    for y in range(14):
        for x in range(14):
            p,h=addr(x,y);mask=15<<(4*h)
            out[p]=(out[p]&~mask)|(new[y][x]<<(4*h))
            masks[p]=masks.get(p,0)|mask
    if out[:1040]!=raw[:1040] or any((a^b)&~masks.get(i,0) for i,(a,b) in enumerate(zip(raw,out))):
        raise ValueError("Cambio fuera del glifo")
    # Read back every nibble, including the blank background.
    for y in range(14):
        for x in range(14):
            p,h=addr(x,y)
            if (out[p]>>(4*h))&15!=new[y][x]:
                raise ValueError("Relectura gráfica incorrecta")
    box=[min(x for x,y,v in ink),min(y for x,y,v in ink),
         max(x for x,y,v in ink)+1,max(y for x,y,v in ink)+1]
    return name,bytes(out),dict(gid=gid,code="f051",dx=dx,
        before_bbox=box,after_bbox=[box[0]+dx,box[1],box[2]+dx,box[3]],
        ink_pixels=len(ink),ftd_unchanged=True,clut_unchanged=True,
        before_sha256=hashlib.sha256(raw).hexdigest(),
        after_sha256=hashlib.sha256(out).hexdigest(),runtime_verified=False)
