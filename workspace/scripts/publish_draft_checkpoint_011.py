"""Publish current463 draft catalog011 and memory-only preflight 005.

37 new source IDs plus five explicitly reviewed same-ID wording supersessions.
No human acceptance, canonical edits, game build or release approval.
"""
import argparse
import copy
import json
from pathlib import Path
from draft_checkpoint import Inputs,historical_pins,json_bytes,memory_preflight,require,sha,validate_ledger,write_new_outputs
from preflight_draft_text_001 import scan
from draft_checkpoint_003 import (append_level_batch,bind_iso_selection,load_current_003,load_package,replace_reviewed_wordings)
from prepare_level_instruction_batches_001 import (BASELINE,BASELINE_SHA,DEPENDENCIES,SOURCE_CONTEXT,SOURCE_CONTEXT_SHA,load_sources)

ROOT=Path(__file__).resolve().parents[2]
PREVIOUS='workspace/text/reports/draft_worklist_010.json'
PREVIOUS_SHA='abc473278793ecddb15b75c4fabeb6cab401a25ae98664859481429dc486987b'
CATALOG='workspace/text/reports/draft_worklist_011.json'
PREFLIGHT='qa/logs/draft_text_preflight_005.json'
TEST_LOG='qa/logs/draft_checkpoint_011_tests.json'
SELF='workspace/scripts/publish_draft_checkpoint_011.py'
HELPER='workspace/scripts/draft_checkpoint_003.py'
SERIALIZER='workspace/scripts/prepare_level_instruction_batches_001.py'
SERIALIZER_SHA='3a794c7dfcdbeace15b9ace11675fc0f9edb8756eb365f441f58eded549752c7'
LEVELS=[
 dict(stem='titanic_dino',kind='level',count=10,units=6,tokens=61,
  draft_sha='e82bb63bfe018d687eb93a417f93803812ec9c9fb4ce800a663c7ebefbead631',
  context_sha='60b793221c629189f15dfe9642f4d57b10798c327245d124dc32207ed12897e2',
  review_sha='e78da6c6c3ba13f1ed6cc26f8ed0d97956179e985be9801941f7da02c0b81b6a'),
 dict(stem='scifi_tomb_forest',kind='level',count=15,units=9,tokens=88,
  draft_sha='e5f8c5f6a6ea48790bab718444ce044c34b23fd84786e44b13a10326380ff626',
  context_sha='53bd4b4991ee6bb8d53486fdad3f2955718a86c7e5e893c390932a9a73a2db38',
  review_sha='7eab0c72180e70424713c7140d746e552e8960822f38d7756c9c1e24bcc2c022'),
 dict(stem='kungfu_studio_survival',kind='level',count=12,units=8,tokens=78,
  draft_sha='2f23af9610e6b1c4e8c03ad9357cd834b5e12511485edf5404a30ae4b2cb3a69',
  context_sha='0e558a6ca9eada71887eaa850fa762725ccba6cf0520ff02324e0684333e0870',
  review_sha='92c33fb8140c33dcc1677b3bda6284ecd166b300dc722b111866929ea864b0cd'),
]
for spec in LEVELS:
 stem='level_'+spec['stem']+'_instructions'
 spec.update(draft_path='workspace/text/translation/'+stem+'_draft_001.json',
             context_path='workspace/text/reports/'+stem+'_001/context.json',
             review_path='work/analysis/'+stem+'_review_001.json')
