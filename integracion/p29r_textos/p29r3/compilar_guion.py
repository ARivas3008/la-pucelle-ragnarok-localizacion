"""Experimental JP-ES TALK compiler. Anchored editorial CSVs only; no game assets bundled."""
import argparse,csv,hashlib,json,struct,collections,re,pathlib,bisect
P=pathlib.Path; H=lambda b:hashlib.sha256(b).hexdigest(); SPACE=b'\x81\x40'
EXTRAS='áéíóúÁÉÍÓÚñÑüÜ¿¡«»àèìòùÀÈÌÒÙâêîôûÂÊÎÔÛäëïöÄËÏÖŸçÇōūŌŪºª©†♀♂–—‘’“”'
CODES={c:bytes((0xf0,k)) for c,k in zip(EXTRAS,list(range(0x40,0x7f))+list(range(0x80,0xfd)))}
MARKERS='￥□△○×♪†'
def get_rows(root):
 rows={};conflicts=set();states=collections.Counter()
 for reviewed,paths in [(False,sorted(root.glob('avance*.csv'))),(True,sorted((root/'revision_literaria').glob('*.csv')))]:
  for path in paths:
   with path.open(encoding='utf-8-sig',newline='') as f:
    for r in csv.DictReader(f):
     resource=r['recurso'];key=resource.split('/')[-1]
     if not resource.startswith('ISO') or not re.fullmatch(r'talk\d+(?:_jp)?\.dat',key):continue
     try:off=int(r['offset_hex'],16);ev=int(r['evento'])
     except (ValueError,TypeError):continue
     state=r['estado'];v=r['es_revisado' if reviewed else 'es_contextual'];line=r['linea_canonica' if reviewed else 'linea_fuente']
     if not v or not state.endswith('_no_insertar') or 'duda' in state or 'pendiente' in state:continue
     k=(key,ev,off);old=rows.get(k);item=(v,reviewed,line,path.name)
     if old and old[1]==reviewed and old[0]!=v:conflicts.add(k)
     elif old is None or reviewed and not old[1]:rows[k]=item;conflicts.discard(k)
     states[state]+=1
 for k in conflicts:rows.pop(k,None)
 return rows,dict(collections.Counter(k[0] for k in rows)),len(conflicts),dict(states)
def inspect(raw):
 n,n2=struct.unpack_from('<II',raw);base=8+32*n
 if not 0<n<10000 or n!=n2 or base>len(raw):raise ValueError('bad header')
 offs=[struct.unpack_from('<I',raw,8+32*i)[0] for i in range(n)];ids=[struct.unpack_from('<I',raw,12+32*i)[0] for i in range(n)]
 if offs[0]!=0 or offs!=sorted(offs) or offs[-1]>len(raw)-base:raise ValueError('bad offsets')
 args={5:2,6:2,7:2,9:2,10:2,11:3,12:3,0xc9:1,0x14:1};pos=base;tokens=[];strings=[];unknown=collections.Counter()
 while pos<len(raw):
  start=pos;op=raw[pos];pos+=1;marks=[]
  if op==0x14:
   count=raw[pos];pos+=1
   for k in range(count):
    mark=raw.find(b'\x01',pos);end=raw.find(b'\0',mark+1)
    if mark<0 or end<0:raise ValueError('bad choice')
    strings.append((mark,end+1,raw[mark+1:end],bisect.bisect_right(offs,mark-base)-1,True));marks.append((mark,end+1));pos=end+1
   tail=raw.find(b'\xfd',pos)
   if tail<0:raise ValueError('choice tail')
   pos=tail+1
  elif op==1:
   end=raw.find(b'\0',pos)
   if end<0:raise ValueError('unterminated')
   strings.append((start,end+1,raw[pos:end],bisect.bisect_right(offs,start-base)-1,False));pos=end+1
  else:
   pos+=args.get(op,0)
   if op not in args and op not in (0,2,3,0xfa,0xfd,0xfe,0xff):unknown[op]+=1
  if pos>len(raw):raise ValueError('token bounds')
  tokens.append((start,pos,op,marks))
 starts={a-base for a,b,o,m in tokens}
 if any(x not in starts and x!=len(raw)-base for x in offs):raise ValueError('entry alignment')
 return base,offs,ids,tokens,strings,unknown
