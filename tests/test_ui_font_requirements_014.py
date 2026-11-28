"""Frozen668 joins, controlled demand, exact assets, null metrics and limits."""
from pathlib import Path
import importlib.util
import json
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
S = importlib.util.spec_from_file_location('audit014_test', ROOT/'workspace/scripts/analyze_ui_font_requirements_014.py')
M = importlib.util.module_from_spec(S)
S.loader.exec_module(M)


class Audit014Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r = M.build()

    def test_scope_not_arithmetic_proof(self):
        r=self.r
        self.assertEqual(len(r['entries']),668)
        self.assertEqual(r['known_consumer_draft_count'],667)
        self.assertEqual(r['unresolved_consumer_draft_count'],1)
        self.assertEqual(len(r['new95_route_evidence']),95)
        self.assertEqual(len(r['resolved_previous_unknown12']),12)
        self.assertTrue(r['helper_rebuilt_all668_exactly'])
        self.assertFalse(r['runtime_verified'] or r['font_changed'] or r['iso_changed'])

    def test_catalog573_and_audit561_preserved(self):
        old=json.loads((ROOT/M.OLD).read_bytes())
        oldcat={r['id']:r for r in old['catalog_bindings']}
        self.assertEqual({r['id']:r for r in self.r['catalog_bindings'] if r['id'] in oldcat},oldcat)
        changed=set(self.r['resolved_previous_unknown12'])
        self.assertEqual([e for e in self.r['entries'] if e['id'] in oldcat and e['id'] not in changed],
                         [e for e in old['entries'] if e['id'] not in changed])

    def test_exact_family_counts(self):
        self.assertEqual({f:p['primary_record_count'] for f,p in self.r['per_font_requirements'].items()},
                         dict(FONT_SIMPLE=409,FONT_ORNATE=252,FONT_SYSTEM=6,FONT_NUMBER=0))
        self.assertEqual(self.r['training_route_counts'],dict(NC_description_or_lock=8,
            training_instruction=33,training_HUD_subtitle=13,NC_unlock_success_subtitle=4))
        for id,r in self.r['new95_route_evidence'].items():
            self.assertTrue(r['exact_source_joins'],id)
            if r['role']=='training_instruction':
                failure=any(j['stage']=='fail' for j in r['exact_source_joins'])
                self.assertEqual(r['styles'],[23,26] if failure else [23])
        self.assertGreater(len(self.r['source_range_rechecks']),100)

    def test_controls_and_style_identity_not_file_order(self):
        s=self.r['style_evidence']
        self.assertEqual((s[3]['name'],s[3]['scale']),('STYLE_SUBTITLE',.8))
        self.assertEqual((s[4]['name'],s[4]['scale']),('STYLE_HUD_SUBTITLE',.9))
        self.assertEqual([s[i]['scale'] for i in [34,35,36]],[.55,.8,.6])
        details=[e for e in self.r['new95_route_evidence'].values() if e['role']=='character_panel_detail']
        self.assertEqual(len(details),18)
        by={e['id']:e for e in self.r['entries']}
        for id,r in self.r['new95_route_evidence'].items():
            if r['role']=='character_panel_detail':
                self.assertTrue(by[id]['draft_text'].startswith('<0.9>'))
                self.assertFalse(set('<>09.') & set(by[id]['rendered_glyph_repertoire']['characters']))
        for e in self.r['short_ui_evidence']['rows']:
            if e.get('enum')=='PLAYER_DIFFICULTY':
                self.assertEqual(e['initial_control_disable_flag'],0)
                self.assertEqual(e['initial_scale_prefix'],'<0.8>')
                self.assertEqual(e['nominal_initial_scale'],.56)

    def test_unknowns_have_no_allocation_or_metrics(self):
        u=self.r['unresolved']
        self.assertEqual(set(u['ids']),{'global_en:IDS_BUTTON_PLAY'})
        self.assertFalse(u['allocation_made'] or u['prefix_or_control_parsing_assumed'])
        for e in u['entries']:
            self.assertEqual(e['required_font_families'],[])
            self.assertIsNone(e['actual_width'])
            self.assertIsNone(e['rendered_demand'])

    def test_deduplicated_missing_and_geometric_capacity(self):
        c=self.r['combined_SIMPLE'];o=self.r['per_font_requirements']['FONT_ORNATE']
        self.assertEqual(c['deduplicated_union']['count'],744)
        self.assertEqual(c['deduplicated_union']['hangul_count'],710)
        self.assertEqual(c['actual_SIMPLE003_missing']['count'],20)
        self.assertEqual(c['required_cells_if_all_added'],712)
        self.assertEqual(c['free_after_all_added'],888)
        self.assertEqual(c['biography_missing']['count'],0)
        self.assertEqual(o['demand']['count'],341)
        self.assertEqual(o['missing']['count'],41)
        self.assertEqual(o['capacity']['used_after_all_missing_added'],328)
        self.assertEqual(o['capacity']['free_after_all_missing_added'],428)
        self.assertEqual(self.r['missing_font_glyph_pairs'],61)
        self.assertFalse(c['runtime_capacity_verified'] or o['capacity']['runtime_capacity_verified'])
        missing=set(c['actual_SIMPLE003_missing']['characters'])|set(o['missing']['characters'])
        self.assertEqual(set(self.r['missing_union_across_families']['characters']),missing)

    def test_biographies_separate_and_fixed(self):
        old=json.loads((ROOT/M.OLD).read_bytes())
        self.assertEqual(self.r['biography_units'],old['biography_units'])
        self.assertEqual(len(self.r['biography_units']),119)
        self.assertEqual(self.r['biography_profile_count'],9)
        self.assertTrue(self.r['biographies_outside_primary_denominator'])

    def test_no_hypothetical_missing_glyph_metrics(self):
        self.assertEqual(len(self.r['actual_metric_models']),667)
        for e in self.r['actual_metric_models']:
            for p in e['profiles']:
                self.assertTrue(p['no_missing_glyph_substitution'])
                self.assertFalse(p['actual_layout_or_runtime_pass'])
                if not p['all_glyph_metrics_supplied']:
                    self.assertIsNone(p['max_width_range'])
                    self.assertIsNone(p['actual_height'])
                for row in p['rows']:
                    self.assertEqual(row['measured_width_range'] is None,bool(row['missing']['count']))

    def test_composed_screen_not_individual_fit(self):
        c=self.r['composed_screen_limits']
        self.assertFalse(c['all_composed_screens_verified'] or c['runtime_verified'])
        self.assertEqual(len(c['character_units']),9)
        for u in c['character_units']:
            self.assertEqual(len(u['objects']),6)
            self.assertEqual([o['style_index'] for o in u['objects']],[34,35,34,36,34,36])
            self.assertFalse(u['complete_screen_fit_verified'])
        self.assertEqual(c['training_contracts']['subtitles']['scale'],.9)
        self.assertEqual(c['training_contracts']['nc_description_lock']['scale'],.8)
        self.assertEqual(c['training_contracts']['nc_unlock_success']['font'],'FONT_SIMPLE')
        self.assertEqual(c['training_contracts']['nc_unlock_success']['scale'],.8)
        self.assertIsNone(c['training_contracts']['nc_unlock_success']['historical_unresolved_contract']['font'])

    def test_exact_NC4_registration_not_suffix_inference(self):
        e=self.r['NC_success_exact_source_evidence']
        self.assertEqual([r['reward_index'] for r in e['entries']],[92,93,94,95])
        a=self.r['NC_success_registration_evidence']
        self.assertTrue(a['list_model_pass'])
        self.assertIn('screen+0x74 branch is not used',a['actual_branch'])
        self.assertEqual(a['anchors']['0x14f773'],'8b4610')
        self.assertEqual(a['anchors']['0x14f77b'],'ff5224')
        for row in e['entries']:
            self.assertEqual(row['route']['style_index'],3)
            self.assertEqual(row['route']['font'],'FONT_SIMPLE')
            self.assertEqual(int(row['subtitle_pointer']['va'],0)-int(row['record']['va'],0),16)

    def test_candidate_identity_and_sampling_rule(self):
        c=self.r['combined_SIMPLE']
        self.assertEqual(c['current_candidate']['record_count'],917)
        self.assertEqual(c['current_candidate']['header_height'],23)
        self.assertEqual(c['independent_review_sha256'],'97491e198f44d4aad9a778b3c5d43ba6ecf03d973b71a75d3968e7e6b5be11f0')
        self.assertEqual(self.r['candidate_sampling']['convention'],'W*U,H*V, never(W-1)*U or(H-1)*V')
        self.assertFalse(self.r['candidate_sampling']['deep_atlas_gpu_acceptance_verified'])

    def test_unknown_control_fail_closed(self):
        for s in ['abc\\z','<0.5>abc','abc<0.9>','abc{def}','abc\nabc','abc\\']:
            with self.assertRaises(AssertionError,msg=repr(s)):
                M.controlled(s)
        self.assertEqual(M.controlled('<0.9>한글\\n\\a'),('한글\\n\\a',.9,['<0.9>','\\n','\\a']))

    def test_changed_input_pin_fails_without_any_write(self):
        target=ROOT/'work/analysis/short_ui_consumers_001/report.json'
        original=Path.read_bytes
        def altered(path):
            raw=original(path)
            return raw+b' ' if path==target else raw
        with patch.object(Path,'read_bytes',altered):
            with self.assertRaises(AssertionError):
                M.build()

    def test_published_reproduction_and_pins(self):
        M.recheck(self.r)
        pins=json.loads((ROOT/M.PINFILE).read_bytes())
        for path,digest in pins['pins'].items():
            self.assertEqual(M.sha((ROOT/path).read_bytes()),digest,path)
        for path,raw in [(M.OUT,M.encode(self.r)),(M.DOC,M.markdown(self.r))]:
            self.assertEqual((ROOT/path).read_bytes(),raw,path)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Assertions are required')
    unittest.main()
