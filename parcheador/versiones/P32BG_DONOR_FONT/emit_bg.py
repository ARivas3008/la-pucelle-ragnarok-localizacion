from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'P32AQ_FULLWIDTH'))
import emit_direct as E
E.AP_ISO='41db6131852868eaac63f3f7784870c70348f079fe4593d9f93e40531c62741d'
E.AP_PATCH='88e77d1710a95f4680a584247dd2e4fd48892b78b528dec20178010a8df29c6e'
if __name__=='__main__':E.main(*map(Path,sys.argv[1:]))
