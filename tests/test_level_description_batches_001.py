"""Read-only source/authored checks and isolated temporary output guard tests."""
import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'workspace/scripts'))
import prepare_level_description_batches_001 as m


class DescriptionBatchTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inputs, cls.rows, cls.raw, cls.source, cls.batches, cls.prepared = m.load_preparation(ROOT)
        cls.by_id = m.unique_index(cls.rows, 'test source ID')
        cls.documents = m.split_documents(cls.inputs, cls.prepared)
        cls.original = m.strict_json((ROOT/m.ORIGINAL_AUTHORED).read_bytes())

    def original_inputs(self, document):
        class Source:
            def read(self, path, expected=None):
                if path != m.ORIGINAL_AUTHORED:
                    raise AssertionError(path)
                return m.json_bytes(document)
        return Source()

    def test_exact_110_whole_units(self):
        union = []
        for batch, units in self.batches.items():
            self.assertEqual(len(units), m.SPECS[batch]['units'])
            entries = self.documents[batch]['entries']
            self.assertEqual(len(entries), m.SPECS[batch]['count'])
            union.extend(entry['id'] for entry in entries)
        self.assertEqual(len(set(union)), 110)
        self.assertEqual(self.prepared['summary']['catalog011_overlap'], 0)
        self.assertEqual(self.prepared['summary']['catalog010_overlap'], 0)

    def test_source_reparse_all1115_and_110_union(self):
        proposals = {entry['id']:entry['draft_text'] for document in self.documents.values()
                     for entry in document['entries']}
        result = m.simulate(self.raw, self.rows, proposals, 0)
        self.assertEqual(result['source_records'], 1115)
        self.assertEqual(result['untouched_records'], 1005)
        self.assertTrue(result['no_op_exact_roundtrip'])
        self.assertFalse(result['INF_emitted'])

    def test_each_batch_reparse(self):
        for batch, document in self.documents.items():
            result = m.simulate(self.raw, self.rows, {e['id']:e['draft_text'] for e in document['entries']}, 0)
            self.assertEqual(result['untouched_records'], 1115-m.SPECS[batch]['count'])

    def test_original_text_utf8_utf16_and_notes_exact(self):
        expected = {entry['id']:entry['draft_text'] for unit in self.original['units'] for entry in unit['entries']}
        for document in self.documents.values():
            origin = document['authoring_origin']
            self.assertEqual(origin['sha256'], m.ORIGINAL_AUTHORED_SHA)
            self.assertEqual(origin['exact_original_metadata']['notes'], self.original['notes'])
            for entry in document['entries']:
                for encoding in ('utf-8', 'utf-16le'):
                    self.assertEqual(entry['draft_text'].encode(encoding), expected[entry['id']].encode(encoding))

    def test_original_scope_order_preserved(self):
        for batch, document in self.documents.items():
            wanted = set(self.prepared['batches'][batch]['unit_ids'])
            units = [unit for unit in self.original['units'] if unit['unit_id'] in wanted]
            self.assertEqual(document['authoring_origin']['original_unit_ids'], [u['unit_id'] for u in units])
            self.assertEqual([entry['id'] for entry in document['entries']], [e['id'] for u in units for e in u['entries']])

    def test_false_approval_build_flags(self):
        for document in [self.prepared, *self.documents.values()]:
            for key in m.FALSE_FLAGS:
                self.assertIs(document[key], False)

    def test_current_taunt_reference_and_lineage(self):
        refs = self.prepared['exact_wording_and_manual_baselines']['training_titles_with_explicit_revisions']
        ref = next(entry for entry in refs if entry['id'] == 'global_en:TIT_NC_TRAIN_2_TITLE')
        self.assertEqual(ref['current_candidate']['draft_text'], '수련의 길: 지독한 조롱')
        self.assertEqual(ref['prior_candidate']['draft_text'], '수련의 길: 지독한 도발')
        self.assertEqual(ref['path'], m.REVISIONS)
        self.assertFalse(ref['human_approval'])

    def test_no_invented_survival1_lock(self):
        unit = next(u for u in self.source['functional_units'] if u['id'] == 'level-unit:NC_SURVIVAL_1')
        self.assertIsNone(unit['record_ids']['lock'])
        pointer = unit['exact_pointer_rows']['lock']
        self.assertEqual(pointer['pointer_state'], 'named_cstring')
        self.assertEqual(pointer['target']['text'], 'LOCK_LEVEL_SURVIVAL1')
        all_ids = {entry['id'] for doc in self.documents.values() for entry in doc['entries']}
        self.assertNotIn('global_en:LOCK_LEVEL_SURVIVAL1', all_ids)

    def test_null_empty_cstring_and_empty_value_preserved(self):
        tables = self.prepared['global_source_evidence']['pointer_tables']
        states = {row['pointer_state'] for table in tables.values() for row in table}
        self.assertTrue({'null', 'empty_cstring', 'named_cstring'} <= states)
        self.assertEqual(sum(record['source_record']['raw_value'] == ''
                             for record in self.prepared['full_functional_source_records']), 4)

    def test_duplicate_unit_rejected(self):
        doc = copy.deepcopy(self.original); doc['units'][1] = copy.deepcopy(doc['units'][0])
        with self.assertRaises(ValueError): m.split_documents(self.original_inputs(doc), self.prepared)

    def test_missing_unit_entry_rejected(self):
        doc = copy.deepcopy(self.original); doc['units'][0]['entries'].pop()
        with self.assertRaises(ValueError): m.split_documents(self.original_inputs(doc), self.prepared)

    def test_cross_unit_move_rejected(self):
        doc = copy.deepcopy(self.original)
        doc['units'][0]['entries'][0],doc['units'][1]['entries'][0] = doc['units'][1]['entries'][0],doc['units'][0]['entries'][0]
        with self.assertRaises(ValueError): m.split_documents(self.original_inputs(doc), self.prepared)

    def test_unknown_entry_field_rejected(self):
        doc = copy.deepcopy(self.original); doc['units'][0]['entries'][0]['approved'] = True
        with self.assertRaises(ValueError): m.split_documents(self.original_inputs(doc), self.prepared)

    def test_old_context_binding_rejected(self):
        doc = copy.deepcopy(self.original); doc['context_sha256'] = '0'*64
        with self.assertRaises(ValueError): m.split_documents(self.original_inputs(doc), self.prepared)

    def test_invalid_global_notes_rejected(self):
        doc = copy.deepcopy(self.original); doc['notes'] = [False]
        with self.assertRaises(ValueError): m.split_documents(self.original_inputs(doc), self.prepared)

    def test_all110_no_controls_numbers_quotes_trailing_spaces(self):
        for doc in self.documents.values():
            for entry in doc['entries']:
                source = self.by_id[entry['id']]['raw_value']
                constraints = m.validate_instruction_text(source, entry['draft_text'])
                self.assertEqual(m.scan(source)[0], [])
                self.assertEqual(m.scan(entry['draft_text'])[0], [])
                self.assertEqual(constraints['literal_quote_count'], 0)

    def test_added_control_rejected(self):
        for ending in (r'\n', r'\j', '\n', '\r', '\t', '<0.9>', '\\z', '%s', '{name}'):
            with self.subTest(ending=ending), self.assertRaises(ValueError):
                m.validate_instruction_text('Get 5 Stars Here!', '여기서 별 5개!'+ending)

    def test_changed_number_rejected(self):
        with self.assertRaises(ValueError): m.validate_instruction_text('Get 5 Stars Here!', '여기서 별 4개!')

    def test_literal_quote_and_trailing_space_rejected(self):
        for text in ('여기서 별 5개! ', '"여기서 별 5개!"'):
            with self.assertRaises(ValueError): m.validate_instruction_text('Get 5 Stars Here!', text)

    def test_line_separator_rejected_by_whole1115_reparse(self):
        identity = self.documents['titanic_dino']['entries'][0]['id']
        text = self.documents['titanic_dino']['entries'][0]['draft_text'] + '\u2028'
        with self.assertRaises(ValueError): m.simulate(self.raw, self.rows, {identity:text}, 0)

    def test_source_range_corruption_rejected(self):
        from prepare_level_instruction_batches_001 import verify_extended_record
        record = copy.deepcopy(self.prepared['exact_target_records'][0]['source_record'])
        raw = (ROOT/record['source_path']).read_bytes()
        record['line_offset'] += 2
        with self.assertRaises(ValueError): verify_extended_record(record, {record['source_path']:raw})

    def test_source_hash_drift_rejected(self):
        inputs = m.Inputs(ROOT)
        with self.assertRaises(ValueError): inputs.read(m.ORIGINAL_AUTHORED, '0'*64)

    def test_prepared_reproduction_exact(self):
        second = m.load_preparation(ROOT)[-1]
        self.assertEqual(m.json_bytes(second), m.json_bytes(self.prepared))

    def test_new_output_readback_and_reproduction(self):
        with tempfile.TemporaryDirectory() as directory:
            inputs = m.Inputs(directory); outputs = {'out/test.json': b'{"value":1}\n'}
            m.write_new_outputs(inputs, outputs)
            m.write_new_outputs(inputs, outputs, True)
            self.assertEqual((Path(directory)/'out/test.json').read_bytes(), outputs['out/test.json'])

    def test_existing_output_refused_without_partial_write(self):
        with tempfile.TemporaryDirectory() as directory:
            inputs = m.Inputs(directory); path = Path(directory)/'existing.json'; path.write_bytes(b'old')
            with self.assertRaises(FileExistsError):
                m.write_new_outputs(inputs, {'new.json':b'new', 'existing.json':b'changed'})
            self.assertEqual(path.read_bytes(), b'old')
            self.assertFalse((Path(directory)/'new.json').exists())

    def test_protected_input_and_product_extension_writes_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            inputs = m.Inputs(directory); path = Path(directory)/'old.json'; path.write_bytes(b'old'); inputs.read('old.json')
            with self.assertRaises(ValueError): m.write_new_outputs(inputs, {'old.json':b'changed'})
            with self.assertRaises(ValueError): m.write_new_outputs(inputs, {'strings.inf':b'resource'})

    def test_full_frozen_packages_reproducible_when_manifest_exists(self):
        if not (ROOT/m.MANIFEST).exists():
            self.skipTest('Manifest not frozen yet; rerun after freeze for exact package reproduction')
        first = m.build_packages(ROOT); second = m.build_packages(ROOT)
        self.assertEqual(first[1], second[1])
        self.assertEqual(len(first[1]), 9)
        for batch, context in first[2].items():
            self.assertEqual(context['mechanical_checks']['candidate_records'], m.SPECS[batch]['count'])
            self.assertEqual(context['all_three_batch_union']['mechanical_checks']['untouched_records'], 1005)
            for flag in m.FALSE_FLAGS: self.assertIs(context[flag], False)


if __name__ == '__main__':
    unittest.main(verbosity=2)
