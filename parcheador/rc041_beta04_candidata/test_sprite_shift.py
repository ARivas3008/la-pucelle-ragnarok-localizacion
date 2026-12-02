"""Synthetic TXP/DAT fixtures only; never certify gameplay."""
import struct
import unittest
import medidas_beta04 as m
import subsanar_beta03 as s

def fixture():
    fnt=[0]*11616;ftd=[0]*11616
    fnt[0]=ftd[0]=11615
    idx=96+(31+0xf0-0xe0)*192+0x51-0x40
    fnt[idx]=2434;ftd[idx]=0x0101
    tex=bytearray(132112);tex[:4]=b"\x00\x02\x00\x02"
    for i,v in enumerate((0,17,34,51,68,85,102,119,135,153,170,187,204,221,238,255)):
        tex[19+4*i]=v
    src,_=m.compact_quote("f051")
    slot=2434%1296;x0=slot%36*14;y0=slot//36*14
    for y,row in enumerate(src):
        for x,v in enumerate(row):
            xx=x0+x;yy=y0+y
            p=1040+((yy//8)*16+xx//32)*128+(yy%8)*16+(xx%32)//2
            tex[p]|=v<<(4*(xx%2))
    return {"fontB.fnt":struct.pack("<11616H",*fnt),"fontB.ftd":struct.pack("<11616H",*ftd),
            "FontB0000.txp":bytes(tex),"FontB0001.txp":bytes(tex),"untouched.dat":b"sentinel"}

def dat(members):
    head=bytearray(16+32*len(members));struct.pack_into("<I",head,0,len(members))
    payload=bytearray()
    for i,(name,raw) in enumerate(members.items()):
        payload.extend(raw);off=16+32*i
        struct.pack_into("<I",head,off,len(payload))
        head[off+4:off+4+len(name)]=name.encode()
    return bytes(head+payload)

def lzs_literal(raw):
    marker=0xfe
    encoded=raw.replace(b"\xfe",b"\xfe\xfe")
    return struct.pack("<4sIIB3s",b"dat\0",len(raw),len(encoded)+12,marker,b"\0"*3)+encoded

class TestNativeShift(unittest.TestCase):
    def test_rigid_shift(self):
        f=fixture();name,out,info=m.shift_closing_quote(f,-2)
        self.assertEqual(name,"FontB0001.txp")
        self.assertEqual(info["before_bbox"],[2,4,12,13])
        self.assertEqual(info["after_bbox"],[0,4,10,13])
        self.assertEqual(info["ink_pixels"],18)
        self.assertEqual(out[:1040],f[name][:1040])
        self.assertFalse(info["runtime_verified"])
        old=f[name];slot=2434%1296;x0=slot%36*14;y0=slot//36*14
        def pixel(raw,x,y):
            p=1040+((y//8)*16+x//32)*128+(y%8)*16+(x%32)//2
            return (raw[p]>>(4*(x%2)))&15
        for y in range(14):
            for x in range(14):
                self.assertEqual(pixel(out,x0+x,y0+y),pixel(old,x0+x+2,y0+y) if x<12 else 0)
    def test_alias_rejected(self):
        f=fixture();v=bytearray(f["fontB.fnt"]);struct.pack_into("<H",v,2,2434);f["fontB.fnt"]=bytes(v)
        with self.assertRaises(ValueError):m.shift_closing_quote(f,-2)
    def test_modified_sprite_rejected(self):
        f=fixture();v=bytearray(f["FontB0001.txp"])
        slot=2434%1296;x=slot%36*14+2;y=slot//36*14+4
        p=1040+((y//8)*16+x//32)*128+(y%8)*16+(x%32)//2;v[p]^=1<<(4*(x%2))
        f["FontB0001.txp"]=bytes(v)
        with self.assertRaises(ValueError):m.shift_closing_quote(f,-2)
    def test_dat_lzs_roundtrip(self):
        raw=dat(fixture());entries=s.dat_entries(raw)
        out,ok,bad=s.apply_quote_sprite(raw,entries,-2)
        self.assertEqual(len(ok),1);self.assertFalse(bad)
        self.assertEqual(s.dat_entries(out),entries)
        for name,(a,b) in entries.items():
            if name!="FontB0001.txp":self.assertEqual(out[a:b],raw[a:b])
        packed=s.lzs_recode(lzs_literal(raw),raw,out)
        self.assertEqual(s.lzs_decode(packed)[0],out)
    def test_blocked_without_modification(self):
        raw=dat(fixture());out,ok,bad=s.apply_quote_sprite(raw,s.dat_entries(raw),-3)
        self.assertEqual(out,raw);self.assertFalse(ok);self.assertEqual(bad[0]["id"],"B03-014")
