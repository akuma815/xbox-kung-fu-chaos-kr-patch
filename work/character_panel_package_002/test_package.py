"""Mechanical package tests, not semantic translation review.

Mutation cases operate on copies or mocked reads, never source/game files.
"""
from pathlib import Path
import copy
import json
import tempfile
import unittest
from unittest.mock import patch
import serialize_package as p


class PackageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.out, cls.checks = p.build()
        cls.ctx = p.strict(cls.out[p.HERE / 'context.json'])
        cls.draft = p.strict(cls.out[p.HERE / 'draft.json'])
        cls.author = p.strict((p.ROOT / p.AUTH).read_bytes())
        cls.source_ctx = p.strict((p.ROOT / p.CONTEXT).read_bytes())
        cls.base = p.strict((p.ROOT / p.SOURCE).read_bytes())
        cls.raw = (p.ROOT / cls.base['source_path']).read_bytes()
        cls.rows = cls.base['records']

    def assert_read_mutation_rejected(self, target, change, expected):
        original = Path.read_bytes
        wanted = p.ROOT / target
        def read(path):
            raw = original(path)
            return change(raw) if path == wanted else raw
        with patch.object(Path, 'read_bytes', new=read):
            with self.assertRaisesRegex(ValueError, expected):
                p.build()

    def test_exact_authoring_and_notes(self):
        self.assertEqual(self.draft['entries'], self.author['entries'])
        self.assertEqual(self.draft['notes'], self.author['notes'])
        self.assertEqual(self.ctx['exact_authored_input'], self.author)
        for entry in self.ctx['entries']:
            self.assertEqual(entry['exact_authored_text'], self.author['entries'][entry['authored_entry_index']]['draft_text'])

    def test_package001_unchanged_and_exact_prose_lineage(self):
        for path, digest in p.PREVIOUS_PINS.items():
            self.assertEqual(p.sha((p.ROOT / path).read_bytes()), digest)
        previous = p.strict((p.ROOT / p.PREVIOUS / 'draft.json').read_bytes())
        self.assertEqual(previous['draft_id'], self.draft['draft_id'])
        self.assertEqual(previous['notes'], self.draft['notes'])
        self.assertEqual(previous['entries'], self.draft['entries'])
        for old, new in zip(previous['entries'], self.draft['entries']):
            self.assertEqual(old['draft_text'].encode('utf-8'), new['draft_text'].encode('utf-8'))
            self.assertEqual(old['draft_text'].encode('utf-16le'), new['draft_text'].encode('utf-16le'))

    def test_administrative_evidence_is_separate(self):
        evidence = self.ctx['administrative_evidence_binding']
        self.assertIs(evidence['snapshots_are_semantic_inputs'], False)
        self.assertIs(evidence['live_progress_files_read_by_reproduction'], False)
        self.assertIs(evidence['live_progress_files_pinned_by_reproduction'], False)
        self.assertIs(evidence['preservation_report_required_for_reproduction'], False)
        for path in p.LIVE_ADMIN:
            self.assertNotIn(path, p.PINS)
            self.assertNotIn(path, self.ctx['input_sha256'])
        self.assertNotIn(p.ADMIN_REPORT, self.ctx['input_sha256'])

    def test_simulated_live_progress_only_change_is_nonsemantic(self):
        original = Path.read_bytes
        administrative_paths = {p.ROOT / item for item in p.LIVE_ADMIN}
        modified = {path: original(path) + b'\nSimulated later progress update; no translation changes.\n'
                    for path in administrative_paths}
        def read(path):
            return modified[path] if path in modified else original(path)
        with patch.object(Path, 'read_bytes', new=read):
            for path in administrative_paths:
                self.assertNotEqual(path.read_bytes(), original(path))
            outputs, checks = p.build()
            p.check_existing(outputs)
        self.assertEqual(outputs, self.out)
        self.assertEqual(checks, self.checks)

    def test_live_progress_files_are_not_read_by_reproduction(self):
        original = Path.read_bytes
        administrative_paths = {p.ROOT / item for item in p.LIVE_ADMIN}
        def read(path):
            if path in administrative_paths:
                raise AssertionError('Live administrative file read during reproduction')
            return original(path)
        with patch.object(Path, 'read_bytes', new=read):
            outputs, checks = p.build()
            p.check_existing(outputs)
        self.assertEqual(outputs, self.out)
        self.assertEqual(checks, self.checks)

    def test_immutable_snapshot_drift_fails_evidence_integrity(self):
        manifest = p.strict((p.ROOT / p.ADMIN).read_bytes())
        target = manifest['files'][0]['snapshot_path']
        self.assert_read_mutation_rejected(target, lambda raw: raw + b'\n', 'Pinned input changed')

    def test_reject_original_xbe_drift(self):
        self.assert_read_mutation_rejected('extracted/disc/default.xbe',
            lambda raw: raw[:-1] + bytes([raw[-1] ^ 1]), 'Pinned input changed')

    def test_reject_canonical_text_drift(self):
        self.assert_read_mutation_rejected('workspace/text/translation/ko_strings.json',
            lambda raw: raw + b' ', 'Pinned input changed')

    def test_complete_context_preserved(self):
        self.assertEqual(self.ctx['exact_source_context'], self.source_ctx)
        self.assertEqual(self.ctx['complete_actor_units'], self.source_ctx['whole_units'])
        self.assertEqual(len(self.ctx['complete_actor_units']), 9)
        self.assertEqual(len(self.ctx['existing_name_context_references']), 18)

    def test_physical_and_authored_orders_distinct(self):
        expected_physical = [r['id'] for r in self.rows if r['id'] in p.EXPECTED_IDS]
        self.assertEqual([e['id'] for e in self.ctx['entries']], expected_physical)
        self.assertEqual(self.ctx['physical_source_order'], expected_physical)
        self.assertEqual(self.ctx['authored_order'], list(p.EXPECTED_IDS))
        self.assertEqual([e['id'] for e in self.draft['entries']], list(p.EXPECTED_IDS))
        self.assertNotEqual(expected_physical, list(p.EXPECTED_IDS))

    def test_full_noop_and_reparse(self):
        self.assertEqual(p.recompose(self.raw, self.rows, {}), self.raw)
        self.assertEqual(p.verify_reparse(self.raw, self.rows, {}), 1115)
        proposal = {e['id']: e['draft_text'] for e in self.author['entries']}
        candidate = p.recompose(self.raw, self.rows, proposal)
        self.assertEqual(p.verify_reparse(candidate, self.rows, proposal), 1094)
        self.assertEqual(p.sha(candidate), self.checks['simulation_sha256'])
        self.assertEqual(self.checks['total_source_records'], 1115)
        self.assertEqual(self.checks['untouched_source_records'], 1094)
        self.assertEqual(self.checks['protected_prefixes'], 18)
        self.assertFalse(self.checks['INF_emitted'])

    def test_exact_multilingual_source_spans(self):
        for entry in self.ctx['entries']:
            self.assertEqual(set(entry['same_disc_comparison']), {'en', 'fr', 'de'})
            for source in entry['same_disc_comparison'].values():
                raw = (p.ROOT / source['source_file']['path']).read_bytes()
                start, size = source['line_offset'], source['line_size']
                self.assertEqual(raw[start:start + size].hex(), source['raw_line_hex'])
                self.assertEqual(p.sha(raw[start:start + size]), source['raw_line_sha256'])

    def test_catalog_and_pending_scope_disjoint(self):
        ids = set(p.EXPECTED_IDS)
        catalog = p.strict((p.ROOT / p.CATALOG).read_bytes())
        self.assertEqual(len(catalog['records']), 573)
        self.assertFalse(ids.intersection(r['id'] for r in catalog['records']))
        for path, count in ((p.COMBAT, 16), (p.TRAINING, 58)):
            other = p.strict((p.ROOT / path).read_bytes())
            self.assertEqual(len(other['entries']), count)
            self.assertFalse(ids.intersection(e['id'] for e in other['entries']))

    def test_false_flags_at_every_new_level(self):
        for obj in [self.draft, self.ctx, self.checks, *self.ctx['entries']]:
            for key in p.FALSE_FLAGS:
                self.assertIs(obj[key], False)
        for entry in self.ctx['entries']:
            for key in p.FALSE_FLAGS:
                self.assertIs(entry['mechanical_checks'][key], False)
        self.assertEqual(self.ctx['independent_review_status'], 'pending')
        self.assertFalse(self.checks['independent_semantic_review'])

    def test_reject_partial_actor_unit(self):
        author = copy.deepcopy(self.author)
        author['entries'].pop(4)
        with self.assertRaisesRegex(ValueError, 'partial unit'):
            p.validate_authoring(author, self.source_ctx)

    def test_reject_duplicate_authored_id(self):
        author = copy.deepcopy(self.author)
        author['entries'][-1] = copy.deepcopy(author['entries'][-2])
        with self.assertRaisesRegex(ValueError, 'scope/order/duplicate'):
            p.validate_authoring(author, self.source_ctx)

    def test_reject_unknown_authored_id(self):
        author = copy.deepcopy(self.author)
        author['entries'][-1]['id'] = 'global_en:UNKNOWN'
        with self.assertRaises(ValueError):
            p.validate_authoring(author, self.source_ctx)

    def test_reject_reordered_authoring(self):
        author = copy.deepcopy(self.author)
        author['entries'][9], author['entries'][13] = author['entries'][13], author['entries'][9]
        with self.assertRaisesRegex(ValueError, 'scope/order/duplicate'):
            p.validate_authoring(author, self.source_ctx)

    def test_reject_corrected_structural_typo(self):
        author = copy.deepcopy(self.author)
        entry = next(e for e in author['entries'] if 'CAPTAIIN' in e['id'])
        entry['id'] = entry['id'].replace('CAPTAIIN', 'CAPTAIN')
        with self.assertRaises(ValueError):
            p.validate_authoring(author, self.source_ctx)

    def test_reject_partial_context_unit(self):
        ctx = copy.deepcopy(self.source_ctx)
        ctx['whole_units'][6]['name_style_special_keys'].pop()
        with self.assertRaisesRegex(ValueError, 'Whole-unit keys'):
            p.validate_units(ctx)

    def test_reject_changed_consumption_order(self):
        ctx = copy.deepcopy(self.source_ctx)
        ctx['whole_units'][0]['consumption_order'].reverse()
        with self.assertRaisesRegex(ValueError, 'consumption order'):
            p.validate_units(ctx)

    def test_reject_missing_comparison_language(self):
        ctx = copy.deepcopy(self.source_ctx)
        del ctx['whole_units'][0]['name_source_by_language']['de']
        with self.assertRaisesRegex(ValueError, 'comparison incomplete'):
            p.validate_units(ctx)

    def test_reject_authored_approval_escalation(self):
        for field in ('human_approval', 'selected_for_build'):
            author = copy.deepcopy(self.author)
            author[field] = True
            with self.assertRaises(ValueError):
                p.validate_authoring(author, self.source_ctx)

    def test_reject_lost_moved_repeated_or_changed_prefix(self):
        for target in ('body', 'body<0.9>', '<0.8>body', '<0.9><0.9>body', '<0.90>body'):
            with self.subTest(target=target), self.assertRaises(ValueError):
                p.check_text('<0.9>source', target)

    def test_reject_markup_in_label(self):
        for target in ('<0.9>body', 'body\\n', '{body}', '%body', 'body>'):
            with self.subTest(target=target), self.assertRaises(ValueError):
                p.check_text('label', target)

    def test_reject_raw_controls_quotes_numbers_and_surrogate(self):
        for target in ('a\nb', 'a\rb', 'a\x00b', 'a\tb', '"body"', 'body2', '\ud800'):
            with self.subTest(target=repr(target)), self.assertRaises((ValueError, UnicodeEncodeError)):
                p.check_text('source', target)

    def test_reject_trailing_or_nbsp_change(self):
        for source, target in (('source ', 'body'), ('source\xa0', 'body'), ('source', 'body ')):
            with self.subTest(target=target), self.assertRaises(ValueError):
                p.check_text(source, target)

    def test_reject_duplicate_or_nonfinite_json(self):
        for raw in ('{"id":1,"id":2}', '{"x":NaN}', '{"x":Infinity}'):
            with self.subTest(raw=raw), self.assertRaises(ValueError):
                p.strict(raw)

    def test_reject_baseline_reorder(self):
        base = copy.deepcopy(self.base)
        base['records'][0], base['records'][1] = base['records'][1], base['records'][0]
        with self.assertRaisesRegex(ValueError, 'identity/order'):
            p.validate_baseline(base, self.raw)

    def test_reject_overlapping_source_spans(self):
        rows = copy.deepcopy(self.rows)
        rows[1]['line_offset'] = rows[0]['line_offset']
        with self.assertRaisesRegex(ValueError, 'Overlapping'):
            p.recompose(self.raw, rows, {})

    def test_reject_untouched_row_mutation(self):
        mutated = bytearray(self.raw)
        row = self.rows[0]
        pos = row['line_offset'] + len(row['prefix'].encode('utf-16le'))
        mutated[pos] ^= 1
        with self.assertRaisesRegex(ValueError, 'Candidate prose'):
            p.verify_reparse(bytes(mutated), self.rows, {})

    def test_reject_missing_source_row(self):
        last = self.rows[-1]
        with self.assertRaisesRegex(ValueError, 'denominator'):
            p.verify_reparse(self.raw[:last['line_offset']], self.rows, {})

    def test_reject_unknown_proposal(self):
        with self.assertRaisesRegex(ValueError, 'Unknown proposal'):
            p.recompose(self.raw, self.rows, {'global_en:UNKNOWN': 'text'})

    def test_reject_source_byte_drift(self):
        self.assert_read_mutation_rejected(self.base['source_path'], lambda raw: raw[:-1] + bytes([raw[-1] ^ 1]), 'Pinned input changed')

    def test_reject_source_context_drift(self):
        self.assert_read_mutation_rejected(p.CONTEXT, lambda raw: raw + b' ', 'Pinned input changed')

    def test_reject_authored_prose_drift(self):
        def change(raw):
            obj = p.strict(raw)
            obj['entries'][0]['draft_text'] += '!'
            return p.encoded(obj)
        self.assert_read_mutation_rejected(p.AUTH, change, 'Pinned input changed')

    def test_reject_authored_note_drift(self):
        def change(raw):
            obj = p.strict(raw)
            obj['notes'].pop()
            return p.encoded(obj)
        self.assert_read_mutation_rejected(p.AUTH, change, 'Pinned input changed')

    def test_reject_code_drift_after_freeze(self):
        self.assert_read_mutation_rejected(p.SELF, lambda raw: raw + b'\n', 'Pinned input changed')

    def test_reject_dependency_source_drift(self):
        target = 'extracted/jam/global_en/fontstyle.txt'
        self.assert_read_mutation_rejected(target, lambda raw: raw + b' ', 'Pinned input changed')

    def test_no_overwrite_and_partial_output_refusal(self):
        with tempfile.TemporaryDirectory(prefix='kungfu_panel_serializer_test_') as temp:
            folder = Path(temp)
            existing = folder / 'context.json'
            existing.write_bytes(b'KEEP')
            output = {folder / 'draft.json': b'new', existing: b'replace', folder / 'README.md': b'new'}
            before = {f.name: f.read_bytes() for f in folder.iterdir()}
            with self.assertRaisesRegex(ValueError, 'Refusing existing'):
                p.write_new(output)
            self.assertEqual(before, {f.name: f.read_bytes() for f in folder.iterdir()})

    def test_no_game_output_names(self):
        with tempfile.TemporaryDirectory(prefix='kungfu_panel_serializer_test_') as temp:
            folder = Path(temp)
            with self.assertRaisesRegex(ValueError, 'Unexpected output set'):
                p.write_new({folder / 'strings.inf': b'not written'})
            self.assertEqual(list(folder.iterdir()), [])

    def test_existing_output_mutation_rejected(self):
        mutated = dict(self.out)
        path = p.HERE / 'draft.json'
        mutated[path] += b' '
        with self.assertRaisesRegex(ValueError, 'Regeneration differs'):
            p.check_existing(mutated)

    def test_freeze_cannot_be_overwritten(self):
        before = (p.ROOT / p.FREEZE).read_bytes()
        with self.assertRaisesRegex(ValueError, 'Refusing existing'):
            p.freeze_code()
        self.assertEqual((p.ROOT / p.FREEZE).read_bytes(), before)

    def test_exact_frozen_reproduction(self):
        p.check_existing(self.out)
        freeze = p.strict((p.ROOT / p.FREEZE).read_bytes())
        for path, expected in freeze['files'].items():
            self.assertEqual(p.sha((p.ROOT / path).read_bytes()), expected)
        self.assertEqual({x.name for x in self.out}, {'draft.json', 'context.json', 'README.md'})


if __name__ == '__main__':
    unittest.main(verbosity=2)
