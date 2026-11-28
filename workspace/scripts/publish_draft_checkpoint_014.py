"""Immutable catalog014/preflight008: reviewed epilogue64 + training-menu21. JSON/Markdown only."""
import argparse
import copy
import json
from pathlib import Path
from draft_checkpoint import historical_pins,json_bytes,memory_preflight,require,sha,validate_ledger,write_new_outputs
from draft_checkpoint_003 import bind_iso_selection
from draft_checkpoint_005 import PackageInputs,load_current_005
from draft_checkpoint_006 import append_reviewed_package,dependencies,reproduce_package,reproduce_review
from prepare_translation_context import validate_baseline
import publish_draft_checkpoint_013 as prior
ROOT=Path(__file__).resolve().parents[2]
SELF='workspace/scripts/publish_draft_checkpoint_014.py'
HELPER='workspace/scripts/draft_checkpoint_006.py'
PREVIOUS='workspace/text/reports/draft_worklist_013.json'
PREVIOUS_SHA='8d28e99449d50e94b9c83289c97ca9174f222f688e007704cdfdc90797a71fb9'
BASELINE=prior.BASELINE
BASELINE_SHA=prior.BASELINE_SHA
CATALOG='workspace/text/reports/draft_worklist_014.json'
PREFLIGHT='qa/logs/draft_text_preflight_008.json'
TEST_LOG='qa/logs/draft_checkpoint_014_tests.json'
PINS={'workspace/scripts/publish_draft_checkpoint_013.py':'0fb305c399b9166fba5d7ca094900ca90d33e50379bdc2bc0c4a73e40c5c61c7',
 'workspace/scripts/draft_checkpoint_005.py':'51445459aa5dbd6cbae24904692603f81a199606490856d3a63e350c457af2bc',
 'qa/logs/draft_text_preflight_007.json':'23393e116979772be9d3000954627807eb0bccd72c172fb0a08d175cc3bd3a80'}


def package_specs():
    data=[dict(kind='epilogue',stem='epilogue_rewards',count=64,tokens=58,quotes=2,nbsp=0,package_outputs=3,
      draft_sha='642936f45549648dd8c1f7661014e0f45041ab3af06d8be28b65ee6c1eaa9c63',
      context_sha='cca6b17fc9e566b59aa93b59d5ff12cc1ab69eeb10406b93e77a699370d3f5e8',
      review_sha='00e26fdb7a989c0636e4b849d5af325a9b4324a1b4c0206215f7ea19d1605e06',
      serializer_sha='56b44381042544fd66ae8f26289cdb63069e25d4dc5cebc6d7fd7dcb5e7ae34d',
      reviewer_sha='ffbd00f30313585a9085c301f27abb2d64ec7b884a504071f94d4aba366a3565',
      review_id='epilogue-rewards-independent-review-001'),
      dict(kind='training_menu',stem='training_menu',count=21,tokens=4,quotes=0,nbsp=0,package_outputs=2,
      draft_sha='1ac93787dba72f79fc804420c7cd04ea1b4c0b507576132e27b13df26b03b806',
      context_sha='ff7544fb964aa49ab343b63e0c22c425c6c1663774d16b12453385d9fc8ee0fa',
      review_sha='9dc54c7528430f10056ba975f3b37c657925e9de85b6036dfb80f7565267fb50',serializer_sha='2961d8f82ba40d40700ceee4ecaad2ea6cb5896af793d58489bf5fe7e3a2c35b',
      reviewer_sha='bc732664c8a30d72e140a256775edba39b1f7f2d4b846875f24d30543e82058c',review_id='training-menu-independent-review-001')]
    for spec in data:
        stem=spec.pop('stem');package='work/'+stem+'_package_001/';review='work/'+stem+'_review_001/'
        spec.update(baseline_sha=BASELINE_SHA,draft_path=package+'draft.json',context_path=package+'context.json',
            review_path=review+'review.json',serializer=package+'serialize_package.py',reviewer=review+'review_checks.py')
        require(all(len(spec[k])==64 for k in ('draft_sha','context_sha','review_sha','serializer_sha','reviewer_sha')),
            'Final reviewed package is not frozen')
    return data


