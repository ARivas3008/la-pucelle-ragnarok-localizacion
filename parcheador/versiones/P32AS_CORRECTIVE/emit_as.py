from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'P32AQ_FULLWIDTH'))
import emit_direct as E
E.AP_ISO='2661befe0e990db693fbbc2b16b5faff602890e01328d88d2067f4624a9cb58c'
E.AP_PATCH='48063f0d5deb151afad929331257b7675b3ed8f81a10e349ef7bd41355cf528f'
if __name__=='__main__': E.main(*map(Path,sys.argv[1:]))
