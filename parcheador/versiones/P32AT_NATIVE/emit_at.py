from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'P32AQ_FULLWIDTH'))
import emit_direct as E
E.AP_ISO='970ea83dd80cea8560c7d36e09b916027a4f425786f833109ac3dcdb9f589669'
E.AP_PATCH='a38d730180d3ec5711ae159761cef5d54f5c01d37b115f685516f6cf9b4e45fe'
if __name__=='__main__': E.main(*map(Path,sys.argv[1:]))