def pairidx(p):
 a,b=p
 if not ((0x81<=a<=0x9f or 0xe0<=a<=0xfc) and 0x40<=b<=0xfc and b!=0x7f):raise ValueError('native control or unsupported pair')
 return 96+(a-0x81 if a<=0x9f else 31+a-0xe0)*192+b-0x40
def encode(s,fnt):
 out=[]
 for c in s:
  p=CODES.get(c)
  if p is None:p=('　' if c==' ' else '、' if c==',' else '。' if c=='.' else chr(ord(c)+0xfee0) if 0x21<=ord(c)<=0x7e else c).encode('cp932')
  if len(p)!=2 or not fnt[pairidx(p)]:raise ValueError('missing glyph '+repr(c))
  out.append(p)
 return out
def layout(text,fnt,cap=20):
 if not text or text!=text.strip(' ') or '  ' in text:raise ValueError('structured whitespace')
 words=[encode(x,fnt) for x in text.split(' ')];lines=[];row=[]
 for word in words:
  if not word or len(word)>cap:raise ValueError('indivisible word')
  if row and len(row)+1+len(word)>cap:lines.append(b''.join(row));row=[]
  row+=([SPACE] if row else [])+word
 if row:lines.append(b''.join(row))
 assert SPACE.join(lines)==b''.join(encode(text,fnt))
 return [lines[i:i+3] for i in range(0,len(lines),3)]
def signature(raw,info):
 result=[]
 for a,b,o,marks in info[3]:
  if o in (1,2):continue
  if o==0x14:
   p=a;parts=[]
   for x,y in marks:parts.extend([raw[p:x],b'\x01\0']);p=y
   parts.append(raw[p:b]);result.append(b''.join(parts))
  else:result.append(raw[a:b])
 return result
def compile_talk(name,raw,rows,fnt,cap=20):
 info=inspect(raw);base,offs,ids,tokens,strings,unknown=info
 if unknown:raise ValueError('unknown opcodes '+str(unknown))
 resets=[a for a,b,o,m in tokens if o in (2,3)];groups=[]
 for t in strings:
  if groups and not t[4] and not groups[-1][-1][4] and t[3]==groups[-1][-1][3] and t[0]==groups[-1][-1][1]:groups[-1].append(t)
  else:groups.append([t])
 edits=[];stats=collections.Counter();blocked=collections.Counter();opening=collections.Counter();seen=set();opening_pages=[];last_end={}
 for g in groups:
  entry=g[0][3];ev=ids[entry];a,b=g[0][0],g[-1][1];keys=[(name,ev,t[0]+1) for t in g];hits=[k for k in keys if k in rows];prev=last_end.get(entry);last_end[entry]=b
  if not hits:continue
  seen.update(hits);stats['matched']+=len(hits);isopening=name=='talk01_jp.dat' and ev==101
  if isopening:opening['matched']+=len(hits)
  def skip(reason):
   blocked[reason]+=len(hits)
   if isopening:opening['blocked']+=len(hits);opening[reason]+=len(hits)
  if len(hits)!=len(g):skip('partial group');continue
  try:
   for t in g:
    if len(t[2])%2:raise ValueError('odd source')
    for i in range(0,len(t[2]),2):pairidx(t[2][i:i+2])
   old=''.join(t[2].decode('cp932') for t in g);text=' '.join(rows[k][0] for k in keys)
   if [c for c in old if c in MARKERS]!=[c for c in text if c in MARKERS]:raise ValueError('marker mismatch')
   if g[0][4]:
    enc=encode(text,fnt)
    if len(enc)>cap:raise ValueError('choice capacity')
    pages=[[b''.join(enc)]]
   else:
    if prev is not None and bisect.bisect_left(resets,a)==bisect.bisect_left(resets,prev):raise ValueError('unknown initial row state')
    pages=layout(text,fnt,cap)
    if len(pages)>1 and (b>=len(raw) or raw[b] not in (2,3)):raise ValueError('terminal before extra page')
   new=b'\x02'.join(b''.join(b'\x01'+r+b'\0' for r in pg) for pg in pages)
   if bisect.bisect_right(offs,a-base)!=bisect.bisect_left(offs,b-base):raise ValueError('entry inside group')
  except (ValueError,UnicodeError) as exc:skip(str(exc));continue
  edits.append((a,b,new));stats['inserted']+=len(g);stats['reviewed_inserted']+=sum(rows[k][1] for k in keys);stats['groups']+=1;stats['rows']+=sum(map(len,pages));stats['pages']+=len(pages)
  if g[0][4]:stats['choices']+=1
  if isopening:opening['inserted']+=len(g);opening['groups']+=1;opening_pages.append({'offset':hex(a+1),'text':text,'rows':[len(z) for z in pages]})
 head=bytearray(raw[:base]);body=bytearray();pos=base;ends=[];shifts=[];delta=0;journal=[]
 for a,b,new in edits:
  if a<pos:raise ValueError('overlapping edits')
  body.extend(raw[pos:a]);newpos=base+len(body);body.extend(new);journal.append((newpos,new,raw[a:b]));pos=b;delta+=len(new)-(b-a);ends.append(b-base);shifts.append(delta)
 body.extend(raw[pos:])
 for i,o in enumerate(offs):
  k=bisect.bisect_right(ends,o)-1;struct.pack_into('<I',head,8+32*i,o+(shifts[k] if k>=0 else 0))
 out=bytes(head+body);after=inspect(out)
 assert after[2]==ids and not after[-1] and signature(raw,info)==signature(out,after)
 assert all(raw[12+32*i:40+32*i]==out[12+32*i:40+32*i] for i in range(len(ids)))
 reverse=bytearray(out)
 for x,new,old in reversed(journal):
  assert reverse[x:x+len(new)]==new;reverse[x:x+len(new)]=old
 reverse[:base]=raw[:base];assert reverse==raw
 if len(out)>286072:raise ValueError('TALK exceeds patched buffer')
 stats['unmatched_editorial']=sum(k[0]==name and k not in seen for k in rows)
 return out,dict(stats),dict(blocked),dict(opening),opening_pages
