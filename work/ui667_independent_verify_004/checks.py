"""Controlled independent-verifier tests, separate from current artifact audit."""
import hashlib, importlib.util, io, json, struct, unittest
from pathlib import Path
P=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('independent667',P/'verify.py');v=importlib.util.module_from_spec(spec);spec.loader.exec_module(v)

class Checks(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.group=v.read('work/ui667_resource_candidate_004/global_en.group');cls.members=v.jam(cls.group)
 def rejected(self,fn,*args):
  with self.assertRaises((ValueError,UnicodeError,struct.error)):fn(*args)
 def mutate(self,offset,data):
  b=bytearray(self.group);b[offset:offset+len(data)]=data;return bytes(b)
 def test_current_sequential_positive(self):self.assertEqual(len(v.jam(self.group)),58)
 def test_original_sequential_positive(self):self.assertEqual(len(v.jam(v.read('extracted/disc/global_en.group'))),58)
 def test_sector_mismatch(self):self.rejected(v.jam,self.mutate(564,struct.pack('<I',3)))
 def test_zero_member_size(self):self.rejected(v.jam,self.mutate(568,bytes(4)))
 def test_member_overflow(self):self.rejected(v.jam,self.mutate(568,struct.pack('<I',0xffffffff)))
 def test_unsafe_name_pointer(self):self.rejected(v.jam,self.mutate(560,bytes(4)))
 def test_jam_truncation(self):self.rejected(v.jam,self.group[:-1])
 def test_jam_extra_tail(self):self.rejected(v.jam,self.group+bytes(2048))
 def test_unknown_group_type(self):self.rejected(v.jam,self.mutate(540,struct.pack('<I',1)))
 def test_jam_name_duplicate(self):
  first=556+v.U(self.group,560);second=584
  self.rejected(v.jam,self.mutate(second+4,struct.pack('<I',first-second)))
 def test_inf_valid(self):self.assertEqual(len(v.inf(self.members['strings.inf']['data'])[1]),1115)
 def test_inf_bad_bom(self):self.rejected(v.inf,b'xx'+self.members['strings.inf']['data'][2:])
 def test_txd_valid(self):self.assertEqual(len(v.txd(self.members['global_en.txd']['data'])[1]),73)
 def test_txd_truncation(self):self.rejected(v.txd,self.members['global_en.txd']['data'][:-1])
 def test_txd_bad_count(self):
  b=bytearray(self.members['global_en.txd']['data']);struct.pack_into('<H',b,24,72);self.rejected(v.txd,bytes(b))
 def test_abc_truncation(self):self.rejected(v.abc,self.members['fe_font_simple.abc']['data'][:-1])
 def test_abc_nan(self):
  b=bytearray(self.members['fe_font_simple.abc']['data']);struct.pack_into('<f',b,28,float('nan'));self.rejected(v.abc,bytes(b))
 def test_abc_unsorted(self):
  b=bytearray(self.members['fe_font_simple.abc']['data']);b[74:76]=b[98:100];self.rejected(v.abc,bytes(b))
 def test_controls_preserve_blanks(self):self.assertNotEqual(v.controls(r'First\n\nSecond\h'),v.controls(r'First\nSecond\h'))
 def test_controls_preserve_numbers(self):self.assertNotEqual(v.controls('3 stars'),v.controls('4 stars'))
 def test_control_unknown_escape(self):self.rejected(v.controls,r'hello\z')
 def test_control_trailing_escape(self):self.rejected(v.controls,'hello'+chr(92))
 def test_raw_control(self):self.rejected(v.controls,'hello\nworld')
 def test_invalid_surrogate(self):self.rejected(v.controls,'hello\ud800')
 def test_stale_source_pin(self):self.rejected(v.pin,'work/ui667_resource_candidate_004/global_en.group','0'*64)
 def test_report_create_only(self):
  before=(P/'run001/verification.json').read_bytes()
  with self.assertRaises(FileExistsError):v.save(P/'run001/verification.json',{'bad':'overwrite'})
  self.assertEqual(before,(P/'run001/verification.json').read_bytes())

if __name__=='__main__':
 stream=io.StringIO();result=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Checks));log=stream.getvalue()
 with(P/'checker_contract_tests.log').open('x',encoding='utf-8')as f:f.write(log)
 v.save(P/'checker_contract_tests.json',{'status':'PASS'if result.wasSuccessful()else'FAIL','tests_run':result.testsRun,'errors':len(result.errors),'failures':len(result.failures),'verifier_sha256':v.sha(P/'verify.py'),'test_script_sha256':v.sha(Path(__file__)),'log_sha256':hashlib.sha256(log.encode()).hexdigest(),'scope':'Controlled parser/validator negative and positive cases, not runtime proof'})
 print(log);raise SystemExit(0 if result.wasSuccessful()else 1)
