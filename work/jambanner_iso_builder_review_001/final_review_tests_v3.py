import sys,pathlib,hashlib,json,io,copy,unittest,unittest.mock as mock
sys.dont_write_bytecode=True
D=pathlib.Path(__file__).resolve().parent
B=D.parent/'jambanner_iso_builder_001'
sys.path.insert(0,str(B))
import build,core,verify_persisted as vp
START_HASHES={n:hashlib.sha256((B/n).read_bytes()).hexdigest() for n in ['build.py','core.py','verify_persisted.py']}
H=lambda x:hashlib.sha256(x).hexdigest()
class Tests(unittest.TestCase):
 def setUp(self):
  self.s=b'01234567'; self.w=[dict(offset=2,before_hex='3233',after_hex='5859')]; self.a=[(dict(offset=8,size=2,sha256=H(b'J\0')),b'J\0')]; self.t=b'01XY4567J\0'
 def verify(self,t,w=None,a=None,protected=()):return vp.verify_bytes(self.s,t,8,self.w if w is None else w,self.a if a is None else a,10,H(self.s),H(self.t),protected)
 def test_independent_valid(self):self.assertTrue(self.verify(self.t)['full_complement'])
 def test_stream_exact(self):
  b=io.BytesIO();self.assertEqual(core.stream(self.s,8,self.w,self.a,10,b),H(self.t));self.assertEqual(b.getvalue(),self.t)
 def test_every_byte_corruption_rejected(self):
  for i in range(len(self.t)):
   with self.subTest(i=i),self.assertRaises(ValueError):self.verify(self.t[:i]+bytes([self.t[i]^1])+self.t[i+1:])
 def test_all_truncations_rejected(self):
  for i in range(len(self.t)):
   with self.subTest(i=i),self.assertRaises(ValueError):self.verify(self.t[:i])
 def test_overlap_independently_rejected(self):
  with self.assertRaises(ValueError):self.verify(self.t,w=self.w*2)
 def test_protected_independently_rejected(self):
  with self.assertRaises(ValueError):self.verify(self.t,protected=[(3,4)])
 def test_append_gap_independently_rejected(self):
  a=copy.deepcopy(self.a);a[0][0]['offset']=9
  with self.assertRaises(ValueError):self.verify(self.t,a=a)
 def test_negative_writer_rejected(self):
  w=copy.deepcopy(self.w);w[0]['offset']=-1
  with self.assertRaises(ValueError):core.validate(self.s,8,w,self.a,10)
 def test_occupied_output_before_any_rehash(self):
  for p in (D/'occupied.iso',D/'occupied_parent'/'new.iso'):
   with mock.patch.object(build,'load',return_value=({'proposed_output':str(p)},{},{})),mock.patch.object(build,'rehash',side_effect=AssertionError('too late')),mock.patch.object(sys,'argv',['build.py']),self.assertRaisesRegex(ValueError,'occupied'):
    build.main()
 def test_incomplete_freeze_rejected(self):
  original=pathlib.Path.read_bytes
  def fake(p):return b'{"files":{}}' if pathlib.Path(p)==B/'PACKAGE_FREEZE.json' else original(p)
  with mock.patch.object(pathlib.Path,'read_bytes',fake),self.assertRaises(ValueError):build.load()
 def test_fixed_baseline_identity(self):
  path=str(build.safe('build/poc_integrated_1014_017/KungFuChaos_Integrated1014_HUD64_BioNames9_Exit2_IntroSub_Dev_017.iso'))
  wanted='36322b618b5092e8d2a2d6e91b53259589e75f9fe2134720218cca621f6342e4'
  self.assertEqual(str(build.baseline_identity({path:wanted})),path)
  for pins in ({},{path:'wrong'},{str(D/'occupied.iso'):wanted}):
   with self.subTest(pins=pins),self.assertRaises(ValueError):build.baseline_identity(pins)
 def test_authorization_scope_is_not_wording_approval(self):
  plan={'proposed_output':'synthetic-only','additional_appends':[{'sha256':H(b'J')} ]}
  record={'schema':'jambanner_development_authorization_v1','output':'synthetic-only','payload_sha256':H(b'J'),'development_only':True,'release_eligible':False,'activate':False,'wording_layout':'UNAPPROVED','bounded_unreviewed_presentation_exception':True,'user_authorization_quote':'SYNTHETIC TEST ONLY NOT REAL PERMISSION','source_message_id':'synthetic-not-real'}
  def run(a):
   raw=json.dumps(a).encode();path=mock.Mock();path.read_bytes.return_value=raw
   with mock.patch.object(build,'safe',return_value=path):
    result=build.authorize('SYNTHETIC-NO-FILE',plan)
    self.assertEqual(result[1],H(raw))
  run(record)
  for key,value in [('output','wrong'),('payload_sha256','wrong'),('development_only',False),('release_eligible',True),('activate',True),('wording_layout','APPROVED'),('bounded_unreviewed_presentation_exception',False),('user_authorization_quote',''),('source_message_id','')]:
   invalid=dict(record);invalid[key]=value
   with self.subTest(key=key),self.assertRaises(ValueError):run(invalid)
if __name__=='__main__':
 result=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Tests))
 print(json.dumps({'tests':result.testsRun,'failures':len(result.failures),'errors':len(result.errors),'source_hashes':{n:H((B/n).read_bytes()) for n in ['build.py','core.py','verify_persisted.py']}}))
 assert START_HASHES=={n:H((B/n).read_bytes()) for n in START_HASHES}, 'reviewed code changed during tests'
 sys.exit(not result.wasSuccessful())



