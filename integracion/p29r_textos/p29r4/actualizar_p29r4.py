"""Actualizador local P29R3 -> P29R4B; requiere ISO inglesa 1.1.2 propia."""
import argparse,hashlib,subprocess,sys,tempfile,shutil
from pathlib import Path
HERE=Path(__file__).resolve().parent
TARGET='6ec46bdc9ab4b22718b22cdd8546b43ce587182c85b05f46896708d064858e95'
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('base',type=Path);p.add_argument('en',type=Path);p.add_argument('output',type=Path);p.add_argument('--cxx',default='g++');a=p.parse_args()
 if a.output.exists():raise ValueError('Destino existe')
 with tempfile.TemporaryDirectory() as td:
  t=Path(td);packer=t/('pack.exe' if sys.platform=='win32' else 'pack');stub=t/'avance.bin';stub.write_bytes(bytes.fromhex((HERE/'avance.hex').read_text()))
  subprocess.run([a.cxx,'-O2',str(HERE/'pack.cpp'),'-o',str(packer)],check=True)
  subprocess.run([sys.executable,str(HERE/'fontb_2px.py'),str(a.base),str(a.en),str(t/'font.iso'),'--packer',str(packer),'--report',str(t/'font.json')],check=True)
  subprocess.run([sys.executable,str(HERE/'avance_nativo.py'),str(t/'font.iso'),str(t/'target.iso'),'--qa',str(t/'font.json'),'--stub',str(stub),'--report',str(t/'advance.json')],check=True)
  h=hashlib.sha256()
  with (t/'target.iso').open('rb') as f:
   for b in iter(lambda:f.read(4*1024*1024),b''):h.update(b)
  if h.hexdigest()!=TARGET:raise ValueError('Hash final distinto')
  shutil.copyfile(t/'target.iso',a.output)
 print('P29R4B',TARGET)
if __name__=='__main__':main()
