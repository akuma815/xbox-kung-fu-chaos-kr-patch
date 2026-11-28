"""Current573 aggregate review, exact disjoint append and preservation tests."""
import copy
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'workspace/scripts'))
import publish_draft_checkpoint_012 as p
import draft_checkpoint_004 as h
from draft_checkpoint import Inputs,sha
from draft_checkpoint_003 import bind_iso_selection


class Current573(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        (cls.inputs,cls.previous,cls.rows,cls.raw,cls.records,cls.batches,cls.new_ids,cls.selection,
         cls.preflight,cls.specs)=p.assemble_current()
        cls.current={r['id']:r for r in cls.records};cls.old={r['id']:r for r in cls.previous['records']}
        cls.source=json.loads((ROOT/p.SOURCE_CONTEXT).read_bytes())
        cls.review=json.loads((ROOT/p.REVIEW).read_bytes())
        cls.validation=json.loads((ROOT/p.VALIDATION).read_bytes())
        cls.documents={s['cluster']:(json.loads((ROOT/s['draft_path']).read_bytes()),
                        json.loads((ROOT/s['context_path']).read_bytes())) for s in cls.specs}

    def append_args(self,index=0):
        spec=copy.deepcopy(self.specs[index]);draft,context=copy.deepcopy(self.documents[spec['cluster']])
        return dict(current=copy.deepcopy(self.old),rows=self.rows,source=self.source,draft=draft,
                    context=context,review=copy.deepcopy(self.review),spec=spec)

    def review_args(self,index=0):
        s=self.specs[index]
        return dict(review=copy.deepcopy(self.review),draft_path=s['draft_path'],draft_sha=s['draft_sha'],
                    context_path=s['context_path'],context_sha=s['context_sha'])

    def test_exact573_unique_source_order(self):
        self.assertEqual(len(self.records),len(self.current));self.assertEqual(len(self.current),573)
        self.assertEqual([r['id'] for r in self.records],[r['id'] for r in self.rows if r['id'] in self.current])

    def test_all463_prior_records_exactly_unchanged(self):
        for identity,old in self.old.items():self.assertEqual(self.current[identity],old)

    def test_exact110_new_scope_no_other_authored_entries(self):
        locks={u['record_ids']['lock'] for u in self.source['functional_units']}-{None}
        expected=set(self.source['primary_description_ids'])|locks
        self.assertEqual(len(self.new_ids),110);self.assertEqual(set(self.new_ids),expected)
        self.assertEqual(set(self.current)-set(self.old),expected);self.assertFalse(expected&set(self.old))
        self.assertEqual(len(locks),22);self.assertEqual(len(self.source['primary_description_ids']),88)

    def test_no_invented_survival1_lock(self):
        self.assertNotIn('global_en:LOCK_LEVEL_SURVIVAL1',self.current)

    def test_three_batches30_45_35_and_all23_units(self):
        self.assertEqual([b['current_catalog_records'] for b in self.batches],[30,45,35])
        units=[u for b in self.batches for u in b['complete_units']]
        self.assertEqual(len(units),len(set(units)));self.assertEqual(len(units),23)

    def test_all110_review_bound_unselected_unapproved(self):
        for identity in self.new_ids:
            r=self.current[identity]
            self.assertEqual(r['independent_review_sha256'],p.REVIEW_SHA)
            self.assertEqual(r['human_approval'],'not_received')
            for key in ('selected_for_product_build','selected_for_development_build','selected_for_release_build',
                        'distribution_eligible','historical_ISO003_ID_membership','exact_current_wording_in_ISO003'):
                self.assertIs(r[key],False)

    def test_same_review_scoped_to_three_distinct_packages(self):
        for i,s in enumerate(self.specs):
            view=h.aggregate_review_view(**self.review_args(i))
            self.assertEqual(len(view['entries']),s['count'])
            self.assertEqual({e['id'] for e in view['entries']},{e['id'] for e in self.documents[s['cluster']][0]['entries']})
        self.assertEqual(len({s['review_path'] for s in self.specs}),1)

    def test_future573_reload_cache_is_package_scoped(self):
        reloaded=h.load_current_004(Inputs(ROOT),dict(self.previous,records=self.records),{},self.rows,p.BASELINE_SHA)
        self.assertEqual(reloaded,self.current)

    def test543_controls_and542_untouched(self):
        self.assertEqual(self.preflight['protected_token_count'],543);self.assertEqual(self.preflight['untouched_records'],542)
        self.assertTrue(self.preflight['no_op_exact_roundtrip']);self.assertFalse(self.preflight['simulated_INF_saved'])
        self.assertEqual(sum(b['protected_tokens'] for b in self.batches),0)

    def test_eight_internal_quotes_preserved(self):
        self.assertEqual(sum(r['draft_text'].count('"') for r in self.records),8)

    def test_iso63_historical61_exact512_absent(self):
        self.assertEqual(self.selection['historical_selected_ID_count'],63)
        self.assertEqual(self.selection['exact_current_wording_matches'],61)
        self.assertEqual(self.selection['current_wordings_absent_from_ISO'],512)
        self.assertEqual(self.selection['historical_wording_bindings'],self.previous['selection_accounting']['historical_wording_bindings'])
        self.assertEqual(self.selection['superseded_historical_IDs'],self.previous['selection_accounting']['superseded_historical_IDs'])

    def test_all_new_wording_exact_from_frozen_drafts(self):
        for draft,context in self.documents.values():
            for entry in draft['entries']:self.assertEqual(self.current[entry['id']]['draft_text'],entry['draft_text'])

    def test_aggregate_context_scopes_complete(self):
        for draft,context in self.documents.values():
            self.assertEqual(len(draft['entries']),len(context['entries']))
            for entry in context['entries']:
                self.assertEqual(self.current[entry['id']]['full_functional_unit_refs'],entry['full_functional_unit_refs'])

    def test_prior463_and_serializer_hashes_frozen(self):
        self.assertEqual(sha((ROOT/p.PREVIOUS).read_bytes()),p.PREVIOUS_SHA)
        self.assertEqual(sha((ROOT/p.SERIALIZER).read_bytes()),p.SERIALIZER_SHA)
        for path,digest in p.PINNED_HELPERS.items():self.assertEqual(sha((ROOT/path).read_bytes()),digest)

    def test_repeated_assembly_exact(self):
        result=p.assemble_current()
        self.assertEqual(result[4:],(self.records,self.batches,self.new_ids,self.selection,self.preflight,self.specs))

    def test_review_wrong_draft_hash_rejected(self):
        args=self.review_args();args['draft_sha']='0'*64
        with self.assertRaisesRegex(ValueError,'hash binding'):h.aggregate_review_view(**args)

    def test_review_wrong_package_context_rejected(self):
        args=self.review_args();args['context_path']=self.specs[1]['context_path'];args['context_sha']=self.specs[1]['context_sha']
        with self.assertRaisesRegex(ValueError,'hash binding'):h.aggregate_review_view(**args)

    def test_duplicate_package_rejected(self):
        args=self.review_args();args['review']['package_bindings'].append(copy.deepcopy(args['review']['package_bindings'][0]))
        with self.assertRaisesRegex(ValueError,'Duplicate aggregate package'):h.aggregate_review_view(**args)

    def test_duplicate_cross_package_id_rejected(self):
        args=self.review_args();packages=args['review']['package_bindings'];packages[1]['reviewed_ids'][0]=packages[0]['reviewed_ids'][0]
        with self.assertRaisesRegex(ValueError,'union'):h.aggregate_review_view(**args)

    def test_missing_entry_review_rejected(self):
        args=self.review_args();args['review']['entry_reviews'].pop()
        with self.assertRaisesRegex(ValueError,'coverage'):h.aggregate_review_view(**args)

    def test_duplicate_unit_review_rejected(self):
        args=self.review_args();args['review']['unit_reviews'].append(copy.deepcopy(args['review']['unit_reviews'][0]))
        with self.assertRaisesRegex(ValueError,'Duplicate reviewed unit'):h.aggregate_review_view(**args)

    def test_missing_whole_unit_id_rejected(self):
        args=self.review_args();args['review']['unit_reviews'][0]['reviewed_ids'].pop()
        with self.assertRaisesRegex(ValueError,'whole-unit coverage'):h.aggregate_review_view(**args)

    def test_confirmed_issue_rejected(self):
        for key in ('confirmed_semantic_issues','confirmed_mechanical_issues'):
            args=self.review_args();args['review'][key]=[{'id':'problem'}]
            with self.subTest(key=key):
                with self.assertRaisesRegex(ValueError,'confirmed issues'):h.aggregate_review_view(**args)

    def test_review_approval_runtime_or_layout_rejected(self):
        for key in ('human_approval','selected_for_build','distribution_eligible','runtime_verified','layout_verified'):
            args=self.review_args();args['review'][key]=True
            with self.subTest(key=key):
                with self.assertRaises(ValueError):h.aggregate_review_view(**args)

    def test_review_guard_drift_rejected(self):
        args=self.review_args();args['review']['source_guards_unchanged']=False
        with self.assertRaisesRegex(ValueError,'guard drift'):h.aggregate_review_view(**args)

    def test_review_added_control_claim_rejected(self):
        args=self.review_args();args['review']['mechanics']['protected_token_count']=1
        with self.assertRaisesRegex(ValueError,'mechanical'):h.aggregate_review_view(**args)

    def test_append_overlap_rejected(self):
        args=self.append_args();identity=args['draft']['entries'][0]['id'];args['current'][identity]=self.current[identity]
        with self.assertRaisesRegex(ValueError,'overlap'):h.append_description_batch(**args)

    def test_append_missing_entry_rejected(self):
        args=self.append_args();args['draft']['entries'].pop()
        with self.assertRaises(ValueError):h.append_description_batch(**args)

    def test_append_source_raw_tamper_rejected(self):
        args=self.append_args();args['context']['entries'][0]['source_record']['raw_line_hex']='00'
        with self.assertRaisesRegex(ValueError,'raw source'):h.append_description_batch(**args)

    def test_append_wrong_role_join_rejected(self):
        args=self.append_args();args['context']['entries'][0]['full_functional_unit_refs'][0]['roles']=['lock']
        with self.assertRaisesRegex(ValueError,'role/unit'):h.append_description_batch(**args)

    def test_append_full_unit_tamper_rejected(self):
        args=self.append_args();args['context']['full_functional_units'][0]['asset']='bad'
        with self.assertRaisesRegex(ValueError,'functional unit'):h.append_description_batch(**args)

    def test_append_authored_wording_tamper_rejected(self):
        args=self.append_args();args['draft']['entries'][0]['draft_text']+='X'
        with self.assertRaisesRegex(ValueError,'authored'):h.append_description_batch(**args)

    def test_review_text_hash_tamper_rejected(self):
        args=self.append_args();args['review']['entry_reviews'][0]['draft_utf8_sha256']='0'*64
        with self.assertRaisesRegex(ValueError,'text hash'):h.append_description_batch(**args)

    def test_context_utf16_tamper_rejected(self):
        args=self.append_args();args['context']['entries'][0]['draft_value_utf16le_hex']='00'
        with self.assertRaisesRegex(ValueError,'UTF16'):h.append_description_batch(**args)

    def test_review_source_number_tamper_rejected(self):
        args=self.append_args();args['review']['entry_reviews'][0]['integer_sequence']=['9']
        with self.assertRaisesRegex(ValueError,'integer sequence'):h.append_description_batch(**args)

    def test_context_added_control_rejected(self):
        args=self.append_args();args['context']['entries'][0]['protected_controls']=[r'\n']
        with self.assertRaisesRegex(ValueError,'controls'):h.append_description_batch(**args)

    def test_validation_extra_batch_rejected(self):
        validation=copy.deepcopy(self.validation);validation['batches']['combat_rules']={}
        with self.assertRaisesRegex(ValueError,'batch scope'):p.package_specs(validation)

    def test_validation_wrong_count_rejected(self):
        validation=copy.deepcopy(self.validation);validation['batches']['titanic_dino']['checks']['candidate_records']=31
        with self.assertRaisesRegex(ValueError,'counts'):p.package_specs(validation)

    def test_final_catalog_metadata_without_image_io(self):
        # Test only serialization. Fake test evidence is never written. Actual
        # publication separately requires the real test log and full ISO hashes.
        original=Inputs.document
        fake=dict(status='PASS',failures=0,errors=0,skipped=0,tests_run=1,tested_source_sha256={})
        def document(instance,path,expected=None):
            if path==p.TEST_LOG:
                instance.hashes[path]='0'*64;return copy.deepcopy(fake)
            return original(instance,path,expected)
        with patch.object(Inputs,'document',document),patch.object(Inputs,'stream',lambda *a:None):
            inputs,outputs,catalog,preflight=p.build_checkpoint()
        self.assertEqual(set(outputs),{p.CATALOG,p.PREFLIGHT,'docs/translation_progress_012.md','docs/draft_text_preflight_006.md'})
        self.assertEqual(catalog['explicit_current_wording_supersessions'],self.previous['explicit_current_wording_supersessions'])
        self.assertEqual(len(catalog['explicit_current_wording_supersessions']),5)
        self.assertEqual(catalog['observed_development_ISO'],self.previous['observed_development_ISO'])
        self.assertEqual(catalog['separate_biography_catalog'],self.previous['separate_biography_catalog'])
        self.assertEqual(sum(b['current_catalog_records'] for b in catalog['batches']),573)
        self.assertEqual(catalog['selected_by_ISO_build_records'],61)
        self.assertEqual(catalog['in_memory_preflight']['sha256'],sha(outputs[p.PREFLIGHT]))
        self.assertEqual(preflight['new_supersessions'],0)
        self.assertEqual(preflight['inherited_wording_supersessions'],self.previous['explicit_current_wording_supersessions'])


if __name__=='__main__':unittest.main()
