"""Immutable 1032 draft / preflight011; file-only, no game output."""
import argparse, copy, json
from pathlib import Path
from draft_checkpoint import require,sha,json_bytes,unique_index,write_new_outputs
from draft_checkpoint_005 import PackageInputs
from draft_checkpoint_007 import preflight,iso_accounting
from draft_checkpoint_009 import append_seven
from prepare_translation_context import validate_baseline
import publish_draft_checkpoint_016 as prior
ROOT=Path(__file__).resolve().parents[2]
SELF='workspace/scripts/publish_draft_checkpoint_017.py'
HELPER='workspace/scripts/draft_checkpoint_009.py'
PINS='workspace/scripts/draft_checkpoint_017_pins.json'
PREVIOUS='workspace/text/reports/draft_worklist_016.json'
CATALOG='workspace/text/reports/draft_worklist_017.json'
PREFLIGHT='qa/logs/draft_text_preflight_011.json'
REVIEW='work/remaining_source_wording_review_001/review.json'

def assemble_current(root=ROOT):
    inputs=PackageInputs(root);pins=inputs.document(PINS)
    for p,h in pins['files'].items():inputs.read(p,h)
    inputs.read(SELF);inputs.read(HELPER)
    previous=inputs.document(PREVIOUS,pins['files'][PREVIOUS])
    old=prior.assemble_current(root)
    require(old[3]==previous['records'],'Previous1025 reconstruction')
    inputs.dependencies(old[0].hashes);inputs.dependencies(old[0].external_hashes)
    for label,b in old[0].regions.items():inputs.region(label,b['path'],b['offset'],b['size'],b['sha256'])
    rows=old[2]; raw=inputs.read(previous['source_path'],previous['source_inf_sha256'])
    authored=[]
    for p in pins['authored']:
        d=inputs.document(p,pins['files'][p])
        for dep in d['inputs']:inputs.read(dep['path'],dep['sha256'])
        authored.append((p,pins['files'][p],d))
    review=inputs.document(REVIEW,pins['files'][REVIEW])
    records,additions=append_seven(old[3],rows,authored,review,REVIEW,pins['files'][REVIEW])
    require(records[:0]==[] and len(records)==1032,'Current scope')
    newindex=unique_index(records,'new')
    for r in old[3]:require(newindex[r['id']]==r,'Prior wording mutated')
    v=inputs.document('work/expanded_text_resources_005/verification.json')
    built=v['wording_bindings'];require(len(built)==995,'Frozen995 scope')
    exact=[r['id'] for r in built if newindex[r['id']]['wording_id']==r['wording_id'] and newindex[r['id']]['draft_text']==r['draft_text']]
    require(len(exact)==995 and not set(exact)&{r['id'] for r in additions},'Frozen selection mismatch')
    # Verify every byte of every one of the1115 current frozen candidate rows.
    frozen=inputs.read('work/expanded_text_resources_005/strings.inf')
    lines=frozen[2:].decode('utf-16le').splitlines(keepends=True);bi=unique_index(built,'frozen')
    require(frozen[:2]==b'\xff\xfe' and len(lines)==1116 and lines[0]=='[strings]\r\n','Frozen header')
    retained=[]
    for row,line in zip(rows,lines[1:]):
        expected=(row['prefix']+bi[row['id']]['draft_text']+row['suffix']).encode('utf-16le') if row['id'] in bi else bytes.fromhex(row['raw_line_hex'])
        require(line.encode('utf-16le')==expected,'Frozen byte mismatch '+row['id'])
        if row['id'] not in bi:retained.append(row['id'])
    require(len(retained)==120,'Frozen raw120')
    accounting=dict(artifact='work/expanded_text_resources_005/strings.inf',sha256=sha(frozen),selected_primary=995,
        exact_current_wording_matches=995,current_wordings_absent=len(records)-len(exact),raw_source_rows=120,raw_source_ids=retained,
        new_seven_built=False,new_resource_or_ISO_built=False,release_exclusions_approved=False,
        biography_units=119,credits_authored_units=80,save_alias_candidates_excluded=14)
    simulation=preflight(raw,rows,records);require(simulation['untouched_records']==83,'Raw83')
    require(not {'README.md','docs/STATUS.md'}&set(inputs.hashes),'Mutable documentation dependency')
    return inputs,previous,rows,records,additions,accounting,simulation

