import importlib.util,io,struct,unittest
from pathlib import Path
p=Path(__file__).resolve().parents[1]/'scripts/survey_text_populations.py'
spec=importlib.util.spec_from_file_location('survey',p);s=importlib.util.module_from_spec(spec);spec.loader.exec_module(s)
def sample():
 b=bytearray(2048);b[:4]=b'JAM1';struct.pack_into('<II',b,4,2048,2048);struct.pack_into('<I',b,0x220,1);o=0x22c;ns=o+28;struct.pack_into('<7I',b,o,0,28,1,20,0,0,0);b[ns:ns+12]=b'strings.inf\0';return b
class SurveyTests(unittest.TestCase):
 def test_valid(self):
  a,z,m=s.parse_metadata(sample(),4096);self.assertEqual(m[0]['name'],'strings.inf');self.assertEqual(m[0]['offset'],2048)
 def test_signature(self):
  b=sample();b[:4]=b'NOPE'
  with self.assertRaises(ValueError):s.parse_metadata(b,4096)
 def test_extent(self):
  b=sample();struct.pack_into('<I',b,0x22c+12,2049)
  with self.assertRaises(ValueError):s.parse_metadata(b,4096)
 def test_table(self):
  b=sample();struct.pack_into('<I',b,0x220,999)
  with self.assertRaises(ValueError):s.parse_metadata(b,4096)
 def test_name_pointer(self):
  b=sample();struct.pack_into('<I',b,0x22c+4,0)
  with self.assertRaises(ValueError):s.parse_metadata(b,4096)
 def test_unterminated(self):
  b=sample();b[0x248:]=b'a'*(2048-0x248)
  with self.assertRaises(ValueError):s.parse_metadata(b,4096)
 def test_length(self):
  with self.assertRaises(ValueError):s.parse_metadata(sample(),4097)
 def test_bounded_read(self):
  with self.assertRaises(ValueError):s.read_at(io.BytesIO(b'1234'),0,4,3,2)
 def test_short_read(self):
  with self.assertRaises(ValueError):s.read_at(io.BytesIO(b'1'),0,4,0,4)
 def test_candidates(self):
  for n in ['strings.inf','foo.fes','font.abc','foo.str','fontstyle.txt','dialog.bin']:self.assertIsNotNone(s.classify(n))
  self.assertIsNone(s.classify('mesh.dff'))
class LevelProbeTests(unittest.TestCase):
 def test_exact_boundaries(self):
  r=s.probe_level_text(b'IDS_A IDS_AX XIDS_A LOCK_FOO',{'IDS_A'},{'IDS_A'})
  self.assertEqual([h['key'] for h in r['key_hits']],['IDS_A','IDS_AX','LOCK_FOO'])
  self.assertEqual(sum(h['unresolved_key'] for h in r['key_hits']),1)
 def test_dynamic(self):
  r=s.probe_level_text(b'IDS_TRAIN_WOOD1_SUB%d IDS_TRAIN_WOOD2_SUB%02d',set(),set())
  self.assertEqual(len(r['dynamic_key_templates']),2)
 def test_nontext_and_context(self):
  r=s.probe_level_text(b'CWoodenManSpawnEntity foo\r\n\x00',set(),set())
  self.assertFalse(r['ascii_text_only']);self.assertEqual(len(r['semantic_name_candidates']),1)
if __name__=='__main__':unittest.main()

