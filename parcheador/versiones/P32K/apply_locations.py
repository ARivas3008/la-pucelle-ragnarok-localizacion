"""P32K: apply the audited delta to an authenticated original or cumulative ISO.
Reuse P32J's strict block checks, isolation and atomic output. Never apply on
top of the already edited P32J location blocks; use the unchanged source blocks.
"""
import argparse,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'P32J'))
import apply_locations as base
base.TARGET_ANM='982f9e7ed4aa2c0b998c692032c428bba93dbc092ead680ed3d84ecae10265f6'
base.LAB_TARGET='d19d19db08323e102c5881b8f8328ab2ba021eafc9ba8e05b780243b199ca69e'

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('base',type=Path);p.add_argument('output',type=Path);p.add_argument('delta',type=Path)
    p.add_argument('--expected-sha256',default=base.P32G)
    p.add_argument('--laboratorio',action='store_true')
    a=p.parse_args();expected=a.expected_sha256.lower()
    if a.laboratorio and expected==base.P32G:expected=base.JP
    base.need(len(expected)==64 and all(c in '0123456789abcdef' for c in expected),'Invalid SHA256')
    manifest=json.loads(a.delta.read_text(encoding='utf8'))
    base.need(manifest.get('version')=='P32K','Wrong revision')
    print(json.dumps(base.build(a.base,a.output,manifest,expected,a.laboratorio),indent=2))
if __name__=='__main__':main()
