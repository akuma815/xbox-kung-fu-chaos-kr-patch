"""Exact joins, deduplication and capacity regression checks; file-only."""
from pathlib import Path
import importlib.util
import json
import unittest

ROOT=Path(__file__).resolve().parents[1]
SPEC=importlib.util.spec_from_file_location('audit011',ROOT/'workspace/scripts/analyze_ui_font_requirements_011.py')
M=importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(M)


class FontAudit011Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.r=M.build()

    def test_exact426_catalog_and_prior372_unchanged(self):
        old=json.loads((ROOT/M.OLD).read_bytes())
        self.assertEqual(self.r['entries'][:372],old['entries'])
        self.assertEqual(len(self.r['entries']),426)
        self.assertEqual(self.r['catalog_sha256'],'abc473278793ecddb15b75c4fabeb6cab401a25ae98664859481429dc486987b')
        self.assertEqual(len({e['id'] for e in self.r['entries']}),426)
        self.assertTrue(self.r['excluded_new_ordinary_NC_instruction37'])

    def test_exact_family_denominators(self):
        counts={k:v['primary_record_count'] for k,v in self.r['per_font_requirements'].items()}
        self.assertEqual(counts,dict(FONT_ORNATE=219,FONT_SIMPLE=188,FONT_SYSTEM=6,FONT_NUMBER=0))
        self.assertEqual(self.r['known_consumer_draft_count'],413)
        self.assertEqual(self.r['unresolved_consumer_draft_count'],13)

    def test_current_biography_wording119_units(self):
        r=self.r
        self.assertEqual(len(r['biography_profiles']),9)
        self.assertEqual(len(r['biography_units']),119)
        self.assertEqual(len({e['wording_id'] for e in r['biography_units']}),119)
        self.assertTrue(r['biographies_outside_primary_denominator'])
        chars=set(''.join(e['draft_prose'] for e in r['biography_units']))
        self.assertEqual(chars,set(r['combined_SIMPLE']['biography_demand']['characters']))
        self.assertFalse(any(e['layout_or_reflow_adopted'] for e in r['biography_units']))

    def test_deficits_are_deduplicated_not_summed(self):
        c=self.r['combined_SIMPLE'];s=c['standalone_biography001']
        a=set(s['old134_missing']['characters']);b=set(s['new54_missing']['characters'])
        self.assertEqual((len(a),len(b),len(a&b),len(a|b)),(25,117,17,125))
        self.assertEqual(a&b,set(s['missing_overlap']['characters']))
        self.assertEqual(a|b,set(s['combined_missing']['characters']))
        self.assertEqual(s['biography_missing']['count'],0)
        self.assertEqual(c['deduplicated_union']['count'],684)
        self.assertEqual(c['primary188_demand']['count'],553)
        self.assertEqual(c['biography_demand']['count'],485)

    def test_retained675_cell_projection(self):
        c=self.r['combined_SIMPLE'];s=c['standalone_biography001'];a=c['unchanged_expanded002']
        self.assertEqual((s['retained_used_append_cells'],s['additional_cells'],s['used_after_addition'],s['free_after_addition']),(528,125,653,22))
        self.assertEqual((a['retained_used_append_cells'],a['additional_cells'],a['used_after_addition'],a['free_after_addition']),(261,392,653,22))
        self.assertEqual(s['current_records'],753)
        self.assertEqual(s['records_after_addition'],878)
        self.assertFalse(c['all_glyphs_currently_supplied'])
        self.assertFalse(c['proposed_new_glyphs_built'])
        self.assertFalse(c['layout_or_runtime_pass'])

    def test_ornate003_is_separate_static_supply(self):
        o=self.r['standalone_ORNATE003']
        self.assertEqual(o['missing']['count'],0)
        self.assertEqual(o['profile']['atlas'],[512,2048])
        self.assertEqual((o['profile']['used_cells'],o['profile']['capacity'],o['profile']['free_cells']),(287,756,469))
        self.assertFalse(o['runtime_verified'])
        self.assertFalse(o['integrated'])
        self.assertFalse(o['full426_font_coverage_claim'])
        self.assertIsNone(o['gpu_dimension_acceptance'])
        self.assertIsNone(o['runtime_peak_memory_budget'])

    def test_unresolved_meanings_not_promoted(self):
        old=json.loads((ROOT/M.OLD).read_bytes())
        self.assertEqual(self.r['unresolved'],old['unresolved'])
        self.assertEqual(self.r['unresolved_entries'],[e for e in old['entries'] if not e['required_font_families']])
        for e in self.r['unresolved_membership_only'].values():
            self.assertFalse(e['font_assigned'])
            self.assertFalse(e['control_state_resolved'])
            self.assertFalse(e['allocated_in_capacity'])

    def test_published_bytes_and_input_preservation(self):
        for p,raw in zip([M.OUT,M.DOC],M.encoded(self.r)):
            self.assertEqual((ROOT/p).read_bytes(),raw,p)
        M.recheck(self.r)


if __name__=='__main__':
    if not __debug__:raise RuntimeError('Assertions required')
    unittest.main()
