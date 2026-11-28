import copy,importlib.util,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'workspace/scripts'))
import analyze_ui_font_requirements_018 as a
class Audit018(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.r=a.build()
 def test_scope(self):
  r=self.r;self.assertEqual((r['unique_draft_count'],r['known_consumer_draft_count'],r['unresolved_consumer_draft_count']),(1032,1010,22));self.assertEqual(r['missing_font_glyph_pair_count'],0)
 def test_unknown_not_allocated(self):
  for e in self.r['unknown_route_entries']:self.assertEqual(e['styles'],[]);self.assertEqual(e['required_font_families'],[]);self.assertIsNone(e['actual_width_if_unknown'])
 def test_full_names_unknown(self):
  ids={e['id']for e in self.r['unknown_route_entries']}
  for k in ['ONE','TWO','THREE','FOUR']:self.assertIn('global_en:IDS_PLAYER_TEAM_'+k+'_FULL',ids)
 def test_all_actual_metrics(self):
  r=self.r;self.assertEqual(r['metric_summary']['incomplete_profiles'],0);self.assertEqual(len(r['exact_new_and_team_alpha_bounds']),12)
  for e in r['actual_metric_models']:
   for p in e['profiles']:self.assertTrue(p['all_glyph_metrics_supplied']);self.assertFalse(p['actual_layout_or_runtime_pass'])
 def test_new_unjoined_null(self):
  for e in self.r['new_seven_profiles'][:4]:
   self.assertIsNone(e['styles']);self.assertIsNone(e['profiles']);self.assertIsNone(e['actual_width_if_unknown'])
 def test_new_ornate_supply(self):
  r=self.r;self.assertEqual(r['per_font_requirements']['FONT_ORNATE']['current_candidate']['records'],611)
  for e in r['new_seven_profiles'][4:]:
   for p in e['profiles']:self.assertTrue(p['all_glyph_metrics_supplied'])
 def test_bound_counts(self):
  for p in self.r['per_font_requirements'].values():
   c=p['capacity']
   if c:self.assertEqual(c['total_geometric_cells'],c['occupied_cells']+len(c['blocked_unoccupied_cells'])+c['safe_future_cell_count'])
 def test_capacity_mutations(self):
  from analyze_ui_font_requirements_015 import abc
  import json
  folder=ROOT/'work/font_delta_candidates_006/assets/simple'
  font=abc((folder/'fe_font_simple.abc').read_bytes());gm=json.loads((folder/'glyph_map.json').read_bytes())
  bad=copy.deepcopy(gm);bad.append(copy.deepcopy(gm[-1]))
  with self.assertRaisesRegex(ValueError,'allocation overlap'):a.capacity(font,bad,(20,28,25,256,1600))
  bad=copy.deepcopy(gm);bad[0]['allocation'][0]+=1
  with self.assertRaisesRegex(ValueError,'allocation alignment'):a.capacity(font,bad,(20,28,25,256,1600))
 def test_missing_glyph_mutation(self):
  from analyze_ui_font_requirements_015 import abc,metrics
  f=abc((ROOT/'work/font_delta_candidates_006/assets/simple/fe_font_simple.abc').read_bytes());g=dict(f[1]);g.pop(0xC058)
  m=metrics(chr(0xC058),self.r['style_evidence'][3],{'FONT_SIMPLE':(f[0],g,f[2])},{})
  self.assertFalse(m['all_glyph_metrics_supplied']);self.assertIsNone(m['max_width_range']);self.assertIsNone(m['actual_height'])
 def test_separate_populations(self):
  self.assertEqual(self.r['biographies']['logical_units'],119);self.assertEqual(sum(p['rows']for p in self.r['credits']['per_font_requirements'].values()),80)
if __name__=='__main__':unittest.main()
