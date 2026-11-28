"""Serializer-only tests. Identity fixtures copy source bytes, not new translations."""
import copy
import json
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'workspace/scripts'))
from draft_checkpoint import Inputs, json_bytes, sha, write_new_outputs
from prepare_miniseries_instruction_batch_002 import (
    BASELINE, SOURCE_CONTEXT, MANUAL, NAMES, LEVELS, TITLES, PINS,
    build_batch, load_sources, output_contract, selected_source_context,
    strict_json, validate_authored, validate_wording, verify_source_record)


class AuthoredContract(unittest.TestCase):
    def setUp(self):
        self.available = {'NINJA_1': {}, 'NINJA_3': {}, 'CHOP_1': {}}
        self.authored = {'groups': [dict(group='NINJA_3', instruction='Text', lock='Lock 5', notes=['As authored'])]}

    def check(self, authored=None, groups=None):
        return validate_authored(self.authored if authored is None else authored,
                                 ['NINJA_3'] if groups is None else groups, self.available)

    def test_explicit_whole_pair(self):
        self.assertEqual(self.check(), self.authored['groups'])

    def test_empty_selection_fails(self):
        with self.assertRaises(ValueError): self.check(groups=[])

    def test_missing_lock_fails(self):
        del self.authored['groups'][0]['lock']
        with self.assertRaises(ValueError): self.check()

    def test_missing_instruction_fails(self):
        del self.authored['groups'][0]['instruction']
        with self.assertRaises(ValueError): self.check()

    def test_extra_authored_role_fails(self):
        self.authored['groups'][0]['title'] = 'Do not author titles here'
        with self.assertRaises(ValueError): self.check()

    def test_empty_prose_fails(self):
        self.authored['groups'][0]['instruction'] = ''
        with self.assertRaises(ValueError): self.check()

    def test_non_string_prose_fails(self):
        self.authored['groups'][0]['lock'] = 5
        with self.assertRaises(ValueError): self.check()

    def test_notes_contract_fails(self):
        self.authored['groups'][0]['notes'] = 'not an array'
        with self.assertRaises(ValueError): self.check()

    def test_duplicate_caller_group_fails(self):
        with self.assertRaises(ValueError): self.check(groups=['NINJA_3', 'NINJA_3'])

    def test_duplicate_authored_group_fails(self):
        self.authored['groups'].append(copy.deepcopy(self.authored['groups'][0]))
        with self.assertRaises(ValueError): self.check()

    def test_unselected_group_fails(self):
        with self.assertRaises(ValueError): self.check(groups=['CHOP_1'])

    def test_unknown_group_fails(self):
        with self.assertRaises(ValueError): self.check(groups=['NO_SUCH_1'])

    def test_explicit_group_order_fails(self):
        self.authored['groups'].append(dict(group='CHOP_1', instruction='Two', lock='Lock 5', notes=[]))
        with self.assertRaises(ValueError): self.check(groups=['CHOP_1', 'NINJA_3'])

    def test_duplicate_json_members_fail(self):
        with self.assertRaises(ValueError): strict_json(b'{"groups":[],"groups":[]}')

    def test_nested_duplicate_json_members_fail(self):
        with self.assertRaises(ValueError): strict_json(b'{"groups":[{"instruction":"A","instruction":"B"}]}')

    def test_safe_output_names(self):
        result = output_contract('miniseries_ninja_chop_instructions_001')
        self.assertEqual(result['draft_id'], 'miniseries-ninja-chop-instructions-draft-001')
        self.assertEqual(result['draft_path'], 'workspace/text/translation/miniseries_ninja_chop_instructions_draft_001.json')
        self.assertEqual(result['context_path'], 'workspace/text/reports/miniseries_ninja_chop_instructions_001/context.json')

    def test_output_traversal_fails(self):
        with self.assertRaises(ValueError): output_contract('../miniseries_bad_instructions_001')

    def test_unversioned_output_fails(self):
        with self.assertRaises(ValueError): output_contract('miniseries_ninja_instructions')


