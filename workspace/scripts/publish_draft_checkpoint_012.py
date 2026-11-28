"""Publish catalog012/preflight006: 110 reviewed descriptions/locks, current573.

File-only JSON/Markdown checkpoint. No game build, prose edit or human approval.
"""
import argparse
import copy
import json
from pathlib import Path
from draft_checkpoint import Inputs,historical_pins,json_bytes,memory_preflight,require,sha,validate_ledger,write_new_outputs
from draft_checkpoint_002 import verify_manifest
from draft_checkpoint_003 import bind_iso_selection
from draft_checkpoint_004 import append_description_batch,load_current_004,verify_aggregate_dependencies
from prepare_translation_context import validate_baseline
from prepare_level_description_batches_001 import build_packages as reproduce_packages

ROOT=Path(__file__).resolve().parents[2]
SELF='workspace/scripts/publish_draft_checkpoint_012.py'
HELPER='workspace/scripts/draft_checkpoint_004.py'
PREVIOUS='workspace/text/reports/draft_worklist_011.json'
PREVIOUS_SHA='e63744a66249dee30704d6c678965dd8579afe1cd4783edd841160590764db85'
CATALOG='workspace/text/reports/draft_worklist_012.json'
PREFLIGHT='qa/logs/draft_text_preflight_006.json'
TEST_LOG='qa/logs/draft_checkpoint_012_tests.json'
BASELINE='workspace/text/source/global_en_strings.json'
BASELINE_SHA='96b91e6ff7ed23badcce6ec275e83284fa0bd3517dae1e3662432cbdcc5ea149'
VALIDATION='qa/logs/level_description_batches_001_validation.json'
VALIDATION_SHA='14e8683b96b7fc44efd2417ab2ee5e159ae3f32f408de43d521a66b948a99521'
SERIALIZER='workspace/scripts/prepare_level_description_batches_001.py'
SERIALIZER_SHA='c016600aed590e6f7eae085b656fdf768faf9f399c0bb2764e2b296f15385288'
REVIEW='work/analysis/level_descriptions_independent_review_001.json'
REVIEW_SHA='8f0f43c4d22b408d87f87e06d4df2bb4b3a9ff7517110c74b0cf59e8f7bf4a41'
SOURCE_CONTEXT='work/analysis/level_instruction_context_001.json'
SOURCE_CONTEXT_SHA='21cad12a89148a241259730ad4399a6fcd90a603770454932ac2d4997cdaf1c6'
COUNTS={'titanic_dino':(30,6),'scifi_tomb_forest':(45,9),'kungfu_studio_survival':(35,8)}
PINNED_HELPERS={
 'workspace/scripts/draft_checkpoint_003.py':'06e68686d4f3e8a8b212aadc351442f9ddafd79da53b09b9053888b5a5abdaa2',
 'workspace/scripts/publish_draft_checkpoint_011.py':'a25fee2cd1ebb09f3b4d344a42835598fe9446c6762877670ad2c50cf349dee2',
}


def package_specs(validation):
    require(validation['status']=='PASS' and set(validation['batches'])==set(COUNTS),'Validation batch scope mismatch')
    require(validation['serializer']==dict(path=SERIALIZER,sha256=SERIALIZER_SHA),'Validation serializer mismatch')
    specs=[]
    for cluster,(count,units) in COUNTS.items():
        batch=validation['batches'][cluster];checks=batch['checks']
        require(checks['candidate_records']==count and checks['whole_functional_units']==units
                and checks['protected_token_count']==0 and checks['INF_emitted'] is False,'Validation counts changed')
        specs.append(dict(cluster=cluster,count=count,units=units,baseline_sha=BASELINE_SHA,
            draft_path=batch['draft_path'],draft_sha=validation['artifacts'][batch['draft_path']],
            context_path=batch['context_path'],context_sha=validation['artifacts'][batch['context_path']],
            review_path=REVIEW,review_sha=REVIEW_SHA))
    return specs


