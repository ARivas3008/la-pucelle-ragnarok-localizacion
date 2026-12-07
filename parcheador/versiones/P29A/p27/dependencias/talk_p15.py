# P13 local reconstruction; never overwrites input. Experimental, NOT playable release.
import argparse, pathlib, struct, json, hashlib, subprocess, shutil, re
from pathlib import Path
from collections import Counter, defaultdict
from bisect import bisect_right
import fontb_p11 as m
def parse_talk(raw):
 n,n2=struct.unpack_from('<II',raw);base=8+32*n
 assert n==n2 and 0<n<10000 and base<=len(raw)
 offsets=[struct.unpack_from('<I',raw,8+32*i)[0] for i in range(n)]
 assert offsets==sorted(offsets) and offsets[0]==0
 args={5:2,6:2,7:2,9:2,10:2,11:3,12:3,0xc9:1,0x14:1}
 pos=base; strings=[]; tokens=[]; unknown=Counter()
 while pos<len(raw):
  st=pos;op=raw[pos];pos+=1
  if op==0x14:
   ct=raw[pos];pos+=1
   for k in range(ct):
    mk=raw.index(1,pos);end=raw.index(0,mk+1)
    strings.append((mk+1,end,bisect_right(offsets,mk-base)-1,True));tokens.append((mk,end+1,1));pos=end+1
   pos=raw.index(0xfd,pos)+1
  elif op==1:
   end=raw.index(0,pos);strings.append((pos,end,bisect_right(offsets,pos-1-base)-1,False));pos=end+1
  else:
   pos+=args.get(op,0)
   if op not in args and op not in (0,2,3,0xfa,0xfd,0xfe,0xff):unknown[op]+=1
  tokens.append((st,pos,op))
 assert pos==len(raw) and not unknown
 return n,base,offsets,strings,tokens
def nis_members(raw):
 n=struct.unpack_from('<I',raw,12)[0]
 return {name.split(b'\0')[0].decode():raw[off:off+size] for name,off,size,_ in [struct.unpack_from('<32sIII',raw,16+44*i) for i in range(n)]}
def encode_text(t,variables=()):
 if not t or '\n' in t or '\r' in t or '\0' in t: raise ValueError('format')
 out=bytearray();i=0
 while i<len(t):
  if variables and t[i:i+2] in variables:
   out+=t[i:i+2].encode('ascii');i+=2;continue
  c=t[i]
  q=m.CODES[c] if c in m.CODES else m.wide(c) if 0x20<=ord(c)<=0x7e else c.encode('cp932')
  if len(q)!=2 or not fnt[m.idx(q)] or 0 in q:raise ValueError('font missing '+repr(c))
  out+=q;i+=1
 return bytes(out)
def layout_text(t,cap=25,variables=(),choice=False):
 # Ordinary lines retain the P13 wrap. A1 is kept as a native two-byte code;
 # 23 glyphs is a provisional reservation, not a measured runtime advance.
 if choice:
  if variables:raise ValueError('choice variable')
  if len(t)>32:raise ValueError('choice width')
  return [encode_text(t)]
 if not t:raise ValueError('format')
 def measure(x):
  return len(x)+sum(21 for v in re.findall(r'A[0-9]',x) if v in variables)
 if variables:cap=28
 words=t.split(' ')
 # Empty tokens represent intentional repeated/leading spaces.
 lines=[];cur=None
 for word in words:
  if measure(word)>cap:
   if not variables and len(word)<=32:
    if cur is not None:lines.append(cur);cur=None
    lines.append(word);continue
   raise ValueError('long word')
  cand=word if cur is None else cur+' '+word
  if cur is not None and measure(cand)>cap:
   lines.append(cur);cur=word
  else:cur=cand
 if cur is not None:lines.append(cur)
 if ' '.join(lines)!=t or any(not x for x in lines):raise ValueError('spacing')
 out=[encode_text(x,variables) for x in lines]
 if any(len(x)>64 for x in out):raise ValueError('row bytes')
 return out
