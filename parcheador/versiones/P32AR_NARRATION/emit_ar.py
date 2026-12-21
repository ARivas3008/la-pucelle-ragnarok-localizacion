#!/usr/bin/env python3
"""Emit cumulative JP ISO->P32AR using the verified AQ direct patch."""
import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'P32AQ_FULLWIDTH'))
import emit_direct as e
e.AP_ISO='99283c002d5a4fcc664f5a49e506b58d7e9240f71d85c38465aed2113b36388d'
e.AP_PATCH='1d1596f562504e6141e0111ded32ff2f5bb1680cbd2a5208a07485a8295439e5'
if __name__=='__main__':
    args=list(map(Path,sys.argv[1:]));e.main(*args)
    q=json.loads(args[4].read_text());q['source_aq_patch_sha256']=q.pop('source_ap_patch_sha256');args[4].write_text(json.dumps(q,indent=2)+'\n')
