"""Focused regressions for source-safe append and memory-only checkpoint output."""
import copy
import json
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'workspace/scripts'))
from draft_checkpoint import (Inputs, append_reviewed, enrich_record, historical_pins,
    json_bytes, load_current, memory_preflight, review_binding, sha, unique_index,
    validate_baseline, verify_reviewed_entry, write_new_outputs)
from preflight_draft_text_001 import validate, recompose, verify_parse
from publish_draft_checkpoint_009 import PREVIOUS, DRAFT, CONTEXT, REVIEW, PINS


class CheckpointAppend(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inputs = Inputs(ROOT)
        cls.previous, pins = historical_pins(cls.inputs, PREVIOUS, PINS[PREVIOUS])
        cls.baseline = cls.inputs.document('workspace/text/source/global_en_strings.json', cls.previous['source_baseline_sha256'])
        cls.raw = cls.inputs.read(cls.baseline['source_path'], cls.baseline['source_sha256'])
        cls.rows = validate_baseline(cls.baseline, cls.raw)
        cls.old = load_current(cls.inputs, cls.previous, pins, cls.rows, cls.previous['source_baseline_sha256'])
        cls.draft = cls.inputs.document(DRAFT, PINS[DRAFT])
        cls.context = cls.inputs.document(CONTEXT, PINS[CONTEXT])
        cls.review = cls.inputs.document(REVIEW, PINS[REVIEW])
        cls.prior = cls.inputs.document(cls.draft['previous_draft'], cls.draft['previous_draft_sha256'])

    def append(self, **changes):
        args = dict(current=self.old, rows=self.rows, draft=self.draft, draft_path=DRAFT,
                    draft_sha=PINS[DRAFT], context=self.context, review=self.review,
                    review_path=REVIEW, review_sha=PINS[REVIEW], prior_draft=self.prior)
        args.update(changes)
        return append_reviewed(**args)

    def test_current372_exact_scope(self):
        current, lineage = self.append()
        self.assertEqual(len(current), 372)
        self.assertEqual(len(lineage), 54)
        self.assertEqual(sum(item['text_changed'] for item in lineage), 2)
        self.assertEqual(len(self.old), 318)

    def test_prior318_unchanged(self):
        current, _ = self.append()
        for identity, record in self.old.items():
            self.assertEqual(current[identity], record)

    def test_current_names002_not_double_counted(self):
        current, _ = self.append()
        for item in self.previous['explicit_draft_replacements']:
            self.assertEqual(current[item['id']]['wording_id'], item['current_wording_id'])
            self.assertEqual(current[item['id']]['draft_text'], item['current_text'])
        self.assertEqual(len(self.previous['explicit_draft_replacements']), 14)

    def test_miniseries001_historical_only(self):
        current, lineage = self.append()
        self.assertEqual(sum(record['draft_path'] == DRAFT for record in current.values()), 54)
        self.assertFalse(any(record['draft_path'] == self.draft['previous_draft'] for record in current.values()))
        self.assertTrue(all(not item['prior_in_primary_catalog'] for item in lineage))

    def test_exact_source_wordings(self):
        current, _ = self.append()
        for row in self.rows:
            if row['id'] in current:
                self.assertEqual(current[row['id']]['source_text'], row['raw_value'])
                self.assertEqual(current[row['id']]['source_line_sha256'], sha(bytes.fromhex(row['raw_line_hex'])))

    def test_duplicate_draft_id_fails(self):
        draft = copy.deepcopy(self.draft)
        draft['entries'].append(draft['entries'][0])
        with self.assertRaises(ValueError): self.append(draft=draft)

    def test_overlap_fails(self):
        current, _ = self.append()
        with self.assertRaises(ValueError): self.append(current=current)

    def test_context_source_text_mutation_fails(self):
        context = copy.deepcopy(self.context)
        context['entries'][0]['source_record']['raw_value'] += ' '
        with self.assertRaises(ValueError): self.append(context=context)

    def test_context_raw_byte_mutation_fails(self):
        context = copy.deepcopy(self.context)
        context['entries'][0]['source_record']['raw_line_hex'] = '0000'
        with self.assertRaises(ValueError): self.append(context=context)

    def test_context_hash_mutation_fails(self):
        context = copy.deepcopy(self.context)
        context['entries'][0]['source_line_sha256'] = '0' * 64
        with self.assertRaises(ValueError): self.append(context=context)

    def test_context_controls_mutation_fails(self):
        context = copy.deepcopy(self.context)
        context['entries'][0]['protected_controls'] = []
        with self.assertRaises(ValueError): self.append(context=context)

    def test_lineage_mutation_fails(self):
        draft = copy.deepcopy(self.draft)
        draft['entries'][0]['supersedes_unapproved_wording_id'] = 'wrong'
        with self.assertRaises(ValueError): self.append(draft=draft)

    def test_lineage_catalog_mutation_fails(self):
        draft = copy.deepcopy(self.draft)
        draft['explicit_supersession_for_future_draft_catalog'][0]['new_wording_id'] = 'wrong'
        with self.assertRaises(ValueError): self.append(draft=draft)

    def test_review_scope_mutation_fails(self):
        review = copy.deepcopy(self.review)
        review['entries'].pop()
        with self.assertRaises(ValueError): self.append(review=review)

    def test_duplicate_review_id_fails(self):
        review = copy.deepcopy(self.review)
        review['entries'].append(review['entries'][0])
        with self.assertRaises(ValueError): self.append(review=review)

    def test_review_wording_mutation_fails(self):
        review = copy.deepcopy(self.review)
        review['entries'][0]['draft_text'] += 'changed'
        with self.assertRaises(ValueError): self.append(review=review)

    def test_review_lineage_mutation_fails(self):
        review = copy.deepcopy(self.review)
        review['entries'][0]['lineage_check']['prior_wording_id'] = 'wrong'
        with self.assertRaises(ValueError): self.append(review=review)

    def test_unbound_review_fails(self):
        with self.assertRaises(ValueError):
            review_binding({'entries': self.draft['entries']}, DRAFT, PINS[DRAFT], self.draft)

    def test_release_eligibility_fails(self):
        draft = copy.deepcopy(self.draft)
        draft['distribution_eligible'] = True
        with self.assertRaises(ValueError): self.append(draft=draft)

    def test_approval_fails(self):
        draft = copy.deepcopy(self.draft)
        draft['human_approval'] = 'approved'
        with self.assertRaises(ValueError): self.append(draft=draft)

    def test_product_selection_fails(self):
        draft = copy.deepcopy(self.draft)
        draft['selected_for_build'] = True
        with self.assertRaises(ValueError): self.append(draft=draft)

    def test_memory_preflight_372_743_111(self):
        current, _ = self.append()
        records = [current[row['id']] for row in self.rows if row['id'] in current]
        report = memory_preflight(self.raw, self.rows, records, 111)
        self.assertEqual((report['proposal_records'], report['untouched_records'], report['protected_token_count']), (372, 743, 111))
        self.assertTrue(report['no_op_exact_roundtrip'])
        self.assertFalse(report['simulated_INF_saved'])
        self.assertFalse(report['human_approval'])

    def test_wrong_token_denominator_fails(self):
        current, _ = self.append()
        with self.assertRaises(ValueError): memory_preflight(self.raw, self.rows, list(current.values()), 110)

    def test_numeric_mutation_fails(self):
        with self.assertRaises(ValueError): validate('Get 3 Stars', 'Get 5 Stars')

    def test_trailing_space_mutation_fails(self):
        with self.assertRaises(ValueError): validate('Source ', 'Target')

    def test_literal_newline_not_raw_lf(self):
        with self.assertRaises(ValueError): validate(r'Title\n(EASY)', 'Title\n(EASY)')

    def test_shao2_internal_space_preserved(self):
        current, _ = self.append()
        record = current['global_en:IDS_VARIETY_SHAO_TITLE_2']
        self.assertTrue(record['source_text'].endswith(' )'))
        self.assertTrue(record['draft_text'].endswith(' )'))

    def test_source_range_overlap_fails(self):
        rows = copy.deepcopy(self.rows)
        rows[1]['line_offset'] = rows[0]['line_offset']
        with self.assertRaises(ValueError): validate_baseline(self.baseline | {'records': rows}, self.raw)

    def test_source_hash_mutation_fails(self):
        with self.assertRaises(ValueError): validate_baseline(self.baseline, self.raw[:-2])

    def test_source_order_mutation_fails(self):
        previous = copy.deepcopy(self.previous)
        previous['records'][0:2] = previous['records'][1::-1]
        with self.assertRaises(ValueError):
            load_current(self.inputs, previous, self.inputs.hashes, self.rows, previous['source_baseline_sha256'])

    def test_reparse_framing_mutation_fails(self):
        blob, plan = recompose(self.raw, self.rows, {})
        altered = blob.replace(' = "'.encode('utf-16le'), '  ="'.encode('utf-16le'), 1)
        with self.assertRaises(ValueError): verify_parse(altered, self.rows, {}, plan)


class CheckpointPublication(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='checkpoint009_test_', dir=ROOT / 'work')
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.inputs = Inputs(self.root)

    def test_path_escape_fails(self):
        with self.assertRaises(ValueError): self.inputs.path('../outside.json')

    def test_bad_hash_fails(self):
        (self.root / 'input.json').write_bytes(b'{}')
        with self.assertRaises(ValueError): self.inputs.read('input.json', '0' * 64)

    def test_changed_input_fails_before_write(self):
        path = self.root / 'input.json'
        path.write_bytes(b'{}'); self.inputs.read('input.json'); path.write_bytes(b'[]')
        with self.assertRaises(ValueError): write_new_outputs(self.inputs, {'new.json': b'{}'})
        self.assertFalse((self.root / 'new.json').exists())

    def test_game_output_rejected(self):
        with self.assertRaises(ValueError): write_new_outputs(self.inputs, {'strings.inf': b'no'})
        self.assertFalse((self.root / 'strings.inf').exists())

    def test_input_output_overlap_rejected(self):
        (self.root / 'input.json').write_bytes(b'{}'); self.inputs.read('input.json')
        with self.assertRaises(ValueError): write_new_outputs(self.inputs, {'input.json': b'new'})

    def test_existing_output_rejected_before_any_write(self):
        (self.root / 'old.md').write_bytes(b'preserved')
        with self.assertRaises(FileExistsError):
            write_new_outputs(self.inputs, {'new.json': b'{}', 'old.md': b'overwrite'})
        self.assertFalse((self.root / 'new.json').exists())
        self.assertEqual((self.root / 'old.md').read_bytes(), b'preserved')

    def test_report_publication_and_check_existing(self):
        output = {'reports/check.json': json_bytes({'status': 'PASS'})}
        hashes = write_new_outputs(self.inputs, output)
        self.assertEqual(hashes['reports/check.json'], sha(output['reports/check.json']))
        self.assertEqual(write_new_outputs(self.inputs, output, check_existing=True), hashes)

    def test_check_existing_mismatch_fails(self):
        (self.root / 'old.json').write_bytes(b'{}')
        with self.assertRaises(ValueError): write_new_outputs(self.inputs, {'old.json': b'[]'}, check_existing=True)
        self.assertEqual((self.root / 'old.json').read_bytes(), b'{}')

    def test_source_region_hash(self):
        (self.root / 'source.bin').write_bytes(b'headMEMBERtail')
        self.inputs.region('member', 'source.bin', 4, 6, sha(b'MEMBER'))
        self.inputs.verify()
        with self.assertRaises(ValueError): self.inputs.region('wrong', 'source.bin', 3, 6, sha(b'MEMBER'))


if __name__ == '__main__':
    unittest.main()
