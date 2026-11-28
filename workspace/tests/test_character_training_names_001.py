import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from prepare_character_training_names_001 import validate

class NameTitleControls(unittest.TestCase):
    def test_plain(self):self.assertEqual(validate('Monkey','몽키')[0],[])
    def test_three_segments(self):self.assertEqual(validate(r'<0.9>The Way of the\nBasic\nCombo',r'<0.9>수련의 길:\n기본\n콤보')[0],['<0.9>',r'\n',r'\n'])
    def test_raw_lf(self):
        with self.assertRaises(ValueError):validate(r'A\nB','가\n나')
    def test_double_slash(self):
        with self.assertRaises(ValueError):validate(r'A\nB',r'가\\n나')
    def test_prefix_moved(self):
        with self.assertRaises(ValueError):validate('<0.9>A','가<0.9>')
    def test_prefix_missing(self):
        with self.assertRaises(ValueError):validate('<0.9>A','가')
    def test_empty_segment(self):
        with self.assertRaises(ValueError):validate(r'A\n\nB',r'가\n중간\n나')
    def test_unknown_escape(self):
        with self.assertRaises(ValueError):validate('A',r'가\b')

if __name__=='__main__':unittest.main()
