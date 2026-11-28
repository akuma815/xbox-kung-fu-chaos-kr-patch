"""Synthetic negative cases and fixed-source protected roundtrip tests."""
import copy
import importlib.util
import json
from pathlib import Path
import unittest
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('longtext',ROOT/'workspace/scripts/extract_frontend_longtext.py')
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)

class ExtractionTests(unittest.TestCase):
    def sample(self):
        raw=b'\xff\xfe'+m.enc('{t1}Hello  \r\n\r\n{t2}\r\nTail')
        return raw,m.parse('sample.inf',raw)
    def test_roundtrip_and_empty_rows(self):
        raw,a=self.sample();self.assertEqual(m.rebuild(a),raw);self.assertEqual(len(a['rows']),4)
        self.assertEqual(a['rows'][1]['source_text'],'');self.assertEqual(a['rows'][2]['source_text'],'{t2}')
    def test_missing_bom(self):
        with self.assertRaises(ValueError):m.parse('x',b'AB')
    def test_odd_length(self):
        with self.assertRaises(ValueError):m.parse('x',b'\xff\xfeA')
    def test_lone_linefeed(self):
        with self.assertRaises(ValueError):m.parse('x',b'\xff\xfe'+m.enc('a\nb'))
    def test_bom_only(self):self.assertEqual(m.rebuild(m.parse('x',b'\xff\xfe')),b'\xff\xfe')
    def test_surrogate_preservation(self):
        raw=b'\xff\xfe'+m.enc('x\ud800');self.assertEqual(m.rebuild(m.parse('x',raw)),raw)
    def test_protected_text_tamper(self):
        raw,a=self.sample();a['rows'][0]['source_text']='changed'
        with self.assertRaises(ValueError):m.rebuild(a)
    def test_order_tamper(self):
        raw,a=self.sample();a['rows'].reverse()
        with self.assertRaises(ValueError):m.rebuild(a)
    def test_offset_tamper(self):
        raw,a=self.sample();a['rows'][0]['offset']+=2
        with self.assertRaises(ValueError):m.rebuild(a)
    def test_segment_tamper(self):
        raw,a=self.sample();a['rows'][0]['segments'][0]['raw_hex']='0000'
        with self.assertRaises(ValueError):m.rebuild(a)
    def test_fixed_source_json_roundtrip(self):
        ids=[]
        for name in m.NAMES:
            raw=(ROOT/'extracted/jam/front_end_en'/name).read_bytes()
            a=json.loads(json.dumps(m.parse(name,raw),ensure_ascii=True))
            self.assertEqual(m.rebuild(a),raw);ids.extend(r['id'] for r in a['rows'])
            self.assertTrue(all(not r['distribution_eligible'] for r in a['rows']))
        self.assertEqual(len(ids),len(set(ids)))

if __name__=='__main__':unittest.main(verbosity=2)
