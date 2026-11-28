"""Read-only current372 font-audit regressions."""
from pathlib import Path
import importlib.util
import json
import unittest

ROOT=Path(__file__).resolve().parents[1]
SPEC=importlib.util.spec_from_file_location('audit010',ROOT/'workspace/scripts/analyze_ui_font_requirements_010.py')
M=importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(M)


class Audit010(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.r=M.audit()

    def test_scope(self):
        r=self.r
        self.assertEqual((r['unique_draft_count'],r['known_consumer_draft_count'],r['unresolved_consumer_draft_count']),(372,359,13))
        self.assertTrue(r['excluded_biography_logical_units'])
        self.assertTrue(r['excluded_lam_instruction_new6'])
        self.assertTrue(r['excluded_combo_alternative'])
        old=json.loads((ROOT/M.OLD).read_text(encoding='utf-8'))
        self.assertEqual(r['entries'][:318],old['entries'])
        self.assertEqual(r['unresolved']['ids'],old['unresolved']['ids'])
        self.assertEqual(r['supersession'],old['supersession'])

    def test_all_exact_title_description_joins(self):
        routes=self.r['new_routes']
        self.assertEqual(len(routes),54)
        for role,field,style,font in [('title',8,14,'FONT_ORNATE'),('description',44,3,'FONT_SIMPLE')]:
            rs=[r for r in routes if r['kind']=='exact_miniseries_'+role+'_consumer']
            self.assertEqual({r['menu_record_index']for r in rs},set(range(27)))
            for r in rs:
                self.assertEqual(r['record_field_offset'],field)
                self.assertEqual(r['style_indices'],[style])
                self.assertEqual(r['font'],font)
                self.assertEqual(r['initial_control_disable_flag'],0)
                self.assertTrue(r['conditional'])
                if role=='description':
                    self.assertIn('last qualifying',r['selection'])
                    self.assertIn('+0x0C==0',r['selection'])
                    self.assertIn('lock+0x30',r['selection'])

    def test_control_and_wording_preservation(self):
        new=self.r['entries'][318:]
        self.assertEqual(sum(len(e['controls'])for e in new),27)
        for e in new:
            self.assertIn('draft-002:',e['wording_id'])
            self.assertIn('draft-001:',e['supersedes_unapproved_wording_id'])
            for c in e['controls']:self.assertEqual(c['token'],'\\n')
        for e in self.r['entries']:
            if not e['required_font_families']:self.assertIsNone(e['rendered_glyph_repertoire'])

    def test_current_ornate_overflow_and_provisional_option(self):
        c=self.r['capacity_profiles']['FONT_ORNATE']
        self.assertEqual(c['missing_proven372_scope_codepoints'],144)
        self.assertEqual(c['geometric_cell_shortfall'],35)
        p=self.r['provisional_ORNATE_geometry']
        self.assertEqual((p['width'],p['height'],p['append_capacity']),(512,2048,756))
        self.assertEqual(p['free_after_proven372_demand'],469)
        self.assertIsNone(p['runtime_peak_budget'])
        self.assertEqual(p['gpu_acceptance'],'UNKNOWN')
        self.assertFalse(p['built_by_this_audit'])

    def test_standalone_simple_is_not_integration(self):
        b=self.r['standalone_biography_SIMPLE_comparison']
        self.assertEqual(b['missing']['count'],25)
        self.assertEqual((b['used_append_cells'],b['free_append_cells'],b['free_after_missing_addition']),(528,147,122))
        self.assertFalse(b['integrated'])
        self.assertEqual(self.r['per_font_requirements']['FONT_SIMPLE']['missing_from_current']['count'],66)

    def test_bounded_unknown_attempt_is_not_assignment(self):
        f=self.r['bounded_unresolved_follow_on']
        self.assertEqual(f['status'],'BOUNDED_ATTEMPT_NO_FAMILY_PROMOTIONS')
        self.assertEqual(len(f['exact_key_search']),13)
        self.assertEqual(len(f['enum_declarations']),3)
        self.assertGreater(len(f['property_FES_candidates']),0)
        for e in f['property_FES_candidates']:self.assertFalse(e['font_assignment_proven'])
        self.assertFalse(self.r['runtime_verified'])
        self.assertFalse(self.r['font_changed'])
        self.assertEqual(self.r['human_approval_count'],0)

    def test_published_bytes_if_present(self):
        for p,raw in zip([M.OUT,M.DOC],M.encoded(self.r)):
            if (ROOT/p).exists():self.assertEqual((ROOT/p).read_bytes(),raw)


if __name__=='__main__':unittest.main()
