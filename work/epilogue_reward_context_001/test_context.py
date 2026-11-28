"""Read-only source, round-trip and deliberate-corruption tests for context001."""
import copy, json, sys, unittest
sys.dont_write_bytecode=True
from pathlib import Path
import build_context as b

class ContextTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.d=json.loads((b.HERE/'context.json').read_text(encoding='utf-8'))
  cls.records={r['key']:r for r in cls.d['records']}
 def test_01_current_inputs_and_all_raw_bytes(self):self.assertTrue(b.validate(self.d))
 def test_02_byte_reproduction(self):
  d=b.build();self.assertEqual((b.HERE/'context.json').read_bytes(),b.blob(d));self.assertEqual((b.HERE/'context.md').read_bytes(),b.make_md(d))
 def test_03_denominator(self):
  self.assertEqual(len(b.source_keys()),54);self.assertEqual(len(b.ADDED),6);self.assertEqual(len(self.d['records']),60)
 def test_04_complete_menu_pairs(self):
  pairs=[x for x in self.d['complete_menu_units'] if x['unit'] in ['cast_bios_option','island_scenes_option']]
  self.assertEqual([len(x['keys']) for x in pairs],[2,2])
 def test_05_terminal_empty_segments(self):
  for k in ['MONKEY','CHOP']:self.assertTrue(self.records['IDS_ISLAND_OUTRO_'+k]['languages']['en']['terminal_empty_segment'])
  self.assertFalse(self.records['IDS_ISLAND_OUTRO_CHOP']['languages']['de']['terminal_empty_segment'])
 def test_06_spaces_and_quotes(self):
  self.assertTrue(self.records['IDS_ISLAND_INTRO']['languages']['en']['raw_value'].endswith(' '))
  self.assertEqual(self.records['IDS_ISLAND_OUTRO_CANDI']['languages']['en']['literal_backslash_n_segments'][2]['leading_spaces'],1)
  self.assertEqual(len(self.records['IDS_ISLAND_OUTRO_CAPTAIN']['languages']['en']['internal_quote_positions']),2)
 def test_07_numbers_are_exact(self):
  self.assertEqual(self.records['IDS_ISLAND_OUTRO_CANDI']['languages']['en']['numbers'],['1','245'])
  self.assertEqual(self.records['IDS_ISLAND_OUTRO_SHAO']['languages']['en']['numbers'],['2','120'])
  self.assertIn('over 200',self.records['IDS_ISLAND_OUTRO_MASTER']['languages']['en']['raw_value'])
 def test_08_scale_is_language_specific(self):
  self.assertTrue(self.records['IDS_ISLAND_OUTRO_CAPTAIN']['languages']['fr']['raw_value'].startswith('<0.9>'))
  self.assertFalse(self.records['IDS_ISLAND_OUTRO_CAPTAIN']['languages']['en']['raw_value'].startswith('<'))
 def test_09_nine_complete_multilingual_bios(self):
  self.assertEqual(sum(len(x['source_languages']) for x in self.d['whole_current_biographies']),27)
  self.assertTrue(all(x['source_languages']['en']['trailing_physical_blank_rows']>0 for x in self.d['whole_current_biographies']))
 def test_10_no_current_draft_overlap(self):
  ids={r['id'] for r in self.d['records']}
  for p in self.d['existing_new_draft_packages_context_only']:self.assertFalse(ids & {r['id'] for r in p['snapshot']['entries']})
 def corrupt(self,mutator):
  d=copy.deepcopy(self.d);mutator(d)
  with self.assertRaises((AssertionError,KeyError,ValueError)):b.validate(d,check_inputs=False)
 def test_11_reject_deleted_target(self):self.corrupt(lambda d:d['records'].pop())
 def test_12_reject_source_change(self):self.corrupt(lambda d:d['records'][0]['languages']['en'].update(raw_value='changed'))
 def test_13_reject_physical_row_change(self):self.corrupt(lambda d:d['whole_current_biographies'][0]['source_languages']['en']['physical_rows'][0].update(text='changed'))
 def test_14_reject_approval_claim(self):self.corrupt(lambda d:d['status'].update(human_approval=True))
 def test_15_reject_current_bio_change(self):self.corrupt(lambda d:d['whole_current_biographies'][0]['current_complete_biography_draft'].update(draft_id='changed'))
 def test_16_reject_source_order_change(self):self.corrupt(lambda d:d['records'].reverse())
 def test_17_reject_current_name_change(self):self.corrupt(lambda d:d['current_name_draft_context_only'].update(draft_id='changed'))
 def test_18_preserve_14_save_aliases(self):self.assertEqual(self.d['protected_save_aliases']['count'],14)

if __name__=='__main__':unittest.main(verbosity=2)
