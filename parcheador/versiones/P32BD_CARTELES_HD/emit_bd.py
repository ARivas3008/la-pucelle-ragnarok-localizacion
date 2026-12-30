from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'P32AQ_FULLWIDTH'))
import emit_direct as E
E.AP_ISO='a4c0af643df36f213ae7f28d1a67f0c7018c23f167942a73634a699c8b2da183'
E.AP_PATCH='e784468af1b4a2c4a84aac36f0560673c18b4bdd6d2b9f15a4f0378105f13879'
if __name__=='__main__':E.main(*map(Path,sys.argv[1:]))
