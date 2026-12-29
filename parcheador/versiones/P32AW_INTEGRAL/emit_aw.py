from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'P32AQ_FULLWIDTH'))
import emit_direct as E
E.AP_ISO='dd2e46a56fa6ccccb5b727bb9fee38d3fa60924ca67a3aeb045b666d9ee35cd3'
E.AP_PATCH='351cabf3cf0e070d0be8ce83aa243f10dcaa32723452b72bdb367a54adaf2c04'
if __name__=='__main__': E.main(*map(Path,sys.argv[1:]))
