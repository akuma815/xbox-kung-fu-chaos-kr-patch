"""Ordinary/NC source-consumer and composition regressions; no game execution."""
from pathlib import Path
import importlib.util
import json
import unittest

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location('instruction002',ROOT/'workspace/scripts/analyze_instruction_text_consumer_002.py')
M = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(M)


class InstructionConsumer002Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r = M.build()

    def test_scope_and_shared_consumers(self):
        r = self.r
        self.assertEqual(len(r['entries']),37)
        self.assertEqual(len(r['exact_pointer_joins']),43)
        self.assertEqual(len(r['summary']['shared_closing_ids']),6)
        self.assertEqual(sum(j['table']=='ordinary_instruction' for j in r['exact_pointer_joins']),20)
        self.assertEqual(sum(j['table']=='ninja_instruction' for j in r['exact_pointer_joins']),23)
        self.assertTrue(all(e['required_font_families']==['FONT_SIMPLE'] for e in r['entries']))
        self.assertFalse(r['scope']['cumulative_demand_recalculated'])

    def test_exact_reviews_and_controls(self):
        self.assertEqual([b['entries'] for b in self.r['bindings']],[10,15,12])
        for e in self.r['entries']:
            self.assertEqual([x['token'] for x in e['source_tokens']],[x['token'] for x in e['draft_tokens']])
            self.assertEqual(e['initial_control_disable_flag'],0)
            self.assertFalse(e['later_writers_exhausted'])
            self.assertTrue(e['independent_review_sha256'])
            self.assertFalse(e['human_approved'] or e['selected_for_build'])
        self.assertEqual(self.r['summary']['authored_row_range'],[2,11])

    def test_style_slots_and_exact_modes(self):
        for m in self.r['mode_composition']:
            self.assertEqual(m['initial_slot_styles'],[25,25,24,23])
            self.assertEqual(m['pause_slot_styles'],[26]*4)
            self.assertFalse(m['runtime_reachability_proven'])
        closing = self.r['mode_composition'][2]
        self.assertEqual(closing['populated_slots'],[0,3])
        self.assertIsNone(closing['combat'])
        self.assertEqual(self.r['mode_composition'][3]['populated_slots'],[3])
        self.assertEqual(self.r['style_evidence']['24']['text_RGBA'],[65,65,130,255])
        self.assertEqual(self.r['style_evidence']['25']['text_RGBA'],[70,110,70,255])
        self.assertEqual(len(self.r['screens']),6)

    def test_composition_not_individual_fit(self):
        x = M.compose([(200,23),(20,23),(400,105.8),(500,271.4)])
        self.assertAlmostEqual(x['assembled_height'],430.2)
        self.assertEqual(x['combined_round_width'],235)
        self.assertEqual(x['objects'][0]['center_offset'][0],-17.5)
        self.assertEqual(x['objects'][1]['center_offset'][0],107.5)
        self.assertEqual(x['objects'][0]['center_offset'][1],x['objects'][1]['center_offset'][1])
        self.assertAlmostEqual(M.compose([(200,23),None,None,(500,271.4)])['assembled_height'],309.4)
        self.assertAlmostEqual(M.compose([None,None,None,(500,299)])['assembled_height'],299)
        self.assertAlmostEqual(M.compose([(200,23),(20,23),(0,0),(500,271.4)])['assembled_height'],324.4)
        synthetic = self.r['layout']['synthetic_unvalidated_mode0_advanced_combat9_and_closing10']
        self.assertAlmostEqual(synthetic['assembled_height'],568.2)
        self.assertFalse(self.r['summary']['whole_composition_fit_recheck_observed'])

    def test_capacity_and_empty_keys(self):
        c = self.r['capacity']
        self.assertIsNone(c['prose_fixed_copy_buffer'])
        self.assertIsNone(c['prose_static_row_cap'])
        self.assertEqual(c['decimal_wrapper']['max_units_including_NUL'],12)
        self.assertEqual(c['decimal_wrapper']['UTF16_copy_limit_units'],20)
        table = self.r['combat_table']
        self.assertEqual(len(table),50)
        self.assertEqual(table[10]['target']['va'],table[11]['target']['va'])
        self.assertEqual([x['table_index'] for x in table if x['source_state']=='named_key_absent_from_source'],[18,19])
        self.assertEqual([x['table_index'] for x in table if x['source_state']=='empty_key_cstring'],[22,23,48,49])
        self.assertFalse(self.r['layout']['word_wrap'] or self.r['layout']['auto_shrink'])

    def test_source_words_not_icons(self):
        for e in self.r['tokens']['physical_word_evidence']:
            self.assertIn(e['exact_source_phrase'],e['source_record']['raw_value'])
        entries = {e['id']:e for e in self.r['entries']}
        ordinary = entries['global_en:IDS_INSTRUCT_LEVEL_KUNGFU_DS']
        self.assertFalse(any(x['kind']=='action_icon' for x in ordinary['source_tokens']))
        nc = entries['global_en:IDS_INSTRUCT_NC_KUNGFU_DS']
        self.assertEqual([x['token'] for x in nc['source_tokens'] if x['kind']=='action_icon'],['\\j','\\s','\\s'])

    def test_all13_and_prior_report_preserved(self):
        prior = json.loads((ROOT/M.PRIOR).read_bytes())
        self.assertEqual(self.r['unresolved_prior13'],prior['unresolved_prior13'])
        self.assertEqual(len(self.r['unresolved_prior13']),13)
        self.assertFalse(self.r['font_candidate_binding']['new37_coverage_claimed'])
        self.assertEqual(self.r['font_candidate_binding']['free_append_cells'],22)

    def test_bounded_bytes_and_unchanged_inputs(self):
        b = (ROOT/M.XBE).read_bytes()
        for e in self.r['bounded_disassembly']:
            raw = bytes.fromhex(e['raw_hex'])
            self.assertEqual(b[e['file_offset']:e['file_offset']+len(raw)],raw)
            self.assertEqual(sum(len(bytes.fromhex(i['bytes_hex'])) for i in e['instructions']),len(raw))
        for p,h in self.r['source_hashes'].items():
            self.assertEqual(M.sha((ROOT/p).read_bytes()),h,p)

    def test_published_reproduction(self):
        for p,raw in zip([M.OUT,M.DOC],M.encoded(self.r)):
            self.assertEqual((ROOT/p).read_bytes(),raw,p)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    unittest.main()
