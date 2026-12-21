from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'P32AQ_FULLWIDTH'))
import emit_direct as E
E.AP_ISO='b9b16c183986f9aeac1939e9d0c49104727230369e0754179161bf0e3afaa293'
E.AP_PATCH='edc63c2b096796932141a2a694a2211ed0269ceeff2cddb38174888ffc738161'
if __name__=='__main__': E.main(*map(Path,sys.argv[1:]))

