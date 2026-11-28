"""Read-only focused source-evidence regression tests."""
import unittest
import build_report as m

class EvidenceTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.r=m.build()
 def test_denominator(self):
  self.assertEqual(len(self.r['rows']),13)
  known=[r for r in self.r['rows'] if r['status']=='CONDITIONAL_STATIC_KEY_TO_FONT_JOIN']
  self.assertEqual(len(known),12)
  self.assertEqual([r['id'] for r in self.r['rows'] if not r['font_families']],['global_en:IDS_BUTTON_PLAY'])
 def test_exact_enum_indices(self):
  e=self.r['enum_declarations']
  self.assertEqual(e['COMBAT_RULE']['indices']['COMBAT_RULE_TAKES'],1)
  self.assertEqual(e['COMBAT_RULE']['indices']['COMBAT_RULE_SUDDEN_DEATH'],6)
  self.assertEqual(e['GAME_SPEED']['indices']['GAME_SPEED_NORMAL'],3)
  self.assertEqual(e['PLAYER_DIFFICULTY']['tokens'],['PLAYER_DIFFICULTY_EASY','PLAYER_DIFFICULTY_MEDIUM','PLAYER_DIFFICULTY_HARD'])
 def test_exact_output_buffer(self):
  for r in self.r['rows']:
   if 'serializer_output_hex' not in r:continue
   raw=bytes.fromhex(r['serializer_output_hex'])
   self.assertEqual(raw,r['id'].split(':',1)[1].encode()+b'\0')
   self.assertLessEqual(len(raw),32)
 def test_model_bounds(self):
  with self.assertRaises(AssertionError):m.enum_serialize_model(['X'],-1)
  with self.assertRaises(AssertionError):m.enum_serialize_model(['X'],1)
  with self.assertRaises(AssertionError):m.enum_serialize_model(['X'*32],0)
 def test_difficulty_control_state(self):
  rows=[r for r in self.r['rows'] if r.get('enum')=='PLAYER_DIFFICULTY']
  self.assertEqual(len(rows),3)
  for r in rows:
   self.assertEqual(r['initial_control_disable_flag'],0)
   self.assertTrue(r['draft_text'].startswith('<0.8>'))
   self.assertEqual(r['rendered_initial_text'],r['draft_text'][5:])
   self.assertEqual(r['nominal_initial_scale'],0.56)
 def test_fes_bindings(self):
  self.assertEqual(len(self.r['property_FES_routes']),32)
  self.assertEqual(len(self.r['descriptor_bindings']),7)
  for r in self.r['property_FES_routes']:
   self.assertNotIn('type',r['attributes'])
   self.assertEqual(r['font'],'FONT_ORNATE')
 def test_constructor_membership(self):
  a=self.r['table_memberships']
  self.assertEqual(a['GameOptions']['property_count'],44)
  self.assertEqual(a['GameConfig']['property_count'],26)
  self.assertEqual(a['GameOptions']['property_slots'],{'BatGameSpeed':9,'ChaGameSpeed':12})
  self.assertEqual(a['GameConfig']['property_slots'],{'COMBAT_RULE':2,'PLAYER_1_DIFFICULTY':10,'PLAYER_2_DIFFICULTY':11,'PLAYER_3_DIFFICULTY':12,'PLAYER_4_DIFFICULTY':13})
 def test_all_enum_tokens_fit(self):
  for e in self.r['enum_declarations'].values():
   for i,key in enumerate(e['tokens']):self.assertEqual(m.enum_serialize_model(e['tokens'],i),key.encode()+b'\0')
 def test_play_not_film(self):
  self.assertEqual(len(self.r['film_button_counterexample']),9)
  self.assertTrue(all(r['argument_key']=='IDS_BUTTON_PLAY_FILM' for r in self.r['film_button_counterexample']))
 def test_no_unconditional_runtime_claim(self):
  self.assertFalse(self.r['runtime_verified'])
  self.assertFalse(self.r['canonical_or_product_changes'])
  self.assertEqual(len(self.r['source_disc_slices']),5)
  self.assertTrue(all(r['conditions'] for r in self.r['rows'] if r['font_families']))
 def test_published_reproduction(self):
  if m.OUT.exists():self.assertEqual(m.OUT.read_bytes(),m.encode(self.r))
  if m.DOC.exists():self.assertEqual(m.DOC.read_bytes(),m.markdown(self.r))
if __name__=='__main__':unittest.main()
