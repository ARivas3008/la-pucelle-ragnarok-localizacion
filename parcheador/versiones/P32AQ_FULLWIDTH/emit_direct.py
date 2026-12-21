#!/usr/bin/env python3
"""Produce a direct JP -> AQ patch; reuse untouched AP VCDIFF windows.
Changed windows use RFC3284 ADD records (self-contained). Verify both base
and resulting ISO hashes via the independent historical VCDIFF decoder.
No original ISO is distributed by this script.
"""
import sys, json, hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'P32AM_LAYOUT'))
import direct as D
AP_ISO='00e5c0bacedeecf4ee1c8c41da526d31df20aa46c229a84337cab0e49e87fd94'
JP='304b5dc4c51b06abed312c2215215a55ec20326dea4adfd960f913790fd1dfc1'
AP_PATCH='06628b9b5fd396c4a405f0ce1403a414976db287efa7e9bd337aa3b75b055167'
HDR=b'\xd6\xc3\xc4\0\0'
require=D.require
sha=D.file_sha

def vi(data,i):
    out=0
    for _ in range(10):
        c=data[i];i+=1;out=(out<<7)|(c&127)
        if c<128:return out,i
    raise ValueError('VCDIFF varint')
def enc(n):
    out=[n&127];n>>=7
    while n:out.append(128|(n&127));n>>=7
    return bytes(reversed(out))
def add_windows(data):
    out=bytearray()
    for p in range(0,len(data),1<<22):
        block=data[p:p+(1<<22)];n=len(block);inst=b'\x01'+enc(n)
        delta=enc(n)+b'\0'+enc(n)+enc(len(inst))+b'\0'+block+inst
        out+=b'\0'+enc(len(delta))+delta
    return out

def main(original,ap_patch,ap_iso,aq_iso,report,output,tmp):
    q=json.loads(report.read_text());require(sha(original)==JP,'JP pin');require(sha(ap_patch)==AP_PATCH,'AP delta pin');require(sha(ap_iso)==AP_ISO,'AP ISO pin');require(sha(aq_iso)==q['target_sha256'],'AQ ISO pin')
    raw=ap_patch.read_bytes();require(raw[:5]==HDR,'VCDIFF header');pos=5;offset=0;reused=changed=0
    with ap_iso.open('rb') as a,aq_iso.open('rb') as c,output.open('wb') as f:
        f.write(HDR)
        while pos<len(raw):
            start=pos;flag=raw[pos];pos+=1;require(flag in (0,1),'only independent source windows allowed')
            if flag:_,pos=vi(raw,pos);_,pos=vi(raw,pos)
            length,pos=vi(raw,pos);end=pos+length;n,_=vi(raw,pos);require(end<=len(raw),'window extent')
            old=a.read(n);new=c.read(n);require(len(old)==n,'base window length')
            if old==new:f.write(raw[start:end]);reused+=1
            else:f.write(add_windows(new));changed+=1
            offset+=n;pos=end
        require(offset==ap_iso.stat().st_size and not a.read(1),'AP extent')
        while tail:=c.read(1<<22):f.write(add_windows(tail));changed+=1
    n=D.decode_vcdiff(original,output,tmp)
    require(sha(tmp)==q['target_sha256'],'independent direct patch mismatch');tmp.unlink()
    q.update(source_sha256=JP,source_ap_patch_sha256=AP_PATCH,patch_sha256=sha(output),patch_bytes=output.stat().st_size,unchanged_vcdiff_windows=reused,changed_vcdiff_windows=changed,independent_vcdiff_windows=n,independent_vcdiff_sha_match=True)
    report.write_text(json.dumps(q,indent=2)+'\n');print({k:q[k] for k in ('target_sha256','patch_sha256','patch_bytes','unchanged_vcdiff_windows','changed_vcdiff_windows','independent_vcdiff_windows')})
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