def assemble_current(root=ROOT):
    inputs=PackageInputs(root);inputs.read(SELF);inputs.read(HELPER)
    for path,digest in PINS.items():inputs.read(path,digest)
    previous,pins=historical_pins(inputs,PREVIOUS,PREVIOUS_SHA)
    baseline=inputs.document(BASELINE,BASELINE_SHA);raw=inputs.read(baseline['source_path'],baseline['source_sha256'])
    rows=validate_baseline(baseline,raw);require(len(rows)==1115,'Source denominator changed')
    ledger=inputs.document('workspace/text/translation/ko_strings.json',previous['production_ledger_sha256'])
    validate_ledger(ledger,rows,BASELINE_SHA)
    current=load_current_005(inputs,previous,pins,rows,BASELINE_SHA)
    require(len(current)==668 and list(current.values())==previous['records'],'Prior668 records changed')
    old_inputs,_,_,_,old_records,*_=prior.assemble_current(root)
    require(old_records==previous['records'],'Prior013 reproduction changed')
    inputs.dependencies(old_inputs.hashes);inputs.dependencies(old_inputs.external_hashes)
    for label,b in old_inputs.regions.items():inputs.region(label,b['path'],b['offset'],b['size'],b['sha256'])
    batches=[];new_ids=[];reproductions={};specs=package_specs()
    for spec in specs:
        draft=inputs.document(spec['draft_path'],spec['draft_sha']);context=inputs.document(spec['context_path'],spec['context_sha'])
        review=inputs.document(spec['review_path'],spec['review_sha']);dependencies(inputs,context,review)
        reproductions[spec['kind']]=reproduce_package(inputs,spec)
        current,batch=append_reviewed_package(current,rows,draft,context,review,spec)
        simulation=memory_preflight(raw,rows,[current[e['id']] for e in draft['entries']],spec['tokens'])
        expected=context['checks']['simulation_sha256'] if spec['kind']=='epilogue' else context['mechanical_checks']['in_memory_serialized_sha256']
        require(simulation['proposal_simulation_sha256']==expected==review['mechanical_verification']['candidate_sha256'],'Package/review candidate simulation differs')
        batches.append(batch);new_ids.extend(e['id'] for e in draft['entries'])
    require(len(new_ids)==len(set(new_ids))==85 and len(current)==753,'Current753 scope differs')
    for record in previous['records']:require(current[record['id']]==record,'Prior668 record changed')
    observed=previous['observed_development_ISO'];iso_report=inputs.document(observed['report'],observed['report_sha256'])
    require(iso_report['output_sha256']==observed['sha256'],'ISO verification identity changed')
    current,selection=bind_iso_selection(current,previous['records'],iso_report)
    require(selection['historical_selected_ID_count']==63 and selection['exact_current_wording_matches']==61
        and selection['current_wordings_absent_from_ISO']==692,'ISO accounting changed')
    require(selection['historical_wording_bindings']==previous['selection_accounting']['historical_wording_bindings'],'Historical wordings changed')
    for record in previous['records']:require(current[record['id']]==record,'ISO binding changed prior668')
    records=[current[r['id']] for r in rows if r['id'] in current];preflight=memory_preflight(raw,rows,records,823)
    require(preflight['untouched_records']==362,'Untouched source denominator differs')
    require(sum(r['draft_text'].count('"') for r in records)==36,'Quote total differs')
    require(sum(r['draft_text'].count('\xa0') for r in records)==2,'NBSP total differs')
    require(not {'README.md','docs/STATUS.md'}&set(inputs.hashes),'Live administrative dependencies forbidden')
    return inputs,previous,rows,raw,records,batches,new_ids,selection,preflight,specs,reproductions