class ProtectedText(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        baseline = json.loads((ROOT / BASELINE).read_bytes())
        cls.row = next(row for row in baseline['records'] if row['id'] == 'global_en:IDS_INSTRUCT_VAR_NINJA_3')

    def test_ninja3_eight_internal_quotes_accepted(self):
        source = self.row['raw_value']
        self.assertEqual(source.count('"'), 8)
        validate_wording(source, source)

    def test_ninja3_removed_quote_fails(self):
        source = self.row['raw_value']
        with self.assertRaises(ValueError): validate_wording(source, source.replace('"', '', 1))

    def test_ninja3_added_quote_fails(self):
        source = self.row['raw_value']
        with self.assertRaises(ValueError): validate_wording(source, source + '"')

    def test_new_quote_on_quote_free_source_fails(self):
        with self.assertRaises(ValueError): validate_wording('No quote', '"Quote"')

    def test_escaped_quote_not_silently_introduced(self):
        with self.assertRaises(ValueError): validate_wording('"text"', r'\"text\"')

    def test_numeric_change_fails(self):
        with self.assertRaises(ValueError): validate_wording('Get 5 Stars', 'Get 4 Stars')

    def test_control_order_change_fails(self):
        with self.assertRaises(ValueError): validate_wording(r'\g then \j', r'\j then \g')

    def test_blank_segment_change_fails(self):
        with self.assertRaises(ValueError): validate_wording(r'A\n\nB', r'A\nExtra\nB')

    def test_terminal_empty_segment_change_fails(self):
        with self.assertRaises(ValueError): validate_wording(r'A\n', 'A')

    def test_trailing_space_change_fails(self):
        with self.assertRaises(ValueError): validate_wording('Source ', 'Target')

    def test_actual_lf_fails(self):
        with self.assertRaises(ValueError): validate_wording(r'A\nB', 'A\nB')

    def test_unpaired_utf16_surrogate_fails(self):
        with self.assertRaises(UnicodeEncodeError): validate_wording('Source', chr(0xd800))

    def test_source_row_raw_mutation_fails(self):
        baseline = json.loads((ROOT / BASELINE).read_bytes())
        raw = (ROOT / baseline['source_path']).read_bytes()
        row = copy.deepcopy(self.row); row['raw_line_hex'] = '0000'
        with self.assertRaises(ValueError): verify_source_record(row, raw)


class FullSourceSerialization(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inputs = Inputs(ROOT)
        cls.baseline, cls.rows, cls.raw, cls.source, cls.data, cls.groups = load_sources(cls.inputs)
        cls.temp = tempfile.TemporaryDirectory(prefix='miniseries_serializer002_test_', dir=ROOT / 'work')
        cls.authored_file = Path(cls.temp.name) / 'identity_fixture.json'
        # Exact source-text identity fixtures only. Never publish these as drafts.
        cls.authored = {'purpose': 'Source-text identity fixture, not a translation', 'groups': [
            dict(group=name, instruction=group['english']['instruction']['raw_value'],
                 lock=group['english']['lock']['raw_value'], notes=['Test fixture; original source text unchanged'])
            for name, group in cls.groups.items()]}
        cls.authored_file.write_bytes(json_bytes(cls.authored))
        cls.relative = cls.authored_file.relative_to(ROOT).as_posix()
        cls.bound, cls.outputs, cls.context = build_batch(cls.relative, 'miniseries_serializer_fixture_instructions_999', list(cls.groups))

    @classmethod
    def tearDownClass(cls):
        cls.temp.cleanup()

    def test_all27_groups_and54_entries(self):
        self.assertEqual(len(self.context['selected_groups']), 27)
        self.assertEqual(len(self.context['entries']), 54)
        self.assertEqual(len({entry['id'] for entry in self.context['entries']}), 54)

    def test_authored_strings_exactly_unchanged(self):
        draft = json.loads(next(raw for path, raw in self.outputs.items() if '/translation/' in path))
        expected = [group[role] for group in self.authored['groups'] for role in ('instruction', 'lock')]
        self.assertEqual([entry['draft_text'] for entry in draft['entries']], expected)

    def test_all27_memory_roundtrip_is_original(self):
        checks = self.context['mechanical_checks']
        self.assertEqual(checks['untouched_records'], 1061)
        self.assertEqual(checks['simulation_sha256'], sha(self.raw))
        self.assertTrue(checks['no_op_exact_roundtrip'])
        self.assertFalse(checks['INF_emitted'])

    def test_full_group_context_copied_exactly(self):
        self.assertEqual(self.context['full_functional_groups'], self.source['functional_groups'])
        for entry in self.context['entries']:
            group = self.groups[entry['full_context_group'].removeprefix('miniseries:')]
            self.assertEqual(entry['full_english_group'], group['english'])
            self.assertEqual(entry['config_refs'], group['config_refs'])

    def test_no_wave_groups_remain_explicit_null(self):
        groups = self.context['full_functional_groups']
        self.assertIsNone(next(group for group in groups if group['group_id'] == 'miniseries:CHOP_1')['wave_file'])

    def test_missing_lucy3_candidate_level_explicitly_unresolved(self):
        self.assertEqual(self.context['full_group_source_evidence']['unresolved_level_definition_candidates'],
                         ['warehouse_deleted_scene'])

    def test_exact_current_candidate_snapshots(self):
        for label, path in [('character_names', NAMES), ('level_titles', LEVELS), ('miniseries_titles', TITLES)]:
            expected = json.loads((ROOT / path).read_bytes())
            bound = self.context['exact_wording_and_manual_baselines'][label]
            self.assertEqual(bound['sha256'], PINS[path])
            self.assertEqual([entry['exact_entry'] for entry in bound['entries']], expected['entries'])

    def test_exact_manual_evidence_snapshot(self):
        self.assertEqual(self.context['exact_wording_and_manual_baselines']['manual']['exact_evidence'],
                         json.loads((ROOT / MANUAL).read_bytes()))

    def test_approval_runtime_and_selection_false(self):
        for key in ['human_approval', 'distribution_eligible', 'selected_for_build', 'runtime_verified']:
            self.assertIs(self.context[key], False)
            self.assertTrue(all(entry[key] is False for entry in self.context['entries']))

    def test_source_context_source_tamper_fails(self):
        selected = [copy.deepcopy(self.groups['NINJA_3'])]
        selected[0]['english']['instruction']['raw_value'] += ' '
        with self.assertRaises(ValueError): selected_source_context(self.source, self.data, selected, self.rows)

    def test_config_refs_missing_fails(self):
        selected = [copy.deepcopy(self.groups['NINJA_3'])]
        selected[0]['config_refs']['script'] = 'MissingScript'
        with self.assertRaises(ValueError): selected_source_context(self.source, self.data, selected, self.rows)

    def test_config_raw_bytes_mutation_fails(self):
        data = dict(self.data); data['source-disc:objects.txt'] = b'changed'
        with self.assertRaises(ValueError): selected_source_context(self.source, data, [self.groups['NINJA_3']], self.rows)

    def test_no_production_outputs_emitted_by_builder(self):
        self.assertTrue(all(not (ROOT / path).exists() for path in self.outputs))

    def test_isolated_publication_readback_and_no_overwrite(self):
        with tempfile.TemporaryDirectory(prefix='isolated_', dir=self.temp.name) as directory:
            isolated = Inputs(directory)
            hashes = write_new_outputs(isolated, self.outputs)
            self.assertEqual(hashes, {path: sha(raw) for path, raw in self.outputs.items()})
            self.assertEqual(write_new_outputs(isolated, self.outputs, check_existing=True), hashes)
            with self.assertRaises(FileExistsError): write_new_outputs(isolated, self.outputs)

    def test_input_changes_detected_before_output(self):
        with tempfile.TemporaryDirectory(prefix='guard_', dir=self.temp.name) as directory:
            isolated = Inputs(directory)
            path = Path(directory) / 'authored.json'; path.write_bytes(b'{}'); isolated.read('authored.json')
            path.write_bytes(b'[]')
            with self.assertRaises(ValueError): write_new_outputs(isolated, {'new.json': b'{}'})
            self.assertFalse((Path(directory) / 'new.json').exists())


if __name__ == '__main__':
    unittest.main()
