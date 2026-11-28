"""Focused source preservation, complete-unit, exclusions and reproduction tests."""
import unittest
import build_context as c

class ContextTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d=c.build();cls.rows={r['key']:r for r in cls.d['records']}
    def test_roundtrip_all_language_rows(self):
        for lang in ['en','fr','de']:
            raw=(c.ROOT/f'extracted/jam/global_{lang}/strings.inf').read_bytes()
            rows=c.parse_inf(raw,lang);self.assertEqual(len(rows),1115)
            for r in rows.values():self.assertEqual(raw[r['line_offset']:r['line_offset']+r['line_size']],bytes.fromhex(r['raw_line_hex']))
    def test_tables_complete_and_aliases(self):
        t=self.d['pointer_tables'];self.assertEqual([len(t[n]) for n in ['combat','initial','fail','win']],[50,15,15,15])
        self.assertEqual(t['combat'][10]['target'],t['combat'][11]['target'])
        self.assertEqual(t['combat'][18]['source_presence'],'missing_named_key')
        self.assertEqual([t['combat'][i]['source_presence'] for i in [4,5]],['present_empty']*2)
        self.assertEqual([t['combat'][i]['pointer_state'] for i in [22,23,48,49]],['empty_cstring']*4)
    def test_no_placeholder_or_duplicate_authoring(self):
        a=self.d['authoring_scope'];new=set(a['new_authoring_candidate_keys'])
        for field in ['existing_catalog_support_only','pending_authored_combat_keys','excluded_empty_source_keys','excluded_placeholder_keys','held_no_direct_key_consumer']:
            self.assertFalse(new.intersection(a[field]),field)
        self.assertEqual(a['excluded_placeholder_keys'],['IDS_INSTRUCT_COMBAT_NINJA_TEAM'])
    def test_complete_training_units(self):
        u=self.d['training_units'];self.assertEqual([x['table_index'] for x in u],list(range(15)))
        for x in u:self.assertEqual([r['role'] for r in x['sequence']],['initial','fail','win'])
        self.assertEqual(u[10]['sequence'][0]['key'],'IDS_INSTRUCT_COMBAT_WOOD_ADV')
        self.assertEqual(u[10]['sequence'][1]['key'],'IDS_FAIL_COMBAT_WOOD_TRAIN_ADV')
        self.assertEqual(len(u[1]['dynamic_subtitle_source_order']),15)
        self.assertEqual(len(u[10]['dynamic_subtitle_source_order']),27)
    def test_nc_nodes(self):
        self.assertEqual([x['training_slot_field_at_0x38'] for x in self.d['nc_training_units']],[1,2,7,10])
        for x in self.d['nc_training_units']:self.assertEqual(len(x['roles']),5)
    def test_controls_quotes_and_whitespace(self):
        self.assertEqual(self.d['pending_draft_binding']['source_counts'],{'literal_line_tokens':25,'internal_quotes':20})
        for key in ['IDS_INSTRUCT_COMBAT_TRIP_TRAIN','IDS_FAIL_COMBAT_TRIP_TRAIN']:
            self.assertEqual(len(self.rows[key]['languages']['en']['nbsp_offsets']),1)
        self.assertEqual(self.rows['IDS_INSTRUCT_COMBAT_TAKES_TEAM']['languages']['en']['trailing_space_count'],1)
        self.assertTrue(self.rows['IDS_INSTRUCT_COMBAT_MOJO_TEAM']['languages']['en']['explicit_segments'][0].endswith(' '))
        self.assertIn('\\n\\n\\n',self.rows['IDS_FAIL_COMBAT_RECOVER']['languages']['en']['raw_value'])
    def test_source_order_and_language_completeness(self):
        for lang in ['en','fr','de']:
            offsets=[r['languages'][lang]['line_offset'] for r in self.d['records'] if 'line_offset' in r['languages'][lang]]
            self.assertEqual(offsets,sorted(offsets))
        for key in self.d['authoring_scope']['requested_keys_in_source_order']:
            self.assertTrue(all('raw_line_hex' in r for r in self.rows[key]['languages'].values()))
    def test_subtitle_and_runtime_limits(self):
        self.assertEqual(self.d['subtitle_exact_refs']['IDS_TRAIN_WOOD_SUB'],[])
        self.assertFalse(self.d['runtime_verified']);self.assertFalse(self.d['translation_written'])
        self.assertEqual(self.d['mystic_entity']['conditional_domain']['index_range'],[0,14])
        self.assertEqual(self.d['mystic_entity']['conditional_domain']['wood2_source_keys_outside_conditional_bound'],list(range(15,27)))
    def test_reproducibility(self):
        for path,raw in c.outputs(self.d).items():self.assertEqual(path.read_bytes(),raw,str(path))

if __name__=='__main__':
    if not __debug__:raise RuntimeError('Assertions must be enabled')
    unittest.main(verbosity=2)
