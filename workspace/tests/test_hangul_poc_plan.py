"""Controlled-fixture tests for the fixed-size Expected Write and glyph-lookup contracts."""
from pathlib import Path
import struct
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from build_hangul_poc import Write, apply_bytes, lookup_record, validate_plan


class ExpectedWriteTests(unittest.TestCase):
    def test_disjoint_writes_preserve_every_other_byte(self):
        source = bytes(range(32))
        plan = [Write('b',20,source[20:23],b'XYZ'),Write('a',2,source[2:4],b'ab')]
        expected = bytearray(source)
        expected[20:23] = b'XYZ'
        expected[2:4] = b'ab'
        self.assertEqual(apply_bytes(source,plan),bytes(expected))
        self.assertEqual(source,bytes(range(32)))

    def test_adjacent_writes_are_valid(self):
        self.assertEqual(apply_bytes(b'abcd',[Write('a',0,b'ab',b'AB'),Write('b',2,b'cd',b'CD')]),b'ABCD')

    def test_overlap_rejected(self):
        with self.assertRaises(ValueError):
            validate_plan([Write('a',0,b'ab',b'AB'),Write('b',1,b'bc',b'BC')],4)

    def test_duplicate_writer_rejected(self):
        with self.assertRaises(ValueError):
            validate_plan([Write('a',0,b'a',b'A'),Write('a',2,b'c',b'C')],4)

    def test_source_mismatch_fails_without_mutating_source(self):
        source = b'abcd'
        with self.assertRaises(ValueError):
            apply_bytes(source,[Write('good',0,b'a',b'A'),Write('bad',2,b'X',b'C')])
        self.assertEqual(source,b'abcd')

    def test_invalid_sizes_and_ranges_rejected(self):
        cases = [Write('empty',0,b'',b''),Write('growth',0,b'a',b'ab'),Write('negative',-1,b'a',b'A'),Write('past-end',4,b'a',b'A')]
        for item in cases:
            with self.subTest(item=item.name),self.assertRaises(ValueError):
                validate_plan([item],4)


class LookupTests(unittest.TestCase):
    def test_append_retains_existing_and_fallback(self):
        def rec(code):
            return struct.pack('<4f3hH',0,0,1,1,0,8,8,code)
        fallback = rec(127)
        original = [fallback]+[rec(c) for c in (32,33,65,255)]
        extended = original+[rec(0xAC00)]
        for c in (32,33,65,255):
            self.assertEqual(lookup_record(extended,c),lookup_record(original,c))
        self.assertEqual(lookup_record(extended,0xAC00),rec(0xAC00))
        for c in (0,31,34,256,0xAC01,65535):
            self.assertEqual(lookup_record(extended,c),fallback)


if __name__ == '__main__':
    unittest.main()
