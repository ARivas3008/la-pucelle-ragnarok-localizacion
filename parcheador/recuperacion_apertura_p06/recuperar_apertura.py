#!/usr/bin/env python3
"""Locate the original JP introduction; recover a verified historical donor.
No translation, image rendering, or modification of the source ISO.
"""
import argparse, hashlib, json, struct
from pathlib import Path

JP_SHA = '304b5dc4c51b06abed312c2215215a55ec20326dea4adfd960f913790fd1dfc1'
ROM038_SHA = 'fa989bc637103110e756af4b382e08e29b1ef56112c0ddd7582d48701c457032'
HISTORICAL_ANM_SHA = '4b985673ab0a62d0907214192674476d6c51750e0261915fad9709c18c9f1de3'
JP_SIZE = 596967424
PATH = '/PSP_GAME/USRDIR/ANMPACK.DAT'
MEMBER = b'anm3000.dat'

def sha(b): return hashlib.sha256(b).hexdigest()
def file_sha(p):
    with p.open('rb') as f: return hashlib.file_digest(f, 'sha256').hexdigest()
def read_at(f, pos, n):
    f.seek(pos); b=f.read(n)
    if len(b)!=n: raise ValueError(f'Truncated interval {pos}:{pos+n}')
    return b
def iso_lookup(f, path):
    d=read_at(f,16*2048,2048)
    if d[:7]!=b'\1CD001\1': raise ValueError('ISO9660 PVD not found')
    r=d[156:190]
    for part in path.strip('/').split('/'):
        off=struct.unpack_from('<I',r,2)[0]*2048
        length=struct.unpack_from('<I',r,10)[0]
        if not r[25]&2 or length>16*1024*1024: raise ValueError('Invalid directory')
        buf=read_at(f,off,length); i=0; found=[]
        while i<len(buf):
            n=buf[i]
            if not n: i=(i//2048+1)*2048; continue
            q=buf[i:i+n]; i+=n
            if len(q)<34 or 33+q[32]>len(q): raise ValueError('Malformed directory record')
            name=q[33:33+q[32]].split(b';')[0]
            if name==part.encode(): found.append(q)
        if len(found)!=1: raise ValueError('Missing or ambiguous path: '+part)
        r=found[0]
    return struct.unpack_from('<I',r,2)[0]*2048,struct.unpack_from('<I',r,10)[0]
def locate(p):
    with p.open('rb') as f:
        base,packsize=iso_lookup(f,PATH)
        hdr=read_at(f,base,16)
        if hdr[:12]!=b'NISPACK\0'+b'\0'*4: raise ValueError('Unknown pack header')
        count=struct.unpack_from('<I',hdr,12)[0]
        if not 0<count<=5000 or 16+44*count>packsize: raise ValueError('Invalid count')
        table=read_at(f,base+16,count*44); hits=[]
        for i in range(count):
            name,o,s,u=struct.unpack_from('<32sIII',table,44*i)
            if name.split(b'\0')[0]==MEMBER:
                if o<16+44*count or o+s>packsize: raise ValueError('Invalid member')
                hits.append((o,s))
        if len(hits)!=1: raise ValueError('Missing or ambiguous opening member')
        off,size=hits[0]
        end=base+off+size
        result=dict(pack_offset=base,pack_size=packsize,count=count,member_offset=off,member_size=size,absolute_offset=base+off,end=end,available=p.stat().st_size,member_complete=p.stat().st_size>=end,header_sha256=sha(hdr+table))
        if result['member_complete']: result['member_sha256']=sha(read_at(f,base+off,size))
        return result
def member(p, info):
    with p.open('rb') as f: return read_at(f,info['absolute_offset'],info['member_size'])
def recover(jp, donor, dest):
    if jp.stat().st_size!=JP_SIZE or file_sha(jp)!=JP_SHA: raise ValueError('JP ISO not authenticated')
    a=locate(jp)
    if a['member_sha256']!=HISTORICAL_ANM_SHA: raise ValueError('JP member does not match the historical original: direct reconstruction needed')
    if file_sha(donor)!=ROM038_SHA: raise ValueError('Donor is not the exact ROM038 candidate')
    b=locate(donor); old=member(jp,a); new=member(donor,b)
    if len(old)!=len(new) or old==new: raise ValueError('Unexpected donor size or content')
    # Original, P05 and donor remain untouched. Save the native member locally.
    with dest.open('xb') as f: f.write(new)
    return dict(source=sha(old),destination=sha(new),size=len(new),source_iso=JP_SHA,donor_iso=ROM038_SHA,ppsspp=False)
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('jp',type=Path)
    parser.add_argument('--donor',type=Path)
    parser.add_argument('--out',type=Path)
    args=parser.parse_args()
    if (args.donor is None)!=(args.out is None): parser.error('Provide both --donor and --out')
    print(json.dumps(recover(args.jp,args.donor,args.out) if args.donor else locate(args.jp),indent=2))
if __name__=='__main__': main()
