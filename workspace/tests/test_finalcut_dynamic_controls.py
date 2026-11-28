import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from prepare_finalcut_dynamic_draft import check_controls

class TestFinalCutControls(unittest.TestCase):
    def test_token_free(self):self.assertEqual(check_controls('Delete','삭제')['mechanical_status'],'PASS')
    def test_prefix_and_blank(self):self.assertEqual(check_controls('<0.9>\\nA\\nB','<0.9>\\n가\\n나')['source_segments'],['','A','B'])
    def test_real_lf_rejected(self):
        with self.assertRaises(ValueError):check_controls('A\\nB','가\n나')
    def test_moved_scale_rejected(self):
        with self.assertRaises(ValueError):check_controls('<0.9>ABC','가<0.9>')
    def test_initial_blank_rejected(self):
        with self.assertRaises(ValueError):check_controls('<0.9>\\nABC','<0.9>가\\n나')
    def test_moved_number_rejected(self):
        with self.assertRaises(ValueError):check_controls('55 blocks\\nFree','블록\\n55개 확보')
    def test_unknown_control_rejected(self):
        with self.assertRaises(ValueError):check_controls('A\\qB','가\\q나')
    def test_trailing_space_rejected(self):
        with self.assertRaises(ValueError):check_controls('Final Cut ','파이널 컷')

if __name__=='__main__':unittest.main()
