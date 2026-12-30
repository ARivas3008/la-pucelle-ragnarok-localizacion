from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'P32AQ_FULLWIDTH'))
import emit_direct as E
E.AP_ISO='29d580cf0983cb2037f9556024e8b06f787b76c8aa9862914162282ac8e23ac4'
E.AP_PATCH='73f7c68109daaecf6eae0821174baac8595d04de8194821439da0d1d4acf94cb'
if __name__=='__main__':E.main(*map(Path,sys.argv[1:]))
