"""Publish catalog013/preflight007: exact reviewed combat16/training58/panel21.

JSON/Markdown only. No prose, game resource, selection, human approval or UI change.
"""
import argparse
import copy
import json
from pathlib import Path
from draft_checkpoint import historical_pins,json_bytes,memory_preflight,require,sha,validate_ledger,write_new_outputs
from draft_checkpoint_003 import bind_iso_selection
from draft_checkpoint_004 import load_current_004
from draft_checkpoint_005 import (PackageInputs,ERRATUM,ERRATUM_SHA,VERIFIER,VERIFIER_SHA,
    append_package,corrected_context,module,reproduce,review_view)
from prepare_translation_context import validate_baseline

ROOT=Path(__file__).resolve().parents[2]
SELF='workspace/scripts/publish_draft_checkpoint_013.py'
HELPER='workspace/scripts/draft_checkpoint_005.py'
PREVIOUS='workspace/text/reports/draft_worklist_012.json'
PREVIOUS_SHA='b2b3f18773c478d3199001e16a968bb408f464b721a97e5c56074cceb890e0ab'
BASELINE='workspace/text/source/global_en_strings.json'
BASELINE_SHA='96b91e6ff7ed23badcce6ec275e83284fa0bd3517dae1e3662432cbdcc5ea149'
CATALOG='workspace/text/reports/draft_worklist_013.json'
PREFLIGHT='qa/logs/draft_text_preflight_007.json'
TEST_LOG='qa/logs/draft_checkpoint_013_tests.json'
CHAR_REVIEW_HELPER='work/analysis/character_panel_review_001.py'
CHAR_REVIEW_HELPER_SHA='bbc38523f957801193b2f6ee9e51c1cad631ade078ca3e361e2e4b2cbd16b1c1'
CLARIFICATION='work/analysis/character_panel_binding_clarification_001.json'
CLARIFICATION_SHA='548e5b6c18cac4b2fbdecd2ee1259bed8a5f78de87099a6042ad1019cf9b64b1'
ORIGINAL='original/Kung Fu Chaos (USA, Asia) (En,Fr,De).iso'
ORIGINAL_SHA='3056e92c978abe7a3473b1f4d2833f00437c689690c853487583d74f1c8680f2'
PINNED_HELPERS={'workspace/scripts/draft_checkpoint.py': 'c9b78a859506bd01fe455b0ca2d578351e7d5d2a61e072b0eecdf4e44b90135c', 'workspace/scripts/draft_checkpoint_002.py': 'b525c4f74789b577f1589c1d47f193cb5565f7546388593d1669c253e71ac108', 'workspace/scripts/draft_checkpoint_003.py': '06e68686d4f3e8a8b212aadc351442f9ddafd79da53b09b9053888b5a5abdaa2', 'workspace/scripts/draft_checkpoint_004.py': '38a426c560a7c4a586c25b9ab01a039badd1e69c2d8d8cfaaa33d34b13736845', 'workspace/scripts/prepare_translation_context.py': '77d9196d0725bf2bf94d045f5b78f8dc0862c5dd443676592d64308f655b63d0', 'workspace/scripts/preflight_draft_text_001.py': '044b12b3ad47e45b778c93e57c390d5220130875d9561e5307879d29df8685a8', 'workspace/scripts/catalog_ui_drafts.py': '4766323380bacbd610d79e808a69b0d6142c51c9cb39f688618dac54320ff0b0', 'workspace/scripts/publish_draft_checkpoint_012.py': '241fd03c5069fafc68218c3044f17d6c92bd23ec3d2e223a89ac815be041aeca'}


