"""Regresión de BETA04-B con datos sintéticos, nunca certifica PPSSPP."""
import unittest
from unittest.mock import patch
import hashlib
import medidas_beta04 as m
import subsanar_beta03 as s
from test_subsanar_beta03 import make_kis

def metadata_fixture():
    base=bytearray(b"\xA5"*860000)
    for off,cap,en,_,_ in m.TITLES:
        base[off:off+cap]=en.encode().ljust(cap,b"\0")
    detail="      Level:　%d \n      Clear Number:　%d\n      Play Time:　%02d:%02d:%02d\n".encode()
    base[859052:859148]=detail.ljust(96,b"\0")
    return bytes(base)

class TestMetadata(unittest.TestCase):
    def test_all_titles_and_format(self):
        a=metadata_fixture()
        with patch.object(m,"BASE_EBOOT_SHA",hashlib.sha256(a).hexdigest()):
            out,ok,bad=m.metadata_patch(a,a)
        self.assertEqual(len(ok),17)
        self.assertFalse(bad)
        self.assertEqual(len(out),len(a))
        self.assertEqual(sum(x["id"]=="B03-006" for x in ok),16)
        for off,cap,_,_,_ in m.TITLES:
            block=out[off:off+cap]
            self.assertIn(0,block)
            self.assertNotIn(b"Chapter",block)
            self.assertEqual(block.split(b"\0",1)[1],b"\0"*(cap-len(block.split(b"\0",1)[0])-1))
        detail=out[859052:859148].split(b"\0",1)[0].decode()
        self.assertIn("Nivel:",detail)
        self.assertIn("Partidas completadas:",detail)
        self.assertIn("Tiempo de juego:",detail)
        self.assertEqual(detail.count("%d"),2)
        self.assertEqual(detail.count("%02d"),3)
    def test_reject_changed_candidate(self):
        a=metadata_fixture(); b=bytearray(a); b[858312]=0x42
        with patch.object(m,"BASE_EBOOT_SHA",hashlib.sha256(a).hexdigest()):
            out,ok,bad=m.metadata_patch(a,bytes(b))
        self.assertEqual(len(ok),16)
        self.assertEqual(len(bad),1)
        self.assertEqual(out[858312:858364],b[858312:858364])
    def test_reject_unknown_base(self):
        with self.assertRaises(ValueError):
            m.metadata_patch(b"x",b"x")

class TestObject(unittest.TestCase):
    def test_lozenge_exact_anchor(self):
        a,b=make_kis()
        a[8:29]=(b"\x87\x40Lozenge").ljust(21,b"\0")
        out,ok,bad=s.kis_patch(bytes(a),bytes(b),False)
        self.assertEqual(len(ok),1)
        self.assertFalse(bad)
        self.assertEqual(out[8:29],(b"\x87\x40Pastilla para tos").ljust(21,b"\0"))
        self.assertEqual(out[29:],b[29:])
    def test_ambiguous_reject(self):
        a,b=make_kis()
        a=bytes(a[:8])+bytes(a[8:])*2
        b=bytes(b[:8])+bytes(b[8:])*2
        a=b"\x02\x00\x00\x00"+a[4:]
        b=b"\x02\x00\x00\x00"+b[4:]
        out,ok,bad=s.kis_patch(a,b,False)
        self.assertEqual(out,b)
        self.assertFalse(ok)
        self.assertEqual(len(bad),1)