def build_checkpoint(root=ROOT):
    inputs,previous,rows,records,added,frozen,sim=assemble_current(root)
    historical={k:iso_accounting(records,v['historical_wordings']) for k,v in previous['selection_accounting_by_ISO'].items()}
    limits=['Development working proposals only; no human voice, name or semantic acceptance; no release eligibility.',
        '1032 unique primary drafts of1115.83 rows remain original source, not approved release exclusions.',
        'Frozen995 candidate remains unchanged with120 source rows; seven new proposals are not built. Historical ISO003/004 are separate.',
        'Fourteen save-alias proposals remain outside catalog and builds pending persistence gate.',
        'Biography119 and credits80 are separate populations, not added to primary1032.',
        'Six literal percent cases and two exact decade exceptions retain helper007 narrow contracts.',
        'Raw built-in soundtrack guard is31 UTF-16 units plus NUL, not a general editor limit. No automatic prose transformation.',
        'Review profiles retain accepted006 metrics, including missing ORNATE U+B41C/U+C600. No current glyph pass claimed; audit017 unchanged.',
        'Four generic labels retain null joined styles, profiles and widths. Three Stinky routes remain conditional; noun and complete rules unapproved.',
        'Empty English Stinky instructions remain empty. No German-rule backfill. Font007 acceptance and a new audit are separate prerequisites.']
    sim.update(previous_catalog=PREVIOUS,retained_primary_IDs=len(previous['records']),appended_primary_IDs=len(added),new_supersessions=0,
        frozen_candidate_accounting=frozen,selection_accounting_by_ISO=historical,
        untouched_source_ids=[r['id'] for r in rows if r['id'] not in {x['id'] for x in records}],
        unresolved_semantic_choices={r['id']:r['unresolved_human_semantic_choice'] for r in added},
        inputs=dict(inputs.hashes),input_regions=copy.deepcopy(inputs.regions),external_read_only_inputs=inputs.external_hashes,limits=limits)
    pf=json_bytes(sim);cat=copy.deepcopy(previous)
    batches=copy.deepcopy(previous['batches'])
    for path in sorted({r['draft_path'] for r in added}):
        group=[r for r in added if r['draft_path']==path]
        batches.append(dict(draft_path=path,draft_sha256=group[0]['draft_sha256'],current_catalog_records=len(group),new_primary_ID_delta=len(group),
            human_approval=False,selected_for_build=False,distribution_eligible=False))
    cat.update(schema_version=8,previous_catalog=PREVIOUS,previous_catalog_sha256=inputs.hashes[PREVIOUS],
        authored_unique_primary_records=len(records),independent_reviewed_primary_records=len(records),records=records,batches=batches,
        new_primary_ids=[r['id'] for r in added],current_checkpoint_new_supersessions=0,appended_remaining_batches=batches[len(previous['batches']):],
        selection_accounting_by_ISO=historical,selection_accounting=historical['ISO003'],
        current_wordings_absent_from_ISO=historical['ISO003']['current_wordings_absent_from_ISO'],
        frozen_candidate_accounting=frozen,limits=limits,unresolved_semantic_choices=sim['unresolved_semantic_choices'],
        unique_draft_hangul_syllables=len({c for r in records for c in r['draft_text'] if 0xac00<=ord(c)<=0xd7a3}),
        inputs=dict(inputs.hashes),external_read_only_inputs=inputs.external_hashes,input_regions=copy.deepcopy(inputs.regions),
        in_memory_preflight=dict(path=PREFLIGHT,sha256=sha(pf),untouched_source_rows=sim['untouched_records'],protected_tokens=sim['protected_token_count'],INF_emitted=False))
    cat.pop('focused_tests',None)
    require(sum(b['current_catalog_records'] for b in batches)==len(records),'Batch count')
    cat['inputs'][PREFLIGHT]=sha(pf)
    doc=('\n'.join(['# Draft checkpoint017 / memory preflight011','']+limits+['','Simulation SHA256: '+sim['proposal_simulation_sha256']])+'\n').encode('utf8')
    return inputs,{CATALOG:json_bytes(cat),PREFLIGHT:pf,'docs/translation_progress_017.md':doc,'docs/draft_text_preflight_011.md':doc},cat,sim

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--check-existing',action='store_true');args=parser.parse_args()
    inputs,outputs,cat,sim=build_checkpoint();print(json.dumps(write_new_outputs(inputs,outputs,args.check_existing),indent=2))
