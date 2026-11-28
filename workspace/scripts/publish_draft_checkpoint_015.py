"""Publish immutable development-only 1017 draft catalog and memory preflight009."""
import argparse
import copy
import json
import subprocess
import sys
from pathlib import Path
from draft_checkpoint import require,sha,json_bytes,unique_index,write_new_outputs,validate_ledger
from draft_checkpoint_005 import PackageInputs
from draft_checkpoint_007 import append_package,reproduce_package,make_record,preflight,iso_accounting
import publish_draft_checkpoint_014 as prior

ROOT=Path(__file__).resolve().parents[2]
SELF='workspace/scripts/publish_draft_checkpoint_015.py'
HELPER='workspace/scripts/draft_checkpoint_007.py'
PINS='workspace/scripts/draft_checkpoint_015_pins.json'
PINS_SHA='8fe142e3eae2867b10a445c3e17613096eac4aeb633c5e08f606957e5c6b1a67'
PREVIOUS='workspace/text/reports/draft_worklist_014.json'
PREVIOUS_SHA='e359f178bbcb51344b0c1664efbd757e008999b0a78051de92cb89e410dfcce4'
CATALOG='workspace/text/reports/draft_worklist_015.json'
PREFLIGHT='qa/logs/draft_text_preflight_009.json'
TEST_LOG='qa/logs/draft_checkpoint_015_tests_003.json'
CAMERA='global_en:IDS_ZOOM_CAMERA_TITLE'

def replace_camera(current,rows,inputs,pins):
    path='workspace/text/translation/camera_zoom_title_candidate_002.json';rp='work/settings_control_review_001/camera_title_review.json'
    draft=inputs.document(path,pins['files'][path]);review=inputs.document(rp,pins['files'][rp]);checked=review['review']
    require(review['status']=='independently_reviewed_not_approved' and review['new_unique_records']==0,'Camera review status')
    require(review['human_approval'] is False and review['distribution_eligible'] is False,'Camera approval')
    require(len(draft['entries'])==len(draft['explicit_supersession_for_future_draft_catalog'])==1,'Camera scope')
    entry=draft['entries'][0];link=draft['explicit_supersession_for_future_draft_catalog'][0];old=current[CAMERA]
    require(entry['id']==link['id']==checked['id']==CAMERA,'Camera ID')
    require(link['prior_wording_id']==entry['supersedes_unapproved_wording_id']==checked['prior_wording_id']==old['wording_id'],'Camera prior identity')
    require(link['prior_draft_path']==old['draft_path'] and link['prior_draft_sha256']==old['draft_sha256'],'Camera prior binding')
    require(checked['prior_text']==old['draft_text'] and checked['draft_text']==entry['draft_text'],'Camera text')
    require(checked['path']==path and checked['sha256']==sha(json_bytes(draft)),'Camera review binding')
    require(link['new_wording_id']==checked['new_wording_id']==draft['draft_id']+':'+CAMERA,'Camera new identity')
    row=next(r for r in rows if r['id']==CAMERA)
    require(checked['source_text']==row['raw_value'] and checked['assessment']=='no_confirmed_meaning_defect_identified','Camera source/assessment')
    spec=dict(kind='camera_existing_ID_replacement',draft_path=path,draft_sha=pins['files'][path],context_path=draft['context_package'],
      context_sha=draft['context_package_sha256'],review_path=rp,review_sha=pins['files'][rp])
    inputs.document(spec['context_path'],spec['context_sha'])
    new=make_record(row,entry['draft_text'],draft,spec,rows.index(row),checked)
    new['supersedes_unapproved_wording_id']=old['wording_id'];current=copy.deepcopy(current);current[CAMERA]=new
    lineage=dict(id=CAMERA,prior_wording_id=old['wording_id'],current_wording_id=new['wording_id'],prior_catalog_record=old,
      current_draft_path=path,current_draft_sha256=spec['draft_sha'],current_context_path=spec['context_path'],current_context_sha256=spec['context_sha'],
      independent_review=rp,independent_review_sha256=spec['review_sha'],source_record=row,prior_text=old['draft_text'],current_text=new['draft_text'],
      new_primary_ID_delta=0,current_selected_for_build=False,human_approval=False,distribution_eligible=False,
      decision_scope='explicit_development_draft_selection_not_human_acceptance_or_game_build')
    return current,lineage