class TestFont(unittest.TestCase):
    def test_layout_bounds_and_collision(self):
        self.assertTrue(m.validate_layout([(1,1,4,5),(5,1,8,5)],(0,0,10,7))["pass"])
        self.assertEqual(m.validate_layout([(1,1,6,5),(5,1,8,5)],(0,0,10,7))["overlaps"],[(0,1)])
        self.assertEqual(m.validate_layout([(1,1,10,5)],(0,0,10,7))["overflow"],[0])
    def test_quote_preserves_ink_and_reduces_width(self):
        for code in m.QUOTE_ROWS:
            src,dst=m.compact_quote(code)
            width=lambda r: max(x for row in r for x,v in enumerate(row) if v)-min(x for row in r for x,v in enumerate(row) if v)+1
            self.assertEqual(width(src),10)
            self.assertEqual(width(dst),8)
            self.assertEqual(sorted(v for row in src for v in row if v),sorted(v for row in dst for v in row if v))
    def test_quote_native_synthetic(self):
        for code,gid in (("f050",2433),("f051",2434)):
            raw=bytearray(132112); raw[:4]=b"\x00\x02\x00\x02"
            for i,value in enumerate((0,17,34,51,68,85,102,119,135,153,170,187,204,221,238,255)):
                raw[19+4*i]=value
            src,dst=m.compact_quote(code)
            slot=gid%1296; x0=slot%36*14; y0=slot//36*14
            def addr(x,y):
                x+=x0;y+=y0
                return 1040+((y//8)*16+x//32)*128+(y%8)*16+(x%32)//2,x%2
            for y,row in enumerate(src):
                for x,v in enumerate(row):
                    p,h=addr(x,y);raw[p]|=v<<(4*h)
            advance=max(x for row in dst for x,v in enumerate(row) if v)+2
            out=m.quote_patch(bytes(raw),gid,code,advance)
            self.assertEqual(out[:1040],raw[:1040])
            self.assertNotEqual(out,raw)
            for y,row in enumerate(dst):
                for x,v in enumerate(row):
                    p,h=addr(x,y);self.assertEqual((out[p]>>(4*h))&15,v)
            with self.assertRaises(ValueError):
                m.quote_patch(bytes(raw),gid,code,advance-1)

class TestReport(unittest.TestCase):
    def test_no_false_close_or_false_pending(self):
        changes=[{"id":"B03-006"} for _ in range(16)]+[{"id":"B03-007"},{"id":"B03-013a"}]
        blocked=[{"id":"B03-013b"},{"id":"B03-011"}]
        r=s.incidence_status(changes,blocked)
        self.assertEqual(len(r),14)
        self.assertEqual(r["B03-006"]["state"],"all_anchors_accepted")
        self.assertEqual(r["B03-007"]["state"],"all_anchors_accepted")
        self.assertEqual(r["B03-013"]["state"],"partial")
        self.assertEqual(r["B03-011"]["state"],"blocked")
        self.assertTrue(all(not x["runtime_verified"] for x in r.values()))

class TestExitWarning(unittest.TestCase):
    def fixture(self):
        a=bytearray(b"\xA5"*800000); b=bytearray(a)
        for off,old,prev,target in s.EXIT_WARNING:
            cap=len(old)+1
            a[off:off+cap]=old+b"\0"
            b[off:off+cap]=prev.ljust(cap-1,b" ")+b"\0"
        return bytes(a),b
    def test_two_lines_atomic_and_bounds(self):
        a,b=self.fixture()
        out,ok,bad=s.exit_warning_patch(a,bytes(b),False)
        self.assertEqual(len(ok),2)
        self.assertFalse(bad)
        self.assertEqual(len(out),len(b))
        for off,old,prev,target in s.EXIT_WARNING:
            cap=len(old)+1
            self.assertEqual(out[off:off+cap],target.ljust(cap-1,b" ")+b"\0")
            self.assertEqual(out[off-1],b[off-1])
            self.assertEqual(out[off+cap],b[off+cap])
        self.assertEqual(out[791780:791794],b[791780:791794])
    def test_no_partial_if_second_line_different(self):
        a,b=self.fixture()
        b[791720]=0x41
        out,ok,bad=s.exit_warning_patch(a,bytes(b),False)
        self.assertEqual(out,b)
        self.assertFalse(ok)
        self.assertEqual(bad[0]["id"],"B03-009")
    def test_requires_base_hash(self):
        a,b=self.fixture()
        with self.assertRaises(ValueError):
            s.exit_warning_patch(a,bytes(b))

if __name__=="__main__":
    unittest.main()
