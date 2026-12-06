"""P29R5C: replay original anchors before proportional reflow. No game assets bundled."""
import argparse, collections, inspect, json, struct, shutil, tempfile, zipfile
from pathlib import Path
import compilar_guion as c
from aplicar_p29r3 import iso_records,read_at,lzs_decompress,members,hashfile,need
BASE='6ec46bdc9ab4b22718b22cdd8546b43ce587182c85b05f46896708d064858e95'
ANCHORS='52ecd2dd17d9132f6667f94fac6d962e6a96dcb5fdd53553817921e159a5ac19'
MASTER='37663495c02808c6247d1199bf8e66ac7b20fae8aa5eabc915bd4760c81dacc4'
ELF='/PSP_GAME/SYSDIR/EBOOT.BIN';START='/PSP_GAME/USRDIR/START_JP.LZS';SCRIPT='/PSP_GAME/USRDIR/SCRIPTPACK.DAT'
H=c.H;MAX_PX=320;MAX_PAIRS=32

def get(p,k):
 o,n,_=iso_records(p)[k];return read_at(p,o,n)
def unpack(raw):
 out={}
 for i in range(struct.unpack_from('<I',raw,12)[0]):
  name,o,s,u=struct.unpack_from('<32sIII',raw,16+44*i);out[name.split(b'\0')[0].decode('ascii')]=raw[o:o+s]
 return out
def tableidx(p):return p[0] if len(p)==1 else {0x81:256,0x82:512,0xf0:768}[p[0]]+p[1]
def patch_table(raw,report):
 need(H(raw)=='14babbd4499429406017666c9fd21069ea97b10b81b103704465598086d75661','EBOOT mismatch')
 ph=struct.unpack_from('<I',raw,28)[0];seg=struct.unpack_from('<8I',raw,ph+32);need(seg[2]==0x08bbc600 and seg[4]==1536,'segment anchor')
 off=seg[1]+512;old=raw[off:off+1024];expected=bytearray(1024);widths=report['advance_by_code'];new=dict(widths)
 for k,v in widths.items():expected[tableidx(bytes.fromhex(k))]=v
 need(old==expected,'table audit mismatch')
 for g in report['glyphs'][:80]:
  k=g['code'];new[k]=min(widths[k],g['new_ink']+2)
 new['8140']=5;dst=bytearray(raw)
 for k,v in new.items():dst[off+tableidx(bytes.fromhex(k))]=v
 return bytes(dst),new,{k:[widths[k],v] for k,v in new.items() if v!=widths[k]}
def line_width(line):return sum(WIDTHS.get(line[i:i+2].hex(),15) for i in range(0,len(line),2))
def layout_vwf(text,fnt,cap=20):
 if not text or text!=text.strip(' ') or '  ' in text:raise ValueError('structured whitespace')
 words=[c.encode(w,fnt) for w in text.split(' ')];lines=[];row=[];px=0
 for w in words:
  width=sum(WIDTHS.get(p.hex(),15) for p in w)
  if not w or width>MAX_PX or len(w)>MAX_PAIRS:raise ValueError('indivisible word')
  space=WIDTHS['8140'] if row else 0
  if row and (px+space+width>MAX_PX or len(row)+1+len(w)>MAX_PAIRS):lines.append(b''.join(row));row=[];px=0
  if row:row.append(c.SPACE);px+=WIDTHS['8140']
  row.extend(w);px+=width
 if row:lines.append(b''.join(row))
 assert c.SPACE.join(lines)==b''.join(c.encode(text,fnt))
 assert all(len(x)<=64 and line_width(x)<=MAX_PX for x in lines)
 return [lines[i:i+3] for i in range(0,len(lines),3)]
def tracked_compiler():
 src=inspect.getsource(c.compile_talk)
 for a,b in [('edits=[];stats=collections.Counter()','accepted=[];edits=[];stats=collections.Counter()'),('edits.append((a,b,new));stats','accepted.append((tuple(keys),new));edits.append((a,b,new));stats'),('return out,dict(stats),dict(blocked),dict(opening),opening_pages','return out,dict(stats),dict(blocked),dict(opening),opening_pages,accepted')]:
  assert src.count(a)==1;src=src.replace(a,b)
 ns=dict(vars(c));exec(compile(src,'tracked_compiler','exec'),ns);return ns['compile_talk'],ns
def flat(raw):
 parts=[];i=0
 while i<len(raw):
  if raw[i]==2:i+=1;continue
  assert raw[i]==1;j=raw.index(0,i+1);parts.append(raw[i+1:j]);i=j+1
 return c.SPACE.join(parts)
