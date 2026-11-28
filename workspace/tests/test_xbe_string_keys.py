import importlib.util
from pathlib import Path
import unittest

spec=importlib.util.spec_from_file_location('keys',Path(__file__).resolve().parents[1]/'scripts/index_xbe_string_keys.py')
mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)


class KeyIndexTests(unittest.TestCase):
    def test_exact_terminated_ascii(self):
        hits=mod.exact_key_hits(b'\0IDS_A\0IDS_A_LONG\0XIDS_A\0','IDS_A')
        self.assertEqual([x['file_offset'] for x in hits],[1])

    def test_requires_terminator(self):
        self.assertEqual(mod.exact_key_hits(b'\0IDS_A','IDS_A'),[])

    def test_utf16(self):
        data=('\0IDS_A\0').encode('utf-16le')
        hits=mod.exact_key_hits(data,'IDS_A')
        self.assertEqual(hits,[dict(encoding='utf-16le',file_offset=2,byte_length=12)])

    def test_mapping_must_cover_range(self):
        sections=[dict(index=0,file_offset=100,raw_size=20,virtual_address=4096,executable=True)]
        self.assertEqual(mod.mapped_address(sections,110)['virtual_address'],4106)
        self.assertIsNone(mod.mapped_address(sections,119,4))

    def test_overlapping_mapping_rejected(self):
        s=dict(index=0,file_offset=100,raw_size=20,virtual_address=4096,executable=True)
        self.assertIsNone(mod.mapped_address([s,s],110))


if __name__=='__main__':unittest.main()
