import hashlib
import importlib.util
from pathlib import Path
import unittest

spec=importlib.util.spec_from_file_location('prep',Path(__file__).resolve().parents[1]/'scripts/prepare_translation_context.py')
mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)


class TranslationContextTests(unittest.TestCase):
    def baseline(self):
        raw='[strings]\r\nIDS_A = "Hello"\r\n'.encode('utf-16le')
        line='IDS_A = "Hello"\r\n'.encode('utf-16le')
        row=dict(id='global_en:IDS_A',key='IDS_A',line_offset=22,line_size=len(line),raw_line_hex=line.hex(),prefix='IDS_A = "',raw_value='Hello',suffix='"\r\n')
        return dict(source_sha256=hashlib.sha256(raw).hexdigest(),record_count=1,records=[row]),raw

    def test_protected_baseline(self):
        d,b=self.baseline();self.assertEqual(len(mod.validate_baseline(d,b)),1)

    def test_modified_value_rejected(self):
        d,b=self.baseline();d['records'][0]['raw_value']='Other'
        with self.assertRaises(ValueError):mod.validate_baseline(d,b)

    def test_raw_identity_rejected(self):
        d,b=self.baseline()
        with self.assertRaises(ValueError):mod.validate_baseline(d,b+b'X')

    def test_protected_key_mismatch_rejected(self):
        d,b=self.baseline();d['records'][0]['key']='IDS_OTHER'
        with self.assertRaises(ValueError):mod.validate_baseline(d,b)

    def test_protected_id_mismatch_rejected(self):
        d,b=self.baseline();d['records'][0]['id']='global_en:IDS_OTHER'
        with self.assertRaises(ValueError):mod.validate_baseline(d,b)

    def test_duplicate_ledger_entry_rejected(self):
        d,b=self.baseline();row={'id':'global_en:IDS_A'}
        with self.assertRaises(ValueError):mod.validate_ledger({'entries':[row,row],'source_baseline_sha256':'x'},d['records'],'x')

    def test_valid_ledger(self):
        d,b=self.baseline();mod.validate_ledger({'entries':[{'id':'global_en:IDS_A'}],'source_baseline_sha256':'x'},d['records'],'x')

    def test_manifest_mismatch_rejected(self):
        with self.assertRaises(ValueError):mod.validate_asset(b'x','file.fes',{'file.fes':mod.sha(b'y')})

    def test_comments_ignored_offsets_preserved(self):
        raw=b'<!-- <STATIC text="IDS_BAD"> -->\r\n<SCREEN title="IDS_A"><OPTION text="IDS_B"></OPTION></SCREEN>'
        tags=mod.parse_fes(raw);self.assertEqual(len(tags),2)
        self.assertEqual(tags[0]['line'],2)
        for t in tags:self.assertTrue(raw[t['byte_offset']:].startswith(t['raw_tag_ascii'].encode()))

    def test_duplicate_attribute_rejected(self):
        with self.assertRaises(ValueError):mod.parse_fes(b'<STATIC text="IDS_A" text="IDS_B">')

    def test_exact_key_boundaries(self):
        self.assertEqual(mod.KEY.findall('IDS_A IDS_A_LONG xIDS_A IDS_Ax'),['IDS_A','IDS_A_LONG'])


if __name__=='__main__':unittest.main()