REPLACEMENTS=[
 dict(kind='reference',draft_path='workspace/text/translation/reference_consistency_candidates_001.json',
  draft_sha='a5ca04cc5cc47026a8a90203aba79c752957ad7a269e46d8b04392fc6e455283',
  context_path='workspace/text/reports/reference_consistency_001/context.json',
  context_sha='b2f68e387e04acf10bc9f7473a0424462b20f09fe56a02da6cb3c2dad44e63cc',
  review_path='work/analysis/reference_consistency_review_001.json',
  review_sha='7ccf6ee8063de3f14e109f2c5782c5ea8439838d8159218de8eab5d3cc5604a7',
  expected_ids={
   'global_en:LOCK_GAME_CHAMPIONSHIP':'ui-title-menu-draft-001:global_en:LOCK_GAME_CHAMPIONSHIP',
   'global_en:IDS_POWER_UP_TITLE':'ui-battle-flow-draft-001:global_en:IDS_POWER_UP_TITLE',
   'global_en:IDS_NC_TRAIN_2_TITLE':'character-training-names-draft-001:global_en:IDS_NC_TRAIN_2_TITLE',
   'global_en:TIT_NC_TRAIN_2_TITLE':'character-training-names-draft-001:global_en:TIT_NC_TRAIN_2_TITLE'}),
 dict(kind='combo',draft_path='workspace/text/translation/training_combo_length_candidate_002.json',
  draft_sha='601f61cf291d9d609b68ce641055dd57e0d637ce0df77f1bc68c0dd7c2177b79',
  context_path='workspace/text/reports/training_combo_length_002/context.json',
  context_sha='64e06a648fb18aa26d81e75ad610e6081dd5d50a170bf19c34f4dca24c69ad24',
  review_path='work/analysis/training_combo_length_review_002.json',
  review_sha='519daa4e8caf273c09d9bb409b2b1841b3eeb7acc44ac2da0bc32f113e8d588c',
  expected_ids={'global_en:IDS_TRAIN_WOOD2_SUB14':'training-wood2-draft-001:global_en:IDS_TRAIN_WOOD2_SUB14'}),
]
SUPERSEDED_ISO_IDS={'global_en:LOCK_GAME_CHAMPIONSHIP','global_en:IDS_POWER_UP_TITLE'}


def assemble_current(root=ROOT):
 inputs=Inputs(root)
 for name,digest in DEPENDENCIES.items(): inputs.read('workspace/scripts/'+name,digest)
 inputs.read(SERIALIZER,SERIALIZER_SHA); inputs.read(SELF); inputs.read(HELPER)
 previous,pins=historical_pins(inputs,PREVIOUS,PREVIOUS_SHA)
 rows,raw,full_source,span_count=load_sources(inputs)
 require(previous['source_baseline_sha256']==BASELINE_SHA,'Previous source hash mismatch')
 ledger=inputs.document('workspace/text/translation/ko_strings.json',previous['production_ledger_sha256'])
 validate_ledger(ledger,rows,BASELINE_SHA)
 current=load_current_003(inputs,previous,pins,rows,BASELINE_SHA)
 require(len(current)==426 and list(current.values())==previous['records'],'Historical current426 changed')
 old=copy.deepcopy(current); new_ids=[]; appended=[]; replacements=[]; replacement_batches=[]
 for spec in LEVELS:
  draft,context,review,reviewed=load_package(inputs,spec,BASELINE_SHA)
  current,batch=append_level_batch(current,rows,full_source,draft,context,review,reviewed,spec)
  appended.append(batch); new_ids.extend(entry['id'] for entry in draft['entries'])
 require(len(new_ids)==len(set(new_ids))==37 and set(new_ids)==set(full_source['primary_instruction_ids']), 'New37 scope mismatch')
 for spec in REPLACEMENTS:
  draft,context,review,reviewed=load_package(inputs,spec,BASELINE_SHA)
  current,lineage,batch=replace_reviewed_wordings(current,rows,draft,context,review,reviewed,spec,spec['expected_ids'])
  replacements.extend(lineage); replacement_batches.append(batch)
 replaced={entry['id'] for entry in replacements}
 require(len(current)== 463 and len(replaced)==5 and not replaced&set(new_ids), 'Current463/replacement denominator changed')
 for identity,record in old.items():
  if identity not in replaced: require(current[identity]==record,'Unrelated prior current wording changed')
  else: require(next(item for item in replacements if item['id']==identity)['prior_catalog_record']==record,'Historical prior state changed')
 observed=previous['observed_development_ISO']
 report=inputs.document(observed['report'],observed['report_sha256'])
 require(report['output_sha256']==observed['sha256'],'Observed ISO identity mismatch')
 current,selection=bind_iso_selection(current,previous['records'],report)
 require(selection['historical_selected_ID_count']==63 and selection['exact_current_wording_matches']==61
         and set(selection['superseded_historical_IDs'])==SUPERSEDED_ISO_IDS,'ISO historical/current distinction changed')
 records=[current[row['id']] for row in rows if row['id'] in current]
 preflight=memory_preflight(raw,rows,records,543)
 require(preflight['untouched_records']==652,'Untouched source denominator changed')
 require(sum(len(scan(item['draft_text'])[0]) for item in records)==543,'Current token mismatch')
 require(sum(item['draft_text'].count('"') for item in records)==8,'Internal quote count changed')
 return inputs,previous,rows,raw,records,appended,replacements,replacement_batches,new_ids,selection,preflight