def pack(raw,replacements):
 assert raw[:12]==b'NISPACK\0\0\0\0\0';n=struct.unpack_from('<I',raw,12)[0];out=bytearray(raw[:2048]);check=[]
 for i in range(n):
  name,o,s,u=struct.unpack_from('<32sIII',raw,16+44*i);name=name.split(b'\0')[0].decode('ascii');assert o%2048==0 and o+s<=len(raw)
  b=replacements.get(name,raw[o:o+s]);out.extend(b'\0'*((-len(out))%2048));pos=len(out);out.extend(b);struct.pack_into('<II',out,48+44*i,pos,len(b));check.append(b)
 for i,b in enumerate(check):
  o,s=struct.unpack_from('<II',out,48+44*i);assert out[o:o+s]==b and out[16+44*i:48+44*i]==raw[16+44*i:48+44*i] and out[56+44*i:60+44*i]==raw[56+44*i:60+44*i]
 return bytes(out)
def main():
 p=argparse.ArgumentParser();p.add_argument('editorial',type=P);p.add_argument('scriptpack',type=P);p.add_argument('font',type=P);p.add_argument('output',type=P);p.add_argument('--cap',type=int,default=20);a=p.parse_args();assert 1<=a.cap<=21
 rows,counts,conflicts,states=get_rows(a.editorial);fnt=struct.unpack('<11616H',a.font.read_bytes());raw=a.scriptpack.read_bytes();changes={};report={};opening={};pages=[]
 for i in range(struct.unpack_from('<I',raw,12)[0]):
  name,o,s,u=struct.unpack_from('<32sIII',raw,16+44*i);name=name.split(b'\0')[0].decode('ascii')
  if not name.startswith('talk'):continue
  b=raw[o:o+s]
  try:
   z,st,bl,op,pg=compile_talk(name,b,rows,fnt,a.cap);changes[name]=z;report[name]={'source':H(b),'target':H(z),'size_before':len(b),'size_after':len(z),'stats':st,'blocked':bl};print(name,st,flush=True)
   if op:opening=op;pages=pg
  except ValueError as e:report[name]={'error':str(e)};print(name,e,flush=True)
 dest=pack(raw,changes);a.output.mkdir(parents=True,exist_ok=False);(a.output/'SCRIPTPACK_p29r3.dat').write_bytes(dest)
 q={'source':H(raw),'target':H(dest),'source_size':len(raw),'target_size':len(dest),'cap_pairs':a.cap,'master_counts':counts,'master_conflicts':conflicts,'states':states,'resources':report,'opening':opening,'opening_groups':pages,'runtime_verified':False}
 (a.output/'qa.json').write_text(json.dumps(q,ensure_ascii=False,indent=2));print('opening',opening,'target',H(dest),flush=True)
if __name__=='__main__':main()
