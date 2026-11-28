import json
import unittest
import serialize_package as p

class PackageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.out,cls.checks=p.build();cls.ctx=json.loads(cls.out[p.HERE/'context.json']);cls.draft=json.loads(cls.out[p.HERE/'draft.json'])
    def test_exact_authoring(self):
        authored=json.loads((p.ROOT/p.AUTH).read_bytes());self.assertEqual(self.draft['entries'],authored['entries'])
        self.assertEqual(len(self.draft['entries']),16)
    def test_roundtrip_and_scope(self):
        self.assertEqual(self.checks['untouched_source_records'],1099);self.assertTrue(self.checks['no_op_exact_roundtrip'])
        self.assertEqual(self.checks['controls'],25);self.assertEqual(self.checks['internal_ascii_quotes'],20)
        self.assertFalse(self.checks['INF_emitted']);self.assertEqual(len(self.ctx['adjacent_level_functional_units']),23)
    def test_sources(self):
        for r in self.ctx['entries']:
            self.assertEqual(len(r['same_disc_comparison']),3)
            for s in r['same_disc_comparison'].values():
                raw=(p.ROOT/s['source_path']).read_bytes();self.assertEqual(raw[s['line_offset']:s['line_offset']+s['line_size']].hex(),s['raw_line_hex'])
    def test_reject_mutated_controls(self):
        with self.assertRaises(ValueError):p.check_text('a\\nb','가 나')
    def test_reject_quote_loss(self):
        with self.assertRaises(ValueError):p.check_text('"a"','가')
    def test_reject_trailing_space_loss(self):
        with self.assertRaises(ValueError):p.check_text('a \\nb','가\\n나')
    def test_reject_number_change(self):
        with self.assertRaises(ValueError):p.check_text('1','2')
    def test_reject_nbsp_loss(self):
        with self.assertRaises(ValueError):p.check_text('a\xa0b','가 나')
    def test_no_approval_or_build_claim(self):
        for field in ['selected_for_build','distribution_eligible','runtime_verified']:self.assertFalse(self.draft[field]);self.assertFalse(self.ctx[field])
        self.assertEqual(self.ctx['independent_review'],'pending')
    def test_duplicate_json_rejected(self):
        with self.assertRaises(ValueError):p.strict('{"id":1,"id":2}')
    def test_reproduction(self):
        for path,raw in self.out.items():self.assertEqual(path.read_bytes(),raw,str(path))

if __name__=='__main__':unittest.main(verbosity=2)
