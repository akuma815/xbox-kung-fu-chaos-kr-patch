import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from prepare_results_menu_draft_001 import WORDING, validate_text

class ResultMenuControls(unittest.TestCase):
    def test_scope(self): self.assertEqual(len(WORDING),48)
    def test_plain(self): self.assertEqual(validate_text('Try Again','다시 도전'),[])
    def test_scale(self): self.assertEqual(validate_text('<0.7>Quit to Main Menu','<0.7>메인 메뉴로 나가기'),['<0.7>'])
    def test_scale_changed(self):
        with self.assertRaises(ValueError): validate_text('<0.7>Quit','<0.8>나가기')
    def test_scale_moved(self):
        with self.assertRaises(ValueError): validate_text('<0.7>Quit','나가기<0.7>')
    def test_unknown_escape(self):
        with self.assertRaises(ValueError): validate_text('Try Again',r'다시\n도전')
    def test_number_loss(self):
        with self.assertRaises(ValueError): validate_text('Round 2','라운드')
    def test_blank(self):
        with self.assertRaises(ValueError): validate_text('Round ','라운드')

if __name__ == '__main__': unittest.main()
