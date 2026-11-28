import importlib.util
from pathlib import Path
import sys
import unittest

scripts = Path(__file__).resolve().parents[1] / 'scripts'
sys.path.insert(0, str(scripts))
s = importlib.util.spec_from_file_location('warning_draft', scripts / 'validate_storage_warning_draft.py')
m = importlib.util.module_from_spec(s); s.loader.exec_module(m)


class ButtonTests(unittest.TestCase):
    def test_korean_particles(self):
        self.assertEqual(m.literal_buttons('A\ub97c \ub20c\ub7ec B\ub85c'), ['A', 'B'])
    def test_ascii_words_not_labels(self):
        self.assertEqual(m.literal_buttons('ABC BACK Xbox PAD_A A1'), [])
    def test_order_preserved(self):
        self.assertEqual(m.literal_buttons('Press A or B.'), ['A', 'B'])
        self.assertNotEqual(m.literal_buttons('B, A'), ['A', 'B'])
    def test_label_after_raw_newline_token(self):
        self.assertEqual(m.literal_buttons('text\\nA\ub97c \ub204\ub974\uc138\uc694.'), ['A'])


if __name__ == '__main__': unittest.main()
