"""Source-bound1017 family separation and immutable-input contracts."""
from pathlib import Path
import importlib.util,json,unittest
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('audit016_test',ROOT/'workspace/scripts/analyze_ui_font_requirements_016.py');M=importlib.util.module_from_spec(spec);spec.loader.exec_module(M)
class Audit016(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.r=M.build();cls.by={e['id']:e for e in cls.r['entries']}
    def test_population(self):
        self.assertEqual(len(self.by),1017);self.assertEqual(self.r['known_consumer_draft_count']+self.r['unresolved_consumer_draft_count'],1017)
        self.assertFalse(self.r['human_approval_count']or self.r['runtime_verified']or self.r['font_changed']or self.r['iso_changed'])
    def test_unknown_no_fallback(self):
        self.assertFalse(self.r['unknown_route_allocation_made'])
        for e in self.r['unknown_route_entries']:
            self.assertEqual(e['required_font_families'],[]);self.assertIsNone(e['rendered_glyph_repertoire'])
        for key in ['IDS_BUTTON_PLAY','PLAYER_TEAM_ONE','PLAYER_TEAM_TWO','PLAYER_TEAM_THREE','PLAYER_TEAM_FOUR']:
            self.assertTrue(self.by['global_en:'+key]['unknown_route'])
    def test_stat_dual_font(self):
        e=self.by['global_en:STAT_POINTS_FOR_ROUND'];self.assertIn(28,e['styles']);self.assertIn(29,e['styles'])
        self.assertEqual(e['required_font_families'],['FONT_ORNATE','FONT_SIMPLE'])
    def test_exact_action_cursor_warning(self):
        self.assertEqual(self.by['global_en:IDS_ACTION_JUMP']['styles'],[37])
        for key in ['IDS_CHAR_SUBTITLE_ADD_PLAYER','IDS_CHAR_SUBTITLE_ADD_CPU']:
            self.assertEqual(self.by['global_en:'+key]['styles'],[9])
        self.assertEqual(self.by['global_en:IDS_CONTROL_DISCONNECT_1']['styles'],[31])
    def test_capacity(self):
        self.assertEqual(self.r['combined_SIMPLE']['capacity']['safe_future_cell_count'],886)
        self.assertEqual(self.r['per_font_requirements']['FONT_ORNATE']['capacity']['safe_future_cell_count'],427)
        self.assertIn('W*U',self.r['candidate_sampling']['convention'])
    def test_system_sampling_guards(self):
        c=self.r['per_font_requirements']['FONT_SYSTEM']['capacity']
        self.assertEqual((c['unoccupied_cells'],c['safe_future_cell_count']),(147,122))
        self.assertEqual([b['slot']for b in c['blocked_unoccupied_cells']],list(range(78,103)))
    def test_credits_comparison_separate(self):
        c=self.r['credits'];self.assertTrue(c['comparison_only']);self.assertEqual(c['authored_rows'],80)
        for f,p in c['per_font_requirements'].items():
            primary=set(self.r['per_font_requirements'][f]['missing']['characters']);missing=set(p['missing']['characters'])
            self.assertEqual(set(p['overlap_with_primary_missing']['characters']),primary&missing)
            self.assertEqual(set(p['incremental_missing_beyond_primary']['characters']),missing-primary)
    def test_changed_camera_only(self):
        old=json.loads((ROOT/M.OLD).read_bytes());changed=[e['id']for e in old['entries']if e['draft_text']!=self.by[e['id']]['draft_text']]
        self.assertEqual(changed,['global_en:IDS_ZOOM_CAMERA_TITLE'])
    def test_biographies_separate(self):
        self.assertEqual(len(self.r['biography_units']),119);self.assertTrue(self.r['combined_SIMPLE']['biographies_outside_primary_denominator'])
        self.assertFalse(self.r['credits']['included'])
    def test_exact_missing_pairs(self):
        expected={(f,c)for f,p in self.r['per_font_requirements'].items()for c in p['missing']['characters']}
        self.assertEqual(expected,{(p['font'],p['character'])for p in self.r['missing_font_codepoint_pairs']})
        for f,p in self.r['per_font_requirements'].items():
            self.assertEqual(set(p['missing']['characters']),set(p['demand']['characters'])-set(p['current_candidate']['actual_supply']['characters']))
    def test_missing_null_metrics(self):
        for e in self.r['actual_metric_models']:
            for p in e['profiles']:
                if not p['all_glyph_metrics_supplied']:self.assertIsNone(p['max_width_range']);self.assertIsNone(p['actual_height'])
                self.assertFalse(p['actual_layout_or_runtime_pass'])
    def test_literal_percent_labels(self):
        e=self.by['global_en:STAT_STUNTMEN_ACCURACY'];self.assertIn('%',e['rendered_glyph_repertoire']['characters'])
    def test_bytes_reproduce(self):
        M.prior.recheck(self.r)
        self.assertEqual((ROOT/M.OUT).read_bytes(),M.encode(self.r));self.assertEqual((ROOT/M.DOC).read_bytes(),M.markdown(self.r))
    def test_mutated_catalog_fails(self):
        original=Path.read_bytes
        def modified(p):return original(p)+(b' 'if p==ROOT/M.CAT else b'')
        with patch.object(Path,'read_bytes',modified):
            with self.assertRaises(AssertionError):M.build()
if __name__=='__main__':unittest.main()