def assemble_current(root=ROOT,replay=True):
    inputs=PackageInputs(root);inputs.read(SELF);inputs.read(HELPER);pins=inputs.document(PINS,PINS_SHA)
    for path,digest in pins['files'].items():inputs.read(path,digest)
    previous=inputs.document(PREVIOUS,PREVIOUS_SHA)
    old_inputs,_,rows,raw,old_records,*_=prior.assemble_current(root)
    require(old_records==previous['records'] and len(old_records)==753,'Previous753 replay differs')
    inputs.dependencies(old_inputs.hashes);inputs.dependencies(old_inputs.external_hashes)
    for label,b in old_inputs.regions.items():inputs.region(label,b['path'],b['offset'],b['size'],b['sha256'])
    validate_ledger(inputs.document('workspace/text/translation/ko_strings.json',previous['production_ledger_sha256']),rows,prior.BASELINE_SHA)
    current=unique_index(old_records,'old');batches=[];reproductions={};new_ids=[]
    for spec in pins['packages']:
        draft=inputs.document(spec['draft_path'],spec['draft_sha']);context=inputs.document(spec['context_path'],spec['context_sha']);review=inputs.document(spec['review_path'],spec['review_sha'])
        inputs.dependencies(context.get('inputs',context.get('immutable_input_sha256',{})))
        if replay:reproductions[spec['kind']]=reproduce_package(inputs,spec)
        current,batch=append_package(current,rows,draft,context,review,spec)
        simulation=preflight(raw,rows,[current[e['id']] for e in draft['entries']]);checks=context.get('checks',context.get('mechanical_checks',{}))
        expected=checks.get('simulation_sha256',checks.get('in_memory_serialized_sha256'))
        require(simulation['proposal_simulation_sha256']==expected,'Package simulation mismatch')
        batches.append(batch);new_ids.extend(e['id'] for e in draft['entries'])
    require(len(new_ids)==len(set(new_ids))==264 and len(current)==1017,'1017/264 scope mismatch')
    current,lineage=replace_camera(current,rows,inputs,pins)
    for old in old_records:
        if old['id']!=CAMERA:require(current[old['id']]==old,'Unrelated prior record changed')
    records=[current[r['id']] for r in rows if r['id'] in current]
    built003=[]
    observed=previous['observed_development_ISO'];iso003=inputs.document(observed['report'],observed['report_sha256'])
    require(iso003['output_sha256']==observed['sha256'],'ISO003 identity')
    for binding in iso003['wording_bindings']:
        identity=binding['wording_id'].split(':',1)[1];built003.append(dict(id=identity,**binding))
    selection003=iso_accounting(records,built003)
    complete=inputs.document('work/ui667_independent_verify_004/completion.json',pins['files']['work/ui667_independent_verify_004/completion.json'])
    require(complete['status']=='PASS_STATIC_ONLY_NON_DISTRIBUTABLE' and complete['final_full_readback']['product']['sha256']==pins['ISO004']['sha256'],'ISO004 verified identity')
    built004=[]
    for binding in inputs.document('work/ui667_independent_verify_004/run001/wording_bindings.json'):
        draft=inputs.document(binding['draft_path'],binding['draft_sha256']);entries=unique_index(draft['entries'],'ISO004 draft')
        text=entries[binding['id']]['draft_text'];row=next(r for r in rows if r['id']==binding['id'])
        require(binding['wording_id']==draft['draft_id']+':'+binding['id'],'ISO004 wording identity')
        require(binding['source_line_sha256']==sha(bytes.fromhex(row['raw_line_hex'])) and binding['output_line_sha256']==sha((row['prefix']+text+row['suffix']).encode('utf-16le')),'ISO004 verified output wording mismatch')
        built004.append(dict(id=binding['id'],wording_id=binding['wording_id'],text=text))
    selection004=iso_accounting(records,built004)
    require(selection003['historical_selected_ID_count']==63 and selection004['historical_selected_ID_count']==667,'ISO scopes')
    # Bind each result separately, preserving historical flags as legacy ISO003 evidence.
    for record in records:
        identity=record['id']
        for version,selection,built in [('003',selection003,built003),('004',selection004,built004)]:
            historical={b['id']:b for b in built};record['historical_ISO'+version+'_ID_membership']=identity in historical
            record['exact_current_wording_in_ISO'+version]=identity in selection['exact_current_wording_IDs']
            if identity in historical:record['historical_ISO'+version+'_wording']={k:historical[identity][k] for k in ('wording_id','text')}
    simulation=preflight(raw,rows,records);require(simulation['untouched_records']==98,'98 untouched rows')
    require(not {'README.md','docs/STATUS.md'}&set(inputs.hashes),'Live administrative dependency')
    return inputs,previous,rows,records,batches,new_ids,lineage,selection003,selection004,simulation,reproductions,pins

