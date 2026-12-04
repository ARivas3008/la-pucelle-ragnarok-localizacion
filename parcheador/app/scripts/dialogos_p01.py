"""TALK P01: reflujo de pares nativos; no modifica EBOOT ni presupone FTD."""
import hashlib
import struct

SPACE = b'\x81\x40'

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def require(ok, why):
    if not ok:
        raise ValueError(why)

def pairs(raw):
    require(len(raw) % 2 == 0, 'cadena impar')
    result = [raw[i:i+2] for i in range(0, len(raw), 2)]
    require(all(p[0] >= 0x80 and p[1] != 0 for p in result),
            'variable/control: exige trazado dinámico, no reflujo')
    return result

def layout(text, advances, width, rows, row_bytes=64):
    """Greedy P04: minimiza filas y páginas con capacidades constantes.
    advances: mapa de par nativo a avance medido, en píxeles enteros.
    """
    require(1 <= rows <= 3 and width > 0 and 0 < row_bytes <= 64
            and row_bytes % 2 == 0, 'perfil inválido')
    pp = pairs(text)
    words = []
    word = []
    for p in pp:
        if p == SPACE:
            require(word, 'espaciado estructurado')
            words.append(word)
            word = []
        else:
            word.append(p)
    require(word, 'texto vacío o espacio final')
    words.append(word)
    def measure(line):
        require(all(p in advances and type(advances[p]) is int and
                    advances[p] > 0 for p in line), 'avance no medido')
        return sum(advances[p] for p in line)
    def fits(line):
        return len(line)*2 <= row_bytes and measure(line) <= width
    lines, current = [], []
    for word in words:
        require(fits(word), 'palabra indivisible fuera de capacidad')
        candidate = current+[SPACE]+word if current else word
        if fits(candidate):
            current = candidate
        else:
            lines.append(b''.join(current))
            current = word
    lines.append(b''.join(current))
    require(SPACE.join(lines) == text, 'pérdida de contenido')
    require(all(fits(pairs(line)) for line in lines), 'desbordamiento')
    return [lines[i:i+rows] for i in range(0,len(lines),rows)]

def compile_span(raw, meta, spec, profile):
    """Solo grupos autorizados de una intervención; nunca infiere pausas.
    spec: start/end, entry, before_sha256, master_hex, removable_pages.
    El intervalo excluye el terminador de página/turno original exterior.
    """
    a,b=spec['start'],spec['end']
    require(0 <= a < b < len(raw), 'intervalo inválido')
    require(sha(raw[a:b]) == spec['before_sha256'], 'ancla distinta')
    selected = [t for t in meta['strings'] if a <= t['offset']-1 < b]
    require(selected and all(not t.get('choice') and
            t['entry']==spec['entry'] for t in selected), 'opción/evento')
    require(selected[0]['offset']-1==a and selected[-1]['end']+1==b,
            'intervalo no coincide con líneas')
    require(not any(a < meta['base']+o < b for o in meta['offsets']),
            'entrada interior')
    page_offsets=[]
    for x,y in zip(selected,selected[1:]):
        gap=raw[x['end']+1:y['offset']-1]
        require(gap in (b'',b'\x02'), 'control narrativo interno')
        if gap:
            page_offsets.append(x['end']+1)
    require(page_offsets == spec['removable_pages'], 'pausa no autorizada')
    # No modificar si el flujo exterior sigue escribiendo filas sin limpiar.
    require(raw[b] in (2,3,0xfd,0xfe,0xff), 'terminal no certificado')
    # Inicio inmediatamente después de cambio de página o entrada de evento.
    require(a==meta['base']+meta['offsets'][spec['entry']] or
            any(x==a-1 and y==a and op in (2,3)
                for x,y,op in meta['tokens']), 'estado inicial de filas desconocido')
    master=bytes.fromhex(spec['master_hex'])
    require(SPACE.join(t['raw'] for t in selected)==master,
            'maestro no coincide con texto físico; conservar grupo')
    require(profile.get('runtime_verified') is True, 'perfil no certificado')
    advances={bytes.fromhex(k):v for k,v in profile['advances'].items()}
    pages=layout(master,advances,profile['width'],profile['rows'],
                 profile.get('row_bytes',64))
    require(len(pages)<=len(page_offsets)+1, 'no aumenta páginas')
    new=b'\x02'.join(b''.join(b'\x01'+line+b'\0' for line in page)
                      for page in pages)
    require(raw[b] in (2,3,0xfd,0xfe,0xff), 'terminal exterior')
    return (a,b,new),dict(before_pages=len(page_offsets)+1,
                          after_pages=len(pages),before_rows=len(selected),
                          after_rows=sum(map(len,pages)),master_sha256=sha(master))

def apply(raw, manifest, profile):
    """Usa el reconstructor TALK del proyecto; devuelve resultado y delta local."""
    from formato_talk import inspect, replace
    require(sha(raw)==manifest['talk_sha256'], 'TALK no autenticado')
    require(manifest['profile_id']==profile['id'], 'perfil distinto')
    meta=inspect(raw)
    require(not meta['unknown'], 'opcodes desconocidos')
    edits,stats=[],[]
    for spec in manifest['groups']:
        edit,stat=compile_span(raw,meta,spec,profile)
        edits.append(edit);stats.append(stat)
    out,journal=replace(raw,edits)
    after=inspect(out)
    require(after['n']==meta['n'], 'recuento de eventos')
    require([o for a,b,o in meta['tokens'] if o not in (1,2)]==
            [o for a,b,o in after['tokens'] if o not in (1,2)],
            'opcodes ajenos cambiados')
    return out,dict(before_sha256=sha(raw),after_sha256=sha(out),
                    groups=stats,journal=journal)

def restore(raw, report):
    """Reversión sin almacenar un recurso comercial entero."""
    require(sha(raw)==report['after_sha256'], 'destino distinto')
    from formato_talk import inspect, replace
    edits=[]
    for j in report['journal']:
        a=j['offset_nuevo'];new=bytes.fromhex(j['despues_hex'])
        require(raw[a:a+len(new)]==new,'delta distinto')
        edits.append((a,a+len(new),bytes.fromhex(j['antes_hex'])))
    old,_=replace(raw,edits)
    require(sha(old)==report['before_sha256'], 'reversión distinta')
    return old
