from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'P32AQ_FULLWIDTH'))
import emit_direct as E
E.AP_ISO='ab23473e2bd73a1456fbd8e2b03f23f5ad794ff2d51b6985d9af1a2f1ae3d444'
E.AP_PATCH='1391fc719e8e727b75b929aff12fbfeab3fdfc2cfca015bbe0f16d7a45b7255d'
if __name__=='__main__':E.main(*map(Path,sys.argv[1:]))
