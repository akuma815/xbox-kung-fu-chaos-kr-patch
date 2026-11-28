import importlib.util
from pathlib import Path
import unittest

p = Path(__file__).resolve().parents[1] / 'scripts/triage_remaining_text_keys.py'
s = importlib.util.spec_from_file_location('remaining', p)
m = importlib.util.module_from_spec(s)
s.loader.exec_module(m)


class LexicalTests(unittest.TestCase):
    def test_identifier_boundaries(self):
        self.assertEqual([x['key'] for x in m.occurrences(b'X_A A A_X AA (A)', ['A'])], ['A', 'A'])

    def test_last_line_context(self):
        h = m.occurrences(b'first\r\nValue ( GAME_SPEED_NORMAL )', ['GAME_SPEED_NORMAL'])[0]
        self.assertEqual(h['line'], 2)
        self.assertEqual(h['line_ascii'], 'Value ( GAME_SPEED_NORMAL )')
        self.assertEqual(h['byte_offset'], 15)

    def test_comments_remain_explicit_lexical(self):
        self.assertEqual(len(m.occurrences(b'// KEY\nKEY\n', ['KEY'])), 2)


if __name__ == '__main__':
    unittest.main()