def build_checkpoint(root=ROOT):
    inputs,previous,rows,raw,records,batches,new_ids,selection,preflight,specs,reproductions=assemble_current(root)
    review_repro={s['kind']:reproduce_review(inputs,s) for s in specs}
    observed=previous['observed_development_ISO'];inputs.stream(observed['path'],observed['sha256']);inputs.stream(prior.ORIGINAL,prior.ORIGINAL_SHA)
    bio_binding=previous['separate_biography_catalog'];bio=inputs.document(bio_binding['path'],bio_binding['sha256'])
    require(bio['profile_count']==9 and bio['logical_units']==119,'Separate biography scope changed')
    tests=inputs.document(TEST_LOG)
    require(tests['status']=='PASS' and tests['failures']==tests['errors']==tests['skipped']==0,'Checkpoint tests failed')
    for path,digest in tests['tested_source_sha256'].items():inputs.read(path,digest)
    limits=[
      '753 counts unique current primary-source-ledger drafts, not whole-game completion or release approval.',
      'Prior668 records and all five historical wording supersession lineages remain exact. No new supersessions.',
      'Epilogue64 is explicitly60 original targets+4 preceding/category headings. Training-menu21 is10 complete option/subtitle pairs+one heading.',
      'All85 appended entries have exact independent review bindings and complete source context; human approval and release eligibility remain0.',
      '823 controls=prior761+epilogue58+menu4;36 internal quotes and2 NBSP. All1115 rows reparse in memory;362 stay untouched.',
      'Unchanged ISO003 retains63 historical selected IDs/wordings,61 exact current matches and692 current wordings absent.',
      'Nine biographies/119 logical units remain separate. Current names/manual and context errata remain bound; human wording, idiom and presentation choices stay open.',
      'Frozen review reconstruction reproduces recorded semantic judgments, not a new automatic semantic review.',
      'Numeric order is protected globally; Master200 and Candi1/245 segment placement differences are descriptive, not an invented target constraint.',
      'All85 additions remain unselected. No game build, INF/JAM/XBE/font/ISO output or live README/STATUS changes.',
      'Glyph supply, consumer capacity, geometry, full-screen layout, runtime and human approval remain unresolved.',
      'Character package001/review001 remain current; unselected002 is not promoted. No UI/emulator/window/focus/input/process interaction.']
    preflight.update(previous_catalog=PREVIOUS,previous_catalog_sha256=PREVIOUS_SHA,retained_primary_IDs=668,
      appended_primary_IDs=85,appended_protected_tokens=62,retained_protected_tokens=761,appended_internal_quotes=2,
      total_internal_quotes=36,appended_NBSP=0,total_NBSP=2,new_supersessions=0,
      inherited_wording_supersessions=copy.deepcopy(previous['explicit_current_wording_supersessions']),
      package_reproduction=reproductions,independent_review_reproduction=review_repro,selection_accounting=selection,
      source_context_citation_erratum=copy.deepcopy(previous['source_context_citation_erratum']),
      inputs=dict(inputs.hashes),external_read_only_inputs=dict(inputs.external_hashes),input_regions=copy.deepcopy(inputs.regions),limits=limits)
    preflight_bytes=json_bytes(preflight);hangul={c for r in records for c in r['draft_text'] if 0xac00<=ord(c)<=0xd7a3}
    catalog=copy.deepcopy(previous)
    catalog.update(schema_version=6,previous_catalog=PREVIOUS,previous_catalog_sha256=PREVIOUS_SHA,
      authored_unique_primary_records=753,independent_reviewed_primary_records=753,human_approved_records=0,release_eligible_records=0,
      selected_by_ISO_build_records=61,historical_ISO_selected_ID_count=63,current_wordings_exactly_matching_ISO=61,current_wordings_absent_from_ISO=692,
      selection_accounting=selection,new_primary_ids=new_ids,appended_epilogue_training_menu_batches=batches,
      current_checkpoint_new_supersessions=0,excluded_pending_scope=None,records=records,
      batches=copy.deepcopy(previous['batches'])+batches,unique_draft_hangul_syllables=len(hangul),
      inputs=dict(inputs.hashes),external_read_only_inputs=dict(inputs.external_hashes),input_regions=copy.deepcopy(inputs.regions),limits=limits,
      focused_tests=dict(path=TEST_LOG,sha256=inputs.hashes[TEST_LOG],tests_run=tests['tests_run'],status='PASS'),
      in_memory_preflight=dict(path=PREFLIGHT,sha256=sha(preflight_bytes),untouched_source_rows=362,protected_tokens=823,INF_emitted=False))
    require(sum(b['current_catalog_records'] for b in catalog['batches'])==753,'Batch IDs double-counted')
    require(catalog['explicit_current_wording_supersessions']==previous['explicit_current_wording_supersessions'],'Historical supersession lineages changed')
    catalog['inputs'][PREFLIGHT]=sha(preflight_bytes)
    progress=f'''# Current working-draft checkpoint 014

753 unique primary-source-ledger IDs have exact independently reviewed draft bindings. Human approval: 0. Release eligibility: 0.

- Previous 668 + epilogue/reward 64 + training-menu 21 = 753. All 85 additions are disjoint; every prior record and five full historical wording lineages remain exact.
- Epilogue scope is 60 original targets plus four explicitly selected preceding/category headings. Menu scope is ten complete option/subtitle pairs plus one heading.
- Preflight 008: 823 protected controls (761+58+4), 36 internal quotes, two NBSP and 362 untouched source rows. Full 1,115-row no-op and candidate reparses remain in memory only.
- Both frozen packages and independent review outputs reproduce byte-for-byte. This reproduces recorded review judgments, not a new automatic semantic review.
- Original ISO and ISO003 are fully rehashed unchanged. ISO003 retains 63 historical selected IDs/wordings, 61 exact current matches and 692 current wordings absent.
- All 85 additions are unselected/unapproved. Biographies: nine profiles/119 logical units, separate. Current repertoire: {len(hangul)} distinct Hangul syllables, not a font-fit claim.

[Catalog 014](../workspace/text/reports/draft_worklist_014.json), [preflight 008](draft_text_preflight_008.md).

Human wording, idiom, name/manual terminology, glyph supply, layout and runtime decisions remain open. Training taunt-source correction cites NINJA_3 rather than LAM_3; three training taunts and five miniseries taunts remain distinct. Live project README/STATUS are not semantic inputs. No source, canonical, prose, previous artifact, game asset or UI change.
'''
    doc=f'''# Working-draft memory preflight 008

PASS: 753 current proposals, 362 untouched source rows, 823 protected controls, 36 internal quotes and two NBSP.

All 668 prior records remain exact. Epilogue 64 and training-menu 21 add 85 disjoint IDs with 62 controls and two internal quotes. Exact source/raw identity, numeric sequence, per-row controls, blank/terminal segments, leading/trailing spaces, quotes, NBSP, key order, framing, overlap and UTF-16LE checks pass. All 1,115 source rows roundtrip/reparse in memory only.

Simulation: {preflight['proposal_simulation_size']} bytes. SHA-256: {preflight['proposal_simulation_sha256']}.

Complete EN/FR/DE, nine biography, menu/lesson, manual/name and consumer contexts remain bound. Epilogue Master 200 and Candi 1/245 numeric line allocation is descriptive; global numeric sequence stays exact. Both independent reviews have no confirmed semantic errors and retain open human judgments. No wording is rewritten or approved.

ISO003 retains 63 historical IDs and 61 exact current wordings. Five prior supersession lineages remain unchanged. All 85 new entries are unselected. Biographies 9/119 remain separate.

No INF or game asset emitted. Static lexical/source checks do not establish human approval, glyph/layout fit, runtime reachability or release readiness.
'''
    return inputs,{CATALOG:json_bytes(catalog),PREFLIGHT:preflight_bytes,'docs/translation_progress_014.md':progress.encode('utf-8'),
        'docs/draft_text_preflight_008.md':doc.encode('utf-8')},catalog,preflight


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--check-existing',action='store_true');args=parser.parse_args()
    inputs,outputs,catalog,preflight=build_checkpoint();hashes=write_new_outputs(inputs,outputs,args.check_existing)
    print(json.dumps(dict(status='PASS',current_primary_IDs=753,new_IDs=85,protected_tokens=823,untouched_source_rows=362,
        historical_ISO_IDs=63,exact_current_ISO_wordings=61,unique_Hangul=catalog['unique_draft_hangul_syllables'],
        human_approved=0,release_eligible=0,INF_emitted=False,check_existing=args.check_existing,output_sha256=hashes),indent=2))

if __name__=='__main__':main()
