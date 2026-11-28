"""Static regressions only. No GUI, emulator, container repack or source writes."""
import copy
import io
import json
from pathlib import Path
import struct
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'scripts'))
import build_ui_font_candidate as candidate
from PIL import Image


class CandidateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.assets, cls.report = candidate.build_data()
        cls.out = candidate.ROOT/'work/font_ui_candidate_001'
        cls.draft = json.loads((candidate.ROOT/next(iter(candidate.INPUTS))).read_text(encoding='utf-8'))

    def test_reproducible_output(self):
        for name,data in self.assets.items():
            self.assertEqual((self.out/name).read_bytes(), data, name)

    def test_all_output_hashes(self):
        for name, item in self.report['outputs'].items():
            self.assertEqual(candidate.sha(self.assets[name]), item['sha256'])
            self.assertEqual(len(self.assets[name]), item['bytes'])

    def test_original_bc3_preserved(self):
        txd = (candidate.ROOT/'extracted/jam/global_en/global_en.txd').read_bytes()
        self.assertEqual(self.assets['atlas.bc3'][:131072], txd[913424:1044496])

    def test_native_chunk_lengths_and_headers(self):
        b = self.assets['fe_font_system.native_texture.bin']
        self.assertEqual(struct.unpack_from('<2I',b), (21,len(b)-12))
        self.assertEqual(struct.unpack_from('<2I',b,12), (1,262236))
        self.assertEqual(struct.unpack_from('<HHBBBBI',b,104), (512,512,32,1,4,15,262144))
        self.assertEqual(b[116:262260], self.assets['atlas.bc3'])
        self.assertEqual(struct.unpack_from('<2I',b,262260), (3,0))

    def test_abc_header_preservation_and_bounds(self):
        b = self.assets['fe_font_system.abc']
        src = (candidate.ROOT/'extracted/jam/global_en/fe_font_system.abc').read_bytes()
        self.assertEqual(b[:12],src[:12]); self.assertEqual(b[16:22],src[16:22])
        self.assertEqual(struct.unpack_from('<I',b,12)[0],512)
        rs = candidate.records(b)
        self.assertEqual(len(rs),343)
        for r in rs:
            x0,y0,x1,y1 = candidate.rect(r,512)
            self.assertTrue(0 <= x0 < x1 <= 512 and 0 <= y0 < y1 <= 512)

    def test_preview_independent_decoder(self):
        image = Image.open(io.BytesIO(self.assets['atlas_preview.png']))
        decoded = Image.frombytes('RGBA',(512,512),self.assets['atlas.bc3'],'bcn',3)
        self.assertEqual(image.tobytes(),decoded.tobytes())

    def test_repertoire(self):
        required,new = candidate.derive_codes(self.draft)
        self.assertEqual((len(required),len(new)),(126,118))
        self.assertEqual(new[:2],[0x2018,0x2019])

    def test_reject_scope_drift(self):
        d=copy.deepcopy(self.draft);d['entries'].pop()
        with self.assertRaises(ValueError): candidate.derive_codes(d)

    def test_reject_new_unsupported_character(self):
        d=copy.deepcopy(self.draft);d['entries'][0]['draft_text'] += '\U0001f600'
        with self.assertRaises(ValueError): candidate.derive_codes(d)

    def test_reject_product_input_status(self):
        d=copy.deepcopy(self.draft);d['entries'][0]['selected_for_build']=True
        with self.assertRaises(ValueError): candidate.derive_codes(d)

    def test_reject_hash_drift(self):
        with self.assertRaises(ValueError): candidate.checked(candidate.FONT,'0'*64)

    def test_reject_output_collision_before_build(self):
        with patch.object(sys,'argv',['build_ui_font_candidate.py']), patch.object(candidate,'build_data') as build:
            with self.assertRaises(FileExistsError): candidate.main()
            build.assert_not_called()

    def test_reject_output_escape(self):
        with patch.object(sys,'argv',['builder','--output-dir','../escape']), patch.object(candidate,'build_data') as build:
            with self.assertRaises(ValueError): candidate.main()
            build.assert_not_called()

    def test_reject_truncated_abc(self):
        with self.assertRaises(ValueError): candidate.records(self.assets['fe_font_system.abc'][:-1])

    def test_static_claim_only(self):
        self.assertEqual(self.report['status'],'STATIC_CANDIDATE_ONLY_RUNTIME_NOT_RUN')
        self.assertFalse(self.report['distribution_eligible'])
        self.assertEqual(self.report['human_approval'],'not_received')
        self.assertEqual(self.report['uint16_lookup_checks'],65536)


if __name__ == '__main__':
    unittest.main(verbosity=2)
