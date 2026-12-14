"""Recover gzip payloads from the five JSON deltas published in GitHub."""
import base64,hashlib,json,os,tempfile
from pathlib import Path
HERE=Path(__file__).resolve().parent
m=json.loads((HERE/'manifest.json').read_text(encoding='utf8'))
assert m['version']=='P32AC'
entries=m['entries']
assert len(entries)==5 and {e['key'] for e in entries}=={'ISO','DLC0','DLC1','DLC2','DLC3'}
out=HERE/'payload'
assert not out.exists(),'payload already exists'
with tempfile.TemporaryDirectory(prefix='.p32ac-',dir=HERE) as td:
    stage=Path(td)/'payload';stage.mkdir()
    for e in entries:
        k=e['key'];d=json.loads((HERE/'deltas'/(k+'.json')).read_text(encoding='utf8'))
        b=base64.b64decode(d['payload'],validate=True)
        assert d['key']==k and d['encoding']=='base64'
        assert len(b)==e['patch_size'] and hashlib.sha256(b).hexdigest()==e['patch_sha256']==d['sha256']
        (stage/(k+'.gz')).write_bytes(b)
    assert not out.exists()
    stage.rename(out)
print('Five authenticated payloads restored.')
