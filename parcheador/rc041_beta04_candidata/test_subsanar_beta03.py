"""Pruebas de formato artificiales; no equivalen a una prueba del juego."""
import struct
import unittest

import subsanar_beta03 as s

class TestMenus(unittest.TestCase):
    def setUp(self):
        self.original=bytearray(b"\xA5"*800000)
        self.current=bytearray(self.original)
        for _,off,oh,ch,_,cap in s.MENU:
            self.original[off:off+cap]=bytes.fromhex(oh).ljust(cap,b"\0")
            self.current[off:off+cap]=bytes.fromhex(ch).ljust(cap,b"\0")
    def test_all_anchors(self):
        original,current=bytes(self.original),bytes(self.current)
        result,ok,bad=s.menu_patch(original,current,False)
        self.assertEqual(len(ok),4)
        self.assertFalse(bad)
        self.assertEqual(len(result),len(current))
        for _,off,_,_,target,cap in s.MENU:
            self.assertEqual(result[off:off+cap],target.ljust(cap,b"\0"))
            self.assertEqual(result[off-1],current[off-1])
            self.assertEqual(result[off+cap],current[off+cap])
        self.assertEqual(bytes(self.original),original)
        self.assertEqual(bytes(self.current),current)
    def test_reject_nonzero_reservation(self):
        self.current[784230]=0x7f
        result,ok,bad=s.menu_patch(bytes(self.original),bytes(self.current),False)
        self.assertEqual([x["id"] for x in bad],["B03-011"])
        self.assertEqual(len(ok),3)
        self.assertEqual(result[784224:784231],self.current[784224:784231])
    def test_original_hash_guard(self):
        with self.assertRaises(ValueError):
            s.menu_patch(bytes(self.original),bytes(self.current))

def make_kis():
    original=bytearray(b"\xCC"*(8+148))
    original[:8]=struct.pack("<II",1,0)
    prefix=b"\x87\x40"
    original[8:29]=(prefix+b"Cough Drop").ljust(21,b"\0")
    original[29:86]=b"Recovers HP".ljust(57,b"\0")
    current=bytearray(original)
    current[8:29]=(prefix+b"Pastilla para la tos")[:21]
    current[29:86]=b"Recupera HP.".ljust(57,b"\0")
    return original,current

class TestKis(unittest.TestCase):
    def test_missing_nul(self):
        a,b=make_kis()
        result,ok,bad=s.kis_patch(bytes(a),bytes(b),False)
        self.assertEqual(len(ok),1)
        self.assertFalse(bad)
        self.assertEqual(result[8:29],(b"\x87\x40Pastilla para tos").ljust(21,b"\0"))
        self.assertEqual(result[29:],b[29:])
        self.assertEqual(result[:8],b[:8])
    def test_valid_terminator_not_changed(self):
        a,b=make_kis()
        b[8:29]=b"Pastilla para la tos\0"
        result,ok,bad=s.kis_patch(bytes(a),bytes(b),False)
        self.assertEqual(result,b)
        self.assertFalse(ok)
        self.assertEqual(bad[0]["id"],"B03-001")
    def test_unknown_original_not_changed(self):
        a,b=make_kis()
        a[8:29]=b"Different item".ljust(21,b"\0")
        result,ok,bad=s.kis_patch(bytes(a),bytes(b),False)
        self.assertEqual(result,b)
        self.assertFalse(ok)
        self.assertTrue(bad)

def wrap(rawlen,encoded,marker=0xFE):
    return struct.pack("<4sIIB3s",b"dat\0",rawlen,len(encoded)+12,marker,b"\0"*3)+encoded

class TestLzs(unittest.TestCase):
    def test_changed_reference(self):
        original=b"ABCABC\xfe!"
        blob=wrap(8,b"ABC\xfe\x03\x03\xfe\xfe!")
        self.assertEqual(s.lzs_decode(blob)[0],original)
        new=b"XBCABC\xfe!"
        result=s.lzs_recode(blob,original,new)
        self.assertEqual(s.lzs_decode(result)[0],new)
    def test_overlap(self):
        old=b"AAAAAAAAAA"
        blob=wrap(10,b"A\xfe\x01\x09")
        self.assertEqual(s.lzs_decode(blob)[0],old)
        new=b"BBBBBBBBBB"
        self.assertEqual(s.lzs_decode(s.lzs_recode(blob,old,new))[0],new)
    def test_reject_truncation(self):
        with self.assertRaises(ValueError):
            s.lzs_decode(wrap(4,b"A"))
    def test_identity(self):
        old=b"ABCABC"
        blob=wrap(6,b"ABC\xfe\x03\x03")
        self.assertEqual(s.lzs_recode(blob,old,old),blob)

if __name__=="__main__":
    unittest.main()
