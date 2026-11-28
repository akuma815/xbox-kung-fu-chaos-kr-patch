"""Read-only focused tests for the current318 conditional consumer audit."""
from pathlib import Path
import importlib.util
import json
import unittest

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location('audit009', ROOT / 'workspace/scripts/analyze_ui_font_requirements_009.py')
M = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(M)


class Audit009(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r = M.audit()
        cls.rows = {e['id']: e for e in cls.r['entries']}

    def test_scope_and_supersession(self):
        self.assertEqual((self.r['unique_draft_count'], self.r['known_consumer_draft_count'], self.r['unresolved_consumer_draft_count']), (318, 305, 13))
        old = json.loads((ROOT / M.OLD).read_text(encoding='utf-8'))
        self.assertEqual(self.r['entries'][:244], old['entries'])
        self.assertEqual(self.r['supersession'], old['supersession'])
        self.assertEqual(len(self.r['catalog_bindings']), 318)
        self.assertTrue(self.r['excluded_biography_logical_units'])

    def test_title_joins_are_exact_and_distinct(self):
        self.assertEqual(len(self.r['title_table_joins']), 46)
        levels = [e for e in self.r['entries'] if e['draft_path'] == M.LEVEL]
        self.assertEqual(len(levels), 46)
        for e in levels:
            self.assertEqual(e['required_font_families'], ['FONT_ORNATE'])
            if ':IDS_' in e['id']:
                routes = [r for r in e['references'] if r['kind'] == 'exact_nonspecial_level_record_and_title_table_join']
                self.assertEqual(len(routes), 1)
                self.assertEqual(routes[0]['special_flag'], 0)
                self.assertEqual(routes[0]['style_indices'], [14])
            else:
                self.assertEqual(e['references'][0]['style_indices'], [0])
        self.assertEqual(sum(r['kind'] == 'exact_unlock_title_table_join' for e in levels for r in e['references']), 22)
        survival = self.rows['global_en:IDS_NC_SURVIVAL_1_TITLE']
        self.assertEqual(len(survival['references']), 1)

    def test_unresolved_not_smuggled_into_demand(self):
        unknown = self.r['unresolved']['ids']
        for i in unknown:
            self.assertIsNone(self.rows[i]['rendered_glyph_repertoire'])
            self.assertEqual(self.rows[i]['required_font_families'], [])
        for f in self.r['per_font_requirements'].values():
            self.assertFalse(set(f['wording_ids']) & {self.rows[i]['wording_id'] for i in unknown})
        for name in ['EASY', 'MEDIUM', 'HARD']:
            e = self.rows['global_en:PLAYER_DIFFICULTY_' + name]
            self.assertEqual(e['controls'][0]['token'], '<0.8>')
            self.assertEqual(e['controls'][0]['interpretation'], 'unresolved_initial_control_flag')

    def test_compact_dynamic_evidence(self):
        for key in ['SCORE', 'MOJO', 'WOODEN_MAN', 'POINTS']:
            e = self.rows['global_en:COMBAT_RULE_' + key]
            self.assertEqual(e['references'][0]['kind'], 'exact_unlock_title_table_join')
        for key in ['TRUE', 'FALSE']:
            e = self.rows['global_en:IDS_BOOL_' + key]
            self.assertEqual(e['references'][0]['style_indices'], [11, 13])
        for key in ['', '_READY', '_READY_REPLAY', '_UNLOAD']:
            self.assertEqual(self.rows['global_en:IDS_LOADING' + key]['required_font_families'], ['FONT_SIMPLE'])

    def test_capacity_and_nonclaims(self):
        for f, c in self.r['capacity_profiles'].items():
            if c['append_capacity'] is None:
                self.assertEqual(f, 'FONT_NUMBER')
                self.assertEqual(c['required_record_count'], 0)
                continue
            self.assertEqual(c['free_after_proven_missing_addition'], c['current_free_append_cells'] - self.r['per_font_requirements'][f]['missing_from_current']['count'])
            self.assertEqual(c['unresolved_records_not_allocated'], 13)
            self.assertFalse(c['actual_font_changed'])
        self.assertFalse(self.r['runtime_verified'])
        self.assertFalse(self.r['font_changed'])
        self.assertEqual(self.r['human_approval_count'], 0)

    def test_reproduction_if_published(self):
        for p, raw in zip([M.OUT, M.DOC], M.encoded(self.r)):
            if (ROOT / p).exists():
                self.assertEqual((ROOT / p).read_bytes(), raw)


if __name__ == '__main__':
    unittest.main()