def build_checkpoint(root=ROOT):
 (inputs,previous,rows,raw,records,appended,replacements,replacement_batches,new_ids,selection,preflight)=assemble_current(root)
 observed=previous['observed_development_ISO']
 inputs.stream(observed['path'],observed['sha256'])
 source=inputs.document(SOURCE_CONTEXT,SOURCE_CONTEXT_SHA)['source_identity']
 inputs.stream(source['iso_relative_path'],source['iso_sha256_prior_verified'])
 bio_binding=previous['separate_biography_catalog']; bio=inputs.document(bio_binding['path'],bio_binding['sha256'])
 require(bio['profile_count']==9 and bio['logical_units']==119,'Separate biography scope changed')
 tests=inputs.document(TEST_LOG)
 require(tests['status']=='PASS' and tests['failures']==tests['errors']==tests['skipped']==0,'Checkpoint tests did not pass')
 for path,digest in tests['tested_source_sha256'].items(): inputs.read(path,digest)
 limits=[
  '463 is the unique current primary-source-ledger working-draft count, not whole-game completion.',
  '37 reviewed instruction IDs are appended once across 23 full units. Six shared ordinary/NC closing roles have no duplicate credit.',
  'Five same-ID development draft supersessions add zero IDs. Prior full source, wording and selection states remain in explicit lineage.',
  'All 463 have independent review bindings; human approval and release eligibility remain zero. Draft integration is not human acceptance.',
  'Unchanged ISO003 contains 63 historical selected IDs and wordings, but only 61 exact CURRENT wordings. The other 402 current wordings are absent.',
  'Championship lock and power-up label retain historical ISO ID membership but their replacement wording is unselected. All five replacements and all 37 append entries are unselected.',
  'Combo first-attack clarification and reference/name/title choices remain pending human judgment, presentation and runtime verification.',
  'Biography 9 profiles/119 units remain separate. Prior names, miniseries and other historical supersessions remain preserved.',
  '543 source controls, eight internal quotes, source integer order, blank segments and existing source spacing constraints are retained.',
  'No font capacity, consumer layout, dynamic behavior, runtime or release readiness is established by memory-only text checks.',
  'No INF, JAM, ISO, font, canonical ledger, source prose, previous artifact, README, STATUS, UI or emulator state is modified.',
 ]
 preflight.update(previous_catalog=PREVIOUS,previous_catalog_sha256=PREVIOUS_SHA,
  retained_primary_IDs=426,appended_primary_IDs=37,superseded_wordings=5,supersession_ID_delta=0,
  previous_protected_tokens=316,appended_protected_tokens=227,supersession_protected_token_delta=0,
  current_internal_literal_quotes=8,selection_accounting=selection,
  explicit_current_wording_supersessions=copy.deepcopy(replacements),
  inputs=dict(inputs.hashes),input_regions=copy.deepcopy(inputs.regions),limits=limits)
 by_id={record['id']:record for record in records}
 for binding in preflight['bindings']:
  record=by_id[binding['id']]
  for key in ('source_integer_sequence','source_segment_trailing_spaces','literal_quote_count'):
   if key in record: binding[key]=copy.deepcopy(record[key])
  binding['historical_ISO003_ID_membership']=record['historical_ISO003_ID_membership']
  binding['exact_current_wording_in_ISO003']=record['exact_current_wording_in_ISO003']
 preflight_bytes=json_bytes(preflight)
 catalog=copy.deepcopy(previous)
 batches=copy.deepcopy(previous['batches'])+appended+replacement_batches
 for batch in batches:
  prior_count=batch['current_catalog_records']
  count=sum(record['draft_path']==batch['draft_path'] for record in records)
  if count!=prior_count: batch['previous_catalog_records_before_supersession']=prior_count
  batch['current_catalog_records']=count
 require(sum(batch['current_catalog_records'] for batch in batches)== 463,'Batch denominator double counts historical candidates')
 hangul={char for record in records for char in record['draft_text'] if 0xac00<=ord(char)<=0xd7a3}
 catalog.update(schema_version=3,purpose='current_development_working_draft_catalog_not_human_acceptance',
  previous_catalog=PREVIOUS,previous_catalog_sha256=PREVIOUS_SHA,
  authored_unique_primary_records= 463,independent_reviewed_primary_records= 463,
  human_approved_records=0,release_eligible_records=0,selected_by_ISO_build_records=61,
  historical_ISO_selected_ID_count=63,current_wordings_exactly_matching_ISO=61,
  current_wordings_absent_from_ISO=402,selection_accounting=selection,
  new_primary_ids=new_ids,appended_level_instruction_batches=appended,
  explicit_current_wording_supersessions=replacements,replacement_batches=replacement_batches,
  historical_alternatives_not_selected=copy.deepcopy(previous['alternatives_not_selected']),alternatives_not_selected=[],
  alternative_promotion_scope='combo002 is now the current development working draft, still unselected for every build and unapproved',
  records=records,batches=batches,unique_draft_hangul_syllables=len(hangul),
  inputs=dict(inputs.hashes),input_regions=copy.deepcopy(inputs.regions),limits=limits,
  focused_tests=dict(path=TEST_LOG,sha256=inputs.hashes[TEST_LOG],tests_run=tests['tests_run'],status='PASS'),
  in_memory_preflight=dict(path=PREFLIGHT,sha256=sha(preflight_bytes),untouched_source_rows=652,protected_tokens=543,INF_emitted=False))
 catalog['inputs'][PREFLIGHT]=sha(preflight_bytes)
 progress=f'''# Current working-draft checkpoint 011

463 unique primary-source-ledger IDs have independently reviewed current draft wordings. Human approval: 0. Release eligibility: 0.

- Previous 426 + 37 new level instructions = 463 IDs. Five explicitly reviewed replacements change wording, not the ID count.
- 23 complete level units are represented by 37 distinct instruction keys. Six NC closing roles share ordinary keys and are counted once.
- Four reference-consistency candidates and combo-length candidate 002 supersede older unapproved wordings as DEVELOPMENT WORKING DRAFT choices only.
- Exact prior source, wording, review and development-selection states remain in five explicit lineage records. No historical artifact is edited.
- Preflight 005 passes: 543 protected controls, eight internal quotes, 652 untouched source rows and an exact 1,115-record no-op roundtrip. The proposal was reparsed in memory only.
- Original ISO and existing ISO003 were rehashed unchanged. ISO003 still contains 63 historical selected IDs/wordings. Only 61 exact current wordings match it; 402 current wordings are absent.
- Championship lock and power-up label are historically present by ID, but their new wordings are not in ISO003. All five replacements and 37 new candidates remain unselected.
- Biography 9 profiles/119 logical units stay separate. Current repertoire: {len(hangul)} distinct Hangul syllables, without a font-capacity or rendering claim.

[Catalog 011](../workspace/text/reports/draft_worklist_011.json) and [preflight 005](draft_text_preflight_005.md) retain exact review/context bindings.

Human wording/terminology choices, combo interpretation, source threshold differences, effective selectors, layout, fonts and runtime remain pending. No game build, canonical update, approval or release action occurred.
'''
 preflight_md=f'''# Working-draft memory preflight 005

PASS: 463 current proposals, 652 untouched source rows and 543 protected controls.

Previous 426 plus 37 unique instruction IDs, with five zero-ID-delta wording supersessions. All 1,115 source identities, order, raw byte ranges, framing and full no-op roundtrip pass. Candidate UTF-16LE serialization and reparse occur only in memory. Eight source-internal quotes remain.

Simulation: {preflight['proposal_simulation_size']} bytes. SHA-256: {preflight['proposal_simulation_sha256']}.

Historical ISO003 ID membership: 63. Exact CURRENT wording matches: 61. Two replaced historical UI wordings are absent, as are all 37 new instructions and the other three replacements. The ISO and its selection manifest are unchanged.

This verifies lexical structure and bound review evidence, not human acceptance, semantic finality, actual font/layout fit, runtime or release readiness. No INF was saved. Biographies 9/119 remain a separate catalog.
'''
 return inputs,{CATALOG:json_bytes(catalog),PREFLIGHT:preflight_bytes,
  'docs/translation_progress_011.md':progress.encode('utf-8'),
  'docs/draft_text_preflight_005.md':preflight_md.encode('utf-8')},catalog,preflight


def main():
 parser=argparse.ArgumentParser(description=__doc__); parser.add_argument('--check-existing',action='store_true'); args=parser.parse_args()
 inputs,outputs,catalog,preflight=build_checkpoint()
 hashes=write_new_outputs(inputs,outputs,args.check_existing)
 print(json.dumps(dict(status='PASS',current_primary_IDs= 463,appended_IDs=37,superseded_wordings=5,
  protected_tokens=543,untouched_rows=652,historical_ISO_IDs=63,current_ISO_wording_matches=61,
  human_approved=0,release_eligible=0,INF_emitted=False,output_sha256=hashes,check_existing=args.check_existing),indent=2))


if __name__=='__main__': main()
