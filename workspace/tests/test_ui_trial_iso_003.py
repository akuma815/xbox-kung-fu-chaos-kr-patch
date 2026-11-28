"""Synthetic contract tests, not runtime or current-image evidence."""
import io, struct, sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from build_ui_trial_iso_003 import patch_chunk,verify_stream,parse_independent,build
class TrialTests(unittest.TestCase):
 def test_patch(self):self.assertEqual(patch_chunk(b'abcdef',0,2,b'cd',b'XY'),b'abXYef')
 def test_cross_chunk(self):
  self.assertEqual(patch_chunk(b'abc',0,2,b'cd',b'XY')+patch_chunk(b'def',3,2,b'cd',b'XY'),b'abXYef')
 def test_expected_before(self):
  with self.assertRaises(ValueError):patch_chunk(b'abcdef',0,2,b'zz',b'XY')
 def test_length(self):
  with self.assertRaises(ValueError):patch_chunk(b'abc',0,0,b'a',b'XX')
 def test_full_diff(self):
  r=verify_stream(io.BytesIO(b'abcdef'),io.BytesIO(b'abXYefTAIL'),6,2,b'cd',b'XY',b'TAIL')
  self.assertEqual((r['prefix_compared_bytes'],r['actual_changed_prefix_bytes'],r['append_compared_bytes']),(6,2,4))
 def test_protected_mutation(self):
  with self.assertRaises(ValueError):verify_stream(io.BytesIO(b'abcdef'),io.BytesIO(b'abXYeZTAIL'),6,2,b'cd',b'XY',b'TAIL')
 def test_append_mutation(self):
  with self.assertRaises(ValueError):verify_stream(io.BytesIO(b'abcdef'),io.BytesIO(b'abXYefFAIL'),6,2,b'cd',b'XY',b'TAIL')
 def test_unexplained_tail(self):
  with self.assertRaises(ValueError):verify_stream(io.BytesIO(b'abcdef'),io.BytesIO(b'abXYefTAIL!'),6,2,b'cd',b'XY',b'TAIL')
 def test_truncated_prefix(self):
  with self.assertRaises(ValueError):verify_stream(io.BytesIO(b'abc'),io.BytesIO(b'abX'),6,2,b'cd',b'XY',b'')
 def test_write_bounds(self):
  with self.assertRaises(ValueError):verify_stream(io.BytesIO(b'abc'),io.BytesIO(b'abc'),3,2,b'cd',b'XY',b'')
 def test_collision(self):
  with tempfile.TemporaryDirectory() as d:
   with self.assertRaisesRegex(ValueError,'collision'):build(Path(d),Path('missing.iso'))
 def fixture(self,p,sector=34,count=5,left=0):
  b=bytearray(35*2048);h=32*2048;b[h:h+20]=b'MICROSOFT*XBOX*MEDIA';b[h+2028:h+2048]=b'MICROSOFT*XBOX*MEDIA';struct.pack_into('<II',b,h+20,33,20)
  struct.pack_into('<HHIIBB',b,33*2048,left,0,sector,count,32,1);b[33*2048+14]=ord('a');p.write_bytes(b)
 def test_parser_valid(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/'fixture.iso';self.fixture(p);self.assertEqual(parse_independent(p)['a']['size'],5)
 def test_parser_bounds(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/'fixture.iso';self.fixture(p,sector=35)
   with self.assertRaisesRegex(ValueError,'bounds'):parse_independent(p)
 def test_parser_extent_overlap(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/'fixture.iso';self.fixture(p,sector=33)
   with self.assertRaisesRegex(ValueError,'overlap'):parse_independent(p)
 def test_parser_invalid_tree_pointer(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/'fixture.iso';self.fixture(p,left=1)
   with self.assertRaises(ValueError):parse_independent(p)
if __name__=='__main__':unittest.main()
