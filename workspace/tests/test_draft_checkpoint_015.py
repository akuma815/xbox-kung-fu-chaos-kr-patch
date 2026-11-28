"""Immutable1017 contracts and adversarial fixtures; no game writes."""
import copy
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'workspace/scripts'))
import publish_draft_checkpoint_015 as pub
import draft_checkpoint_007 as h
from draft_checkpoint import sha,json_bytes,unique_index
from draft_checkpoint_005 import PackageInputs
from preflight_draft_text_001 import validate

class Checkpoint015Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result=pub.assemble_current();cls.rows=cls.result[2];cls.records=cls.result[3];cls.pins=cls.result[-1]
    def package(self,kind='settings_control'):
        spec=copy.deepcopy(next(s for s in self.pins['packages'] if s['kind']==kind))
        docs=[json.loads((ROOT/spec[k]).read_bytes()) for k in ('draft_path','context_path','review_path')]
        return spec,docs
    def reject_mutation(self,mutate,kind='settings_control',repin=False):
        spec,docs=self.package(kind);mutate(*docs)
        if repin:
            for label,doc in zip(('draft','context','review'),docs):spec[label+'_sha']=sha(json_bytes(doc))
        with self.assertRaises((ValueError,KeyError,TypeError)):
            h.append_package({},self.rows,*docs,spec)
    def test_1017_scope(self):
        self.assertEqual(len(self.records),1017);self.assertEqual(len(set(self.result[5])),264)
        self.assertEqual([s['count'] for s in self.pins['packages']],[53,93,65,53])
    def test_memory_preflight(self):
        pf=self.result[9];self.assertEqual((pf['untouched_records'],pf['protected_token_count'],pf['internal_quotes'],pf['NBSP'],pf['literal_percent_glyphs']),(98,874,36,2,6))
        self.assertEqual(pf['proposal_simulation_sha256'],'fd9faec86a59504f7844cf0be42577bba7d369f6450da8007314fc29a6846878')
        self.assertFalse(pf['simulated_INF_saved'])
    def test_iso_independent_scopes(self):
        a,b=self.result[7:9];self.assertEqual((a['historical_selected_ID_count'],a['exact_current_wording_matches'],a['current_wordings_absent_from_ISO']),(63,60,957))
        self.assertEqual((b['historical_selected_ID_count'],b['exact_current_wording_matches'],b['current_wordings_absent_from_ISO']),(667,666,351))
        self.assertIn(pub.CAMERA,a['superseded_historical_IDs']);self.assertEqual(b['superseded_historical_IDs'],[pub.CAMERA])
    def test_explicit_camera_lineage(self):
        line=self.result[6];self.assertEqual(line['new_primary_ID_delta'],0)
        self.assertEqual((line['prior_text'],line['current_text']),('카메라 확대','카메라 줌'))
        self.assertEqual(line['prior_catalog_record'],next(r for r in self.result[1]['records'] if r['id']==pub.CAMERA))
    def test_exact_decades_only(self):
        for identity,(source,text) in h.DECADES.items():
            h.check_text(identity,source,text)
            for i,s,t in [(identity,source,text+'1'),(identity,source+'!',text),('global_en:OTHER',source,text)]:
                with self.assertRaises(ValueError):h.check_text(i,s,t)
            with self.assertRaises(ValueError):validate(source,text)
    def test_general_numeric_order(self):
        with self.assertRaises(ValueError):h.check_text('global_en:OTHER','3 then 5','5 다음 3')
    def test_percent_only_six_exact_labels(self):
        with self.assertRaises(ValueError):h.check_text('global_en:OTHER','Rate%','비율%')
        identity=next(iter(h.PERCENT_IDS))
        with self.assertRaises(ValueError):h.check_text(identity,'Rate%','비율%%')
        with self.assertRaises(ValueError):h.check_text(identity,'Rate%','비율')
    def test_raw_controls(self):
        for c in ('\n','\t','\u2028','\u2029','\u0085'):
            with self.assertRaises(ValueError):h.check_text('global_en:X','abc','한'+c)
    def test_tokens_blank_quotes_nbsp_spaces(self):
        for a,b in [(r'a\n\nb',r'가\n나'),('"a"','가'),('a\xa0','가 '),(' a','가'),('a ','가'),('<0.8>a','<0.9>가')]:
            with self.assertRaises(ValueError):h.check_text('global_en:X',a,b)
    def test_draft_tamper(self):self.reject_mutation(lambda d,c,r:d['entries'][0].update(draft_text='변경'))
    def test_context_tamper(self):self.reject_mutation(lambda d,c,r:c['entries'][0]['source_record'].update(line_offset=0),repin=True)
    def test_duplicate_scope(self):self.reject_mutation(lambda d,c,r:d['entries'].append(copy.deepcopy(d['entries'][0])),repin=True)
    def test_missing_scope(self):self.reject_mutation(lambda d,c,r:d['entries'].pop(),repin=True)
    def test_review_wording_tamper(self):self.reject_mutation(lambda d,c,r:r['reviewer_findings']['records'][0].update(reviewed_draft_text='변경'),repin=True)
    def test_approval_rejected(self):self.reject_mutation(lambda d,c,r:d.update(human_approval=True),repin=True)
    def test_entry_approval_rejected(self):self.reject_mutation(lambda d,c,r:r['reviewer_findings']['records'][0].update(human_approval=True),repin=True)
    def test_review_defect_rejected(self):self.reject_mutation(lambda d,c,r:r.update(confirmed_semantic_errors=['defect']),'results_statistics',repin=True)
    def test_frontend_verdict_rejected(self):self.reject_mutation(lambda d,c,r:r['entries'][0].update(semantic_verdict='pending'),'remaining_frontend',repin=True)
    def test_overlap_rejected(self):
        spec,docs=self.package();identity=docs[0]['entries'][0]['id']
        with self.assertRaises(ValueError):h.append_package({identity:{}},self.rows,*docs,spec)
    def test_iso_text_equality_not_id_only(self):
        records=[dict(id='x',wording_id='w',draft_text='new')];built=[dict(id='x',wording_id='w',text='old')]
        self.assertEqual(h.iso_accounting(records,built)['exact_current_wording_matches'],0)
    def test_future_metadata_tamper(self):
        catalog=dict(records=copy.deepcopy(self.records),explicit_current_wording_supersessions=self.result[1]['explicit_current_wording_supersessions']+[self.result[6]],selection_accounting_by_ISO={'ISO003':self.result[7],'ISO004':self.result[8]})
        with patch.object(pub,'assemble_current',return_value=self.result):
            self.assertEqual(len(h.load_current_007(PackageInputs(ROOT),catalog)),1017)
            catalog['records'][0]['draft_text']='변경'
            with self.assertRaises(ValueError):h.load_current_007(PackageInputs(ROOT),catalog)
    def test_exact_packages_replayed(self):
        self.assertEqual(set(self.result[10]),{s['kind'] for s in self.pins['packages']})
    def test_no_live_admin_inputs(self):
        self.assertFalse({'README.md','docs/STATUS.md'}&set(self.result[0].hashes))
    def test_administrative_filter_is_exact_not_glob(self):
        from replay_draft_reviews_015 import without_admin
        original={'README.md':'a','docs/STATUS.md':'b','work/package/README.md':'c','extracted/disc/default.xbe':'d','workspace/text/translation/ko_strings.json':'e'}
        self.assertEqual(set(without_admin(original)),set(original)-{'README.md','docs/STATUS.md'})
    def test_readonly_reviews_replayed(self):
        evidence=pub.replay_reviews(PackageInputs(ROOT),self.pins)
        self.assertEqual(len(evidence),4)
        for entry in evidence:
            self.assertEqual(entry['returncode'],0)
            if 'administrative_guard_scope' in entry:
                scope=entry['administrative_guard_scope'];self.assertFalse(scope['historical_live_document_preservation_claim_renewed'])
                self.assertEqual(scope['excluded_historical_administrative_guards'],['README.md','docs/STATUS.md'])
    def test_settings_nonadministrative_guard_tamper_rejected(self):
        import importlib.util
        from replay_draft_reviews_015 import without_admin
        spec=importlib.util.spec_from_file_location('guard_negative_settings',ROOT/'work/settings_control_review_001/verify_review.py')
        reviewer=importlib.util.module_from_spec(spec);spec.loader.exec_module(reviewer)
        bundle=reviewer.get_bundle();bundle['guards']=without_admin(bundle['guards']);bundle['actual_guards']=without_admin(bundle['actual_guards'])
        self.assertEqual(len(bundle['guards']),85);reviewer.validate(bundle)
        for target in bundle['guards']:
            bad=copy.deepcopy(bundle);bad['actual_guards'][target]='0'*64
            with self.assertRaises(ValueError,msg=target):reviewer.validate(bad)
    def test_results_nonadministrative_guard_tamper_rejected(self):
        import importlib.util
        from replay_draft_reviews_015 import without_admin
        spec=importlib.util.spec_from_file_location('guard_negative_results',ROOT/'work/results_statistics_review_001/verify_review.py')
        reviewer=importlib.util.module_from_spec(spec);spec.loader.exec_module(reviewer)
        pins=json.loads((ROOT/'work/results_statistics_review_001/pins.json').read_bytes());pins['preservation']=without_admin(pins['preservation'])
        reviewer.verify_pins(pins,True)
        # Pure in-memory corruption of immutable and preserved asset expectations, no input writes.
        for group in ('inputs','preservation'):
            target=next(k for k,v in pins[group].items() if 'sha256' in v)
            bad=copy.deepcopy(pins);bad[group][target]['sha256']='0'*64
            with self.assertRaises(ValueError):reviewer.verify_pins(bad,True)

if __name__=='__main__':unittest.main()
