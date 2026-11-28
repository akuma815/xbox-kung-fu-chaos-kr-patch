"""Current426 append and immutable-source publication regression tests."""
import copy
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'workspace/scripts'))
from draft_checkpoint import Inputs, memory_preflight, sha
from draft_checkpoint_002 import (append_instruction_batch, historical_instruction_lineage,
    load_current_002, require_completed_review, review_view, segment_trailing_spaces,
    validate_instruction_text, verify_context_dependencies)
from publish_draft_checkpoint_010 import BATCHES, assemble_current, batch_paths


class Current426(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        (cls.inputs, cls.previous, cls.baseline, cls.rows, cls.raw, cls.records, cls.appended,
         cls.lineage, cls.new_ids, cls.combo) = assemble_current()
        cls.current = {record['id']: record for record in cls.records}
        cls.old = {record['id']: record for record in cls.previous['records']}
        cls.source = json.loads((ROOT / 'work/analysis/miniseries_context_001.json').read_bytes())

    def args_for(self, number=0):
        spec = BATCHES[number]
        paths = batch_paths(spec)
        return dict(current=self.old, rows=self.rows, full_source_context=self.source,
            draft=json.loads((ROOT / paths['draft_path']).read_bytes()),
            context=json.loads((ROOT / paths['context_path']).read_bytes()),
            review=json.loads((ROOT / paths['review_path']).read_bytes()),
            **paths, draft_sha=spec['draft_sha'], context_sha=spec['context_sha'], review_sha=spec['review_sha'],
            expected_groups=[f'miniseries:{actor}_{episode}' for actor in spec['actors'] for episode in (1, 2, 3)],
            expected_tokens=spec['tokens'])

    def test_426_unique_and54_new(self):
        self.assertEqual(len(self.current), 426)
        self.assertEqual(len(self.new_ids), len(set(self.new_ids)))
        self.assertEqual(len(self.new_ids), 54)
        self.assertTrue(set(self.new_ids).isdisjoint(self.old))

    def test_prior372_records_exactly_unchanged(self):
        for identity, record in self.old.items():
            self.assertEqual(self.current[identity], record)

    def test_four_current_batch_counts(self):
        self.assertEqual([batch['current_catalog_records'] for batch in self.appended], [6, 12, 18, 18])
        self.assertEqual([batch['protected_tokens'] for batch in self.appended], [23, 49, 67, 66])

    def test_memory_only_426_689_316(self):
        report = memory_preflight(self.raw, self.rows, self.records, 316)
        self.assertEqual((report['proposal_records'], report['untouched_records'], report['protected_token_count']), (426, 689, 316))
        self.assertFalse(report['simulated_INF_saved'])
        self.assertTrue(report['no_op_exact_roundtrip'])

    def test_source_order_preserved(self):
        self.assertEqual([record['id'] for record in self.records], [row['id'] for row in self.rows if row['id'] in self.current])

    def test_all27_groups_and108_distinct_ids(self):
        identities = [group['english'][role]['id'] for group in self.source['functional_groups']
                      for role in ('title', 'description', 'instruction', 'lock')]
        self.assertEqual(len(identities), 108)
        self.assertEqual(len(set(identities)), 108)
        self.assertTrue(set(identities) <= set(self.current))

    def test_ninja002_and_candi002_only(self):
        paths = {self.current[identity]['draft_path'] for identity in self.new_ids}
        self.assertEqual(len(paths), 4)
        self.assertNotIn('workspace/text/translation/miniseries_ninja_chop_instructions_draft_001.json', paths)
        self.assertNotIn('workspace/text/translation/miniseries_candi_lucy_monkey_instructions_draft_001.json', paths)

    def test_lineage30_with_two_changed_wordings(self):
        self.assertEqual(len(self.lineage), 30)
        self.assertEqual({item['id'] for item in self.lineage if item['text_changed']},
                         {'global_en:IDS_INSTRUCT_VAR_LUCY_1', 'global_en:IDS_INSTRUCT_VAR_CHIKI_2'})
        self.assertTrue(all(item['prior_in_primary_catalog'] is False for item in self.lineage))

    def test_combo_alternative_not_selected(self):
        self.assertEqual(self.combo['retained_current_wording_id'], 'training-wood2-draft-001:global_en:IDS_TRAIN_WOOD2_SUB14')
        self.assertEqual(self.current[self.combo['id']], self.old[self.combo['id']])
        self.assertNotEqual(self.current[self.combo['id']]['wording_id'], self.combo['alternative_wording_id'])
        self.assertFalse(self.combo['included_in_current_primary_count'])

    def test_eight_internal_quotes(self):
        self.assertEqual(sum(self.current[identity]['literal_quote_count'] for identity in self.new_ids), 8)
        self.assertEqual(self.current['global_en:IDS_INSTRUCT_VAR_NINJA_3']['draft_text'].count('"'), 8)

    def test_shao1_source_wu_alias_and_space(self):
        record = self.current['global_en:IDS_INSTRUCT_VAR_WU_1']
        self.assertEqual(record['full_context_group'], 'miniseries:SHAO_1')
        self.assertEqual(record['source_segment_trailing_spaces'][0], ' ')
        self.assertTrue(record['draft_text'].split(r'\n')[0].endswith(' '))
        self.assertNotIn('global_en:IDS_INSTRUCT_VAR_SHAO_1', self.current)

    def test_human_release_runtime_and_build_not_granted(self):
        for record in self.records:
            self.assertEqual(record['human_approval'], 'not_received')
            self.assertFalse(record['distribution_eligible'])
            self.assertFalse(record['selected_for_release_build'])
            self.assertEqual(record['runtime'], 'NOT_RUN')
        self.assertEqual(sum(record['selected_for_development_build'] for record in self.records), 63)

    def test_future_loader_reads_all426_review_schemas(self):
        loaded = load_current_002(Inputs(ROOT), {'records': self.records}, {}, self.rows,
                                  self.previous['source_baseline_sha256'])
        self.assertEqual(list(loaded.values()), self.records)

    def test_repeat_append_fails(self):
        args = self.args_for(); args['current'] = self.current
        with self.assertRaises(ValueError): append_instruction_batch(**args)

    def test_duplicate_entry_fails(self):
        args = self.args_for(); args['draft']['entries'].append(args['draft']['entries'][0])
        with self.assertRaises(ValueError): append_instruction_batch(**args)

    def test_missing_lock_fails(self):
        args = self.args_for(); args['draft']['entries'].pop(1)
        with self.assertRaises(ValueError): append_instruction_batch(**args)

    def test_group_order_change_fails(self):
        args = self.args_for(); args['expected_groups'].reverse()
        with self.assertRaises(ValueError): append_instruction_batch(**args)

    def test_unknown_expected_group_fails(self):
        args = self.args_for(); args['expected_groups'][0] = 'miniseries:UNKNOWN_1'
        with self.assertRaises(ValueError): append_instruction_batch(**args)

    def test_source_wording_mutation_fails(self):
        args = self.args_for(); args['context']['entries'][0]['source_record']['raw_value'] += 'changed'
        with self.assertRaises(ValueError): append_instruction_batch(**args)

    def test_source_raw_mutation_fails(self):
        args = self.args_for(); args['context']['entries'][0]['source_record']['raw_line_hex'] = '0000'
        with self.assertRaises(ValueError): append_instruction_batch(**args)

    def test_context_hash_mutation_fails(self):
        args = self.args_for(); args['context_sha'] = '0' * 64
        with self.assertRaises(ValueError): append_instruction_batch(**args)

    def test_config_reference_mutation_fails(self):
        args = self.args_for(); args['context']['entries'][0]['config_refs']['script'] = 'Other'
        with self.assertRaises(ValueError): append_instruction_batch(**args)

    def test_review_wording_mutation_fails(self):
        args = self.args_for(); args['review']['entries'][0]['reviewed_draft_text'] += 'changed'
        with self.assertRaises(ValueError): append_instruction_batch(**args)

    def test_review_scope_omission_fails(self):
        args = self.args_for(); args['review']['entries'].pop()
        with self.assertRaises(ValueError): append_instruction_batch(**args)

    def test_review_approval_mutation_fails(self):
        args = self.args_for(); args['review']['human_approval'] = True
        with self.assertRaises(ValueError): append_instruction_batch(**args)

    def test_incomplete_mechanical_review_fails(self):
        args = self.args_for(); args['review']['summary']['mechanical_checks_passed'] = False
        with self.assertRaises(ValueError): append_instruction_batch(**args)

    def test_current_serializer_dependency_drift_fails(self):
        args = self.args_for(1); args['review']['summary']['all_recorded_dependencies_match'] = False
        with self.assertRaises(ValueError): append_instruction_batch(**args)

    def test_wrong_token_total_fails(self):
        args = self.args_for(); args['expected_tokens'] = 22
        with self.assertRaises(ValueError): append_instruction_batch(**args)

    def test_draft_build_selection_fails(self):
        args = self.args_for(); args['draft']['selected_for_build'] = True
        with self.assertRaises(ValueError): append_instruction_batch(**args)

    def test_captain_review_view_does_not_modify_source(self):
        review = self.args_for(3)['review']; before = copy.deepcopy(review)
        view = review_view(review)
        self.assertEqual(review, before)
        self.assertEqual(len(view['entries']), 18)
        self.assertEqual(view['summary']['protected_controls'], 66)

    def test_captain_semantic_group_omission_fails(self):
        args = self.args_for(3); args['review']['semantic_group_reviews'].pop()
        with self.assertRaises(ValueError): append_instruction_batch(**args)

    def test_captain_mechanical_failure_fails(self):
        args = self.args_for(3); args['review']['mechanical_checks']['status'] = 'FAIL'
        with self.assertRaises(ValueError): append_instruction_batch(**args)

    def test_input_hash_drift_fails(self):
        args = self.args_for(); context = args['context']
        context['input_sha256']['workspace/text/source/global_en_strings.json'] = '0' * 64
        with self.assertRaises(ValueError): verify_context_dependencies(Inputs(ROOT), context, args['review'])


class InstructionProtection(unittest.TestCase):
    def test_remove_shao1_first_segment_space_fails(self):
        with self.assertRaises(ValueError): validate_instruction_text(r'World \nrecord', r'World\nrecord')

    def test_terminal_space_change_fails(self):
        with self.assertRaises(ValueError): validate_instruction_text('World ', 'World')

    def test_internal_quote_removal_fails(self):
        with self.assertRaises(ValueError): validate_instruction_text('"Hello"', 'Hello')

    def test_internal_quote_addition_fails(self):
        with self.assertRaises(ValueError): validate_instruction_text('Hello', '"Hello"')

    def test_integer_order_change_fails(self):
        with self.assertRaises(ValueError): validate_instruction_text('5 stars in 90 seconds, 5 lives', '90 seconds, 5 stars, 5 lives')

    def test_token_order_change_fails(self):
        with self.assertRaises(ValueError): validate_instruction_text(r'\g then \s', r'\s then \g')

    def test_blank_segment_change_fails(self):
        with self.assertRaises(ValueError): validate_instruction_text(r'A\n\nB', r'A\nAdded\nB')

    def test_terminal_newline_change_fails(self):
        with self.assertRaises(ValueError): validate_instruction_text(r'A\n', 'A')

    def test_protected_shape_retained(self):
        result = validate_instruction_text(r'"World" \n5 stars ', r'"World" \n5 stars ')
        self.assertEqual(result['source_segment_trailing_spaces'], [' ', ' '])
        self.assertEqual(result['source_integer_sequence'], ['5'])
        self.assertEqual(result['literal_quote_count'], 2)


if __name__ == '__main__':
    unittest.main()
