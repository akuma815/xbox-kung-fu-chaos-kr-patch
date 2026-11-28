"""Read-only checks for context package; no source/build writes."""
import copy
import importlib.util
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location('bio_context', ROOT / 'workspace/scripts/prepare_character_bio_context.py')
M = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(M)


class ContextTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.expected = M.build()
        cls.saved = M.readj(M.OUTPUT)

    def test_saved_matches_sources(self):
        self.assertTrue(M.validate_package(self.saved, self.expected))

    def test_json_roundtrip(self):
        self.assertTrue(M.validate_package(json.loads(json.dumps(self.saved)), self.expected))

    def test_complete_separate_profiles(self):
        self.assertEqual(len(self.saved['logical_units']), 13)
        self.assertEqual(len(self.saved['additional_profiles'][0]['logical_units']), 13)
        self.assertEqual(self.saved['logical_view_denominator']['primary_physical_rows'], 48)
        self.assertEqual(self.saved['additional_profiles'][0]['denominator']['physical_rows'], 49)

    def test_ids_and_rows_cannot_change(self):
        bad = copy.deepcopy(self.saved)
        bad['source_snapshots'][0]['protected_asset_snapshot']['rows'][7]['id'] += '_changed'
        with self.assertRaises(ValueError):
            M.validate_package(bad, self.expected)

    def test_no_crlf_normalization(self):
        bad = copy.deepcopy(self.saved)
        bad['logical_units'][-1]['source_with_controls_and_exact_crlf'] = bad['logical_units'][-1]['source_with_controls_and_exact_crlf'].replace('\r\n', '\n')
        with self.assertRaises(ValueError):
            M.validate_package(bad, self.expected)

    def test_no_whitespace_trim(self):
        bad = copy.deepcopy(self.saved)
        bad['source_snapshots'][0]['protected_asset_snapshot']['rows'][27]['source_text'] = bad['source_snapshots'][0]['protected_asset_snapshot']['rows'][27]['source_text'].rstrip()
        with self.assertRaises(ValueError):
            M.validate_package(bad, self.expected)

    def test_no_style_case_change(self):
        bad = copy.deepcopy(self.saved)
        bad['style_candidates'][0]['decoded'] = bad['style_candidates'][0]['decoded'].replace('T0', 't0')
        with self.assertRaises(ValueError):
            M.validate_package(bad, self.expected)

    def test_no_eligibility_promotion(self):
        bad = copy.deepcopy(self.saved)
        bad['source_snapshots'][0]['protected_asset_snapshot']['rows'][7]['translation_eligible'] = True
        with self.assertRaises(ValueError):
            M.validate_package(bad, self.expected)

    def test_no_mixed_actor_row(self):
        bad = copy.deepcopy(self.saved)
        bad['additional_profiles'][0]['logical_units'][0]['original_row_ids'] = bad['logical_units'][0]['original_row_ids']
        with self.assertRaises(ValueError):
            M.validate_package(bad, self.expected)

    def test_no_new_source_baseline(self):
        self.assertFalse(self.saved['status']['new_extraction_baseline'])
        self.assertFalse(self.saved['status']['distribution_eligible'])
        self.assertFalse(self.saved['preservation']['token_policy_assignments_made'])

    def test_reading_document_matches(self):
        self.assertEqual((ROOT / M.DOC).read_bytes(), M.document(self.expected).encode('utf-8'))


if __name__ == '__main__':
    unittest.main(verbosity=2)