def package_specs():
    data=[
      ('combat','combat_rules_rounds',16,25,20,0,
       'f642f73d4c6ebeacfbd6ce723c68215663e91be377712e83ac19aa86cd1a8706',
       '68ef5af14b8625578ba7cbe58efaa16729946220bf714b1a05a4c066dc3bc1ae',
       'qa/combat_rules_rounds_review_001.json','f06ae9ea96647fc9b8815c123f057f0d68fe534af335b0e01d72a8101a9ce700',
       'combat_rules_rounds_review_001','af1a211a2c58f4cd6888c99be2d4db652f24e017512130e3d550b38968128cc9'),
      ('training','training_lessons',58,175,6,2,
       '7994020bf415a2b2f0e9b94ae8403654ca53031a681f203fce4ee37c19fccb12',
       '3900d570e455f3555ebbd154ef27d072d5caf8c8a9d1bc96a6333b0cc488cf09',
       'qa/training_lessons_review_002.json','4c28af3d880101cc6370482ccb34906132efed2b5143ce4c1ed87df1482cd5f7',
       'training_lessons_review_002','6f75681297acff8d89601f11b9258b95decac8424408ce5525e92041b5805842'),
      ('character','character_panel',21,18,0,0,
       '34890b1d0200920b4cf82435cc10c73aa4abb11572bf3dc41a77b8128dbfa6b4',
       '494a88659ed3eef73376d652f4778b8ed0c624b3a1ceb3c9883404a7becd7595',
       'work/analysis/character_panel_review_001.json','70c7b71abe2ffad3e80fd8e679c995423ae99541eb3eeb20e86494b1e77f9a1f',
       'character-panel-review-001','ca14a99d4dcc384eff7c3ed182fa5ee8073952cd02fb8d07ca1e3cc7d7c4f025')]
    return [dict(kind=k,count=n,tokens=t,quotes=q,nbsp=b,baseline_sha=BASELINE_SHA,
        draft_path='work/'+stem+'_package_001/draft.json',draft_sha=ds,
        context_path='work/'+stem+'_package_001/context.json',context_sha=cs,
        review_path=rp,review_sha=rs,review_id=rid,
        serializer='work/'+stem+'_package_001/serialize_package.py',serializer_sha=ss)
        for k,stem,n,t,q,b,ds,cs,rp,rs,rid,ss in data]


def review_dependencies(inputs,review,kind):
    if kind=='character':
        bindings=review['package_binding']+review['current_input_bindings']+[review['review_script_binding']]
    else:
        bindings=list(review['bindings'].values())+[review[k] for k in ('source_baseline','source_context','context_erratum',
            'current_reference_catalog','verifier','manifest','independent_verification_log')]
    for b in bindings:inputs.dependencies({b['path']:b['sha256']})


