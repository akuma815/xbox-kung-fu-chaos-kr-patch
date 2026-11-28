"""Small synthetic contracts only. No project image construction or disk fixtures."""
import copy,io,json,pathlib,sys,unittest
sys.dont_write_bytecode=True
from core import digest,stream,validate
from verify_persisted import verify_bytes
class Contracts(unittest.TestCase):
    def setUp(self):
        self.s=b'0123456789abcdef';self.w=[dict(offset=2,before_hex=b'23'.hex(),after_hex=b'XY'.hex()),dict(offset=9,before_hex=b'9'.hex(),after_hex=b'Z'.hex())]
        self.apps=[(dict(offset=16,size=3,sha256=digest(b'jam')),b'jam'),(dict(offset=19,size=1,sha256=digest(b'\0')),b'\0')]
        self.t=b'01XY45678Zabcdefjam\0'
    def run_stream(self,w=None,apps=None,end=20,protected=()):
        out=io.BytesIO();h=stream(self.s,16,self.w if w is None else w,self.apps if apps is None else apps,end,out,protected);return out.getvalue(),h
    def check_bytes(self,t):return verify_bytes(self.s,t,16,self.w,self.apps,20,digest(self.s),digest(self.t))
    def test_exact_stream_and_independent_inverse(self):
        t,h=self.run_stream();self.assertEqual((t,h),(self.t,digest(self.t)));self.assertTrue(self.check_bytes(t)['full_complement'])
    def test_overlap_rejected(self):
        with self.assertRaises(ValueError):self.run_stream(w=self.w[:1]*2)
    def test_preimage_rejected(self):
        w=copy.deepcopy(self.w);w[0]['before_hex']='0000'
        with self.assertRaises(ValueError):self.run_stream(w=w)
    def test_protected_rejected(self):
        with self.assertRaises(ValueError):self.run_stream(protected=[(3,5)])
    def test_gap_rejected(self):
        a=copy.deepcopy(self.apps);a[1][0]['offset']=20
        with self.assertRaises(ValueError):self.run_stream(apps=a)
    def test_stale_payload_rejected(self):
        a=copy.deepcopy(self.apps);a[0]=(a[0][0],b'bad')
        with self.assertRaises(ValueError):self.run_stream(apps=a)
    def test_planned_eof_rejected(self):
        with self.assertRaises(ValueError):self.run_stream(end=21)
    def test_complement_corruption_rejected(self):
        with self.assertRaises(ValueError):self.check_bytes(b'!'+self.t[1:])
    def test_writer_corruption_rejected(self):
        with self.assertRaises(ValueError):self.check_bytes(self.t[:2]+b'!'+self.t[3:])
    def test_padding_corruption_rejected(self):
        with self.assertRaises(ValueError):self.check_bytes(self.t[:-1]+b'!')
    def test_extra_eof_rejected(self):
        with self.assertRaises(ValueError):self.check_bytes(self.t+b'!')
    def test_short_write_rejected(self):
        class Short:
            def write(self,b):return max(0,len(b)-1)
        with self.assertRaises(ValueError):stream(self.s,16,self.w,self.apps,20,Short())
    def test_missing_pin_rejected(self):
        import build
        with self.assertRaises(FileNotFoundError):build.rehash({str(pathlib.Path(__file__).parent/'MISSING_DEPENDENCY_FIXTURE'):digest(b'')})
    def test_stale_pin_rejected(self):
        import build
        with self.assertRaises(ValueError):build.rehash({str(pathlib.Path(__file__)):digest(b'wrong')})
    def test_occupied_output_rejected(self):
        import build
        from unittest.mock import Mock
        for image,report,parent in [(True,False,False),(False,True,False),(False,False,True)]:
            target=Mock();target.exists.return_value=image;target.with_suffix.return_value.exists.return_value=report;target.parent.exists.return_value=parent
            with self.assertRaises(ValueError):build.output_available(target)
    def test_missing_authorization_rejected(self):
        import build
        with self.assertRaises(ValueError):build.authorize(None,{})
if __name__=='__main__':unittest.main(verbosity=2)
