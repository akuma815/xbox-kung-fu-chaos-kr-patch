import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from preflight_draft_text_001 import validate, scan, recompose, verify_parse

class DraftTextPreflight(unittest.TestCase):
    def test_action_order(self):validate(r'Block \b then hit \f',r'방어 \b 후 공격 \f')
    def test_action_swap(self):
        with self.assertRaises(ValueError):validate(r'\b then \f',r'\f 후 \b')
    def test_lf_rejected(self):
        with self.assertRaises(ValueError):scan('가\n나')
    def test_double_slash_rejected(self):
        with self.assertRaises(ValueError):scan(r'가\\n나')
    def test_prefix(self):validate(r'<0.9>\nNone',r'<0.9>\n없음')
    def test_empty_segment(self):
        with self.assertRaises(ValueError):validate(r'A\n\nB',r'가\n중간\n나')
    def test_unknown(self):
        with self.assertRaises(ValueError):scan(r'가\q')
    def test_exact_trailing_spaces(self):
        with self.assertRaises(ValueError):validate('Round  ','라운드 ')
    def test_new_format(self):
        with self.assertRaises(ValueError):scan('%s')
    def test_surrogate(self):
        with self.assertRaises(UnicodeEncodeError):scan(chr(0xD800))

class DraftTextRoundtrip(unittest.TestCase):
    def setUp(self):
        header='[strings]\r\n';line='IDS_TEST = "Test"\r\n'
        self.raw=b'\xff\xfe'+(header+line).encode('utf-16le')
        self.rows=[dict(id='global_en:IDS_TEST',key='IDS_TEST',line_offset=2+len(header.encode('utf-16le')),line_size=len(line.encode('utf-16le')),raw_line_hex=line.encode('utf-16le').hex(),raw_value='Test',prefix='IDS_TEST = "',suffix='"\r\n')]
    def test_noop_exact(self):
        b,p=recompose(self.raw,self.rows,{})
        self.assertEqual(b,self.raw);self.assertEqual(verify_parse(b,self.rows,{},p),1)
    def test_proposal_roundtrip(self):
        d={'global_en:IDS_TEST':'시험'};b,p=recompose(self.raw,self.rows,d)
        self.assertEqual(verify_parse(b,self.rows,d,p),0)
    def test_unknown_identity(self):
        with self.assertRaises(ValueError):recompose(self.raw,self.rows,{'global_en:IDS_OTHER':'시험'})
    def test_overlap(self):
        with self.assertRaises(ValueError):recompose(self.raw,self.rows+self.rows,{})
    def test_wrong_final_value(self):
        b,p=recompose(self.raw,self.rows,{})
        with self.assertRaises(ValueError):verify_parse(b,self.rows,{'global_en:IDS_TEST':'다른 값'},p)
    def test_extra_line(self):
        b,p=recompose(self.raw,self.rows,{})
        with self.assertRaises(ValueError):verify_parse(b+'\r\n'.encode('utf-16le'),self.rows,{},p)

if __name__=='__main__':unittest.main()
