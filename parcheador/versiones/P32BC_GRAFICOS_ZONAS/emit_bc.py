from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'P32AQ_FULLWIDTH'))
import emit_direct as E
E.AP_ISO='35db140f91cc69be0cac43f711635d9cd5393bf0bde0b1d578908f982b532041'
E.AP_PATCH='2a5caf752de0c59e9d6f208dd01847e9e4e1cc472eeab72756939cafb041753e'
if __name__=='__main__':E.main(*map(Path,sys.argv[1:]))
