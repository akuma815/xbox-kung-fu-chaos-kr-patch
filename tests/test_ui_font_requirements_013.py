"""Frozen573 source routes, actual glyph union and subtitle metric checks."""
from pathlib import Path
import importlib.util
import json
import unittest

ROOT=Path(__file__).resolve().parents[1]
S=importlib.util.spec_from_file_location('audit013',ROOT/'workspace/scripts/analyze_ui_font_requirements_013.py')
M=importlib.util.module_from_spec(S);S.loader.exec_module(M)


class FontRequirements013Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.r=M.build()

    def test_current_scope_and_prior463(self):
        old=json.loads((ROOT/M.OLD).read_bytes());prior={e['id'] for e in old['entries']}
        self.assertEqual(len(self.r['entries']),573)
        self.assertEqual([e for e in self.r['entries'] if e['id'] in prior],old['entries'])
        self.assertEqual(self.r['known_consumer_draft_count'],560)
        self.assertEqual(self.r['primary_raw_union']['hangul_count'],616)
        self.assertTrue(self.r['helper_rebuilt_all573_exactly'])
        self.assertTrue(self.r['excluded_tentative_combat_round16'])

    def test_all110_exact_roles(self):
        c=self.r['description_consumer_evidence']
        self.assertEqual(len(c['entries']),110)
        self.assertEqual(len(c['exact_pointer_joins']),110)
        self.assertEqual(c['role_counts'],dict(description=23,battle_description=13,championship_description=6,
            lock=22,description_at_3=23,description_at_4=23))
        self.assertEqual(sum(x['special_flag']==0 for x in c['source_list_nodes']),23)
        for e in c['entries']:
            self.assertEqual(e['required_font_families'],['FONT_SIMPLE'])
            self.assertEqual(e['initial_control_disable_flag'],0)
            self.assertEqual(e['controls'],[])
            self.assertFalse(e['later_writers_exhausted'] or e['runtime_verified'])

    def test_championship_index_not_tripled(self):
        joins=self.r['description_consumer_evidence']['exact_pointer_joins']
        champs=[j for j in joins if j['role']=='championship_description']
        self.assertEqual([j['table_slot'] for j in champs],list(range(6)))
        self.assertTrue(all(j['index_expression']=='first argument only; second ignored' for j in champs))
        self.assertTrue(all(j['numeric_coordinates'] is None for j in champs))

    def test_SUBTITLE_not_INSTRUCTION_geometry(self):
        c=self.r['description_consumer_evidence'];l=c['layout']
        self.assertEqual(l['style_index'],3)
        self.assertEqual(l['scale'],.8)
        self.assertEqual(l['line_spacing'],1)
        self.assertEqual([l['rectangle_width'],l['rectangle_height']],[640,200])
        self.assertEqual(l['rest_rectangle'],[0,293.6,640,493.6])
        self.assertIsNone(l['fixed_copied_prose_buffer'])
        self.assertFalse(l['word_wrap'] or l['auto_shrink'])
        self.assertEqual(len(c['screens']),4)

    def test_deduplicated_39_missing_and17_shortfall(self):
        c=self.r['combined_SIMPLE'];a=c['actual_unified_SIMPLE002']
        self.assertEqual(c['primary_record_count'],335)
        self.assertEqual(c['deduplicated_union']['count'],723)
        self.assertEqual(c['deduplicated_union']['hangul_count'],690)
        self.assertEqual(a['prior463_plus_biographies_missing']['count'],33)
        self.assertEqual(a['new110_missing']['count'],9)
        self.assertEqual(a['missing_overlap']['count'],3)
        self.assertEqual(a['combined_missing']['count'],39)
        self.assertEqual(set(a['marginal_new_missing']['characters']),set('곁둑둣벨싼탕'))
        self.assertEqual(a['used_after_all_missing_added'],692)
        self.assertEqual(a['geometric_shortfall'],17)
        self.assertFalse(a['all_demand_supplied'] or a['partial_supply_accepted'])

    def test_other_families_and_biographies_unchanged(self):
        old=json.loads((ROOT/M.OLD).read_bytes())
        for f in ['FONT_ORNATE','FONT_SYSTEM','FONT_NUMBER']:
            self.assertEqual(self.r['per_font_requirements'][f]['demand'],old['per_font_requirements'][f]['demand'])
        self.assertEqual(self.r['per_font_requirements']['FONT_ORNATE']['missing']['characters'],'롱')
        self.assertEqual(self.r['biography_units'],old['biography_units'])
        self.assertEqual(len(self.r['biography_units']),119)

    def test_actual_width_not_fallback(self):
        for e in self.r['new110_actual_metric_models']:
            m=e['actual_candidate_metric_model']
            self.assertEqual(m['authored_row_count'],1)
            self.assertFalse(m['hypothetical_missing_Hangul_advance18'])
            self.assertFalse(m['actual_layout_pass'] or e['actual_layout_or_runtime_pass'])
            if e['missing']['count']:
                self.assertIsNone(m['max_width_range'])
                self.assertIsNone(m['rows'][0]['measured_width_range'])
                self.assertIsNone(e['nominal_width_overflow'])

    def test_unknown13_and_bounded_evidence(self):
        old=json.loads((ROOT/M.OLD).read_bytes());self.assertEqual(self.r['unresolved_entries'],old['unresolved_entries'])
        b=(ROOT/'extracted/disc/default.xbe').read_bytes()
        for e in self.r['description_consumer_evidence']['bounded_disassembly']:
            raw=bytes.fromhex(e['raw_hex'])
            self.assertEqual(b[e['file_offset']:e['file_offset']+len(raw)],raw)
            self.assertEqual(sum(len(bytes.fromhex(x['bytes_hex'])) for x in e['instructions']),len(raw))
        self.assertEqual(len(self.r['description_consumer_evidence']['bounded_disassembly']),13)

    def test_published_reproducibility(self):
        M.PREV.recheck(self.r)
        for p,raw in zip([M.OUT,M.DOC],M.encoded(self.r)):
            self.assertEqual((ROOT/p).read_bytes(),raw,p)


if __name__=='__main__':
    if not __debug__:raise RuntimeError('Assertions required')
    unittest.main()
