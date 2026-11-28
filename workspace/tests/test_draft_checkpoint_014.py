"""Current753 exact preservation, review binding, negative and future-reader tests."""
import copy
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'workspace/scripts'))
import publish_draft_checkpoint_014 as p
import draft_checkpoint_006 as h
from draft_checkpoint import Inputs,json_bytes,sha,write_new_outputs

class Current753(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        (cls.inputs,cls.previous,cls.rows,cls.raw,cls.records,cls.batches,cls.new_ids,cls.selection,
         cls.preflight,cls.specs,cls.repro)=p.assemble_current()
        cls.old={r['id']:r for r in cls.previous['records']};cls.current={r['id']:r for r in cls.records};cls.source={r['id']:r for r in cls.rows}
        cls.documents=[tuple(json.loads((ROOT/s[k+'_path']).read_bytes()) for k in ('draft','context','review')) for s in cls.specs]

    def args(self,index=0):
        draft,context,review=copy.deepcopy(self.documents[index]);spec=copy.deepcopy(self.specs[index])
        return dict(current=copy.deepcopy(self.old),rows=self.rows,draft=draft,context=context,review=review,spec=spec)

    def test753_unique_source_order(self):
        self.assertEqual(len(self.records),753);self.assertEqual(len(self.current),753)
        self.assertEqual([r['id'] for r in self.records],[r['id'] for r in self.rows if r['id'] in self.current])

    def test_all668_exact(self):
        for identity,record in self.old.items():self.assertEqual(self.current[identity],record)

    def test85_disjoint_scope(self):
        self.assertEqual(len(set(self.new_ids)),85);self.assertEqual(set(self.new_ids),set(self.current)-set(self.old))
        self.assertEqual([b['current_catalog_records'] for b in self.batches],[64,21])

    def test823_controls362_untouched(self):
        self.assertEqual(self.preflight['protected_token_count'],823);self.assertEqual(self.preflight['untouched_records'],362)
        self.assertEqual([b['protected_tokens'] for b in self.batches],[58,4])
        self.assertTrue(self.preflight['no_op_exact_roundtrip']);self.assertFalse(self.preflight['simulated_INF_saved'])

    def test36_quotes2_nbsp(self):
        self.assertEqual(sum(r['draft_text'].count('"') for r in self.records),36)
        self.assertEqual(sum(r['draft_text'].count('\xa0') for r in self.records),2)

    def test_all85_unselected_unapproved(self):
        for identity in self.new_ids:
            r=self.current[identity];self.assertEqual(r['human_approval'],'not_received')
            for k in ('selected_for_product_build','selected_for_development_build','selected_for_release_build','distribution_eligible',
                'historical_ISO003_ID_membership','exact_current_wording_in_ISO003'):self.assertIs(r[k],False)

    def test63_historical61_current692_absent(self):
        self.assertEqual(self.selection['historical_selected_ID_count'],63);self.assertEqual(self.selection['exact_current_wording_matches'],61)
        self.assertEqual(self.selection['current_wordings_absent_from_ISO'],692)
        self.assertEqual(self.selection['historical_wording_bindings'],self.previous['selection_accounting']['historical_wording_bindings'])

    def test_exact_prose(self):
        for draft,context,review in self.documents:
            for entry in draft['entries']:self.assertEqual(self.current[entry['id']]['draft_text'],entry['draft_text'])

    def test_full_context_scope(self):
        self.assertEqual(self.documents[0][0]['scope']['original_context_targets'],60)
        self.assertEqual(len(self.documents[0][0]['scope']['explicitly_added_context_keys']),4)
        self.assertEqual(len(self.documents[0][1]['exact_source_context']['whole_current_biographies']),9)
        self.assertEqual(len(self.documents[1][1]['complete_ten_menu_lesson_units']),10)
        self.assertTrue(self.documents[1][1]['required_context_erratum']['applied'])

    def test_five_package_outputs_reproduce(self):
        self.assertEqual([len(self.repro[k]['artifacts']) for k in ('epilogue','training_menu')],[3,2])

    def test_review_hashes_exact(self):
        for spec in self.specs:
            for label in ('draft','context','review'):self.assertEqual(sha((ROOT/spec[label+'_path']).read_bytes()),spec[label+'_sha'])

    def test_future753_reader(self):
        loaded=h.load_current_006(h.PackageInputs(ROOT),dict(self.previous,records=self.records),{},self.rows,p.BASELINE_SHA)
        self.assertEqual(loaded,self.current)

    def test_future_reader_tamper_rejected(self):
        records=copy.deepcopy(self.records);next(r for r in records if r['id'] in self.new_ids)['draft_text']+='!'
        with self.assertRaises(ValueError):h.load_current_006(h.PackageInputs(ROOT),dict(self.previous,records=records),{},self.rows,p.BASELINE_SHA)

    def test_repeat_assembly_exact(self):
        self.assertEqual(p.assemble_current()[4:],(self.records,self.batches,self.new_ids,self.selection,self.preflight,self.specs,self.repro))

    def test_overlap_rejected(self):
        a=self.args();ident=a['draft']['entries'][0]['id'];a['current'][ident]=self.current[ident]
        with self.assertRaisesRegex(ValueError,'overlaps'):h.append_reviewed_package(**a)

    def test_prose_and_duplicate_rejected(self):
        for duplicate in (False,True):
            a=self.args()
            if duplicate:a['draft']['entries'].append(a['draft']['entries'][0])
            else:a['draft']['entries'][0]['draft_text']+='!'
            with self.assertRaisesRegex(ValueError,'draft content'):h.append_reviewed_package(**a)

    def test_whole_context_tamper_rejected(self):
        for i in (0,1):
            a=self.args(i);a['context']['entries'][0]['source_record']['raw_line_hex']='00'
            with self.assertRaisesRegex(ValueError,'context content'):h.append_reviewed_package(**a)

    def test_review_tamper_rejected(self):
        a=self.args();a['review']['per_unit_review'][0]['draft_utf8_sha256']='0'*64
        with self.assertRaisesRegex(ValueError,'review content'):h.append_reviewed_package(**a)

    def test_incomplete_review_rejected(self):
        for i in (0,1):
            review=copy.deepcopy(self.documents[i][2]);review['independent_semantic_review_completed']=False
            with self.assertRaisesRegex(ValueError,'incomplete'):h.review_entries(review,self.specs[i])

    def test_confirmed_error_rejected(self):
        review=copy.deepcopy(self.documents[1][2]);review['confirmed_semantic_errors']=[{'id':'error'}]
        with self.assertRaisesRegex(ValueError,'semantic error'):h.review_entries(review,self.specs[1])

    def test_review_missing_duplicate_rejected(self):
        for duplicate in (False,True):
            review=copy.deepcopy(self.documents[0][2])
            if duplicate:review['per_unit_review'].append(review['per_unit_review'][0])
            else:review['per_unit_review'].pop()
            with self.assertRaises(ValueError):h.review_entries(review,self.specs[0])

    def test_review_binding_rejected(self):
        spec=dict(self.specs[0],draft_sha='0'*64)
        with self.assertRaisesRegex(ValueError,'binding'):h.review_entries(self.documents[0][2],spec)

    def test_review_flags_rejected(self):
        for flag in ('human_approval','selected_for_build','distribution_eligible','runtime_verified','wording_approved'):
            review=copy.deepcopy(self.documents[1][2]);review[flag]=True
            with self.subTest(flag=flag):
                with self.assertRaises(ValueError):h.review_entries(review,self.specs[1])

    def test_simulation_status_rejected(self):
        for i in (0,1):
            review=copy.deepcopy(self.documents[i][2]);review['mechanical_verification']['candidate_never_written']=False
            with self.assertRaises(ValueError):h.review_entries(review,self.specs[i])

    def test_review_source_hash_rejected(self):
        checked=copy.deepcopy(self.documents[0][2]['per_unit_review'][0]);checked['source_line_sha256']='0'*64
        with self.assertRaisesRegex(ValueError,'source hash'):h.verify_review_entry(checked,self.source[checked['id']],self.current[checked['id']]['draft_text'])

    def test_review_wording_hash_rejected(self):
        checked=copy.deepcopy(self.documents[1][2]['per_unit_review'][0]);checked['draft_utf8_sha256']='0'*64
        with self.assertRaisesRegex(ValueError,'wording'):h.verify_review_entry(checked,self.source[checked['id']],self.current[checked['id']]['draft_text'])

    def test_leading_space_rejected(self):
        with self.assertRaisesRegex(ValueError,'Leading'):h.check_text('A'+r'\n B','A'+r'\nB')

    def test_trailing_space_rejected(self):
        with self.assertRaisesRegex(ValueError,'Trailing'):h.check_text('A ','A')

    def test_quote_row_rejected(self):
        with self.assertRaisesRegex(ValueError,'Quote'):h.check_text('"A"'+r'\nB','A'+r'\n"B"')

    def test_nbsp_row_rejected(self):
        with self.assertRaisesRegex(ValueError,'NBSP'):h.check_text('A\xa0'+r'\nB','A'+r'\nB'+'\xa0')

    def test_numbers_rejected(self):
        with self.assertRaisesRegex(ValueError,'Decimal'):h.check_text('1 then245','245 then1')

    def test_unknown_control_and_physical_newline_rejected(self):
        for text in ('A\nB',r'A\z',r'A\nB'):
            with self.assertRaises(ValueError):h.check_text('AB',text)

    def test_numeric_line_allocation_is_not_protected(self):
        self.assertEqual(h.check_text('A200'+r'\nB','A'+r'\nB200')['integer_sequence'],['200'])

    def test_blank_and_terminal_segments_rejected(self):
        for a,b in [(r'A\n\nB',r'A\nX\nB'),(r'A\n','A')]:
            with self.assertRaises(ValueError):h.check_text(a,b)

    def test_live_admin_not_bound_or_read(self):
        self.assertNotIn('README.md',self.inputs.hashes);self.assertNotIn('docs/STATUS.md',self.inputs.hashes)
        targets={(ROOT/'README.md').resolve(),(ROOT/'docs/STATUS.md').resolve()};original=Path.read_bytes
        def guarded(path):
            if path.resolve() in targets:raise AssertionError('Live administration read')
            return original(path)
        with patch.object(Path,'read_bytes',guarded):result=p.assemble_current()
        self.assertEqual(result[4:],(self.records,self.batches,self.new_ids,self.selection,self.preflight,self.specs,self.repro))

    def test_no_overwrite_no_partial_creation(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);(root/'a.json').write_bytes(b'old')
            with self.assertRaises(FileExistsError):write_new_outputs(Inputs(root),{'a.json':b'new','b.json':b'new'})
            self.assertEqual((root/'a.json').read_bytes(),b'old');self.assertFalse((root/'b.json').exists())

    def test_check_existing_exact(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);out={'a.json':b'{}'};hashes=write_new_outputs(Inputs(root),out)
            self.assertEqual(write_new_outputs(Inputs(root),out,True),hashes)
            with self.assertRaises(ValueError):write_new_outputs(Inputs(root),{'a.json':b'bad'},True)

    def test_input_drift_stops_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);(root/'source.json').write_bytes(b'old');inputs=Inputs(root);inputs.read('source.json');(root/'source.json').write_bytes(b'changed')
            with self.assertRaises(ValueError):write_new_outputs(inputs,{'out.json':b'{}'})
            self.assertFalse((root/'out.json').exists())

    def test_final_metadata_without_expensive_rehash(self):
        original=Inputs.document;fake=dict(status='PASS',failures=0,errors=0,skipped=0,tests_run=1,tested_source_sha256={})
        def document(instance,path,expected=None):
            if path==p.TEST_LOG:instance.hashes[path]='0'*64;return copy.deepcopy(fake)
            return original(instance,path,expected)
        with patch.object(Inputs,'document',document),patch.object(Inputs,'stream',lambda *a:None),patch.object(p,'reproduce_review',return_value={'recorded':'0'*64}):
            inputs,outputs,catalog,preflight=p.build_checkpoint()
        self.assertEqual(set(outputs),{p.CATALOG,p.PREFLIGHT,'docs/translation_progress_014.md','docs/draft_text_preflight_008.md'})
        self.assertEqual(catalog['explicit_current_wording_supersessions'],self.previous['explicit_current_wording_supersessions'])
        self.assertEqual(len(catalog['explicit_current_wording_supersessions']),5)
        self.assertEqual(catalog['observed_development_ISO'],self.previous['observed_development_ISO'])
        self.assertEqual(catalog['separate_biography_catalog'],self.previous['separate_biography_catalog'])
        self.assertEqual(catalog['in_memory_preflight']['sha256'],sha(outputs[p.PREFLIGHT]))
        self.assertEqual(sum(b['current_catalog_records'] for b in catalog['batches']),753)
        self.assertEqual(preflight['new_supersessions'],0)
        self.assertEqual(catalog['human_approved_records'],0);self.assertEqual(catalog['release_eligible_records'],0)

if __name__=='__main__':unittest.main()