def write_iso(base,dest,changes):
 rr=iso_records(base);shutil.copyfile(base,dest)
 with dest.open('r+b') as f:
  for key,payload in changes.items():
   _,_,d=rr[key];f.seek(0,2);lba=(f.tell()+2047)//2048;f.seek(lba*2048);f.write(payload);f.write(b'\0'*((-len(payload))%2048));sectors=f.tell()//2048
   f.seek(d+2);f.write(struct.pack('<I',lba)+struct.pack('>I',lba));f.seek(d+10);f.write(struct.pack('<I',len(payload))+struct.pack('>I',len(payload)));f.seek(16*2048+80);f.write(struct.pack('<I',sectors)+struct.pack('>I',sectors))
 for k in rr:need(get(dest,k)==(changes[k] if k in changes else get(base,k)),f'ISO reread {k}')
def main():
 global WIDTHS
 p=argparse.ArgumentParser(description=__doc__)
 for x in ('base','anchors','editorial','font_audit','output','report'):p.add_argument(x,type=Path)
 a=p.parse_args();need(hashfile(a.base)==BASE,'base');need(hashfile(a.anchors)==ANCHORS,'anchor ISO');need(hashfile(a.editorial)==MASTER,'editorial');need(not a.output.exists(),'output exists')
 newelf,WIDTHS,changed=patch_table(get(a.base,ELF),json.loads(a.font_audit.read_text()))
 oldraw=get(a.anchors,SCRIPT);oldpack=unpack(oldraw);basepack=unpack(get(a.base,SCRIPT));fnt=struct.unpack('<11616H',members(lzs_decompress(get(a.anchors,START)))['fontB.fnt']);targetfnt=struct.unpack('<11616H',members(lzs_decompress(get(a.base,START)))['fontB.fnt'])
 with tempfile.TemporaryDirectory() as td:
  with zipfile.ZipFile(a.editorial) as z:
   for x in z.infolist():need(not Path(x.filename).is_absolute() and '..' not in Path(x.filename).parts,'zip path')
   z.extractall(td)
  rows,counts,conflicts,states=c.get_rows(Path(td)/'guion_iso_jp')
 fn,ns=tracked_compiler();replacements={};resources={};total=collections.Counter();opening=[]
 for name,raw in oldpack.items():
  if not name.startswith('talk'):need(raw==basepack[name],'non-TALK changed');continue
  ns['layout']=c.layout;old,st,bl,op,pg,accepted=fn(name,raw,rows,fnt,20);need(old==basepack[name],f'baseline mismatch {name}')
  keep={k:rows[k] for keys,_ in accepted for k in keys};ns['layout']=layout_vwf
  new,st2,bl2,op2,pg2,accepted2=fn(name,raw,keep,targetfnt,20)
  need([k for k,b in accepted]==[k for k,b in accepted2],f'lost/added anchors {name}')
  need(all(flat(b)==flat(d) for (k,b),(l,d) in zip(accepted,accepted2)),f'content regression {name}')
  for _,b in accepted2:
   i=0
   while i<len(b):
    if b[i]==2:i+=1;continue
    assert b[i]==1;j=b.index(0,i+1);line=b[i+1:j];assert len(line)<=64 and line_width(line)<=MAX_PX;i=j+1
  replacements[name]=new;resources[name]={'records':st2['inserted'],'groups':st2['groups'],'rows_before':st['rows'],'rows_after':st2['rows'],'pages_before':st['pages'],'pages_after':st2['pages'],'sha_before':H(old),'sha_after':H(new),'source_anchors_identical':True,'text_identical':True}
  total.update({k:v for k,v in resources[name].items() if isinstance(v,int) and not isinstance(v,bool)})
  if name=='talk01_jp.dat':opening=[{'offset':x['offset'],'rows':x['rows']} for x in pg2];print('opening',op2,flush=True)
  print(name,resources[name],flush=True)
 newpack=c.pack(oldraw,replacements);need(all(unpack(newpack)[k]==v for k,v in oldpack.items() if k not in replacements),'SCRIPT changed')
 write_iso(a.base,a.output,{ELF:newelf,SCRIPT:newpack})
 q={'base':BASE,'anchors':ANCHORS,'editorial':MASTER,'candidate_sha256':hashfile(a.output),'candidate_bytes':a.output.stat().st_size,'max_width_model':MAX_PX,'max_row_bytes':64,'table_changes':changed,'unchanged_iso_files':len(iso_records(a.base))-2,'font_and_intro_unchanged':True,'source_anchors_and_content_identical':True,'resources':resources,'totals':dict(total),'opening_groups':opening,'runtime_verified':False,'note':'Original anchors replay exact P29R4B for each TALK before new compile. No additions or losses. Choices remain capped at 20 pairs. Native fallback width modeled as 15; actual visual capacity must be tested.'}
 a.report.write_text(json.dumps(q,ensure_ascii=False,indent=2)+'\n');print(q['candidate_sha256'],dict(total),flush=True)
if __name__=='__main__':main()
