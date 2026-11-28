import copy
import hashlib
import importlib.util
from pathlib import Path
import unittest

PATH = Path(__file__).resolve().parents[1] / 'scripts/build_ui_text_candidate.py'
spec = importlib.util.spec_from_file_location('ui_text_candidate', PATH)
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)


class CandidateTests(unittest.TestCase):
    def setUp(self):
        self.source = b'\xff\xfe' + '[Strings]\r\nA = "Get 3 Stars"\r\nB = "Leave Me"\r\n'.encode('utf-16le')
        self.records = []
        pos = 2 + len('[Strings]\r\n'.encode('utf-16le'))
        for key, value in [('A', 'Get 3 Stars'), ('B', 'Leave Me')]:
            prefix, suffix = key + ' = "', '"\r\n'
            raw = (prefix + value + suffix).encode('utf-16le')
            self.records.append(dict(id='global_en:' + key, key=key, prefix=prefix, suffix=suffix,
                                     raw_value=value, raw_line_hex=raw.hex(), line_offset=pos, line_size=len(raw)))
            pos += len(raw)
        self.entries = [dict(id='global_en:A', source_key='A',
                             source_line_sha256=hashlib.sha256(bytes.fromhex(self.records[0]['raw_line_hex'])).hexdigest(),
                             draft_text='\ubcc4 3\uac1c')]

    def test_inverse_and_protected_tail(self):
        out, plan = m.compile_candidate(self.source, self.records, self.entries)
        self.assertIn('A = "\ubcc4 3\uac1c"'.encode('utf-16le'), out)
        self.assertTrue(out.endswith('B = "Leave Me"\r\n'.encode('utf-16le')))
        m.verify_candidate(self.source, out, plan, self.records, self.entries)

    def test_duplicate_selection_rejected(self):
        with self.assertRaises(ValueError):
            m.compile_candidate(self.source, self.records, self.entries * 2)

    def test_changed_source_rejected(self):
        with self.assertRaises(ValueError):
            m.compile_candidate(self.source[:-2] + b'XX', self.records, self.entries)

    def test_foreign_source_hash_rejected(self):
        self.entries[0]['source_line_sha256'] = '0' * 64
        with self.assertRaises(ValueError):
            m.compile_candidate(self.source, self.records, self.entries)

    def test_token_syntax_rejected(self):
        for text in ('x\\n3', 'x"3', 'x\n3', '<0.7>x3', '{T0}3', '3%'):
            self.entries[0]['draft_text'] = text
            with self.assertRaises(ValueError):
                m.compile_candidate(self.source, self.records, self.entries)

    def test_numeric_condition_rejected(self):
        self.entries[0]['draft_text'] = '4 stars'
        with self.assertRaises(ValueError):
            m.compile_candidate(self.source, self.records, self.entries)

    def test_overlap_rejected(self):
        self.records[1]['line_offset'] -= 2
        with self.assertRaises(ValueError):
            m.compile_candidate(self.source, self.records, self.entries)

    def test_modified_output_rejected(self):
        out, plan = m.compile_candidate(self.source, self.records, self.entries)
        with self.assertRaises(ValueError):
            m.verify_candidate(self.source, out[:-2] + b'XX', plan, self.records, self.entries)

    def test_missing_segment_rejected(self):
        out, plan = m.compile_candidate(self.source, self.records, self.entries)
        with self.assertRaises(ValueError):
            m.verify_candidate(self.source, out, plan[:-1], self.records, self.entries)

    def test_forged_manifest_id_rejected(self):
        out, plan = m.compile_candidate(self.source, self.records, self.entries)
        forged = copy.deepcopy(plan)
        next(s for s in forged if s['kind'] == 'draft_line')['id'] = 'global_en:B'
        with self.assertRaises(ValueError):
            m.verify_candidate(self.source, out, forged, self.records, self.entries)

    def test_forged_manifest_text_rejected(self):
        out, plan = m.compile_candidate(self.source, self.records, self.entries)
        forged = copy.deepcopy(plan)
        s = next(s for s in forged if s['kind'] == 'draft_line')
        after = bytes.fromhex(s['after_hex']).replace('3'.encode('utf-16le'), '4'.encode('utf-16le'))
        s['after_hex'], s['after_sha256'] = after.hex(), hashlib.sha256(after).hexdigest()
        changed = out[:s['output_offset']] + after + out[s['output_offset'] + len(after):]
        with self.assertRaises(ValueError):
            m.verify_candidate(self.source, changed, forged, self.records, self.entries)

    def test_duplicate_source_rejected(self):
        with self.assertRaises(ValueError):
            m.compile_candidate(self.source, [self.records[0], self.records[0]], self.entries)


if __name__ == '__main__':
    unittest.main()
