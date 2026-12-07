
"""P23: reflow native TALK rows with P22 metrics; never edit text content or choices."""
from collections import Counter
from bisect import bisect_right
import struct, hashlib, json
import talk_p15 as fmt
SPACE=b'\x81\x40'
def split_rows(data,allow_pages):
 n,base,offs,rows,toks=fmt.parse_talk(data)
 groups=[]
 for a,b,e,c in rows:
  if c:continue
  if groups and groups[-1][-1][2]==e:
   last=groups[-1][-1]
   gap=data[last[1]+1:a-1]
   if gap==b'' or (allow_pages and gap==b'\x02'):
    groups[-1].append((a,b,e,c));continue
  groups.append([(a,b,e,c)])
 return n,base,offs,rows,toks,groups
def events(data,parsed):
 n,base,offs,rows,toks,groups=parsed
 d={}
 for i,off in enumerate(offs):
  d[i]=[base+off,base+offs[i+1] if i+1<n else len(data),[]]
 for g in groups:d[g[0][2]][2].append(g)
 return d
def skeleton(data,evt):
 a,b,groups=evt;out=[];pos=a
 for g in groups:
  x,y=g[0][0]-1,g[-1][1]+1
  out.append(data[pos:x]);pos=y
 out.append(data[pos:b])
 # Padding is not a semantic event, but do not ignore interior data.
 out[-1]=out[-1].rstrip(b'\0')
 return out
def width(s,metrics):
 return sum(metrics.get(s[i:i+2],15) for i in range(0,len(s),2))
def join_rows(data,g):
 return SPACE.join(data[a:b] for a,b,_,_ in g)
def plain(s):
 if not s or len(s)%2 or s.startswith(SPACE) or s.endswith(SPACE):return False
 return all((0x81<=s[i]<=0x9f or 0xe0<=s[i]<=0xfc) and 0x40<=s[i+1]<=0xfc and s[i+1]!=0x7f for i in range(0,len(s),2))
def wrap(s,metrics,px=320,cap=64):
 # Split only at the native full-width space. No Unicode conversion.
 pairs=[s[i:i+2] for i in range(0,len(s),2)]
 words=[[]]
 for q in pairs:
  if q==SPACE:words.append([])
  else:words[-1].append(q)
 if any(not w for w in words):return None
 lines=[];line=b''
 for w in words:
  w=b''.join(w)
  if len(w)>cap or width(w,metrics)>px:return None
  cand=line+SPACE+w if line else w
  if len(cand)>cap or width(cand,metrics)>px:
   lines.append(line);line=w
  else:line=cand
 if line:lines.append(line)
 assert SPACE.join(lines)==s
 return lines
def rewrite(data,edits):
 n,base,offs,rows,toks=fmt.parse_talk(data)
 out=bytearray(data[:base]);pos=base;ends=[];shifts=[];journal=[]
 for a,b,new in sorted(edits):
  assert pos<=a<b and not any(a<base+o<b for o in offs)
  out+=data[pos:a];journal.append((len(out),len(new),data[a:b]))
  out+=new;pos=b;ends.append(b-base);shifts.append(len(out)-b)
 out+=data[pos:]
 for i,o in enumerate(offs):
  j=bisect_right(ends,o)-1
  struct.pack_into('<I',out,8+32*i,o+(shifts[j] if j>=0 else 0))
 new=bytes(out);nn,bb,oo,ss,tt=fmt.parse_talk(new)
 assert nn==n and bb==base and all(data[12+i*32:40+i*32]==new[12+i*32:40+i*32] for i in range(n))
 old=bytearray(new)
 for a,b,v in reversed(journal):old[a:a+b]=v
 old[:base]=data[:base];assert old==data
 return new
