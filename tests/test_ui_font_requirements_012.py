"""Exact463 union, supersession, capacity and no-fallback regression checks."""
from pathlib import Path
import importlib.util
import json
import unittest

ROOT=Path(__file__).resolve().parents[1]
SPEC=importlib.util.spec_from_file_location('audit012',ROOT/'workspace/scripts/analyze_ui_font_requirements_012.py')
M=importlib.util.module_from_spec(SPEC);SPEC.loader.exec_module(M)


class FontRequirements012Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r=M.build()

    def test_current_catalog_scope(self):
        r=self.r
        self.assertEqual(len(r['entries']),463)
        self.assertEqual(r['known_consumer_draft_count'],450)
        self.assertEqual(r['unresolved_consumer_draft_count'],13)
        self.assertTrue(r['helper_rebuilt_all463_exactly'])
        self.assertEqual({k:v['primary_record_count'] for k,v in r['per_font_requirements'].items()},
            dict(FONT_ORNATE=219,FONT_SIMPLE=225,FONT_SYSTEM=6,FONT_NUMBER=0))
        self.assertEqual(r['primary_raw_union']['hangul_count'],607)

    def test_five_exact_replacements_only(self):
        old=json.loads((ROOT/M.OLD).read_bytes())
        before={e['id']:e for e in old['entries']};after={e['id']:e for e in self.r['entries']}
        changed={e['id'] for e in self.r['current_five_supersessions']}
        self.assertEqual(len(changed),5)
        self.assertEqual(sum(before[id]==after[id] for id in before),421)
        for id in changed:
            self.assertNotEqual(before[id]['draft_text'],after[id]['draft_text'])
            self.assertEqual(before[id]['references'],after[id]['references'])
            self.assertEqual(before[id]['controls'],after[id]['controls'])
            self.assertEqual(before[id]['required_font_families'],after[id]['required_font_families'])

    def test_exact_SIMPLE_deduplicated_shortfall(self):
        c=self.r['combined_SIMPLE'];a=c['actual_unified_SIMPLE002']
        self.assertEqual(c['deduplicated_union']['count'],717)
        self.assertEqual(c['deduplicated_union']['hangul_count'],684)
        self.assertEqual(c['primary_demand']['count'],616)
        self.assertEqual(c['new37_demand']['count'],348)
        self.assertEqual(a['new37_missing']['count'],32)
        self.assertEqual(a['same_ID_revisions_missing']['count'],1)
        self.assertEqual(a['same_ID_revisions_missing']['characters'],'첫')
        self.assertEqual(a['missing_overlap']['count'],0)
        self.assertEqual(a['combined_missing']['count'],33)
        self.assertEqual(a['current_free_cells'],22)
        self.assertEqual(a['used_after_all_missing_added'],686)
        self.assertEqual(a['geometric_shortfall'],11)
        self.assertFalse(a['partial_supply_accepted'] or a['all_demand_supplied'])
        self.assertEqual(set(a['combined_missing']['characters']),
            set(a['new37_missing']['characters'])|set(a['same_ID_revisions_missing']['characters']))

    def test_ORNATE_same_count_different_membership(self):
        p=self.r['per_font_requirements']['FONT_ORNATE']
        self.assertEqual(p['demand']['count'],300)
        self.assertEqual(p['missing']['characters'],'롱')
        self.assertEqual(p['capacity']['used_after_all_missing_added'],288)
        self.assertEqual(p['capacity']['free_after_all_missing_added'],468)
        self.assertEqual(self.r['standalone_ORNATE003']['dimensions'],[512,2048])
        self.assertIsNone(self.r['standalone_ORNATE003']['gpu_dimension_acceptance'])

    def test_new37_actual_metrics_do_not_invent_missing_widths(self):
        rows=0;missing_records=0
        for e in self.r['new37_actual_metric_models']:
            m=e['actual_candidate_metric_model']
            self.assertFalse(m['hypothetical_missing_Hangul_advance18'])
            self.assertFalse(m['actual_layout_pass'] or e['whole_screen_fit_pass'])
            if e['missing']['count']:
                missing_records+=1
                self.assertIsNone(m['max_width_range'])
            for row in m['rows']:
                if row['missing_glyph_occurrences']:
                    rows+=1
                    self.assertIsNone(row['measured_width_range'])
        self.assertGreater(rows,0)
        self.assertEqual(self.r['metric_summary']['incomplete_individual_metric_records'],missing_records)

    def test_biographies_separate_and_unchanged(self):
        old=json.loads((ROOT/M.OLD).read_bytes())
        self.assertEqual(len(self.r['biography_units']),119)
        self.assertEqual(self.r['biography_units'],old['biography_units'])
        self.assertEqual(self.r['biography_profiles'],old['biography_profiles'])
        self.assertEqual(self.r['combined_SIMPLE']['actual_unified_SIMPLE002']['biography_missing']['count'],0)

    def test_prior_unknown13_verbatim(self):
        old=json.loads((ROOT/M.OLD).read_bytes())
        self.assertEqual(self.r['unresolved_entries'],old['unresolved_entries'])
        self.assertEqual(self.r['unresolved'],old['unresolved'])
        for e in self.r['unresolved_membership_only'].values():
            self.assertFalse(e['font_assigned'] or e['control_state_resolved'] or e['allocated_in_capacity'])

    def test_recomputed_inputs_and_published_outputs(self):
        M.recheck(self.r)
        for p,raw in zip([M.OUT,M.DOC],M.encoded(self.r)):
            self.assertEqual((ROOT/p).read_bytes(),raw,p)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    unittest.main()