def assemble_current(root=ROOT):
    inputs=PackageInputs(root);inputs.read(SELF);inputs.read(HELPER)
    for path,digest in PINNED_HELPERS.items():inputs.read(path,digest)
    clarification=inputs.document(CLARIFICATION,CLARIFICATION_SHA)
    inputs.dependencies(clarification['historical001_artifacts_unchanged'])
    check=clarification['mocked_live_admin_changes']
    require(check['live_admin_reads']==0 and check['actual_files_modified'] is False
            and check['serializer_three_outputs_byte_exact'] is True and check['review_two_outputs_byte_exact'] is True,
            'Administrative dependency clarification failed')
    require(len(clarification['real_input_drift_fail_closed'])==5
            and all(c['rejected'] is True for c in clarification['real_input_drift_fail_closed'])
            and clarification['package002_selected'] is False and clarification['review002_created'] is False,
            'Current001 clarification contract changed')
    previous,pins=historical_pins(inputs,PREVIOUS,PREVIOUS_SHA)
    baseline=inputs.document(BASELINE,BASELINE_SHA);raw=inputs.read(baseline['source_path'],baseline['source_sha256'])
    rows=validate_baseline(baseline,raw);require(len(rows)==1115,'Source denominator changed')
    ledger=inputs.document('workspace/text/translation/ko_strings.json',previous['production_ledger_sha256'])
    validate_ledger(ledger,rows,BASELINE_SHA)
    current=load_current_004(inputs,previous,pins,rows,BASELINE_SHA)
    require(len(current)==573 and list(current.values())==previous['records'],'Previous573 changed')
    erratum,corrected=corrected_context(inputs)
    verifier=module(inputs,VERIFIER,VERIFIER_SHA)
    require(verifier.parse_inf(raw,'en')==rows,'Independent EN parse differs')
    languages={}
    for language in ('en','fr','de'):
        path='extracted/jam/global_'+language+'/strings.inf'
        parsed=verifier.parse_inf(inputs.read(path),'%s'%language)
        require(len(parsed)==1115,'Multilingual source denominator changed')
        languages[language]={r['id']:r for r in parsed}
    batches=[];new_ids=[];specs=package_specs();reproductions={}
    require(len(specs)==3 and sum(s['count'] for s in specs)==95,'All three final reviewed batches required')
    for spec in specs:
        draft=inputs.document(spec['draft_path'],spec['draft_sha'])
        context=inputs.document(spec['context_path'],spec['context_sha'])
        review=inputs.document(spec['review_path'],spec['review_sha'])
        inputs.dependencies(context['input_sha256']);review_dependencies(inputs,review,spec['kind'])
        producer=module(inputs,spec['serializer'],spec['serializer_sha'])
        artifacts,checks=reproduce(inputs,producer)
        require(len(artifacts)==(2 if spec['kind']=='training' else 3),'Unexpected serializer artifact count')
        reproductions[spec['kind']]=dict(artifacts=artifacts,checks=checks)
        view=review_view(review,spec)
        if spec['kind']=='training':require(context['corrected_source_context']==corrected,'Training corrected context differs')
        for entry in context['entries']:
            for language,record in entry['same_disc_comparison'].items():
                canonical=languages[language][record['id']]
                require(all(record[k]==v for k,v in canonical.items()),'Package multilingual raw source mismatch')
        current,batch=append_package(current,rows,draft,context,review,spec,view,verifier.token_checks)
        sim=verifier.simulate(raw,rows,{e['id']:e['draft_text'] for e in draft['entries']})
        require(sim['simulation_sha256']==context['mechanical_checks']['simulation_sha256'],'Package simulation mismatch')
        rm=review['mechanical_verification'] if spec['kind']=='character' else review['mechanical_result']['simulation']
        require(sim['simulation_sha256']==rm['simulation_sha256'],'Reviewed simulation mismatch')
        batches.append(batch);new_ids.extend(e['id'] for e in draft['entries'])
    require(len(new_ids)==len(set(new_ids))==95 and len(current)==668,'Current668 scope/count mismatch')
    for record in previous['records']:require(current[record['id']]==record,'Prior573 record changed')
    observed=previous['observed_development_ISO']
    iso_report=inputs.document(observed['report'],observed['report_sha256'])
    require(iso_report['output_sha256']==observed['sha256'],'ISO verification identity changed')
    current,selection=bind_iso_selection(current,previous['records'],iso_report)
    require(selection['historical_selected_ID_count']==63 and selection['exact_current_wording_matches']==61,'ISO accounting changed')
    require(selection['historical_wording_bindings']==previous['selection_accounting']['historical_wording_bindings'],
            'Historical selected wordings changed')
    for record in previous['records']:require(current[record['id']]==record,'ISO observation changed prior573 record')
    records=[current[row['id']] for row in rows if row['id'] in current]
    preflight=memory_preflight(raw,rows,records,761)
    require(preflight['untouched_records']==447,'Untouched denominator changed')
    require(sum(r['draft_text'].count('"') for r in records)==34,'Current quote total changed')
    require(sum(r['draft_text'].count('\xa0') for r in records)==2,'Current NBSP total changed')
    require(not {'README.md','docs/STATUS.md'} & set(inputs.hashes),'Live administrative documents are not semantic dependencies')
    return inputs,previous,rows,raw,records,batches,new_ids,selection,preflight,specs,reproductions