def rewrite_talk(raw, rr):
 n,base,offsets,ss,toks=parse_talk(raw)
 # Group consecutive text opcodes within same event; retain all original page/turn separators.
 groups=[]
 for x in ss:
  if groups and not x[3] and not groups[-1][-1][3] and x[2]==groups[-1][-1][2] and x[0]-1==groups[-1][-1][1]+1:groups[-1].append(x)
  else:groups.append([x])
 edits=[]; qa=Counter(); reasons=Counter(); blocked=[]; installed=[]
 # P14: first text after exact event initialization or explicit page reset.
 # This is a static hypothesis; runtime memory errors from P12 remain unresolved.
 token_starts={a:(b,op) for a,b,op in toks}
 previous_text={};next_text={};prev_by_event={}
 for s in ss:
  previous_text[s[0]]=prev_by_event.get(s[2]);prev_by_event[s[2]]=s
  if previous_text[s[0]]:next_text[previous_text[s[0]][0]]=s
 def fresh(g):
  start=g[0][0]-1;event_start=base+offsets[g[0][2]]
  previous=previous_text[g[0][0]]
  a0=previous[1]+1 if previous else event_start
  ops=[];positions=[]
  while a0<start:
   if a0 not in token_starts:return False
   b0,op=token_starts[a0]
   if b0>start:return False
   positions.append(a0);ops.append(op);a0=b0
  if not previous:
   return (ops==[0xc9,0x0b,0x05] and raw[event_start:event_start+6]==bytes.fromhex('c9010b000000')) or ops==[5] or (
     0xc9 in ops and 0x0b in ops and all(op in (5,6,7,9,0x0b,0xc9) for op in ops)
     and any(raw[a:a+2]==b'\xc9\x01' for a in positions))
  return bool(ops) and ops[0] in (2,3) and all(op in (5,6,7,0x0b,0xc9) for op in ops[1:])

 def expression_continuation(g):
  previous=previous_text[g[0][0]]
  if not previous or previous[3]:return False
  a0=previous[1]+1;stop=g[0][0]-1;ops=[]
  while a0<stop:
   if a0 not in token_starts:return False
   b0,op=token_starts[a0]
   if b0>stop:return False
   ops.append(op);a0=b0
  # Historical recompilar_talk.py adds 02 after expression 09 only when
  # neither 02 nor 03 intervenes. Restrict other opcodes to setup.
  return 9 in ops and all(op in (5,6,7,9,0x0b,0xc9) for op in ops)
 def safe_tail(g):
  end=g[-1][1]+1
  if raw[end:end+1] in (b'\x02',b'\x03'):return True
  nxt=next_text.get(g[-1][0])
  event=g[-1][2];limit=base+offsets[event+1] if event+1<n else len(raw)
  if nxt and nxt[3]:return False
  stop=nxt[0]-1 if nxt else limit
  ops=[]
  while end<stop:
   if end not in token_starts:return False
   b0,op=token_starts[end]
   if b0>stop:return False
   ops.append(op);end=b0
  # Only accept documented flow/expressions where no new text can inherit
  # the increased row count before a reset. Do not cross jumps or selectors.
  for o in ops:
   if o in (2,3):return True
   if o not in (5,6,7,9,10,11,0xff,0xfe,0xfd,0):return False
  return not nxt
 markers='￥□△○×♪†'
 def fixed_rows(g):
  """Fallback only for known source records. Exact count and controls retained.
  32 pairs is a binary limit, not measured visual geometry.
  Never insert a reset, cross a selector or modify an unselected row.
  """
  from functools import lru_cache
  hits=[x for x in g if x[0] in rr]
  if not hits or any(x[3] for x in hits):return None
  runs=[]
  for x in g:
   if x[0] not in rr:continue
   if runs and x[0]==runs[-1][-1][1]+2:runs[-1].append(x)
   else:runs.append([x])
  result=[]
  for run in runs:
   if any(struct.unpack_from('<I',raw,12+32*x[2])[0] not in rr[x[0]][0] for x in run):return None
   if any((x[1]-x[0])%2 or any(raw[j]<0x80 for j in range(x[0],x[1],2)) for x in run):return None
   old=''.join(raw[x[0]:x[1]].decode('cp932') for x in run)
   text=' '.join(rr[x[0]][1] for x in run)
   if [c for c in old if c in markers]!=[c for c in text if c in markers]:return None
   words=text.split(' ')
   if not all(words):return None
   solution=None
   for cap in (25,28,32):
    @lru_cache(None)
    def solve(i,remaining):
     if remaining==0:return () if i==len(words) else None
     for j in range(len(words)-remaining+1,i,-1):
      s=' '.join(words[i:j])
      if len(s)>cap:continue
      try:v=encode_text(s)
      except (ValueError,UnicodeError):continue
      if len(v)>2*cap:continue
      tail=solve(j,remaining-1)
      if tail is not None:return ((s,v),)+tail
     return None
    solution=solve(0,len(run))
    if solution:break
   if not solution:return None
   assert ' '.join(s for s,v in solution)==text
   for x,(_,v) in zip(run,solution):result.append((x[0]-1,x[1]+1,b'\1'+v+b'\0'))
  return result
 def fail(g,reason):
  hits=[x for x in g if x[0] in rr]
  if reason in ('incomplete group','unknown row state','unsafe terminal'):
   result=fixed_rows(g)
   if result:
    edits.extend(result);qa['inserted']+=len(hits);qa['fixed_row_recovery']+=len(hits)
    qa['literary']+=sum(rr[x[0]][2] for x in hits)
    installed.extend((x[0],rr[x[0]][1]) for x in hits)
    return
  qa['blocked']+=len(hits);reasons[reason]+=len(hits)
  blocked.extend((hex(x[0]),reason) for x in hits)
 for g in groups:
  hits=[x for x in g if x[0] in rr]
  if not hits:continue
  if len(hits)!=len(g):fail(g,'incomplete group');continue
  if any(struct.unpack_from('<I',raw,12+32*x[2])[0] not in rr[x[0]][0] for x in g):fail(g,'event mismatch');continue
  original_pairs=[raw[i:i+2] for x in g for i in range(x[0],x[1],2)]
  if any((x[1]-x[0])%2 for x in g):fail(g,'odd source');continue
  native_vars=[]
  for pair in original_pairs:
   if not (0x81<=pair[0]<=0x9f or 0xe0<=pair[0]<=0xfc):
    if pair==b'A1':native_vars.append('A1')
    else:native_vars.append('?')
  try:
   old=''.join(raw[x[0]:x[1]].decode('cp932') for x in g)
   text=' '.join(rr[x[0]][1] for x in g)
   if native_vars and native_vars!=re.findall(r'A[0-9]',text):raise ValueError('variable/control')
   if [c for c in old if c in markers]!=[c for c in text if c in markers]:raise ValueError('functional markers')
   lines=layout_text(text,variables=tuple(set(native_vars)),choice=g[0][3])
   if native_vars:
    actual=[line[i:i+2].decode('ascii') for line in lines for i in range(0,len(line),2) if line[i]<0x80]
    if actual!=native_vars:raise ValueError('variable/control')
  except (UnicodeError,ValueError) as e:fail(g,str(e));continue
  st=g[0][0]-1;en=g[-1][1]+1
  if g[0][3]:
   if len(lines)!=1:fail(g,'choice width');continue
   repl=b'\1'+lines[0]+b'\0'
  else:
   extra_reset=False
   if len(lines)>len(g) and len(g)<3 and st!=base+offsets[g[0][2]] and raw[st-1]!=2 and not fresh(g):
    extra_reset=expression_continuation(g)
   if len(lines)>len(g) and (not safe_tail(g) or (len(g)<3 and st!=base+offsets[g[0][2]] and raw[st-1]!=2 and not fresh(g) and not extra_reset)):
    fail(g,'unknown row state');continue
   # New page only when previous page-state is established.
   if len(lines)>3 and not safe_tail(g):fail(g,'unsafe terminal');continue
   repl=(b'\2' if extra_reset else b'')+b'\2'.join(b''.join(b'\1'+l+b'\0' for l in lines[i:i+3]) for i in range(0,len(lines),3))
  edits.append((st,en,repl));qa['inserted']+=len(g);qa['literary']+=sum(rr[x[0]][2] for x in g)
  installed.extend((x[0],rr[x[0]][1]) for x in g)
  qa['extra_pages']+=max(0,(len(lines)-1)//3)
 # Verify offsets unaffected except displacement and restore by journal.
 out=bytearray(raw[:base]);p0=base;ends=[];shifts=[];journal=[];shift=0
 for a0,b0,v in edits:
  assert a0>=p0 and not any(a0<base+o<b0 for o in offsets)
  out+=raw[p0:a0];newpos=len(out);out+=v
  shift+=len(v)-(b0-a0);ends.append(b0-base);shifts.append(shift)
  journal.append((newpos,len(v),raw[a0:b0]));p0=b0
 out+=raw[p0:]
 for i,o in enumerate(offsets):
  j=bisect_right(ends,o)-1;struct.pack_into('<I',out,8+32*i,o+(shifts[j] if j>=0 else 0))
 nn,bb,oo,s2,t2=parse_talk(out)
 assert n==nn
 assert all(raw[12+i*32:40+i*32]==out[12+i*32:40+i*32] for i in range(n))
 # Selector token includes all choices; compare its op/arg plus delimiter structure via normalized stripping of strings and page controls.
 def structural(buf,strings,tokens):
  # tokenize gaps, preserving all non-text bytes except page marker 02.
  result=[];last=base
  for a0,b0,_,_ in strings:
   result.append(bytes(buf[last:a0-1]).replace(b'\2',b''));last=b0+1
  result.append(bytes(buf[last:]).replace(b'\2',b''))
  return b''.join(result)
 assert structural(raw,ss,toks)==structural(out,s2,t2)
 restored=bytearray(out)
 for pos,nv,v in reversed(journal):restored[pos:pos+nv]=v
 restored[:base]=raw[:base];assert restored==raw
 unmatched=set(rr)-{x[0] for x in ss}
 qa['unmatched']=len(unmatched)
 return bytes(out),dict(qa),dict(reasons),blocked,installed
def padn(b,n): return b+b'\0'*(-len(b)%n)
def start_repack(old, members, changes):
 n=len(members);base=16+32*n;head=bytearray(old[:base]);body=bytearray()
 for i,(name,raw) in enumerate(members.items()):
  v=padn(changes.get(name,raw),16);body+=v;struct.pack_into('<I',head,16+32*i,len(body))
 return bytes(head+body)
def nis_repack(old,changes):
 n=struct.unpack_from('<I',old,12)[0];head=bytearray(old[:16+44*n]);out=bytearray(padn(head,2048))
 for i in range(n):
  name,off,size,unk=struct.unpack_from('<32sIII',old,16+44*i)
  key=name.split(b'\0')[0].decode();v=changes.get(key,old[off:off+size]);off=len(out)
  struct.pack_into('<32sIII',out,16+44*i,name,off,len(v),unk)
  out+=v
  if i!=n-1:out+=b'\0'*(-len(out)%2048)
 return bytes(out)

def start_members(b):
 n=struct.unpack_from('<I',b)[0];base=16+32*n;prev=0;out={}
 for i in range(n):
  end,name=struct.unpack_from('<I28s',b,16+32*i);name=name.split(b'\0')[0].decode()
  assert prev<=end<=len(b)-base and name not in out
  out[name]=b[base+prev:base+end];prev=end
 assert base+prev==len(b)
 return out
def apply_journal(members,journal,resource=lambda x:x['resource']):
 changes={}
 for j in journal:
  k=resource(j)
  if k not in changes:changes[k]=bytearray(members[k])
  o=j['offset'];old=bytes.fromhex(j['before']);new=bytes.fromhex(j['after'])
  assert len(old)==len(new) and changes[k][o:o+len(old)]==old
  changes[k][o:o+len(old)]=new
 return {k:bytes(v) for k,v in changes.items()}
def talk(raw,rows):
 return rewrite_talk(raw,{int(o):(tuple(v[0]),v[1],v[2]) for o,v in rows.items()})[0]
def pack_start(label,original,orig_raw,orig_lz,changes,work):
 raw=start_repack(orig_raw,original,changes)
 assert start_members(raw)=={k:padn(changes.get(k,b),16) for k,b in original.items()}
 temp=work/(label+'.raw');newpath=work/(label+'.lzs');temp.write_bytes(raw)
 subprocess.run([str(work/'pack'),str(temp),str(newpath),str(orig_lz[12])],check=True)
 new=newpath.read_bytes();assert m.decompress(new)==raw
 temp.unlink();newpath.unlink()
 return new
def main():
 global fnt
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('iso',type=Path);p.add_argument('dlc',type=Path);p.add_argument('out',type=Path)
 p.add_argument('--resources-only',action='store_true',help='allow extracted complete resources from incomplete ISO; never creates ISO')
 a=p.parse_args()
 if not a.resources_only:raise SystemExit('P13 is resource-only QA; use --resources-only')
 here=Path(__file__).resolve().parent;plan=json.loads((here/'plan_p13.json').read_text(encoding='utf8'))
 sources=plan['source_sha256'];targets=plan['target_sha256']
 lz=m.member(a.iso,'PSP_GAME/USRDIR/START_JP.LZS');sp=m.member(a.iso,'PSP_GAME/USRDIR/SCRIPTPACK.DAT')
 assert m.sha(lz)==sources['START_JP.LZS'] and m.sha(sp)==sources['SCRIPTPACK.DAT']
 dlcs={k:(a.dlc/k).read_bytes() for k in plan['dlc_talk']}
 assert all(m.sha(b)==sources[k] for k,b in dlcs.items())
 a.out.mkdir(parents=True,exist_ok=False);w=a.out.resolve()
 subprocess.run(['g++','-O3','-std=c++17',str(here/'pack.cpp'),'-o',str(w/'pack')],check=True)
 raw=m.decompress(lz);st=start_members(raw);spm=nis_members(sp)
 fonts,_=m.extend(st);fnt=struct.unpack('<11616H',fonts['fontB.fnt'])
 changes={**fonts,**apply_journal(st,plan['table_journal']['ISO_START'])}
 changes.update(apply_journal(st,[j for j in plan['script_journal'] if j['resource'].startswith('ISO_START')],lambda j:j['resource'].split('/')[-1]))
 changes['talk00.dat']=talk(st['talk00.dat'],plan['talk']['ISO_START/talk00.dat'])
 newsp=apply_journal(spm,[j for j in plan['script_journal'] if j['resource'].startswith('ISO/')],lambda j:j['resource'].split('/')[-1])
 for k,rr in plan['talk'].items():
  if k.startswith('ISO/'):
   name=k.split('/')[-1];newsp[name]=talk(spm[name],rr)
 out={'START_JP.LZS':pack_start('start',st,raw,lz,changes,w),'SCRIPTPACK.DAT':nis_repack(sp,newsp)}
 assert nis_members(out['SCRIPTPACK.DAT'])=={**spm,**newsp}
 for k,ed in dlcs.items():
  lz=next(iter(nis_members(ed).values()));raw=m.decompress(lz);st=start_members(raw)
  assert tuple(m.sha(st[n]) for n in m.NAMES)==m.HASHES
  changes={**fonts,**apply_journal(st,plan['table_journal'][k]),'talk00.dat':talk(st['talk00.dat'],plan['dlc_talk'][k])}
  new=pack_start(k,st,raw,lz,changes,w);out[k]=nis_repack(ed,{'start_jp.lzs':new})
  assert nis_members(out[k])=={'start_jp.lzs':new}
 assert {k:m.sha(b) for k,b in out.items()}==targets
 for k,b in out.items():(w/k).write_bytes(b)
 (w/'pack').unlink()
 print(json.dumps(targets,indent=2))
if __name__=='__main__':main()
