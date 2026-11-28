"""File-only regression checks for the complete level instruction evidence set."""
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import unittest

ROOT=Path(__file__).resolve().parents[2]
SCRIPT=ROOT/'workspace/scripts/analyze_level_instruction_context_001.py'
spec=importlib.util.spec_from_file_location('level_context',SCRIPT)
mod=importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)


class LevelInstructionContextTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data=mod.build()
        cls.units=cls.data['functional_units']
        cls.rows={r['id']:r for r in cls.data['records']}

    def test_exact_scope_and_title_join(self):
        source=json.loads((ROOT/'workspace/text/source/global_en_strings.json').read_text(encoding='utf-8-sig'))
        expected={r['id'] for r in source['records'] if r['key'].startswith(('IDS_INSTRUCT_LEVEL_','IDS_INSTRUCT_NC_'))}
        self.assertEqual(expected,set(self.data['primary_instruction_ids']))
        self.assertEqual((23,37,88,46),(len(self.units),len(expected),len(self.data['primary_description_ids']),sum(len(u['title_candidates']) for u in self.units)))

    def test_all_utf16_rows_reconstruct_and_match_source(self):
        for entry in self.rows.values():
            for r in [entry['source_record'],*entry['same_disc_comparison'].values()]:
                raw=bytes.fromhex(r['raw_line_hex'])
                self.assertEqual(raw,(r['prefix']+r['raw_value']+r['suffix']).encode('utf-16le'))
                original=(ROOT/r['source_path']).read_bytes()
                self.assertEqual(raw,original[r['line_offset']:r['line_offset']+r['line_size']])
                self.assertEqual(hashlib.sha256(raw).hexdigest(),r['raw_line_sha256'])
                self.assertEqual([m[0] for m in re.finditer(r'\\.',r['raw_value'])],[c['token'] for c in r['controls_in_source_order']])

    def test_closing_shares_exact_ordinary_instruction_and_hard_thresholds(self):
        closing=[u for u in self.units if u['closing_scene_threshold_comparison']]
        self.assertEqual(len(closing),6)
        for u in closing:
            self.assertEqual(u['record_ids']['ordinary_instruction'],u['record_ids']['ninja_instruction'])
            candidates=u['closing_scene_threshold_comparison']['templates']
            matching=[c for c in candidates if c['matches_source_instruction_3_and_5']]
            self.assertEqual(len(matching),1)
            self.assertTrue(matching[0]['config'].endswith('_Hard'))

    def test_missing_empty_and_null_are_distinct(self):
        self.assertIn('IDS_INSTRUCT_LEVEL_WAREHOUSE_CS',self.data['missing_table_source_keys'])
        self.assertIn('LOCK_LEVEL_SURVIVAL1',self.data['missing_table_source_keys'])
        self.assertNotIn('global_en:IDS_INSTRUCT_LEVEL_WAREHOUSE_CS',self.rows)
        empties=[r['id'] for r in self.rows.values() if r['source_record']['empty_value']]
        self.assertEqual(len(empties),4)
        states={p['pointer_state'] for rows in self.data['pointer_tables'].values() for p in rows}
        self.assertEqual(states,{'named_cstring','empty_cstring','null'})

    def test_warehouse_asset_mapping_and_gates_not_swapped(self):
        u={u['id']:u for u in self.units}
        self.assertEqual(u['level-unit:WAREHOUSE_MAIN']['asset'],'dojo_deleted_scene')
        self.assertEqual(u['level-unit:WAREHOUSE_DELETED']['asset'],'warehouse')
        main=self.rows['global_en:IDS_INSTRUCT_NC_WAREHOUSE_MF']['source_record']['raw_value']
        gate=self.rows['global_en:LOCK_LEVEL_7_DELETED']['source_record']['raw_value']
        final=self.rows['global_en:IDS_INSTRUCT_NC_WAREHOUSE_DS']['source_record']['raw_value']
        self.assertIn('4 Stars',main)
        self.assertIn('5 Stars',gate)
        self.assertIn('5 Stars',final)

    def test_no_miniseries_configuration_leak(self):
        self.assertEqual(len(self.data['configuration_blocks']),32)
        for c in self.data['configuration_blocks']:
            self.assertNotIn('Variety',c['type'])
            self.assertNotIn('Variety',c['name'])
        self.assertEqual(len(self.data['wave_files']),30)

    def test_complete_source_blocks_match_bytes(self):
        with (ROOT/self.data['source_identity']['iso_relative_path']).open('rb') as f:
            f.seek(mod.OBJECT_OFFSET)
            objects=f.read(mod.OBJECT_SIZE)
        for r in [*self.data['level_blocks'],*self.data['configuration_blocks'],*self.data['wave_files'],*self.data['screens']]:
            whole=objects if r['source']=='source-disc:objects.txt' else (ROOT/r['source']).read_bytes()
            raw=bytes.fromhex(r['raw_hex'])
            self.assertEqual(raw,whole[r['byte_offset']:r['byte_offset']+r['byte_size']])
            self.assertEqual(hashlib.sha256(raw).hexdigest(),r['sha256'])
            self.assertEqual(raw,r['text'].encode('cp1252'))

    def test_progression_is_full_source_order(self):
        nodes=self.data['source_progression_order']
        self.assertEqual(len(nodes),27)
        self.assertEqual(sum(bool(n['specialized_flag']) for n in nodes),4)
        self.assertEqual({n['ordinary_unit_slot'] for n in nodes if not n['specialized_flag']},{u['slot'] for u in self.units})
        self.assertEqual(nodes[0]['ordinary_unit_slot'],30)
        self.assertEqual(nodes[-1]['ordinary_unit_slot'],20)

    def test_bounded_disassembly_has_no_gaps(self):
        raw=(ROOT/'extracted/disc/default.xbe').read_bytes()
        for block in self.data['bounded_disassembly']:
            chunks=[bytes.fromhex(i['raw_hex']) for i in block['instructions']]
            self.assertEqual(b''.join(chunks),bytes.fromhex(block['raw_hex']))
            self.assertEqual(b''.join(chunks),raw[block['file_offset']:block['file_offset']+block['byte_size']])
            addr=int(block['va_start'],16)
            for i,chunk in zip(block['instructions'],chunks):
                self.assertEqual(int(i['va'],16),addr)
                addr+=len(chunk)
            self.assertEqual(addr,int(block['va_end_exclusive'],16))

    def test_no_new_translation_or_runtime_claim(self):
        self.assertFalse(self.data['summary']['translation_written'])
        self.assertFalse(self.data['summary']['runtime_operations'])
        self.assertFalse(self.data['source_identity']['iso_rehashed_this_run'])
        self.assertEqual(len(self.data['preservation']['output_allowlist']),2)


if __name__=='__main__':
    unittest.main()
