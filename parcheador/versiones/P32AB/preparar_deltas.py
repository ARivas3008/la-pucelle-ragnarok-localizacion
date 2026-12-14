"""Materializa los cinco deltas LPCOPY03 del repositorio, con SHA-256."""
import base64,hashlib,json,tempfile
from pathlib import Path
HERE=Path(__file__).resolve().parent
m=json.loads((HERE/'manifest.json').read_text(encoding='utf8'))
entries=m['entries']
if len(entries)!=5 or {e['key'] for e in entries}!={'ISO','DLC0','DLC1','DLC2','DLC3'}:raise ValueError('manifiesto incompatible')
with tempfile.TemporaryDirectory(dir=HERE) as d:
    stage=Path(d)/'payload';stage.mkdir()
    for e in entries:
        k=e['key'];q=json.loads((HERE/'deltas'/(k+'.json')).read_text(encoding='utf8'))
        b=base64.b64decode(q['payload'],validate=True)
        if q['key']!=k or q['encoding']!='base64' or len(b)!=e['patch_size'] or hashlib.sha256(b).hexdigest()!=q['sha256'] or q['sha256']!=e['patch_sha256']:raise ValueError('delta incompatible '+k)
        (stage/(k+'.gz')).write_bytes(b)
    if (HERE/'payload').exists():raise FileExistsError('payload ya existe')
    stage.rename(HERE/'payload')
print('Cinco deltas verificados.')
