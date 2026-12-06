"""Experimental MIPS proportional advance for the JP renderer at 0885c414.
Uses an additional PT_LOAD; retains all original memory and code except one jump.
Only whitelisted Latin / Spanish / selected punctuation widths are changed.
"""
import argparse,json,struct,shutil,hashlib
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent / "p29r3"))
from aplicar_p29r3 import iso_records,read_at,hashfile
H=lambda b:hashlib.sha256(b).hexdigest()
ELF='/PSP_GAME/SYSDIR/EBOOT.BIN';START='/PSP_GAME/USRDIR/START_JP.LZS';HOOK=0x0885c414;CODE=0x08bbc600;TABLE=0x08bbc800

def need(x,msg):
 if not x:raise ValueError(msg)
def build_elf(raw,stub,widths):
 need(raw[:4]==b'\x7fELF','ELF');phoff=struct.unpack_from('<I',raw,28)[0];phsz,phnum=struct.unpack_from('<HH',raw,42);need((phsz,phnum)==(32,1),'original segment count')
 seg=struct.unpack_from('<8I',raw,phoff);ty,off,vaddr,paddr,fs,ms,flags,align=seg;need(ty==1 and vaddr+ms==CODE and flags==7,'native segment anchor');hookoff=off+HOOK-vaddr;need(raw[hookoff:hookoff+8]==bytes.fromhex('3dff001021a8b602'),'native instruction mismatch')
 t=bytearray(1024)
 for k,w in widths.items():
  p=bytes.fromhex(k);i=p[0] if len(p)==1 else {0x81:256,0x82:512,0xf0:768}[p[0]]+p[1];need(1<=w<=18,'advance bounds');t[i]=w
 need(len(stub)<=TABLE-CODE,'stub overflow');payload=stub+b'\0'*(TABLE-CODE-len(stub))+t
 out=bytearray(raw);struct.pack_into('<II',out,hookoff,0x08000000|((CODE>>2)&0x03ffffff),0)
 # Keep original file offsets and all section headers; relocate the program-header table.
 newph=(len(out)+15)&~15;out.extend(b'\0'*(newph-len(out)));payload_off=newph+64
 out.extend(struct.pack('<8I',*seg));out.extend(struct.pack('<8I',1,payload_off,CODE,CODE,len(payload),len(payload),7,16));out.extend(payload)
 struct.pack_into('<I',out,28,newph);struct.pack_into('<H',out,44,2)
 need(out[payload_off:]==payload,'payload reread');return bytes(out),dict(hook=hex(HOOK),file_offset=hookoff,original=raw[hookoff:hookoff+8].hex(),modified=out[hookoff:hookoff+8].hex(),code=hex(CODE),table=hex(TABLE),payload_sha256=H(payload),phoff=newph,original_segment=list(seg),new_segment_size=len(payload),original_elf_sha256=H(raw),elf_sha256=H(out))
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('base',type=Path);p.add_argument('output',type=Path);p.add_argument('--qa',type=Path,required=True);p.add_argument('--stub',type=Path,required=True);p.add_argument('--report',type=Path,required=True);a=p.parse_args();q=json.loads(a.qa.read_text());need(hashfile(a.base)==q['target_sha256'],'base font mismatch');need(not a.output.exists(),'output exists')
 rr=iso_records(a.base);o,n,d=rr[ELF];raw=read_at(a.base,o,n);new,report=build_elf(raw,a.stub.read_bytes(),q['advance_by_code']);shutil.copyfile(a.base,a.output)
 with a.output.open('r+b') as f:
  f.seek(0,2);lba=(f.tell()+2047)//2048;f.seek(lba*2048);f.write(new);f.write(b'\0'*((-len(new))%2048));sectors=f.tell()//2048
  f.seek(d+2);f.write(struct.pack('<I',lba)+struct.pack('>I',lba));f.seek(d+10);f.write(struct.pack('<I',len(new))+struct.pack('>I',len(new)));f.seek(16*2048+80);f.write(struct.pack('<I',sectors)+struct.pack('>I',sectors))
 r2=iso_records(a.output);need(all(r2[k]==rr[k] for k in rr if k!=ELF),'unrelated files moved');need(read_at(a.output,lba*2048,len(new))==new,'ELF reread');report.update(target_sha256=hashfile(a.output),target_bytes=a.output.stat().st_size,base_sha256=q['target_sha256'],unchanged_iso_files=len(rr)-1,runtime_verified=False);a.report.write_text(json.dumps(report,indent=2));print(report)
if __name__=='__main__':main()
