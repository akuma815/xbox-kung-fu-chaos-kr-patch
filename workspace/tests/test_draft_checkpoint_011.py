"""Current463, five same-ID supersessions and exact-vs-historical ISO tests."""
import copy
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'workspace/scripts'))
import publish_draft_checkpoint_011 as p
import draft_checkpoint_003 as h
from draft_checkpoint import Inputs,json_bytes,sha,memory_preflight


class Checkpoint463(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  (cls.inputs,cls.previous,cls.rows,cls.raw,cls.records,cls.appended,cls.lineage,cls.replacement_batches,
   cls.new_ids,cls.selection,cls.preflight)=p.assemble_current()
  cls.old={record['id']:record for record in cls.previous['records']}
  cls.current={record['id']:record for record in cls.records}
  cls.full=json.loads((ROOT/p.SOURCE_CONTEXT).read_bytes())
  cls.packages={spec['draft_path']:h.load_package(cls.inputs,spec,p.BASELINE_SHA) for spec in p.LEVELS+p.REPLACEMENTS}
  cls.report=json.loads((ROOT/cls.previous['observed_development_ISO']['report']).read_bytes())

 def level_args(self,index=0):
  spec=copy.deepcopy(p.LEVELS[index]); draft,context,review,reviewed=copy.deepcopy(self.packages[spec['draft_path']])
  return dict(current=copy.deepcopy(self.old),rows=self.rows,full_source=self.full,draft=draft,context=context,
              review=review,reviewed=reviewed,spec=spec)

 def replace_args(self,index=0):
  spec=copy.deepcopy(p.REPLACEMENTS[index]); draft,context,review,reviewed=copy.deepcopy(self.packages[spec['draft_path']])
  return dict(current=copy.deepcopy(self.old),rows=self.rows,draft=draft,context=context,review=review,
              reviewed=reviewed,spec=spec,expected_ids=spec['expected_ids'])

 def test_463_unique_source_order(self):
  self.assertEqual(len(self.records),463); self.assertEqual(len(self.current),463)
  self.assertEqual([r['id'] for r in self.records],[r['id'] for r in self.rows if r['id'] in self.current])

 def test_37_new_exact_source_union(self):
  self.assertEqual(len(self.new_ids),37); self.assertEqual(set(self.new_ids),set(self.full['primary_instruction_ids']))
  self.assertFalse(set(self.new_ids)&set(self.old))

 def test_five_same_id_replacements(self):
  self.assertEqual(len(self.lineage),5)
  self.assertEqual({e['id'] for e in self.lineage},{i for spec in p.REPLACEMENTS for i in spec['expected_ids']})
  self.assertTrue(all(e['new_primary_ID_delta']==0 for e in self.lineage))

 def test_421_unaffected_records_unchanged_except_iso_observation(self):
  replaced={e['id'] for e in self.lineage}
  self.assertEqual(len(set(self.old)-replaced),421)
  for identity in set(self.old)-replaced:
   new=copy.deepcopy(self.current[identity])
   for key in ('historical_ISO003_ID_membership','exact_current_wording_in_ISO003','historical_ISO003_wording'): new.pop(key,None)
   self.assertEqual(new,self.old[identity])

 def test_complete_prior_state_retained(self):
  for line in self.lineage:
   self.assertEqual(line['prior_catalog_record'],self.old[line['id']])
   self.assertEqual(line['prior_text'],self.old[line['id']]['draft_text'])
   self.assertEqual(line['current_text'],self.current[line['id']]['draft_text'])
   self.assertNotEqual(line['prior_text'],line['current_text'])

 def test_only_two_prior_replacements_were_selected(self):
  self.assertEqual({e['id'] for e in self.lineage if e['prior_catalog_record']['selected_for_development_build']},p.SUPERSEDED_ISO_IDS)

 def test_all_42_changed_wordings_unselected(self):
  ids=set(self.new_ids)|{e['id'] for e in self.lineage}; self.assertEqual(len(ids),42)
  for identity in ids:
   r=self.current[identity]
   for key in ('selected_for_development_build','selected_for_product_build','selected_for_release_build','distribution_eligible','exact_current_wording_in_ISO003'):
    self.assertIs(r[key],False)
   self.assertEqual(r['human_approval'],'not_received'); self.assertEqual(r['runtime'],'NOT_RUN')

 def test_63_historical_61_exact_402_absent(self):
  self.assertEqual(self.selection['historical_selected_ID_count'],63)
  self.assertEqual(self.selection['exact_current_wording_matches'],61)
  self.assertEqual(self.selection['current_wordings_absent_from_ISO'],402)
  self.assertEqual(sum(r['historical_ISO003_ID_membership'] for r in self.records),63)
  self.assertEqual(sum(r['exact_current_wording_in_ISO003'] for r in self.records),61)
  self.assertEqual(sum(r['selected_for_development_build'] for r in self.records),61)

 def test_historical_iso_manifest_exact(self):
  self.assertEqual(self.selection['historical_wording_bindings'],self.report['wording_bindings'])
  self.assertFalse(self.selection['historical_ISO_manifest_changed']); self.assertFalse(self.selection['new_build_created'])

 def test_superseded_ui_ids_not_new_wording_matches(self):
  for identity in p.SUPERSEDED_ISO_IDS:
   r=self.current[identity]
   self.assertTrue(r['historical_ISO003_ID_membership']); self.assertFalse(r['exact_current_wording_in_ISO003'])
   self.assertEqual(r['historical_ISO003_wording']['text'],self.old[identity]['draft_text'])
   self.assertNotEqual(r['historical_ISO003_wording']['text'],r['draft_text'])

 def test_future_catalog_can_recover_historical_iso_wordings(self):
  current,selection=h.bind_iso_selection(self.current,self.records,self.report)
  self.assertEqual(current,self.current); self.assertEqual(selection,self.selection)

 def test_current_loader_supports_all_review_schemas(self):
  previous=dict(self.previous,records=self.records)
  reloaded=h.load_current_003(Inputs(ROOT),previous,{},self.rows,p.BASELINE_SHA)
  self.assertEqual(reloaded,self.current)

 def test_543_tokens_652_untouched_noop(self):
  self.assertEqual(self.preflight['protected_token_count'],543)
  self.assertEqual(self.preflight['untouched_records'],652)
  self.assertTrue(self.preflight['no_op_exact_roundtrip']); self.assertFalse(self.preflight['simulated_INF_saved'])

 def test_8_internal_quotes_retained(self):
  self.assertEqual(sum(r['draft_text'].count('"') for r in self.records),8)

 def test_full23_units_once(self):
  units=[u for b in self.appended for u in b['complete_units']]
  self.assertEqual(len(units),len(set(units))); self.assertEqual(len(units),23)

 def test_new_token_counts(self):
  self.assertEqual([b['protected_tokens'] for b in self.appended],[61,88,78])
  self.assertEqual(sum(b['current_catalog_records'] for b in self.appended),37)

 def test_shao1_segment_space_unchanged(self):
  identity='global_en:IDS_INSTRUCT_VAR_WU_1'
  self.assertTrue(self.current[identity]['draft_text'].split(r'\n')[0].endswith(' '))
  self.assertEqual(self.current[identity]['draft_text'],self.old[identity]['draft_text'])

 def test_original_prose_and_new_exact_review_bindings(self):
  for spec in p.LEVELS+p.REPLACEMENTS:
   draft,context,review,checked=self.packages[spec['draft_path']]
   for e in draft['entries']:
    record=self.current[e['id']]
    self.assertEqual(record['draft_text'],e['draft_text']); self.assertEqual(record['independent_review_sha256'],spec['review_sha'])

 def test_old_catalog_and_frozen_serializer_hashes(self):
  self.assertEqual(sha((ROOT/p.PREVIOUS).read_bytes()),p.PREVIOUS_SHA)
  self.assertEqual(sha((ROOT/p.SERIALIZER).read_bytes()),p.SERIALIZER_SHA)

 def test_repeated_assembly_deterministic(self):
  result=p.assemble_current(); self.assertEqual(result[4:],(self.records,self.appended,self.lineage,self.replacement_batches,self.new_ids,self.selection,self.preflight))

 def test_append_overlap_rejected(self):
  args=self.level_args(); identity=args['draft']['entries'][0]['id']; args['current'][identity]=self.current[identity]
  with self.assertRaisesRegex(ValueError,'overlaps'): h.append_level_batch(**args)

 def test_level_source_tamper_rejected(self):
  args=self.level_args(); args['context']['entries'][0]['source_record']['raw_value']='bad'
  with self.assertRaisesRegex(ValueError,'source'): h.append_level_batch(**args)

 def test_level_authored_tamper_rejected(self):
  args=self.level_args(); args['draft']['entries'][0]['draft_text']+='bad'
  with self.assertRaisesRegex(ValueError,'wording'): h.append_level_batch(**args)

 def test_level_unit_tamper_rejected(self):
  args=self.level_args(); args['context']['full_functional_units'][0]['asset']='invented'
  with self.assertRaisesRegex(ValueError,'functional unit'): h.append_level_batch(**args)

 def test_semantic_unit_omission_rejected(self):
  args=self.level_args(); args['review']['semantic_unit_reviews'].pop()
  with self.assertRaisesRegex(ValueError,'coverage'): h.append_level_batch(**args)

 def test_level_review_text_tamper_rejected(self):
  args=self.level_args(); next(iter(args['reviewed'].values()))['draft_text']='wrong'
  with self.assertRaisesRegex(ValueError,'wording'): h.append_level_batch(**args)

 def test_reference_prior_state_tamper_rejected(self):
  args=self.replace_args(); args['context']['entries'][0]['previous_catalog_record']['selected_for_development_build']=False
  with self.assertRaisesRegex(ValueError,'prior catalog'): h.replace_reviewed_wordings(**args)

 def test_reference_wrong_prior_identity_rejected(self):
  args=self.replace_args(); args['expected_ids'][next(iter(args['expected_ids']))]='wrong'
  with self.assertRaisesRegex(ValueError,'prior identity'): h.replace_reviewed_wordings(**args)

 def test_reference_unlisted_id_rejected(self):
  args=self.replace_args(); args['expected_ids'].pop(next(iter(args['expected_ids'])))
  with self.assertRaisesRegex(ValueError,'scope'): h.replace_reviewed_wordings(**args)

 def test_replacement_cannot_add_id(self):
  args=self.replace_args(); args['current'].pop(next(iter(args['expected_ids'])))
  with self.assertRaisesRegex(ValueError,'new ID'): h.replace_reviewed_wordings(**args)

 def test_replacement_cannot_overwrite_approved(self):
  args=self.replace_args(); identity=next(iter(args['expected_ids'])); args['current'][identity]['human_approval']='approved'
  with self.assertRaisesRegex(ValueError,'approved'): h.replace_reviewed_wordings(**args)

 def test_reference_review_candidate_tamper_rejected(self):
  args=self.replace_args(); next(iter(args['reviewed'].values()))['draft_text']='wrong'
  with self.assertRaisesRegex(ValueError,'wording'): h.replace_reviewed_wordings(**args)

 def test_combo_lineage_tamper_rejected(self):
  args=self.replace_args(1); args['draft']['explicit_supersession_for_future_draft_catalog'][0]['prior_draft_sha256']='0'*64
  with self.assertRaisesRegex(ValueError,'lineage'): h.replace_reviewed_wordings(**args)

 def test_combo_prior_wording_tamper_rejected(self):
  args=self.replace_args(1); args['context']['prior_wording']['draft_text']='wrong'
  with self.assertRaisesRegex(ValueError,'prior wording'): h.replace_reviewed_wordings(**args)

 def test_combo_full_source_tamper_rejected(self):
  args=self.replace_args(1); args['context']['complete_wood2_source_group'][0]['raw_value']='wrong'
  with self.assertRaisesRegex(ValueError,'source group'): h.replace_reviewed_wordings(**args)

 def test_historical_id_does_not_imply_current_selected(self):
  current=copy.deepcopy(self.current); current['global_en:IDS_POWER_UP_TITLE']['selected_for_development_build']=True
  with self.assertRaisesRegex(ValueError,'exact ISO wording'): h.bind_iso_selection(current,self.previous['records'],self.report)

 def test_historical_iso_text_tamper_rejected(self):
  report=copy.deepcopy(self.report); report['wording_bindings'][0]['text']='wrong'
  with self.assertRaisesRegex(ValueError,'mismatched'): h.bind_iso_selection(self.current,self.previous['records'],report)

 def test_historical_iso_duplicate_rejected(self):
  report=copy.deepcopy(self.report); report['wording_bindings'].append(copy.deepcopy(report['wording_bindings'][0]))
  with self.assertRaisesRegex(ValueError,'duplicate'): h.bind_iso_selection(self.current,self.previous['records'],report)

 def test_human_approval_or_runtime_review_rejected(self):
  for spec in p.LEVELS+p.REPLACEMENTS:
   original=json.loads((ROOT/spec['review_path']).read_bytes())
   for key in ('human_approval','selected_for_build','distribution_eligible','runtime_verified'):
    bad=copy.deepcopy(original); bad[key]=True
    with self.subTest(kind=spec['kind'],key=key):
     with self.assertRaises(ValueError): h.review_view_003(bad)

 def test_level_semantic_defect_rejected(self):
  review=json.loads((ROOT/p.LEVELS[0]['review_path']).read_bytes()); review['confirmed_semantic_issues']=[{'id':'new'}]
  with self.assertRaisesRegex(ValueError,'semantic defect'): h.review_view_003(review)

 def test_reference_guard_drift_rejected(self):
  review=json.loads((ROOT/p.REPLACEMENTS[0]['review_path']).read_bytes()); review['input_hashes_after']['bad']='0'*64
  with self.assertRaisesRegex(ValueError,'guard drift'): h.review_view_003(review)

 def test_combo_failed_check_rejected(self):
  review=json.loads((ROOT/p.REPLACEMENTS[1]['review_path']).read_bytes()); review['mechanical_checks']['explicit_supersession_present']=False
  with self.assertRaisesRegex(ValueError,'mechanical'): h.review_view_003(review)

 def test_catalog_build_metadata_without_image_io(self):
  # Test final serialization before freezing. No fake evidence is written;
  # the real publisher requires the actual final test log and full ISO hashes.
  original=Inputs.document
  fake_log=dict(status='PASS',failures=0,errors=0,skipped=0,tests_run=1,tested_source_sha256={})
  def document(instance,path,expected=None):
   if path==p.TEST_LOG:
    instance.hashes[path]='0'*64
    return copy.deepcopy(fake_log)
   return original(instance,path,expected)
  with patch.object(Inputs,'document',document),patch.object(Inputs,'stream',lambda *a:None):
   inputs,outputs,catalog,preflight=p.build_checkpoint()
  self.assertEqual(set(outputs),{p.CATALOG,p.PREFLIGHT,'docs/translation_progress_011.md','docs/draft_text_preflight_005.md'})
  self.assertEqual(catalog['selected_by_ISO_build_records'],61)
  self.assertEqual(catalog['historical_ISO_selected_ID_count'],63)
  self.assertEqual(sum(b['current_catalog_records'] for b in catalog['batches']),463)
  self.assertEqual(catalog['alternatives_not_selected'],[])
  self.assertEqual(len(catalog['explicit_current_wording_supersessions']),5)
  self.assertEqual(catalog['observed_development_ISO'],self.previous['observed_development_ISO'])
  self.assertEqual(catalog['separate_biography_catalog'],self.previous['separate_biography_catalog'])
  self.assertEqual(catalog['in_memory_preflight']['sha256'],sha(outputs[p.PREFLIGHT]))
  self.assertEqual(preflight['supersession_ID_delta'],0)


if __name__=='__main__': unittest.main()
