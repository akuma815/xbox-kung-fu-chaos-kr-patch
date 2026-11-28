"""Current668 exact source, review, erratum, selection and preservation tests."""
import copy
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'workspace/scripts'))
import publish_draft_checkpoint_013 as p
import draft_checkpoint_005 as h
from draft_checkpoint import Inputs,json_bytes,sha,write_new_outputs


class Current668(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        (cls.inputs,cls.previous,cls.rows,cls.raw,cls.records,cls.batches,cls.new_ids,cls.selection,
         cls.preflight,cls.specs,cls.repro)=p.assemble_current()
        cls.old={r['id']:r for r in cls.previous['records']};cls.current={r['id']:r for r in cls.records}
        cls.source={r['id']:r for r in cls.rows}
        cls.verifier=h.module(h.PackageInputs(ROOT),h.VERIFIER,h.VERIFIER_SHA)
        cls.documents=[tuple(json.loads((ROOT/s[k+'_path']).read_bytes()) for k in ('draft','context','review')) for s in cls.specs]

    def args(self,index=0):
        draft,context,review=copy.deepcopy(self.documents[index]);spec=copy.deepcopy(self.specs[index])
        return dict(current=copy.deepcopy(self.old),rows=self.rows,draft=draft,context=context,review=review,
            spec=spec,view=h.review_view(review,spec),token_checks=self.verifier.token_checks)

    def test668_unique_source_order(self):
        self.assertEqual(len(self.records),668);self.assertEqual(len(self.current),668)
        self.assertEqual([r['id'] for r in self.records],[r['id'] for r in self.rows if r['id'] in self.current])

    def test_all573_records_exact(self):
        for identity,record in self.old.items():self.assertEqual(self.current[identity],record)

    def test95_disjoint_exact_authored_scope(self):
        ids=[e['id'] for d,c,r in self.documents for e in d['entries']]
        self.assertEqual(len(ids),len(set(ids)));self.assertEqual(len(ids),95)
        self.assertEqual(set(ids),set(self.current)-set(self.old));self.assertFalse(set(ids)&set(self.old))
        self.assertEqual([b['current_catalog_records'] for b in self.batches],[16,58,21])

    def test761_controls447_untouched_no_inf(self):
        self.assertEqual(self.preflight['protected_token_count'],761)
        self.assertEqual(self.preflight['untouched_records'],447)
        self.assertTrue(self.preflight['no_op_exact_roundtrip']);self.assertFalse(self.preflight['simulated_INF_saved'])
        self.assertEqual(sum(b['protected_tokens'] for b in self.batches),218)

    def test34_quotes_two_nbsp(self):
        self.assertEqual(sum(r['draft_text'].count('"') for r in self.records),34)
        self.assertEqual(sum(r['draft_text'].count('\xa0') for r in self.records),2)

    def test_new95_unselected_and_unapproved(self):
        for identity in self.new_ids:
            r=self.current[identity];self.assertEqual(r['human_approval'],'not_received')
            for key in ('selected_for_product_build','selected_for_development_build','selected_for_release_build',
                        'distribution_eligible','historical_ISO003_ID_membership','exact_current_wording_in_ISO003'):
                self.assertIs(r[key],False)

    def test63_historical61_exact607_absent(self):
        self.assertEqual(self.selection['historical_selected_ID_count'],63)
        self.assertEqual(self.selection['exact_current_wording_matches'],61)
        self.assertEqual(self.selection['current_wordings_absent_from_ISO'],607)
        self.assertEqual(self.selection['historical_wording_bindings'],self.previous['selection_accounting']['historical_wording_bindings'])
        self.assertEqual(self.selection['superseded_historical_IDs'],self.previous['selection_accounting']['superseded_historical_IDs'])

    def test_all_authored_prose_exact(self):
        for draft,context,review in self.documents:
            for entry in draft['entries']:self.assertEqual(self.current[entry['id']]['draft_text'],entry['draft_text'])

    def test_all_packages_reproduced(self):
        self.assertEqual(set(self.repro),{'combat','training','character'})
        self.assertEqual([len(self.repro[k]['artifacts']) for k in ('combat','training','character')],[3,2,3])

    def test_character_authored_and_physical_order_distinct(self):
        draft,context,review=self.documents[2]
        self.assertNotEqual([e['id'] for e in draft['entries']],[e['id'] for e in context['entries']])
        self.assertEqual({e['id'] for e in draft['entries']},{e['id'] for e in context['entries']})

    def test_CAPTAIIN_preserved(self):
        self.assertIn('global_en:IDS_SC_CAPTAIIN_SPECIAL',self.current)
        self.assertNotIn('global_en:IDS_SC_CAPTAIN_SPECIAL',self.current)

    def test_empty_and_untraced_training_keys_excluded(self):
        self.assertNotIn('global_en:IDS_TRAIN_WOOD_SUB',self.new_ids)
        for identity in self.new_ids:self.assertNotEqual(self.source[identity]['raw_value'],'')

    def test_review_and_raw_hashes_exact(self):
        for spec in self.specs:
            for key in ('draft','context','review'):
                self.assertEqual(sha((ROOT/spec[key+'_path']).read_bytes()),spec[key+'_sha'])

    def test_corrected_citation_not_translation_replacement(self):
        erratum,corrected=h.corrected_context(h.PackageInputs(ROOT))
        self.assertTrue(erratum['no_translation_changes'])
        question=next(q for q in corrected['semantic_questions'] if q['id']=='taunt_threshold')
        self.assertIn('IDS_INSTRUCT_VAR_NINJA_3',question['evidence_keys'])
        self.assertNotIn('IDS_INSTRUCT_VAR_LAM_3',question['evidence_keys'])
        self.assertIn('FIVE',self.source['global_en:IDS_INSTRUCT_VAR_NINJA_3']['raw_value'])
        self.assertIn('10 lives',self.source['global_en:IDS_INSTRUCT_VAR_LAM_3']['raw_value'])
        self.assertEqual(self.documents[1][1]['corrected_source_context'],corrected)

    def test_future668_loader(self):
        loaded=h.load_current_005(h.PackageInputs(ROOT),dict(self.previous,records=self.records),{},self.rows,p.BASELINE_SHA)
        self.assertEqual(loaded,self.current)

    def test_repeat_assembly_exact(self):
        self.assertEqual(p.assemble_current()[4:],(self.records,self.batches,self.new_ids,self.selection,self.preflight,self.specs,self.repro))

    def test_overlap_rejected(self):
        a=self.args();identity=a['draft']['entries'][0]['id'];a['current'][identity]=self.current[identity]
        with self.assertRaisesRegex(ValueError,'overlaps'):h.append_package(**a)

    def test_draft_prose_or_duplicate_rejected(self):
        for duplicate in (False,True):
            a=self.args()
            if duplicate:a['draft']['entries'].append(a['draft']['entries'][0])
            else:a['draft']['entries'][0]['draft_text']+='x'
            with self.assertRaisesRegex(ValueError,'draft content'):h.append_package(**a)

    def test_context_full_unit_tamper_rejected(self):
        a=self.args(1);a['context']['complete_training_units'][0]['bad']='changed'
        with self.assertRaisesRegex(ValueError,'complete context'):h.append_package(**a)

    def test_context_raw_tamper_rejected(self):
        a=self.args();a['context']['entries'][0]['source_record']['raw_line_hex']='00'
        with self.assertRaisesRegex(ValueError,'complete context'):h.append_package(**a)

    def test_review_prose_hash_tamper_rejected(self):
        a=self.args();a['review']['entries'][0]['wording_sha256']='0'*64
        with self.assertRaisesRegex(ValueError,'review content'):h.append_package(**a)

    def test_unreviewed_character_rejected(self):
        review=copy.deepcopy(self.documents[2][2]);review['independent_review_completed']=False
        with self.assertRaisesRegex(ValueError,'incomplete'):h.character_review_view(review,self.specs[2])

    def test_character_missing_entry_rejected(self):
        review=copy.deepcopy(self.documents[2][2]);review['entries'].pop()
        with self.assertRaisesRegex(ValueError,'count'):h.character_review_view(review,self.specs[2])

    def test_character_confirmed_error_rejected(self):
        review=copy.deepcopy(self.documents[2][2]);review['summary']['confirmed_new_meaning_errors']=1
        with self.assertRaisesRegex(ValueError,'scope'):h.character_review_view(review,self.specs[2])

    def test_character_wrong_package_hash_rejected(self):
        spec=dict(self.specs[2],context_sha='0'*64)
        with self.assertRaisesRegex(ValueError,'binding'):h.character_review_view(self.documents[2][2],spec)

    def test_missing_erratum_rejected(self):
        review=copy.deepcopy(self.documents[0][2]);review['context_erratum']['sha256']='0'*64
        with self.assertRaisesRegex(ValueError,'erratum'):h.combat_review_view(review,self.specs[0])

    def test_reversed_taunt_correction_rejected(self):
        review=copy.deepcopy(self.documents[0][2]);review['confirmed_context_evidence_errors'][0]['correct_key']='IDS_INSTRUCT_VAR_LAM_3'
        with self.assertRaisesRegex(ValueError,'context error'):h.combat_review_view(review,self.specs[0])

    def test_extra_context_error_rejected(self):
        review=copy.deepcopy(self.documents[0][2]);review['confirmed_context_evidence_errors'].append({'id':'other'})
        with self.assertRaisesRegex(ValueError,'one bound'):h.combat_review_view(review,self.specs[0])

    def test_confirmed_translation_error_rejected(self):
        review=copy.deepcopy(self.documents[1][2]);review['confirmed_translation_errors']=[{'id':'error'}]
        with self.assertRaisesRegex(ValueError,'translation error'):h.combat_review_view(review,self.specs[1])

    def test_review_flags_rejected(self):
        for key in ('human_approval','selected_for_build','distribution_eligible','runtime_verified','build_eligible'):
            review=copy.deepcopy(self.documents[0][2]);review[key]=True
            with self.subTest(key=key):
                with self.assertRaises(ValueError):h.combat_review_view(review,self.specs[0])

    def test_review_missing_duplicate_entry_rejected(self):
        for duplicate in (False,True):
            review=copy.deepcopy(self.documents[0][2])
            if duplicate:review['entries'].append(review['entries'][0])
            else:review['entries'].pop()
            with self.assertRaises(ValueError):h.combat_review_view(review,self.specs[0])

    def test_review_wrong_control_totals_rejected(self):
        review=copy.deepcopy(self.documents[1][2]);review['mechanical_result']['ordered_controls']=174
        with self.assertRaisesRegex(ValueError,'totals'):h.combat_review_view(review,self.specs[1])

    def test_review_wording_hash_independently_checked(self):
        entry=copy.deepcopy(self.documents[0][2]['entries'][0]);entry['wording_sha256']='0'*64
        row=self.source[entry['id']];text=self.current[entry['id']]['draft_text']
        with self.assertRaisesRegex(ValueError,'wording hash'):h.verify_combat_entry(entry,row,text,self.verifier.token_checks)

    def test_review_source_hash_independently_checked(self):
        entry=copy.deepcopy(self.documents[0][2]['entries'][0]);entry['source_line_sha256']='0'*64
        with self.assertRaisesRegex(ValueError,'source hash'):
            h.verify_combat_entry(entry,self.source[entry['id']],self.current[entry['id']]['draft_text'],self.verifier.token_checks)

    def test_quote_per_row_not_only_total(self):
        with self.assertRaisesRegex(ValueError,'Quote row'):self.verifier.token_checks('"A"'+r'\nB','A'+r'\n'+'"B"')

    def test_nbsp_per_row_not_only_total(self):
        with self.assertRaisesRegex(ValueError,'NBSP row'):self.verifier.token_checks('A\xa0'+r'\nB','A'+r'\n'+'B\xa0')

    def test_significant_trailing_space_rejected(self):
        with self.assertRaisesRegex(ValueError,'Trailing spaces'):self.verifier.token_checks('A '+r'\nB','A'+r'\nB')

    def test_blank_row_rejected(self):
        with self.assertRaisesRegex(ValueError,'Blank row'):self.verifier.token_checks(r'A\n\nB',r'A\nX\nB')

    def test_number_sequence_rejected(self):
        with self.assertRaisesRegex(ValueError,'Decimal'):self.verifier.token_checks('3 then 5','5 then 3')

    def test_unknown_controls_and_raw_newline_rejected(self):
        from preflight_draft_text_001 import scan
        with self.assertRaises(ValueError):scan(r'A\z')
        with self.assertRaises(ValueError):self.verifier.token_checks('A','A\nB')

    def test_external_evidence_readonly_boundary(self):
        inputs=h.PackageInputs(ROOT)
        with self.assertRaises(ValueError):inputs.external_read('relative.png','0'*64)
        with self.assertRaises(ValueError):inputs.external_read(str(ROOT/'README.md'),'0'*64)
        with self.assertRaises(ValueError):inputs.path(str(ROOT.parent/'outside.json'))

    def test_live_progress_documents_not_semantic_inputs(self):
        self.assertNotIn('README.md',self.inputs.hashes);self.assertNotIn('docs/STATUS.md',self.inputs.hashes)
        targets={(ROOT/'README.md').resolve(),(ROOT/'docs/STATUS.md').resolve()}
        original=Path.read_bytes
        def guarded(path):
            if path.resolve() in targets:raise AssertionError('Unexpected live administrative document read')
            return original(path)
        with patch.object(Path,'read_bytes',guarded):
            result=p.assemble_current()
        self.assertEqual(result[4:],(self.records,self.batches,self.new_ids,self.selection,self.preflight,self.specs,self.repro))

    def test_original001_current_no002_promotion(self):
        spec=self.specs[2]
        self.assertEqual(spec['draft_path'],'work/character_panel_package_001/draft.json')
        self.assertEqual(spec['review_path'],'work/analysis/character_panel_review_001.json')
        clarification=json.loads((ROOT/p.CLARIFICATION).read_bytes())
        self.assertEqual(sha((ROOT/p.CLARIFICATION).read_bytes()),p.CLARIFICATION_SHA)
        self.assertFalse(clarification['package002_selected']);self.assertFalse(clarification['review002_created'])
        self.assertEqual(len(clarification['real_input_drift_fail_closed']),5)
        self.assertTrue(all(c['rejected'] for c in clarification['real_input_drift_fail_closed']))

    def test_no_overwrite_no_partial_creation(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);(root/'a.json').write_bytes(b'old')
            with self.assertRaises(FileExistsError):write_new_outputs(Inputs(root),{'a.json':b'new','b.json':b'new'})
            self.assertEqual((root/'a.json').read_bytes(),b'old');self.assertFalse((root/'b.json').exists())

    def test_readback_check_existing(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);outputs={'a.json':json_bytes({'x':1})}
            hashes=write_new_outputs(Inputs(root),outputs)
            self.assertEqual(write_new_outputs(Inputs(root),outputs,True),hashes)
            with self.assertRaises(ValueError):write_new_outputs(Inputs(root),{'a.json':b'bad'},True)

    def test_input_drift_stops_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);(root/'source.json').write_bytes(b'old');inputs=Inputs(root);inputs.read('source.json')
            (root/'source.json').write_bytes(b'changed')
            with self.assertRaises(ValueError):write_new_outputs(inputs,{'out.json':b'{}'})
            self.assertFalse((root/'out.json').exists())

    def test_final_metadata_without_expensive_iso_reads(self):
        original=Inputs.document
        fake=dict(status='PASS',failures=0,errors=0,skipped=0,tests_run=1,tested_source_sha256={})
        def document(instance,path,expected=None):
            if path==p.TEST_LOG:instance.hashes[path]='0'*64;return copy.deepcopy(fake)
            return original(instance,path,expected)
        # Producers' true byte reproduction is separately exercised by publication.
        with patch.object(Inputs,'document',document),patch.object(Inputs,'stream',lambda *a:None),patch.object(p,'reproduce',wraps=p.reproduce):
            inputs,outputs,catalog,preflight=p.build_checkpoint()
        self.assertEqual(set(outputs),{p.CATALOG,p.PREFLIGHT,'docs/translation_progress_013.md','docs/draft_text_preflight_007.md'})
        self.assertEqual(catalog['explicit_current_wording_supersessions'],self.previous['explicit_current_wording_supersessions'])
        self.assertEqual(len(catalog['explicit_current_wording_supersessions']),5)
        self.assertEqual(catalog['observed_development_ISO'],self.previous['observed_development_ISO'])
        self.assertEqual(catalog['separate_biography_catalog'],self.previous['separate_biography_catalog'])
        self.assertEqual(sum(b['current_catalog_records'] for b in catalog['batches']),668)
        self.assertEqual(catalog['in_memory_preflight']['sha256'],sha(outputs[p.PREFLIGHT]))
        self.assertEqual(preflight['new_supersessions'],0)
        self.assertEqual(preflight['inherited_wording_supersessions'],self.previous['explicit_current_wording_supersessions'])
        self.assertEqual(catalog['human_approved_records'],0);self.assertEqual(catalog['release_eligible_records'],0)


if __name__=='__main__':unittest.main()
