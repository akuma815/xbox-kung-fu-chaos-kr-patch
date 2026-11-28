"""Frozen tests for exact training58 serialization; no source or asset writes."""
import copy
import json
from pathlib import Path
import tempfile
import unittest
import serialize_package as p


class PackageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.out, cls.checks = p.build()
        cls.ctx = json.loads(cls.out[p.HERE / 'context.json'])
        cls.draft = json.loads(cls.out[p.HERE / 'draft.json'])
        cls.authored = json.loads((p.ROOT / p.AUTH).read_bytes())
        cls.source = json.loads((p.ROOT / p.SOURCE).read_bytes())
        cls.historical_context = json.loads((p.ROOT / p.CONTEXT).read_bytes())
        cls.erratum = json.loads((p.ROOT / p.ERRATUM).read_bytes())
        from build_erratum import apply_erratum
        cls.context = apply_erratum(cls.historical_context, cls.erratum)
        from preflight_draft_text_001 import scan, recompose, verify_parse
        cls.scan, cls.recompose, cls.verify_parse = staticmethod(scan), staticmethod(recompose), staticmethod(verify_parse)

    def test_exact_authoring_and_history(self):
        self.assertEqual(self.draft['entries'], self.authored['entries'])
        self.assertEqual(self.ctx['exact_authored_input'], self.authored)
        self.assertEqual(len(self.draft['entries']), 58)
        self.assertEqual(p.sha((p.ROOT / p.OLD_AUTH).read_bytes()), p.PINS[p.OLD_AUTH])

    def test_complete_exact_context(self):
        self.assertEqual(self.ctx['corrected_source_context'], self.context)
        self.assertEqual(len(self.ctx['complete_training_units']), 15)
        self.assertEqual(len(self.ctx['complete_nc_nodes']), 4)
        self.assertEqual(len(self.context['records']), 200)
        self.assertIsNone(self.context['consumer_contracts']['nc_unlock_success']['font'])

    def test_required_source_correction(self):
        self.assertEqual(self.ctx['exact_source_erratum'], self.erratum)
        self.assertEqual(self.ctx['required_context_correction']['sha256'], p.PINS[p.ERRATUM])
        self.assertEqual(self.context['training_units'], self.historical_context['training_units'])
        self.assertEqual(self.context['authoring_scope'], self.historical_context['authoring_scope'])
        proposals = {r['id']: r['draft_text'] for r in self.draft['entries']}
        with self.assertRaisesRegex(ValueError, 'five-taunt'):
            p.validate_units(self.historical_context, proposals, self.source['records'])

    def test_protected_counters_and_full_roundtrip(self):
        self.assertEqual(self.checks['untouched_source_records'], 1057)
        self.assertEqual(self.checks['total_source_records'], 1115)
        self.assertTrue(self.checks['no_op_exact_roundtrip'])
        self.assertEqual((self.checks['controls'], self.checks['internal_ascii_quotes'], self.checks['nbsp_count']), (175, 6, 2))
        self.assertFalse(self.checks['INF_emitted'])

    def test_all_multilingual_raw_sources(self):
        for row in self.context['records']:
            self.assertEqual(set(row['languages']), {'en', 'fr', 'de'})
            for source in row['languages'].values():
                if source['presence'] == 'missing_named_key':
                    self.assertEqual(set(source), {'key', 'presence'})
                    continue
                raw = (p.ROOT / source['source_path']).read_bytes()
                self.assertEqual(raw[source['line_offset']:source['line_offset'] + source['line_size']].hex(), source['raw_line_hex'])
        self.assertEqual(len(self.ctx['multilingual_absence_checks']), 33)

    def test_source_order_and_unique_identity(self):
        ids = [r['id'] for r in self.ctx['entries']]
        self.assertEqual(ids, [r['id'] for r in self.source['records'] if r['id'] in ids])
        self.assertEqual(len(ids), len(set(ids)))

    def test_current_references_and_no_overlap(self):
        refs = {r['id'] for r in self.ctx['current_context_references']}
        self.assertTrue({'global_en:' + key for key in self.context['authoring_scope']['existing_catalog_support_only']} <= refs)
        self.assertTrue({'global_en:' + key for key in p.EXTRA_REFERENCE_KEYS} <= refs)
        self.assertFalse(refs & {r['id'] for r in self.draft['entries']})
        self.assertEqual(len(self.ctx['exact_lock_title_references']), 4)
        self.assertEqual(self.ctx['separate_combat_draft_binding']['overlapping_authored_ids'], 0)

    def test_frozen_code_bindings(self):
        freeze = json.loads((p.ROOT / p.FREEZE).read_bytes())
        self.assertEqual(set(freeze['code_sha256']), set(p.CODE_FILES))
        for path, digest in freeze['code_sha256'].items():
            self.assertEqual(p.sha((p.ROOT / path).read_bytes()), digest)

    def test_no_approval_build_distribution_runtime(self):
        for doc in [self.ctx, self.draft] + self.ctx['entries']:
            for field in p.FALSE_FLAGS:
                self.assertIs(doc[field], False)
        self.assertEqual(self.ctx['independent_review'], 'pending')

    def test_reject_control_change(self):
        with self.assertRaisesRegex(ValueError, 'Control'):
            p.check_text('a\\nb', 'ab', self.scan)

    def test_reject_token_moved_across_row(self):
        with self.assertRaisesRegex(ValueError, 'Control'):
            p.check_text('a\\f\\nb', 'a\\nb\\f', self.scan)

    def test_reject_quote_loss(self):
        with self.assertRaisesRegex(ValueError, 'quote'):
            p.check_text('"a"', 'a', self.scan)

    def test_reject_quote_row_change(self):
        with self.assertRaisesRegex(ValueError, 'quote row'):
            p.check_text('"a"\\nb', 'a\\n"b"', self.scan)

    def test_reject_trailing_space_loss(self):
        with self.assertRaisesRegex(ValueError, 'Trailing'):
            p.check_text('a \\nb', 'a\\nb', self.scan)

    def test_reject_number_change(self):
        with self.assertRaisesRegex(ValueError, 'Decimal'):
            p.check_text('3', '5', self.scan)

    def test_reject_nbsp_loss_or_move(self):
        for draft in ['a b\\nc', 'ab\\nc\xa0']:
            with self.assertRaisesRegex(ValueError, 'NBSP'):
                p.check_text('a\xa0b\\nc', draft, self.scan)

    def test_reject_blank_row_loss(self):
        with self.assertRaises(ValueError):
            p.check_text('a\\n\\nb', 'a\\nx\\nb', self.scan)

    def test_reject_physical_control_and_unknown_escape(self):
        for draft in ['a\n', 'a\x00', 'a\t']:
            with self.assertRaises(ValueError):
                p.check_text('a', draft, self.scan)
        with self.assertRaises(ValueError):
            p.check_text('a\\q', 'a\\q', self.scan)

    def test_reject_duplicate_json(self):
        with self.assertRaisesRegex(ValueError, 'Duplicate'):
            p.strict('{"id":1,"id":2}')

    def test_reject_partial_authoring_unit(self):
        proposals = {r['id']: r['draft_text'] for r in self.draft['entries']}
        del proposals['global_en:IDS_FAIL_COMBAT_COUNT_TRAIN']
        with self.assertRaisesRegex(ValueError, 'scope'):
            p.validate_units(self.context, proposals, self.source['records'])

    def test_reject_reordered_source(self):
        proposals = {r['id']: r['draft_text'] for r in self.draft['entries']}
        with self.assertRaisesRegex(ValueError, 'order'):
            p.validate_units(self.context, proposals, list(reversed(self.source['records'])))

    def test_reject_partial_source_unit(self):
        proposals = {r['id']: r['draft_text'] for r in self.draft['entries']}
        ctx = copy.deepcopy(self.context)
        ctx['training_units'][3]['sequence'].pop()
        with self.assertRaisesRegex(ValueError, 'Partial'):
            p.validate_units(ctx, proposals, self.source['records'])
        ctx = copy.deepcopy(self.context)
        ctx['nc_training_units'][0]['roles'].pop('unlock_success')
        with self.assertRaisesRegex(ValueError, 'Partial'):
            p.validate_units(ctx, proposals, self.source['records'])

    def test_reject_source_drift(self):
        with tempfile.TemporaryDirectory(prefix='training58-test-') as folder:
            root = Path(folder)
            (root / 'source').write_bytes(b'original')
            digest = p.sha(b'original')
            self.assertEqual(p.pinned_read(root, 'source', digest), b'original')
            (root / 'source').write_bytes(b'changed')
            with self.assertRaisesRegex(ValueError, 'Pinned input changed'):
                p.pinned_read(root, 'source', digest)

    def test_reject_no_overwrite_and_partial_output_set(self):
        with tempfile.TemporaryDirectory(prefix='training58-test-') as folder:
            a, b = Path(folder) / 'draft.json', Path(folder) / 'context.json'
            b.write_bytes(b'existing')
            with self.assertRaisesRegex(ValueError, 'Refusing existing'):
                p.write_new({a: b'new', b: b'new'})
            self.assertFalse(a.exists())
            self.assertEqual(b.read_bytes(), b'existing')

    def test_write_and_readback_then_reject_repeat(self):
        with tempfile.TemporaryDirectory(prefix='training58-test-') as folder:
            outputs = {Path(folder) / 'draft.json': b'{}\n', Path(folder) / 'context.json': b'{}\n'}
            p.write_new(outputs)
            p.check_existing(outputs)
            with self.assertRaisesRegex(ValueError, 'Refusing existing'):
                p.write_new(outputs)

    def test_reject_output_drift(self):
        with tempfile.TemporaryDirectory(prefix='training58-test-') as folder:
            path = Path(folder) / 'draft.json'
            path.write_bytes(b'changed')
            with self.assertRaisesRegex(ValueError, 'Regeneration differs'):
                p.check_existing({path: b'expected'})

    def test_reject_unselected_byte_mutation(self):
        source = self.source
        raw = (p.ROOT / source['source_path']).read_bytes()
        simulation, plan = self.recompose(raw, source['records'], {})
        changed = bytearray(simulation)
        changed[source['records'][0]['line_offset']] ^= 1
        with self.assertRaises(ValueError):
            self.verify_parse(bytes(changed), source['records'], {}, plan)

    def test_deterministic_reproduction(self):
        again, checks = p.build()
        self.assertEqual(again, self.out)
        self.assertEqual(checks, self.checks)
        if any(path.exists() for path in self.out):
            p.check_existing(self.out)


if __name__ == '__main__':
    unittest.main(verbosity=2)