def build_checkpoint(root=ROOT):
    inputs,previous,rows,raw,records,batches,new_ids,selection,preflight,specs,reproductions=assemble_current(root)
    review_repro={}
    for path,digest in ((VERIFIER,VERIFIER_SHA),(CHAR_REVIEW_HELPER,CHAR_REVIEW_HELPER_SHA)):
        artifacts,_=reproduce(inputs,module(inputs,path,digest));review_repro.update(artifacts)
    observed=previous['observed_development_ISO'];inputs.stream(observed['path'],observed['sha256'])
    inputs.stream(ORIGINAL,ORIGINAL_SHA)
    bio_binding=previous['separate_biography_catalog'];bio=inputs.document(bio_binding['path'],bio_binding['sha256'])
    require(bio['profile_count']==9 and bio['logical_units']==119,'Separate biography scope changed')
    tests=inputs.document(TEST_LOG)
    require(tests['status']=='PASS' and tests['failures']==tests['errors']==tests['skipped']==0,'Checkpoint tests failed')
    for path,digest in tests['tested_source_sha256'].items():inputs.read(path,digest)
    limits=[
      '668 is the unique current primary-source-ledger draft count, not whole-game completion.',
      'The 95 added IDs are combat16, training58 and character-panel21, with exact final independent reviews and no overlap.',
      'All 573 prior records and five full wording supersession lineages remain exact. There are no new supersessions.',
      'The required source citation erratum corrects only LAM_3 to NINJA_3 for FIVE taunts; Korean wording is unchanged.',
      '761 protected tokens, 34 internal quotes and two NBSP are preserved. All 1115 source rows reparse in memory; 447 remain untouched.',
      'All 668 current wordings have independent review bindings. Human approval and release eligibility remain zero.',
      'Unchanged ISO003 contains 63 historical selected IDs/wordings, with 61 exact current wording matches and 607 current wordings absent.',
      'All 95 appended wordings remain unselected/unapproved. Nine biographies/119 logical units remain separate.',
      'Package reproduction retains all complete units and exact multilingual/manual/name context, not just isolated translated values.',
      'Character package001/review001 remain current. Live project README/STATUS are not reproduction inputs; immutable package README and archival evidence are distinct dependencies.',
      'Human wording/wordplay decisions, font supply, layout, consumer capacity and runtime remain unresolved.',
      'No INF, JAM, ISO, font, canonical ledger, source/draft prose, prior artifact, project README/STATUS or UI state is modified.'
    ]
    preflight.update(previous_catalog=PREVIOUS,previous_catalog_sha256=PREVIOUS_SHA,
      retained_primary_IDs=573,appended_primary_IDs=95,appended_protected_tokens=218,retained_protected_tokens=543,
      appended_internal_quotes=26,total_internal_quotes=34,appended_NBSP=2,total_NBSP=2,new_supersessions=0,
      inherited_wording_supersessions=copy.deepcopy(previous['explicit_current_wording_supersessions']),
      source_context_citation_erratum=dict(path=ERRATUM,sha256=ERRATUM_SHA,translation_changes=False),
      package_reproduction=reproductions,independent_review_reproduction=review_repro,
      administrative_binding_clarification=dict(path=CLARIFICATION,sha256=CLARIFICATION_SHA,live_progress_documents_bound=False),
      selection_accounting=selection,inputs=dict(inputs.hashes),external_read_only_inputs=dict(inputs.external_hashes),
      input_regions=copy.deepcopy(inputs.regions),limits=limits)
    preflight_bytes=json_bytes(preflight)
    hangul={c for r in records for c in r['draft_text'] if 0xac00<=ord(c)<=0xd7a3}
    catalog=copy.deepcopy(previous)
    catalog.update(schema_version=5,previous_catalog=PREVIOUS,previous_catalog_sha256=PREVIOUS_SHA,
      authored_unique_primary_records=668,independent_reviewed_primary_records=668,
      human_approved_records=0,release_eligible_records=0,selected_by_ISO_build_records=61,
      historical_ISO_selected_ID_count=63,current_wordings_exactly_matching_ISO=61,current_wordings_absent_from_ISO=607,
      selection_accounting=selection,new_primary_ids=new_ids,appended_combat_training_panel_batches=batches,
      source_context_citation_erratum=dict(path=ERRATUM,sha256=ERRATUM_SHA,translation_changes=False),
      administrative_binding_clarification=dict(path=CLARIFICATION,sha256=CLARIFICATION_SHA,live_progress_documents_bound=False),
      current_checkpoint_new_supersessions=0,excluded_pending_scope=None,records=records,
      batches=copy.deepcopy(previous['batches'])+batches,unique_draft_hangul_syllables=len(hangul),
      inputs=dict(inputs.hashes),external_read_only_inputs=dict(inputs.external_hashes),input_regions=copy.deepcopy(inputs.regions),limits=limits,
      focused_tests=dict(path=TEST_LOG,sha256=inputs.hashes[TEST_LOG],tests_run=tests['tests_run'],status='PASS'),
      in_memory_preflight=dict(path=PREFLIGHT,sha256=sha(preflight_bytes),untouched_source_rows=447,protected_tokens=761,INF_emitted=False))
    require(sum(b['current_catalog_records'] for b in catalog['batches'])==668,'Batch counts double-count IDs')
    require(catalog['explicit_current_wording_supersessions']==previous['explicit_current_wording_supersessions'],
      'Five prior supersession lineages changed')
    catalog['inputs'][PREFLIGHT]=sha(preflight_bytes)
    progress=f"""# Current working-draft checkpoint 013

668 unique primary-source-ledger IDs have exact independently reviewed draft bindings. Human approval: 0. Release eligibility: 0.

- Previous 573 + combat 16 + training 58 + character panel 21 = 668. The 95 IDs are disjoint and every prior record remains exact.
- Five full historical wording supersession lineages remain unchanged. No new prose replacements or selections occur.
- Required citation erratum: NINJA_3, not LAM_3, supplies the FIVE-taunt source. Korean candidates are unchanged.
- Preflight 007: 761 protected controls, 34 internal quotes, two NBSP and 447 untouched source rows. Full 1,115-record no-op/candidate reparses occur only in memory.
- All three frozen packages and both independent review producers reproduce existing artifacts exactly. This reproduces recorded review judgments, not a new automatic semantic review.
- Original ISO and ISO003 are fully rehashed unchanged. ISO003 retains 63 historical selected IDs/wordings, with 61 exact current wording matches. The other 607 current wordings are absent.
- All 95 new entries are unselected/unapproved. Biographies 9 profiles/119 units remain separate. Current repertoire: {len(hangul)} distinct Hangul syllables, not a font-fit claim.

[Catalog 013](../workspace/text/reports/draft_worklist_013.json), [preflight 007](draft_text_preflight_007.md).

Human wording/wordplay decisions, glyph supply, layout and runtime remain pending. Frozen character package001 and review001 are current. Live project README/STATUS are not reproduction inputs; the immutable package README and local archival evidence remain hash-bound. No game resource, canonical ledger, prose, prior artifact or UI state changed.
"""
    doc=f"""# Working-draft memory preflight 007

PASS: 668 current proposals, 447 untouched source rows, 761 protected tokens, 34 internal quotes and two NBSP.

All 573 prior records remain exact. Combat16, training58 and panel21 add 95 disjoint source IDs with 218 controls, 26 quotes and two NBSP. Exact source/raw bytes, numeric sequences, per-row action controls, blank/trailing-space/quote/NBSP positions, key order, framing, overlap and UTF-16LE checks pass. All 1,115 source records roundtrip and reparse in memory only.

Simulation: {preflight['proposal_simulation_size']} bytes. SHA-256: {preflight['proposal_simulation_sha256']}.

The required taunt-citation erratum is source-bound and applied to the training context; it does not change Korean wording. All complete package contexts and recorded reviews reproduce exactly. Panel actor order and physical INF order remain distinct and explicitly checked; CAPTAIIN stays exact.

ISO003 retains 63 historical IDs and 61 exact current wordings. Five prior wording supersession lineages and the historical manifest are unchanged. All 95 new entries remain unselected/unapproved. Biographies 9/119 stay separate.

No INF was emitted. This lexical/source evidence is not human approval, glyph/layout fit, runtime verification or release readiness.
"""
    return inputs,{CATALOG:json_bytes(catalog),PREFLIGHT:preflight_bytes,
      'docs/translation_progress_013.md':progress.encode('utf-8'),'docs/draft_text_preflight_007.md':doc.encode('utf-8')},catalog,preflight


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--check-existing',action='store_true');args=parser.parse_args()
    inputs,outputs,catalog,preflight=build_checkpoint()
    hashes=write_new_outputs(inputs,outputs,args.check_existing)
    print(json.dumps(dict(status='PASS',current_primary_IDs=668,new_IDs=95,protected_tokens=761,untouched_source_rows=447,
      historical_ISO_IDs=63,exact_current_ISO_wordings=61,unique_Hangul=catalog['unique_draft_hangul_syllables'],
      human_approved=0,release_eligible=0,INF_emitted=False,check_existing=args.check_existing,output_sha256=hashes),indent=2))


if __name__=='__main__':main()
