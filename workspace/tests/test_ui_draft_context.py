import importlib.util
from pathlib import Path
import sys
import unittest

scripts = Path(__file__).resolve().parents[1] / 'scripts'
sys.path.insert(0, str(scripts))
spec = importlib.util.spec_from_file_location('ui_context', scripts / 'prepare_ui_draft_context.py')
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)


class WordingChecks(unittest.TestCase):
    def test_plain_text(self): m.validate_wording('Sound', '\uc74c\ud5a5')
    def test_number_preservation(self):
        with self.assertRaises(ValueError): m.validate_wording('Get 4 stars', 'Get 3 stars')
    def test_space_preservation(self):
        with self.assertRaises(ValueError): m.validate_wording('Rounds ', '\ub77c\uc6b4\ub4dc')
    def test_controls_rejected(self):
        for t in ('A\\nB', '<0.8>A', 'A\nB', 'A%'):
            with self.assertRaises(ValueError): m.validate_wording(t, 'text')
    def test_unpaired_surrogate_rejected(self):
        with self.assertRaises(UnicodeEncodeError): m.validate_wording('text', '\ud800')


if __name__ == '__main__': unittest.main()