def reflow(data,original,metrics,px=320):
 p=split_rows(data,True);o=split_rows(original,True)
 ev=events(data,p);orig=events(original,o)
 assert p[0]==o[0]
 edits=[];qa=Counter();examples=[]
 resets=[st for st,en,op in p[4] if op in (2,3)]
 for i,(a,b,groups) in ev.items():
  oe=orig[i]
  same=(data[12+i*32:40+i*32]==original[12+i*32:40+i*32] and skeleton(data,ev[i])==skeleton(original,oe) and len(groups)==len(oe[2]))
  for j,g in enumerate(groups):
   qa['groups']+=1;qa['rows_before']+=len(g)
   pages=[[]]
   for row in g:
    if pages[-1] and data[pages[-1][-1][1]+1:row[0]-1]==b'\x02':pages.append([])
    pages[-1].append(row)
   qa['internal_pages_before']+=len(pages)-1
   # Remove a generated reset only if original group has no internal reset,
   # group starts fresh and no subsequent normal row can inherit row state.
   prev=groups[j-1][-1][1]+1 if j else a
   nxt=groups[j+1][0][0]-1 if j+1<len(groups) else b
   prevgap=data[prev:g[0][0]-1];nextgap=data[g[-1][1]+1:nxt]
   # Inspect real top-level opcodes, not incidental control argument bytes.
   def reset_in(x,y):
    j0=bisect_right(resets,x-1);return j0<len(resets) and resets[j0]<y
   fresh=(j==0 or reset_in(prev,g[0][0]-1))
   terminal=(j+1==len(groups) or reset_in(g[-1][1]+1,nxt))
   merge=same and len(pages)>1 and fresh and terminal and all(original[x[1]+1:y[0]-1]==b'' for x,y in zip(oe[2][j],oe[2][j][1:]))
   subgroups=[g] if merge else pages
   rows_after=0;pages_after=len(pages)-1
   for sub in subgroups:
    start,end=sub[0][0]-1,sub[-1][1]+1
    if not all(plain(data[x[0]:x[1]]) for x in sub):
     qa['preserved_control_or_space']+=1;rows_after+=len(sub);continue
    text=join_rows(data,sub)
    lines=wrap(text,metrics,px)
    if lines and len(lines)<len(sub) and not (fresh and terminal and same):
     qa['preserved_uncertain_row_state']+=1;rows_after+=len(sub);continue
    if not lines or len(lines)>len(sub):
     qa['preserved_capacity']+=1;rows_after+=len(sub);continue
    # One page cannot grow. Merged generated pages are rebuilt in groups of 3.
    if not merge and len(lines)>3:
     qa['preserved_row_state']+=1;rows_after+=len(sub);continue
    new=b'\x02'.join(b''.join(b'\x01'+l+b'\0' for l in lines[k:k+3]) for k in range(0,len(lines),3)) if merge else b''.join(b'\x01'+l+b'\0' for l in lines)
    if merge:pages_after=(len(lines)-1)//3
    rows_after+=len(lines)
    if new==data[start:end]:continue
    edits.append((start,end,new));qa['changed_groups']+=1
    qa['rows_saved']+=len(sub)-len(lines)
    if len(examples)<15 or (b'\x82\x92\x82\x81\x82\x82\x82\x89\x82\x81' in text and len(lines)==1):
     examples.append({'event':i,'old':[data[x[0]:x[1]].hex() for x in sub],'new':[l.hex() for l in lines],'widths':[width(l,metrics) for l in lines]})
   qa['rows_after']+=rows_after
   qa['internal_pages_after']+=pages_after
 new=rewrite(data,edits)
 # Every group text, choice, original controls outside edited groups must agree.
 pp=split_rows(new,True);ee=events(new,pp)
 assert len(p[5])==len(pp[5])
 for i,e in ev.items():
  assert skeleton(data,e)==skeleton(new,ee[i])
  assert len(e[2])==len(ee[i][2])
  for g,h in zip(e[2],ee[i][2]):
   assert join_rows(data,g)==join_rows(new,h)
 assert [data[a:b] for a,b,e,c in p[3] if c]==[new[a:b] for a,b,e,c in pp[3] if c]
 qa['pages_saved']=qa['internal_pages_before']-qa['internal_pages_after']
 assert qa['rows_before']-qa['rows_after']==qa['rows_saved']
 return new,dict(qa),examples
