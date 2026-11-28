"""Focused, file-only regressions for current244 demand. Run with python -B."""
from pathlib import Path
import collections
import copy
import importlib.util
import json
import re
import struct
import unittest

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location('demand008', ROOT / 'workspace/scripts/analyze_ui_font_requirements_008.py')
audit008 = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(audit008)


class CurrentDemandTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = audit008.audit()
        cls.entries = {e['id']: e for e in cls.report['entries']}
        cls.catalog = json.loads((ROOT / audit008.CATALOG).read_bytes())
        cls.old = json.loads((ROOT / audit008.OLD).read_bytes())
        cls.before = {p: audit008.sha((ROOT / p).read_bytes()) for p in cls.report['source_hashes']}

    @classmethod
    def tearDownClass(cls):
        audit008.recheck_inputs(cls.before)

    def test_current_catalog_exact_membership_and_text(self):
        self.assertEqual(len(self.entries), 244)
        self.assertEqual(set(self.entries), {e['id'] for e in self.catalog['records']})
        for row in self.catalog['records']:
            draft = json.loads((ROOT / row['draft_path']).read_bytes())
            chosen = next(e for e in draft['entries'] if e['id'] == row['id'])
            actual = self.entries[row['id']]
            self.assertEqual(actual['draft_text'], chosen['draft_text'])
            self.assertEqual(actual['wording_id'], row['wording_id'])

    def test_superseded14_are_not_double_counted(self):
        lineage = self.report['supersession']
        self.assertEqual((lineage['replaced_count'], lineage['changed_text_count'], lineage['new_count'],
                          lineage['current_name_count']), (14, 8, 4, 18))
        current_words = {e['wording_id'] for e in self.entries.values()}
        self.assertFalse(current_words.intersection(lineage['historical_wordings_excluded']))
        self.assertEqual(sum(e['draft_path'] == audit008.NAMES for e in self.entries.values()), 18)
        self.assertEqual(sum('character_training_names_draft_001.json' in e['draft_path']
                             for e in self.entries.values()), 8)
        self.assertTrue(self.report['excluded_biography_logical_units'])

    def test_independent_source_control_and_repertoire_calculation(self):
        source = json.loads((ROOT / 'workspace/text/source/global_en_strings.json').read_bytes())
        source = {e['id']: e['raw_value'] for e in source['records']}
        total = set()
        for e in self.entries.values():
            raw = e['draft_text']
            # Independent parser from the generator: remove only whole leading prefix
            # and exact two-unit command pairs, never every matching ASCII character.
            controls = re.findall(r'<[0-9]+\.[0-9]+>|\\.', raw)
            self.assertEqual(controls, re.findall(r'<[0-9]+\.[0-9]+>|\\.', source[e['id']]))
            self.assertEqual(controls, [c['token'] for c in e['controls']])
            cleaned = re.sub(r'^<0\.[789]>', '', raw)
            for token in ('\\n', '\\a', '\\b', '\\f', '\\h'):
                cleaned = cleaned.replace(token, '')
            self.assertNotIn('\\', cleaned)
            self.assertNotIn('<', cleaned)
            expected = set(cleaned)
            self.assertEqual(set(e['rendered_glyph_repertoire']['characters']), expected)
            total |= expected
        self.assertEqual(len(total), 351)
        self.assertEqual(sum(0xAC00 <= ord(c) <= 0xD7A3 for c in total), 328)
        self.assertEqual(set(self.report['rendered_union']['characters']), total)

    def test_formatted_titles_have_two_conditional_ornate_routes(self):
        title = self.report['formatted_training_title_evidence']
        self.assertEqual(title['sha256'], '5f0f65b90f58783dca877a12dfe9424617f6872e640e1ffcae2a39fe98550e6c')
        for i, unlock, level in ((1, 92, 1), (2, 95, 5), (3, 94, 9), (4, 93, 14)):
            e = self.entries[f'global_en:IDS_NC_TRAIN_{i}_TITLE']
            self.assertEqual(e['required_font_families'], ['FONT_ORNATE'])
            self.assertEqual(e['initial_control_disable_flag'], 0)
            self.assertEqual({r['style_index'] for r in e['references']}, {14, 39})
            self.assertTrue(all(r['conditional'] and r['unresolved'] for r in e['references']))
            routes = {r['kind']: r for r in e['references']}
            self.assertEqual(routes['unlock_record']['record_index'], unlock)
            self.assertEqual(routes['level_list_record']['record_index'], level)
            self.assertEqual([c['token'] for c in e['controls']], ['<0.9>', '\\n', '\\n'])
            self.assertFalse(set('<>\\09.n').intersection(e['rendered_glyph_repertoire']['characters']))

    def test_new_name_routes_and_enum_exclusions(self):
        for suffix in ('CAPTAIN', 'XUITAN'):
            full = self.entries['global_en:PLAYER_' + suffix]
            short = self.entries['global_en:IDS_PLAYER_' + suffix + '_SHORT']
            self.assertEqual(len(full['references']), 1)
            self.assertEqual(full['references'][0]['style_indices'], [0])
            self.assertEqual(len(short['references']), 20)
            self.assertTrue(all(r['style_indices'] == [8] and r['conditional'] for r in short['references']))
        self.assertEqual(self.report['excluded_gamevalue_enum_reference_count'], 180)
        self.assertEqual(self.report['new_name_direct_fes_references'], {'title': 2, 'cursortext': 40})
        self.assertFalse(any(r.get('attribute') == 'gamevalue' for e in self.entries.values()
                             for r in e['references']))

    def test_per_font_independent_membership_and_missing_counts(self):
        expected = {'FONT_ORNATE': (135, 183, 177, 34), 'FONT_SIMPLE': (103, 276, 264, 5),
                    'FONT_SYSTEM': (6, 90, 78, 0), 'FONT_NUMBER': (0, 0, 0, 0)}
        missing_union = set()
        for family, counts in expected.items():
            f = self.report['per_font_requirements'][family]
            rows = [e for e in self.entries.values() if family in e['required_font_families']]
            chars = set(''.join(e['rendered_glyph_repertoire']['characters'] for e in rows))
            raw = (ROOT / f['current_asset']['path']).read_bytes()
            size = int.from_bytes(raw[24:28], 'little')
            supplied = {chr(int.from_bytes(raw[o + 22:o + 24], 'little'))
                        for o in range(52, 28 + size * 24, 24)}
            gap = chars - supplied
            self.assertEqual((len(rows), len(chars), sum(0xAC00 <= ord(c) <= 0xD7A3 for c in chars), len(gap)), counts)
            self.assertEqual(set(f['missing_from_current']['characters']), gap)
            missing_union |= gap
        self.assertEqual(len(missing_union), 39)
        self.assertEqual(set(self.report['current_missing_union']['characters']), missing_union)

    def test_capacity_is_geometry_not_mutation(self):
        expected = {'FONT_ORNATE': (252, 143, 109, 34, 75), 'FONT_SIMPLE': (675, 261, 414, 5, 409),
                    'FONT_SYSTEM': (225, 78, 147, 0, 147)}
        for family, values in expected.items():
            p = self.report['capacity_profiles'][family]
            self.assertEqual(tuple(p[k] for k in ('append_capacity', 'current_used_append_cells',
                'current_free_append_cells', 'missing_current244_codepoints', 'free_after_current244_addition')), values)
            self.assertTrue(p['geometric_only'])
            self.assertFalse(p['actual_font_changed'])

    def test_token_validation_rejects_unknown_moved_and_missing_tokens(self):
        bad = [('x\\z', [{'token': '\\z'}]), ('x<0.9>', [{'token': '<0.9>'}]),
               ('x\\n', []), ('x\\n', [{'token': '\\n', 'offset': 0}]), ('<0.9>x', [])]
        for text, controls in bad:
            with self.subTest(text=text, controls=controls), self.assertRaises(AssertionError):
                audit008.glyph_text(text, controls)
        self.assertEqual(audit008.glyph_text('banana\\n9.0', [{'token': '\\n'}]), 'banana9.0')

    def test_fallback_record_is_not_explicit_coverage(self):
        raw = bytearray(28 + 2 * 24)
        struct.pack_into('<I', raw, 24, 2)
        struct.pack_into('<H', raw, 28 + 22, ord('Z'))
        struct.pack_into('<H', raw, 52 + 22, ord('A'))
        self.assertEqual(audit008.supplied_codes(raw), {'A'})

    def test_existing_wording_evidence_remains_unchanged(self):
        replaced = set(self.report['supersession']['replaced_ids'])
        for old in self.old['entries']:
            new = self.entries[old['id']]
            if old['id'] not in replaced:
                self.assertEqual(new['draft_text'], old['draft_text'])
                self.assertEqual(new['rendered_glyph_repertoire'], old['rendered_glyph_repertoire'])
            if not old['id'].startswith('global_en:IDS_NC_TRAIN_'):
                self.assertEqual(new['references'], old['references'])
                self.assertEqual(new['required_font_families'], old['required_font_families'])
                self.assertEqual(new['controls'], old['controls'])

    def test_approval_build_and_runtime_not_promoted(self):
        r = self.report
        for key in ('runtime_verified', 'design_approved', 'game_operation_pass', 'font_changed', 'iso_changed'):
            self.assertIs(r[key], False)
        self.assertEqual((r['human_approval_count'], r['current_font_draft_count'], r['selected_by_existing_development_catalog']), (0, 170, 63))
        self.assertTrue(all(not e['human_approved'] and not e['runtime_verified'] for e in self.entries.values()))

    def test_published_outputs_exact_if_present(self):
        paths = [ROOT / audit008.JSON_OUT, ROOT / audit008.MD_OUT]
        if not any(p.exists() for p in paths):
            self.skipTest('Initial publication not yet created.')
        self.assertTrue(all(p.exists() for p in paths))
        for path, raw in zip(paths, audit008.encoded_outputs(self.report)):
            self.assertEqual(path.read_bytes(), raw)


if __name__ == '__main__':
    unittest.main(verbosity=2)