def assemble_current(root=ROOT):
    # The frozen producer must reproduce every existing package byte exactly.
    inputs,expected_packages,_=reproduce_packages(root)
    inputs.read(SERIALIZER,SERIALIZER_SHA)
    inputs.read(SELF);inputs.read(HELPER)
    for path,digest in PINNED_HELPERS.items():inputs.read(path,digest)
    validation=inputs.document(VALIDATION,VALIDATION_SHA)
    specs=package_specs(validation)
    for path,digest in validation['artifacts'].items():inputs.read(path,digest)
    for path,expected in expected_packages.items():
        require(inputs.read(path,validation['artifacts'][path])==expected,'Frozen description package reproduction differs')
    require(len(expected_packages)==9,'Expected exactly nine description report artifacts')
    verify_manifest(inputs,validation['guards']['input_files_verified_before_and_after'])
    require(validation['guards']['all_inputs_unchanged'] is True,'Validation input guards failed')
    previous,pins=historical_pins(inputs,PREVIOUS,PREVIOUS_SHA)
    baseline=inputs.document(BASELINE,BASELINE_SHA);raw=inputs.read(baseline['source_path'],baseline['source_sha256'])
    rows=validate_baseline(baseline,raw);require(len(rows)==1115,'Source denominator changed')
    ledger=inputs.document('workspace/text/translation/ko_strings.json',previous['production_ledger_sha256'])
    validate_ledger(ledger,rows,BASELINE_SHA)
    source=inputs.document(SOURCE_CONTEXT,SOURCE_CONTEXT_SHA)
    current=load_current_004(inputs,previous,pins,rows,BASELINE_SHA)
    require(len(current)==463 and list(current.values())==previous['records'],'Previous current463 changed')
    review=inputs.document(REVIEW,REVIEW_SHA)
    batches=[];new_ids=[]
    for spec in specs:
        draft=inputs.document(spec['draft_path'],spec['draft_sha'])
        context=inputs.document(spec['context_path'],spec['context_sha'])
        verify_aggregate_dependencies(inputs,context,review)
        current,batch=append_description_batch(current,rows,source,draft,context,review,spec)
        batches.append(batch);new_ids.extend(entry['id'] for entry in draft['entries'])
    locks={unit['record_ids']['lock'] for unit in source['functional_units']} - {None}
    require(len(locks)==22 and len(source['primary_description_ids'])==88,'Description/lock source denominator changed')
    require(len(new_ids)==len(set(new_ids))==110 and set(new_ids)==set(source['primary_description_ids'])|locks,
            'New110 union differs from exact existing description/lock keys')
    require(len(current)==573 and not set(new_ids)&{record['id'] for record in previous['records']},'Current573 overlap/count mismatch')
    for record in previous['records']:require(current[record['id']]==record,'Prior current wording or metadata changed')
    observed=previous['observed_development_ISO']
    iso_report=inputs.document(observed['report'],observed['report_sha256'])
    require(iso_report['output_sha256']==observed['sha256'],'ISO verification identity changed')
    current,selection=bind_iso_selection(current,previous['records'],iso_report)
    require(selection['historical_selected_ID_count']==63 and selection['exact_current_wording_matches']==61,
            'Historical/current ISO accounting changed')
    require(selection['superseded_historical_IDs']==previous['selection_accounting']['superseded_historical_IDs'],
            'Historical superseded UI IDs changed')
    records=[current[row['id']] for row in rows if row['id'] in current]
    for record in previous['records']:require(current[record['id']]==record,'ISO observation changed prior record')
    preflight=memory_preflight(raw,rows,records,543)
    require(preflight['untouched_records']==542,'Current573 untouched denominator changed')
    require(sum(record['draft_text'].count('"') for record in records)==8,'Source-internal quote count changed')
    return inputs,previous,rows,raw,records,batches,new_ids,selection,preflight,specs