def replay_reviews(inputs,pins):
    results=[]
    for command in pins['review_replay_commands']:
        historical_command=list(command)
        adapter='workspace/scripts/replay_draft_reviews_015.py'
        if command[0] in ('work/settings_control_review_001/verify_review.py','work/results_statistics_review_001/verify_review.py'):
            inputs.read(adapter)
            kind=command[0].split('/')[1].replace('_review_001','')
            command=[adapter,kind]
        run=subprocess.run([sys.executable,'-B',*command],cwd=inputs.root,capture_output=True)
        require(run.returncode==0,'Read-only review replay failed: '+str(command)+'\n'+run.stderr.decode('utf8',errors='replace'))
        result=dict(command=['python','-B',*command],historical_command=historical_command,returncode=0,stdout_sha256=sha(run.stdout),stderr_sha256=sha(run.stderr))
        if command[0]==adapter:result['administrative_guard_scope']=json.loads(run.stdout)
        results.append(result)
    return results

def build_checkpoint(root=ROOT):
    inputs,previous,rows,records,batches,new_ids,lineage,s003,s004,simulation,reproductions,pins=assemble_current(root)
    replay=replay_reviews(inputs,pins);tests=inputs.document(TEST_LOG)
    require(tests['status']=='PASS' and tests['failures']==tests['errors']==tests['skipped']==0,'Tests incomplete')
    inputs.dependencies(tests['tested_source_sha256'])
    limits=['Development drafts only. Human approval0; release eligibility0. No game asset emitted.',
      '1017 unique primary IDs are not whole-game completion.98 primary rows remain untouched; biographies9/119 and title artwork remain separate.',
      '753 retained IDs plus53 settings+93 rewards+65 results+53 frontend=1017. One explicit existing-ID camera title replacement adds0 IDs.',
      'Exact decade correspondence is restricted to two pinned IDs/source/target strings. Six literal percent labels are not dynamic formatting.',
      'Recorded semantic judgments and read-only replay are not human approval or new automatic semantic assessment.',
      'Settings/results historical review replay excludes only mutable README.md and docs/STATUS.md preservation guards; no historical live-document preservation claim is renewed. All semantic/source/package/asset checks remain.',
      'ISO003 and ISO004 historical membership and exact current wording are computed independently from pinned verified wording evidence.',
      'ISO004 full-byte identity is inherited from pinned independent static full-readback evidence; no new full-ISO verification or runtime claim.',
      'All264 additions and the camera replacement remain outside existing ISOs. Unknown consumers, font supply, layout, save behavior and runtime remain gates.',
      'Source-retained98 rows are not approved release exclusions. No live README/STATUS, canonical translation, original/game/font/ISO changes.']
    supersessions=copy.deepcopy(previous['explicit_current_wording_supersessions'])+[lineage]
    simulation.update(previous_catalog=PREVIOUS,previous_catalog_sha256=PREVIOUS_SHA,retained_primary_IDs=753,appended_primary_IDs=264,
      new_supersessions=1,explicit_current_wording_supersessions=supersessions,package_reproduction=reproductions,review_replay=replay,
      selection_accounting_by_ISO={'ISO003':s003,'ISO004':s004},numeric_policy=inputs.document('work/settings_control_package_001/context.json')['numeric_policy'],
      inputs=dict(inputs.hashes),input_regions=copy.deepcopy(inputs.regions),external_read_only_inputs=dict(inputs.external_hashes),limits=limits)
    pf=json_bytes(simulation);catalog=copy.deepcopy(previous)
    # Recount batch ownership after explicitly moving the one camera ID to its replacement.
    all_batches=copy.deepcopy(previous['batches'])+batches
    oldpath=lineage['prior_catalog_record']['draft_path'];matches=[b for b in all_batches if b.get('draft_path',b.get('draft'))==oldpath]
    require(len(matches)==1,'Camera prior batch missing');matches[0]['current_catalog_records']-=1
    all_batches.append(dict(draft_path=lineage['current_draft_path'],draft_sha256=lineage['current_draft_sha256'],current_catalog_records=1,
      new_primary_ID_delta=0,human_approval=False,selected_for_build=False,distribution_eligible=False,explicit_supersession=lineage))
    catalog.update(schema_version=7,previous_catalog=PREVIOUS,previous_catalog_sha256=PREVIOUS_SHA,
      authored_unique_primary_records=1017,independent_reviewed_primary_records=1017,human_approved_records=0,release_eligible_records=0,
      selected_by_ISO_build_records=s003['exact_current_wording_matches'],historical_ISO_selected_ID_count=63,
      current_wordings_exactly_matching_ISO=s003['exact_current_wording_matches'],current_wordings_absent_from_ISO=s003['current_wordings_absent_from_ISO'],
      selection_accounting=s003,selection_accounting_by_ISO={'ISO003':s003,'ISO004':s004},observed_development_ISO004=pins['ISO004'],
      new_primary_ids=new_ids,current_checkpoint_new_supersessions=1,explicit_current_wording_supersessions=supersessions,
      records=records,batches=all_batches,appended_remaining_batches=batches,excluded_pending_scope=None,
      unique_draft_hangul_syllables=len({c for r in records for c in r['draft_text'] if 0xac00<=ord(c)<=0xd7a3}),
      inputs=dict(inputs.hashes),external_read_only_inputs=dict(inputs.external_hashes),input_regions=copy.deepcopy(inputs.regions),limits=limits,
      focused_tests=dict(path=TEST_LOG,sha256=inputs.hashes[TEST_LOG],tests_run=tests['tests_run'],status='PASS'),
      in_memory_preflight=dict(path=PREFLIGHT,sha256=sha(pf),untouched_source_rows=98,protected_tokens=simulation['protected_token_count'],INF_emitted=False))
    require(sum(b['current_catalog_records'] for b in all_batches)==1017,'Batch ownership count')
    catalog['inputs'][PREFLIGHT]=sha(pf)
    doc=('\n'.join(['# Development draft checkpoint015 / preflight009','',
      '1017 unique primary drafts.753+53+93+65+53. Camera title has one explicit replacement; no extra ID.',
      'Human approval:0. Release eligible:0.98 source rows untouched. No game output.',
      'Protected controls: '+str(simulation['protected_token_count'])+'. Memory simulation SHA256: '+simulation['proposal_simulation_sha256'],
      'ISO003 historical63, exact current '+str(s003['exact_current_wording_matches'])+'. ISO004 historical667, exact current '+str(s004['exact_current_wording_matches'])+'.',
      'Both populations computed independently from pinned verified wording bindings; no new full-ISO or runtime claim.','']+limits)+'\n').encode('utf8')
    return inputs,{CATALOG:json_bytes(catalog),PREFLIGHT:pf,'docs/translation_progress_015.md':doc,'docs/draft_text_preflight_009.md':doc},catalog,simulation

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--check-existing',action='store_true');args=parser.parse_args()
    inputs,outputs,catalog,pf=build_checkpoint();print(json.dumps(write_new_outputs(inputs,outputs,args.check_existing),indent=2))
if __name__=='__main__':main()
