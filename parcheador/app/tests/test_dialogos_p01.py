import sys, unittest, struct
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from dialogos_p01 import layout, pairs, SPACE, apply, restore, sha

A=bytes.fromhex('8260')
B=bytes.fromhex('8261')
ADV={A:6,B:9,SPACE:4}
def fixture():
    line=lambda s:b'\1'+s+b'\0'
    body=line(A)+b'\2'+line(B)+b'\3'
    raw=struct.pack('<II',2,2)+struct.pack('<II24s',0,17,b'')+struct.pack('<II24s',len(body),18,b'')+body+line(A)+b'\3'
    a=72;b=a+len(body)-1
    manifest={'talk_sha256':sha(raw),'profile_id':'fixture','groups':[{
       'start':a,'end':b,'entry':0,'before_sha256':sha(raw[a:b]),
       'master_hex':(A+SPACE+B).hex(),'removable_pages':[a+4]}]}
    profile={'id':'fixture','runtime_verified':True,'width':19,'rows':3,
             'advances':{k.hex():v for k,v in ADV.items()}}
    return raw,manifest,profile

class Reflow(unittest.TestCase):
    def test_layout_optimum(self):
        for n in range(1,11):
            for width in [9,10,15,19,24,33,100]:
                with self.subTest(n=n,width=width):
                    text=SPACE.join([A if i%2==0 else B for i in range(n)])
                    pages=layout(text,ADV,width,3)
                    self.assertEqual(SPACE.join(x for p in pages for x in p),text)
                    self.assertTrue(all(sum(ADV[p] for p in pairs(x))<=width and len(x)<=64 for page in pages for x in page))
                    words=text.split(SPACE)
                    best=[999]*(len(words)+1);best[0]=0
                    for i in range(len(words)):
                        for j in range(i+1,len(words)+1):
                            line=SPACE.join(words[i:j])
                            if sum(ADV[p] for p in pairs(line))<=width and len(line)<=64:
                                best[j]=min(best[j],best[i]+1)
                    self.assertEqual(sum(map(len,pages)),best[-1])
    def test_bad_input(self):
        for bad in [b'',A+SPACE,SPACE+A,A+SPACE+SPACE+B,b'A0',b'\x82',b'\x82\x00']:
            with self.subTest(bad=bad),self.assertRaises(ValueError):
                layout(bad,ADV,30,3)
    def test_binary(self):
        raw,m,p=fixture()
        out,report=apply(raw,m,p)
        self.assertEqual(report['groups'][0]['before_pages'],2)
        self.assertEqual(report['groups'][0]['after_pages'],1)
        self.assertEqual(restore(out,report),raw)
        self.assertEqual(struct.unpack_from('<I',out,40)[0],struct.unpack_from('<I',raw,40)[0]-1)
    def test_unverified(self):
        raw,m,p=fixture();p['runtime_verified']=False
        with self.assertRaises(ValueError):apply(raw,m,p)
    def test_unauthorized_pause(self):
        raw,m,p=fixture();m['groups'][0]['removable_pages']=[]
        with self.assertRaises(ValueError):apply(raw,m,p)
    def test_master_mismatch(self):
        raw,m,p=fixture();m['groups'][0]['master_hex']=B.hex()
        with self.assertRaises(ValueError):apply(raw,m,p)
    def test_row_bytes(self):
        text=SPACE.join([A]*30)
        self.assertGreater(len(layout(text,ADV,1000,3)[0]),1)

if __name__=='__main__':unittest.main()
