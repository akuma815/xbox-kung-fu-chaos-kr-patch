"""Independent source-context invariants and parser fixtures; file-only, read-only."""
import copy, importlib.util, json, unittest
from pathlib import Path
HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('context_builder',HERE/'build_context.py')
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)

class ContextTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.d=m.build();cls.records={r['key']:r for r in cls.d['records']};cls.units={u['key']:u for u in cls.d['logical_units']}
 def test_exact_scope(self):
  self.assertEqual(len(self.records),93);self.assertEqual(sum(self.d['scope']['groups'].values()),93)
  self.assertTrue(self.d['scope']['disjoint_from_catalog'])
 def test_no_false_targets(self):
  for k in ['LOCK_BIO_LAM_S','LOCK_CHARACTER_SPANKY_S','LOCK_PAYOFF_LAM_S','LOCK_TRAINING_COMBO1_NC_S','LOCK_VARIETY_LAM_1','LOCK_PREVIEWS','IDS_UNLOCKED']:
   self.assertIsNone(m.classify(k),k)
 def test_raw_roundtrip(self):
  for r in self.d['records']+self.d['related_context_records']:
   for lang,v in r['languages'].items():
    self.assertEqual((v['prefix']+v['raw_value']+v['suffix']).encode('utf-16le').hex(),v['raw_line_hex'])
    self.assertEqual(m.sha(bytes.fromhex(v['raw_line_hex'])),v['raw_line_sha256'])
 def test_parser_preserves_quotes_controls_spaces(self):
  src='[strings]\r\nKEY = "Hi "friend"\\n\\a <0.9>end  "\r\n'
  v=m.parse(b'\xff\xfe'+src.encode('utf-16le'),'en')['KEY']
  self.assertEqual(v['raw_value'],'Hi "friend"\\n\\a <0.9>end  ')
  self.assertEqual(v['suffix'],'"\r\n')
  self.assertEqual([x['token'] for x in v['controls']],['\\n','\\a','<0.9>'])
 def test_parser_rejects_duplicate(self):
  with self.assertRaises(AssertionError):m.parse(b'\xff\xfe'+'[strings]\r\nA = "a"\r\nA = "b"\r\n'.encode('utf-16le'),'en')
 def test_all_levels_exact_reward_join(self):
  expected=[f'LOCK_LEVEL_{n}_{t}_S' for t,nums in [('MAIN',range(1,8)),('DELETED',range(1,8)),('CLOSING',range(1,7))] for n in nums]+['LOCK_LEVEL_SURVIVAL2_S','LOCK_LEVEL_SURVIVAL3_S']
  self.assertEqual([u['key'] for u in self.d['logical_units'] if u['group']=='level_success_22'],expected)
  for i,k in enumerate(expected):self.assertEqual(self.units[k]['reward_index'],i+2)
 def test_wordplay_correct_scenes(self):
  for k,uid in [('LOCK_LEVEL_2_DELETED_S','level-unit:FOREST_DELETED'),('LOCK_LEVEL_3_CLOSING_S','level-unit:ADVENTURE_CLOSING'),('LOCK_LEVEL_7_MAIN_S','level-unit:WAREHOUSE_MAIN')]:self.assertEqual(self.units[k]['level_unit']['id'],uid)
 def test_complete_scene_population(self):
  self.assertEqual(len(self.d['level_context']['functional_units']),23)
  self.assertEqual(len(self.d['miniseries_context']['functional_groups']),27)
  for g in self.d['miniseries_context']['functional_groups']:self.assertEqual(set(g['english']),{'title','description','lock','instruction'})
 def test_font_roles_not_suffix(self):
  self.assertIn('0x1BC',self.d['consumer']['operative_subtitle_route'])
  for u in self.d['logical_units']:
   if u['reward_index'] is not None:
    self.assertEqual(u['success_consumer']['font'],'FONT_SIMPLE');self.assertEqual(u['success_consumer']['style_index'],3)
    self.assertEqual(u['title_consumer']['font'],'FONT_ORNATE');self.assertEqual(u['title_consumer']['style_index'],39)
  self.assertEqual(self.d['consumer']['category']['style_index'],40)
 def test_full_series_kind_and_source_order(self):
  rs=self.d['all_reward_records']
  for a in [66,75,81]:self.assertEqual(rs[a]['kind'],9)
  for a in [67,68,76,77,82,83]:self.assertEqual(rs[a]['kind'],8)
  self.assertEqual(self.d['source_order']['actor_numeric_table_order'][4],'LUCY')
  self.assertEqual(self.d['source_order']['miniseries_character_menu_left_to_right'],['LAM','NINJA','CHIKI','CHOP','XUITAN','LUCY','SPANKY','CAPTAIN','ANG_WU'])
  self.assertEqual(self.d['source_order']['miniseries_source_title_actor_order'][-1],'LUCY')
 def test_duds_conflict_preserved(self):
  rows=[r for r in self.d['records'] if r['group']=='outfit_success_8'];self.assertEqual(len(rows),8)
  for r in rows:
   self.assertIn('Duds',r['languages']['en']['raw_value']);self.assertIn('fringues',r['languages']['fr']['raw_value']);self.assertIn('Trottelfreunde',r['languages']['de']['raw_value'])
 def test_source_gaps_not_unused(self):
  for ri in [1,67,68,76,77,82,83]:
   u=next(u for u in self.d['logical_units'] if u['reward_index']==ri)
   self.assertIn('no individual queue',u['presentation_status'])
   self.assertIn('meaning_established',u['translation_eligibility'])
 def test_no_live_dependencies(self):
  self.assertNotIn('README.md',self.d['input_files']);self.assertNotIn('docs/STATUS.md',self.d['input_files'])
 def test_no_new_korean_or_product_claim(self):
  self.assertEqual(self.d['translation_status']['new_drafts'],0)
  self.assertFalse(self.d['translation_status']['distribution_eligible'])
  for u in self.d['logical_units']:self.assertIsNone(u['new_translation']);self.assertFalse(u['selected_for_build'])
 def test_named_conditions_match_all_episodes(self):
  ep=self.d['predicate_context']['named_summary']['episodes'];self.assertEqual(len(ep),27)
  by={e['key']:e for e in ep}
  self.assertEqual(by['LOCK_VAR_NINJA_1_S']['trigger']['source_title'],'To Catch a Princess')
  self.assertEqual(by['LOCK_VAR_CHIKI_3_S']['trigger']['source_title'],'Four Poles and a Princess')
  self.assertEqual(by['LOCK_VAR_LAM_1_S']['trigger']['rating'],5)
 def test_mutation_changes_exact_source_guard(self):
  original=self.records['LOCK_LEVEL_2_DELETED_S']['languages']['en'];mut=copy.deepcopy(original)
  mut['raw_value']=mut['raw_value'].replace('Pole-ar','Polar')
  self.assertNotEqual((mut['prefix']+mut['raw_value']+mut['suffix']).encode('utf-16le').hex(),original['raw_line_hex'])

if __name__=='__main__':unittest.main(verbosity=2)
