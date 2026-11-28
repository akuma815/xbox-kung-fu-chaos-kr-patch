"""Focused source-bound regression checks; no game writes or execution."""
from pathlib import Path
import importlib.util
import json
import unittest

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location('instruction_consumer', ROOT/'workspace/scripts/analyze_instruction_text_consumer_001.py')
M = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(M)


class InstructionConsumerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result = M.build()

    def test_exact_scope_and_pointer_joins(self):
        r = self.result
        self.assertEqual(len(r['entries']),54)
        self.assertEqual(len(r['exact_group_joins']),27)
        self.assertEqual({(e['actor'],e['episode']) for e in r['exact_group_joins']}, {(a,b) for a in range(9) for b in range(3)})
        self.assertEqual(sum(e['role']=='instruction' for e in r['entries']),27)
        self.assertTrue(all(e['required_font_families']==['FONT_SIMPLE'] for e in r['entries']))
        self.assertFalse(r['scope']['cumulative_demand_recalculated'])

    def test_exact_candidate_versions_and_reviews(self):
        r = self.result
        self.assertEqual([e['entries'] for e in r['bindings']],[6,12,18,18])
        self.assertTrue(all(e['independent_review_sha256'] for e in r['entries']))
        self.assertFalse(any(e['human_approved'] or e['selected_for_build'] for e in r['entries']))
        self.assertEqual(sum('ninja_chop_instructions_draft_002' in e['draft_path'] for e in r['entries']),12)
        self.assertEqual(sum('candi_lucy_monkey_instructions_draft_002' in e['draft_path'] for e in r['entries']),18)

    def test_consumer_styles_and_no_scrolly_cap(self):
        r = self.result
        self.assertEqual(r['style_evidence']['23']['scale'],1)
        self.assertEqual(r['style_evidence']['26']['scale'],1)
        self.assertEqual(r['style_evidence']['3']['scale'],.8)
        self.assertEqual(r['instruction_layout']['current_authoring_row_range'],[6,10])
        self.assertIsNone(r['instruction_layout']['fixed_copied_prose_capacity'])
        self.assertIsNone(r['instruction_layout']['static_row_buffer_cap'])
        self.assertFalse(r['instruction_layout']['word_wrap'])
        self.assertFalse(r['instruction_layout']['auto_shrink'])
        self.assertFalse(r['instruction_layout']['visible_safe_area_proven'])

    def test_tokens_and_icons_preserve_meaning(self):
        for e in self.result['entries']:
            self.assertEqual([t['token'] for t in e['source_tokens']],[t['token'] for t in e['draft_tokens']])
            self.assertEqual(e['initial_control_disable_flag'],0)
            self.assertFalse(e['later_writers_exhausted'])
        actions = {a['token']:a for a in self.result['action_icon_evidence']['actions']}
        self.assertEqual({a['measured_advance_at_SIMPLE_height23'] for a in actions['\\s']['alternatives']},{23,46})
        self.assertEqual({a['measured_advance_at_SIMPLE_height23'] for a in actions['\\j']['alternatives']},{23})
        self.assertRaises(AssertionError,M.tokenize,'a\nb')
        self.assertRaises(AssertionError,M.tokenize,'a\\q')
        self.assertEqual(len(M.tokenize('a\\n\\nb')),2)
        self.assertEqual(sum(e['actual_candidate_metric_models']['expanded002']['terminal_blank_row_preserved'] for e in self.result['entries']),3)

    def test_missing_glyphs_never_become_actual_layout(self):
        r = self.result
        comparison = r['new54_supply_comparison']['standalone_biography001']
        self.assertEqual(comparison['missing_from_new54']['count'],117)
        self.assertFalse(comparison['all54_have_complete_metrics'])
        missing_rows = []
        for e in r['entries']:
            a = e['actual_candidate_metric_models']['standalone_biography001']
            for row in a['rows']:
                if row['missing_glyph_occurrences']:
                    missing_rows.append(row)
                    self.assertIsNone(row['measured_width_range'])
            self.assertFalse(a['hypothetical_missing_Hangul_advance18'])
            self.assertFalse(a['actual_layout_pass'])
        self.assertTrue(missing_rows)
        self.assertTrue(r['hypothetical_metric_scenario']['hypothetical'])
        self.assertFalse(r['hypothetical_metric_scenario']['actual_layout_pass'])
        self.assertEqual(r['hypothetical_metric_scenario']['max_instruction_width'],433)
        self.assertEqual(r['hypothetical_metric_scenario']['conditional_nominal_overflow_count'],0)
        self.assertAlmostEqual(r['hypothetical_metric_scenario']['max_instruction_height'],271.4,places=3)

    def test_unresolved13_preserved_verbatim(self):
        old = json.loads((ROOT/M.OLD).read_bytes())
        expected = [e for e in old['entries'] if not e['required_font_families']]
        self.assertEqual(self.result['unresolved_prior13'],expected)
        self.assertEqual(len(expected),13)

    def test_byte_evidence_and_source_hash_guards(self):
        r = self.result
        b = (ROOT/M.XBE).read_bytes()
        for e in r['bounded_disassembly']:
            raw = bytes.fromhex(e['raw_hex'])
            self.assertEqual(b[e['file_offset']:e['file_offset']+len(raw)],raw)
            self.assertEqual(sum(len(bytes.fromhex(i['bytes_hex'])) for i in e['instructions']),len(raw))
        for p,h in r['source_hashes'].items():
            self.assertEqual(M.sha((ROOT/p).read_bytes()),h,p)

    def test_published_reproducibility(self):
        for p,raw in zip([M.OUT,M.DOC],M.encoded(self.result)):
            self.assertEqual((ROOT/p).read_bytes(),raw,p)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    unittest.main()