def build_checkpoint(root=ROOT):
    inputs,previous,rows,raw,records,batches,new_ids,selection,preflight,specs=assemble_current(root)
    observed=previous['observed_development_ISO'];inputs.stream(observed['path'],observed['sha256'])
    source=inputs.document(SOURCE_CONTEXT,SOURCE_CONTEXT_SHA)['source_identity']
    inputs.stream(source['iso_relative_path'],source['iso_sha256_prior_verified'])
    bio_binding=previous['separate_biography_catalog'];bio=inputs.document(bio_binding['path'],bio_binding['sha256'])
    require(bio['profile_count']==9 and bio['logical_units']==119,'Separate biography scope changed')
    tests=inputs.document(TEST_LOG)
    require(tests['status']=='PASS' and tests['failures']==tests['errors']==tests['skipped']==0,'Checkpoint tests failed')
    for path,digest in tests['tested_source_sha256'].items():inputs.read(path,digest)
    limits=[
        '573 is the unique current primary-source-ledger draft count, not whole-game completion.',
        '110 new IDs comprise88 descriptions and22 existing locks across23 complete units, with zero overlap and no invented missing keys.',
        'The complete463 prior records and all five exact wording supersession lineages are preserved. There are no new supersessions.',
        'The shared aggregate independent review is bound separately to each exact draft/context package and its reviewed IDs.',
        'All573 current wordings have independent review bindings. Human approval and release eligibility remain zero.',
        'No controls are added:543 protected tokens and eight source-internal quotes remain.542 source rows remain unchanged.',
        'Unchanged ISO003 contains63 historical selected IDs/wordings.61 exact current wordings match it;512 current wordings are absent.',
        'All110 appended wordings remain unselected/unapproved. Newly authored16 combat-rule candidates are excluded.',
        'Biographies9 profiles/119 logical units remain separate from the primary denominator.',
        'Font supply, layout, consumer capacity, semantics requiring human judgment and runtime remain unresolved by this lexical checkpoint.',
        'No INF, JAM, ISO, font, canonical ledger, source or draft prose, prior artifact, README, STATUS or UI state is modified.',
    ]
    limits=[line.replace('comprise88','comprise 88').replace('and22','and 22').replace('across23','across 23')
            .replace('complete463','complete 463').replace('All573','All 573').replace('added:543','added: 543')
            .replace('remain.542','remain. 542').replace('contains63','contains 63').replace('wordings.61','wordings. 61')
            .replace('it;512','it; 512').replace('All110','All 110').replace('authored16','authored 16')
            .replace('Biographies9','Biographies 9') for line in limits]
    preflight.update(previous_catalog=PREVIOUS,previous_catalog_sha256=PREVIOUS_SHA,
        retained_primary_IDs=463,appended_primary_IDs=110,appended_description_IDs=88,appended_lock_IDs=22,
        appended_protected_tokens=0,retained_protected_tokens=543,new_supersessions=0,
        inherited_wording_supersessions=copy.deepcopy(previous['explicit_current_wording_supersessions']),
        selection_accounting=selection,inputs=dict(inputs.hashes),input_regions=copy.deepcopy(inputs.regions),limits=limits)
    by_id={record['id']:record for record in records}
    for binding in preflight['bindings']:
        record=by_id[binding['id']]
        for key in ('source_integer_sequence','source_segment_trailing_spaces','literal_quote_count',
                    'historical_ISO003_ID_membership','exact_current_wording_in_ISO003'):
            if key in record:binding[key]=copy.deepcopy(record[key])
    preflight_bytes=json_bytes(preflight)
    hangul={char for record in records for char in record['draft_text'] if 0xac00<=ord(char)<=0xd7a3}
    catalog=copy.deepcopy(previous)
    catalog.update(schema_version=4,previous_catalog=PREVIOUS,previous_catalog_sha256=PREVIOUS_SHA,
        authored_unique_primary_records=573,independent_reviewed_primary_records=573,
        human_approved_records=0,release_eligible_records=0,selected_by_ISO_build_records=61,
        historical_ISO_selected_ID_count=63,current_wordings_exactly_matching_ISO=61,current_wordings_absent_from_ISO=512,
        selection_accounting=selection,new_primary_ids=new_ids,appended_level_description_batches=batches,
        aggregate_description_review=dict(path=REVIEW,sha256=REVIEW_SHA,unique_reviewed_IDs=110,whole_units=23),
        description_validation=dict(path=VALIDATION,sha256=VALIDATION_SHA,exact_nine_package_reproduction=True),
        current_checkpoint_new_supersessions=0,excluded_pending_scope='16 newly authored combat-rule candidates are not integrated',
        records=records,batches=copy.deepcopy(previous['batches'])+batches,
        unique_draft_hangul_syllables=len(hangul),inputs=dict(inputs.hashes),input_regions=copy.deepcopy(inputs.regions),limits=limits,
        focused_tests=dict(path=TEST_LOG,sha256=inputs.hashes[TEST_LOG],tests_run=tests['tests_run'],status='PASS'),
        in_memory_preflight=dict(path=PREFLIGHT,sha256=sha(preflight_bytes),untouched_source_rows=542,protected_tokens=543,INF_emitted=False))
    require(sum(batch['current_catalog_records'] for batch in catalog['batches'])==573,'Batch counts double-count IDs')
    require(catalog['explicit_current_wording_supersessions']==previous['explicit_current_wording_supersessions'],
            'Existing five supersession lineages changed')
    catalog['inputs'][PREFLIGHT]=sha(preflight_bytes)
    progress=f'''# Current working-draft checkpoint 012

573 unique primary-source-ledger IDs have exact independently reviewed draft bindings. Human approval: 0. Release eligibility: 0.

- Previous 463 + 110 new IDs = 573. The addition contains 88 descriptions and 22 existing locks across 23 complete functional units, without overlap or invented missing keys.
- Three packages contain 30, 45 and 35 entries. One aggregate independent review is bound to each exact package and its reviewed IDs.
- All 463 prior records and five full wording supersession lineages are unchanged. No new wording replacements occur.
- Preflight 006 passes with 543 protected tokens, eight internal quotes and 542 untouched source rows. No controls are added. Full no-op and proposal reparses cover 1,115 records in memory only.
- Original ISO and ISO003 were fully rehashed unchanged. ISO003 retains 63 historical selected IDs/wordings, with 61 exact CURRENT wording matches. The other 512 current wordings are absent.
- All 110 new wordings remain unselected and unapproved. The 16 newly authored combat-rule candidates are excluded.
- Biography 9 profiles/119 logical units remain separate. Current repertoire: {len(hangul)} distinct Hangul syllables, without a font-capacity or rendering claim.

[Catalog 012](../workspace/text/reports/draft_worklist_012.json), [preflight 006](draft_text_preflight_006.md), and [aggregate independent review](../work/analysis/level_descriptions_independent_review_001.json).

Human wording decisions, source/configuration differences, font supply, consumer layout and runtime remain pending. No game resource, canonical ledger, source/draft prose, prior artifact or UI state changed.
'''
    preflight_md=f'''# Working-draft memory preflight 006

PASS: 573 current proposals, 542 untouched source rows, 543 protected controls and eight internal quotes.

Previous 463 candidates are unchanged. Three reviewed description/lock packages append 110 disjoint IDs and zero controls. Exact source bytes, source ranges, integer sequences, blank/trailing-space constraints, key order, framing, overlap and UTF-16LE checks pass. All 1,115 records roundtrip and reparse in memory only.

Simulation: {preflight['proposal_simulation_size']} bytes. SHA-256: {preflight['proposal_simulation_sha256']}.

Historical ISO003 selected IDs: 63. Exact current wording matches: 61. The ISO and its historical manifest remain unchanged. Five prior wording supersessions remain fully preserved; no new supersession occurs. The 110 new entries and 16 excluded combat-rule candidates are not build selections.

This is lexical/source binding evidence, not human approval, font/layout fit, gameplay verification or release readiness. No INF was emitted. Biographies 9/119 remain separate.
'''
    return inputs,{CATALOG:json_bytes(catalog),PREFLIGHT:preflight_bytes,
        'docs/translation_progress_012.md':progress.encode('utf-8'),
        'docs/draft_text_preflight_006.md':preflight_md.encode('utf-8')},catalog,preflight


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--check-existing',action='store_true');args=parser.parse_args()
    inputs,outputs,catalog,preflight=build_checkpoint()
    hashes=write_new_outputs(inputs,outputs,args.check_existing)
    print(json.dumps(dict(status='PASS',current_primary_IDs=573,new_IDs=110,protected_tokens=543,untouched_source_rows=542,
        historical_ISO_IDs=63,exact_current_ISO_wordings=61,unique_Hangul=catalog['unique_draft_hangul_syllables'],
        human_approved=0,release_eligible=0,INF_emitted=False,check_existing=args.check_existing,output_sha256=hashes),indent=2))


if __name__=='__main__':main()
