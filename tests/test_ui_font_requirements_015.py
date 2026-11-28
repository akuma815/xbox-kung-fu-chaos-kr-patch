"""Frozen753 exact joins, same-context biographies and fresh004 metric contracts."""
from pathlib import Path
import importlib.util
import json
import unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
S=importlib.util.spec_from_file_location('audit015_test',ROOT/'workspace/scripts/analyze_ui_font_requirements_015.py')
M=importlib.util.module_from_spec(S);S.loader.exec_module(M)


class Audit015Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.r=M.build()

    def test_catalog_and_denominators(self):
        r=self.r
        self.assertEqual((len(r['entries']),r['known_consumer_draft_count'],r['unresolved_consumer_draft_count']),(753,752,1))
        self.assertEqual(len(r['new85_route_evidence']),85)
        self.assertTrue(r['helper_rebuilt_all753_exactly'])
        self.assertFalse(r['runtime_verified']or r['font_changed']or r['iso_changed'])

    def test_old668_exact(self):
        old=json.loads((ROOT/M.OLD).read_bytes());ids={r['id']for r in old['catalog_bindings']}
        self.assertEqual([r for r in self.r['catalog_bindings']if r['id']in ids],old['catalog_bindings'])
        self.assertEqual([r for r in self.r['entries']if r['id']in ids],old['entries'])

    def test_family_counts(self):
        self.assertEqual({f:p['primary_record_count']for f,p in self.r['per_font_requirements'].items()},
            dict(FONT_SIMPLE=479,FONT_ORNATE=267,FONT_SYSTEM=6,FONT_NUMBER=0))
        for id,r in self.r['new85_route_evidence'].items():self.assertTrue(r['exact_source_joins'],id)

    def test_success_category_actor_separated(self):
        routes=self.r['new85_route_evidence']
        success=[r for r in routes.values()if r['role']=='reward_success_subtitle']
        self.assertEqual(len(success),21)
        self.assertTrue(all(r['styles']==[3]and r['family']=='FONT_SIMPLE'for r in success))
        category=[r for r in routes.values()if r['role']=='reward_category_heading']
        self.assertEqual(len(category),3)
        self.assertTrue(all(r['styles']==[40]for r in category))
        self.assertEqual(len(self.r['additional_existing_actor_title_routes']),9)
        for r in self.r['additional_existing_actor_title_routes']:
            self.assertEqual(r['style_index'],39)
            p=next(x for x in self.r['actual_metric_models']if x['id']==r['id'])
            self.assertIn(39,[x['style_index']for x in p['profiles']])

    def test_unlock_special_first_list(self):
        n=self.r['NC_success_registration_evidence']
        self.assertTrue(n['list_model_pass'])
        self.assertIn('screen+0x74 branch is not used',n['actual_branch'])
        self.assertEqual(n['anchors']['0x14f773'],'8b4610')
        self.assertEqual(n['anchors']['0x14f77b'],'ff5224')

    def test_epilogue_entire_objects(self):
        units=self.r['composed_screen_limits']['epilogue_units']
        self.assertEqual(len(units),11)
        self.assertEqual(sum(u['role']=='actor_epilogue'for u in units),9)
        for u in units:
            self.assertEqual(u['metric']['style_index'],38)
            self.assertEqual(u['metric']['effective_scale'],1.5)
            if u['role']=='actor_epilogue':self.assertEqual(u['nominal_instruction_rectangle'],[0,-48,640,432])
            self.assertFalse(u['whole_screen_fit_verified'])

    def test_same_context_biography119(self):
        self.assertEqual(len(self.r['biography_units']),119)
        self.assertEqual(len(self.r['same_context_biography_joins']),9)
        joined={w for b in self.r['same_context_biography_joins']for w in b['wording_ids']}
        self.assertEqual(joined,{b['wording_id']for b in self.r['biography_units']})
        self.assertEqual(self.r['combined_SIMPLE']['biography_missing']['count'],0)

    def test_biography_existing_proposal_remeasured(self):
        profiles=self.r['biography_existing_proposal_fresh_metrics']
        self.assertEqual(sum(len(p['logical_units'])for p in profiles),119)
        self.assertEqual(sum(len(p['unchanged_proposal_rows'])for p in profiles),331)
        for p in profiles:
            self.assertTrue(p['proposal_not_adopted']and p['all_rows_within512']and p['nonblank_rows_within79_UTF16'])
            self.assertFalse(p['whole_screen_fit_verified']or p['runtime_verified'])
            self.assertEqual(p['supplied_rows_horizontal_failures'],[])
            for row in p['unchanged_proposal_rows']:
                self.assertEqual(row['missing']['count'],0)
                self.assertIsNotNone(row['fresh_actual004_metrics'])

    def test_multiblock_crossproduct_not_accepted(self):
        d=self.r['composed_screen_limits']['fresh_multiblock_diagnostics']
        env=d['synthetic_constituent_envelope']
        self.assertAlmostEqual(env['height'],568.2,places=3)
        self.assertTrue(env['exceeds480'])
        self.assertFalse(env['accepted_cross_product']or env['runtime_observed'])
        for c in d['mode3_closing']:
            self.assertEqual(c['present_slots'],[0,3])
            self.assertFalse(c['combat_or_counter_included'])

    def test_separate_dictionary_old_scope(self):
        d=self.r['separate_dictionary_binding']
        self.assertEqual((d['texture_members'],d['unchanged_native_chunks'],d['static_coverage_baseline']),(73,70,668))
        self.assertFalse(d['current753_coverage']or d['runtime_verified'])

    def test_current004_safe_capacity_not_manifest_pool(self):
        s=self.r['combined_SIMPLE']['capacity'];o=self.r['per_font_requirements']['FONT_ORNATE']['capacity']
        self.assertEqual((s['occupied_cells'],s['unoccupied_cells'],s['safe_future_cell_count']),(712,888,886))
        self.assertEqual([b['slot']for b in s['blocked_unoccupied_cells']],[692,713])
        self.assertEqual((o['occupied_cells'],o['unoccupied_cells'],o['safe_future_cell_count']),(328,428,427))
        self.assertEqual([b['slot']for b in o['blocked_unoccupied_cells']],[287])
        self.assertTrue(self.r['candidate_sampling']['current004_full_record_guards_rederived'])

    def test_repertoire_unions_reconcile(self):
        s=self.r['combined_SIMPLE'];p=set(s['primary_demand']['characters']);b=set(s['biography_demand']['characters'])
        self.assertEqual(set(s['deduplicated_union']['characters']),p|b)
        self.assertEqual(set(s['overlap']['characters']),p&b)
        sets=[set(x['missing']['characters'])for x in self.r['per_font_requirements'].values()]
        sets.append(set(s['actual_SIMPLE004_missing']['characters']))
        self.assertEqual(set.union(*sets),set(self.r['missing_union_across_families']['characters']))
        self.assertEqual(self.r['missing_font_glyph_pairs'],sum(x['missing']['count']for x in self.r['per_font_requirements'].values()))
        self.assertEqual(self.r['runtime_insertion_repertoire']['incremental_over_primary_demand']['count'],0)

    def test_missing_metrics_null(self):
        for r in self.r['actual_metric_models']:
            for p in r['profiles']:
                self.assertFalse(p['actual_layout_or_runtime_pass'])
                self.assertTrue(p['no_missing_glyph_substitution'])
                for row in p['rows']:self.assertEqual(row['measured_width_range']is None,bool(row['missing']['count']))
                if not p['all_glyph_metrics_supplied']:
                    self.assertIsNone(p['max_width_range']);self.assertIsNone(p['actual_height'])

    def test_unknown_PLAY_no_allocation(self):
        u=self.r['unresolved'];self.assertEqual(u['ids'],['global_en:IDS_BUTTON_PLAY'])
        self.assertFalse(u['allocation_made']or u['prefix_or_control_parsing_assumed'])
        for r in u['entries']:self.assertIsNone(r['actual_width']);self.assertIsNone(r['rendered_demand'])

    def test_training_pairs_title_and_prefix(self):
        c=self.r['composed_screen_limits'];self.assertEqual(len(c['training_menu_units']),10)
        self.assertEqual([p['style_index']for p in c['training_menu_screen_heading']['profiles']],[0])
        for unit in c['training_menu_units']:
            self.assertEqual([p['style_index']for p in unit['pairs'][0]['profiles']],[6,7])
            self.assertEqual([p['style_index']for p in unit['pairs'][1]['profiles']],[3])
            self.assertFalse(unit['whole_screen_fit_verified'])

    def test_panels_six_objects_and_left_edge(self):
        for u in self.r['composed_screen_limits']['character_units']:
            self.assertEqual([o['style_index']for o in u['objects']],[34,35,34,36,34,36])
            self.assertFalse(u['whole_screen_fit_verified'])
            for o in u['objects']:
                if o['nominal_metric_bounds']and o['horizontal_justification']=='JUSTIFY_LEFT':
                    self.assertAlmostEqual(o['nominal_metric_bounds'][0],o['anchor'][0]-320)

    def test_control_grammar_fails_closed(self):
        for text in ['bad\\z','<0.5>x','x\ny','x<0.9>','x\\']:
            with self.assertRaises(AssertionError):M.controlled(text)
        self.assertEqual(M.controlled('<0.9>한글\\n')[0],'한글\\n')

    def test_changed_pin_fails(self):
        target=ROOT/M.CAT;original=Path.read_bytes
        def modified(p):
            raw=original(p);return raw+b' 'if p==target else raw
        with patch.object(Path,'read_bytes',modified):
            with self.assertRaises(AssertionError):M.build()

    def test_publication_byte_reproduction(self):
        M.recheck(self.r)
        self.assertEqual((ROOT/M.OUT).read_bytes(),M.encode(self.r))
        self.assertEqual((ROOT/M.DOC).read_bytes(),M.markdown(self.r))


if __name__=='__main__':
    if not __debug__:raise RuntimeError('Assertions required')
    unittest.main()
