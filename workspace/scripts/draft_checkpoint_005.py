"""Source-bound package append with exact review, erratum and reproduction guards.

Frozen helpers001-004 remain unchanged. No prose transformation or game output.
"""
import copy
import importlib.util
from pathlib import Path
from draft_checkpoint import Inputs,enrich_record,json_bytes,require,review_binding,sha,unique_index
from draft_checkpoint_002 import validate_instruction_text,verify_manifest
from draft_checkpoint_003 import new_record,unapproved,verify_exact_entry
from draft_checkpoint_004 import load_current_004
from preflight_draft_text_001 import scan

ERRATUM='work/combat_training_context_erratum_001/erratum.json'
ERRATUM_SHA='c346e8fd514fd2849bcb81d319ea5bfd20935d3684f3009f394af0b59d725778'
ERRATUM_HELPER='work/combat_training_context_erratum_001/build_erratum.py'
ERRATUM_HELPER_SHA='bcd91fdb556e6f928e0c31763bbfa5753aa5227d9499f72675364b9ce2a72895'
VERIFIER='qa/verify_combat_training_review_001.py'
VERIFIER_SHA='f6caba31068e20d9688ed4a469e1298ecc22f4919086af471be73226ebc8fe23'


class PackageInputs(Inputs):
    """Separate read-only archival evidence from the root-limited output API."""
    def __init__(self,root):
        super().__init__(root);self.external_hashes={}

    def external_read(self,path,expected):
        p=Path(path)
        require(p.is_absolute(),'External evidence must be absolute')
        require(p.suffix.lower() in ('.pdf','.png'),'Only archival manual PDF/PNG evidence allowed')
        require(sha(p.read_bytes())==expected,'External evidence hash changed')
        require(path not in self.external_hashes or self.external_hashes[path]==expected,'External evidence conflict')
        self.external_hashes[path]=expected

    def dependencies(self,mapping):
        for path,digest in mapping.items():
            if Path(path).is_absolute():self.external_read(path,digest)
            else:verify_manifest(self,{path:digest})

    def verify(self):
        super().verify()
        for path,digest in self.external_hashes.items():
            require(sha(Path(path).read_bytes())==digest,'External evidence changed before publication')


def module(inputs,path,digest):
    inputs.read(path,digest)
    spec=importlib.util.spec_from_file_location('checkpoint_'+digest,inputs.path(path))
    result=importlib.util.module_from_spec(spec);spec.loader.exec_module(result)
    return result


def reproduce(inputs,producer):
    outputs,checks=producer.build()
    require(checks.get('status','PASS')=='PASS','Frozen producer did not pass')
    bindings={}
    for path,raw in outputs.items():
        path=Path(path)
        if path.is_absolute():path=path.relative_to(inputs.root)
        relative=path.as_posix()
        require(inputs.read(relative)==raw,'Frozen artifact reproduction differs: '+relative)
        bindings[relative]=sha(raw)
    return bindings,checks


def corrected_context(inputs):
    erratum=inputs.document(ERRATUM,ERRATUM_SHA)
    producer=module(inputs,ERRATUM_HELPER,ERRATUM_HELPER_SHA)
    require(erratum==producer.build(),'Erratum reproduction differs')
    inputs.dependencies(erratum['input_sha256'])
    context=producer.load_corrected_context()
    require(erratum['no_translation_changes'] is True and erratum['no_canonical_or_iso_changes'] is True
            and erratum['runtime_operations'] is False,'Erratum scope changed')
    return erratum,context


def combat_review_view(review,spec):
    unapproved(review)
    require(review['review_id']==spec['review_id'],'Review identity mismatch')
    require(review['review_status']=='needs_human_review' and review['independent_review_completed'] is True
            and review['technical_checks_passed'] is True and review['build_eligible'] is False,'Review incomplete or build eligible')
    require(review['confirmed_translation_errors']==[],'Confirmed translation error')
    errors=review['confirmed_context_evidence_errors']
    require(len(errors)==1,'Only the one bound citation erratum is permitted')
    error=errors[0]
    require(error['id']=='taunt_threshold_wrong_miniseries_key' and error['wrong_key']=='IDS_INSTRUCT_VAR_LAM_3'
            and error['correct_key']=='IDS_INSTRUCT_VAR_NINJA_3'
            and error['json_location']=='semantic_questions[id=taunt_threshold]'
            and error['source_context']==review['source_context']['path'],'Unexpected context error')
    require(review['context_erratum']==dict(path=ERRATUM,sha256=ERRATUM_SHA),'Missing exact source-bound erratum')
    for key in ('draft','context'):
        require(review['bindings'][key]==dict(path=spec[key+'_path'],sha256=spec[key+'_sha']),'Review package binding mismatch')
    entries=unique_index(review['entries'],'review ID')
    require(len(entries)==review['reviewed_record_count']==spec['count']
            and list(entries)==review['reviewed_entry_ids'],'Review entry coverage mismatch')
    m=review['mechanical_result'];sim=m['simulation']
    require(m['count']==m['record_count']==spec['count'] and m['ordered_controls']==spec['tokens']
            and m['ascii_quotes']==spec['quotes'] and m['nbsp_count']==spec['nbsp'],'Review mechanical totals mismatch')
    require(sim['records_parsed']==1115 and sim['replaced_records']==spec['count']
            and sim['untouched_records']==1115-spec['count'] and sim['INF_written'] is False,'Review reparse scope mismatch')
    for entry in entries.values():
        unapproved(entry)
        require(entry['semantic_review']=='independently_reviewed_no_confirmed_mistranslation'
                and entry['source_languages_reviewed']==['en','fr','de'] and entry['complete_unit_refs'],'Entry review incomplete')
    return review


def verify_combat_entry(entry,row,text,token_checks):
    require(entry['wording_sha256']==sha(text.encode('utf-8')),'Review wording hash mismatch')
    require(entry['source_line_sha256']==sha(bytes.fromhex(row['raw_line_hex'])),'Review source hash mismatch')
    validate_instruction_text(row['raw_value'],text)
    require(entry['mechanical_checks']==token_checks(row['raw_value'],text),'Review mechanical entry mismatch')


def append_package(current,rows,draft,context,review,spec,view,token_checks):
    # Exact serialized bindings also cover all full units, notes and context refs.
    require(sha(json_bytes(draft))==spec['draft_sha'],'Exact draft content differs')
    require(sha(json_bytes(context))==spec['context_sha'],'Exact complete context differs')
    require(sha(json_bytes(review))==spec['review_sha'],'Exact review content differs')
    unapproved(draft);unapproved(context)
    require(draft['source_baseline_sha256']==spec['baseline_sha'],'Package baseline mismatch')
    require(draft['context_package']==spec['context_path'] and context['draft_path']==spec['draft_path']
            and context['draft_sha256']==spec['draft_sha'],'Draft/context binding mismatch')
    entries=unique_index(draft['entries'],'package draft ID');contexts=unique_index(context['entries'],'package context ID')
    reviewed=review_binding(view,spec['draft_path'],spec['draft_sha'],draft)
    require(len(entries)==spec['count'] and set(entries)==set(contexts),'Package exact ID set differs')
    require(not set(entries)&set(current),'Package append overlaps current IDs')
    source=unique_index(rows,'source ID');positions={row['id']:i for i,row in enumerate(rows)}
    result=copy.deepcopy(current)
    for identity,entry in entries.items():
        row=source[identity];ctx=contexts[identity];text=entry['draft_text'];checked=reviewed[identity]
        unapproved(ctx,runtime_optional=True)
        require(ctx['source_record']==row,'Package raw source mismatch')
        require(ctx['exact_authored_text']==text,'Exact authored wording differs')
        require(scan(row['raw_value'])[0]==scan(text)[0],'Protected controls mismatch')
        token_checks(row['raw_value'],text)
        if spec['kind'] in ('combat','training'):verify_combat_entry(checked,row,text,token_checks)
        else:verify_exact_entry(checked,row,text,draft['draft_id']+':'+identity)
        record=new_record(row,text,draft,spec,positions[identity],ctx)
        record['independent_review_scope']='exact_frozen_package_with_complete_source_context'
        record['source_context_package']=spec['context_path']
        record['source_context_citation_erratum']=dict(path=ERRATUM,sha256=ERRATUM_SHA) if spec['kind']!='character' else None
        record['source_row_nbsp_counts']=[x.count('\xa0') for x in row['raw_value'].split(r'\n')]
        record['source_row_quote_counts']=[x.count('"') for x in row['raw_value'].split(r'\n')]
        result[identity]=record
    require(sum(len(scan(e['draft_text'])[0]) for e in entries.values())==spec['tokens'],'Package token total mismatch')
    require(sum(e['draft_text'].count('"') for e in entries.values())==spec['quotes'],'Package quote total mismatch')
    require(sum(e['draft_text'].count('\xa0') for e in entries.values())==spec['nbsp'],'Package NBSP total mismatch')
    return result,dict(draft_path=spec['draft_path'],draft_sha256=spec['draft_sha'],context_path=spec['context_path'],
        context_sha256=spec['context_sha'],independent_review=spec['review_path'],independent_review_sha256=spec['review_sha'],
        current_catalog_records=len(entries),new_primary_ID_delta=len(entries),protected_tokens=spec['tokens'],
        kind=spec['kind'],source_bound_context_erratum=record['source_context_citation_erratum'],
        human_approval=False,selected_for_build=False,distribution_eligible=False)


def character_review_view(review,spec):
    unapproved(review)
    require(review['review_id']=='character-panel-review-001' and review['state']=='needs_human_review'
            and review['independent_review_completed'] is True,'Character review incomplete')
    summary=review['summary'];m=review['mechanical_verification']
    require(summary==dict(reviewed_records=21,complete_actor_units=9,shared_labels=3,confirmed_new_meaning_errors=0,
            mechanical_violations=0,prose_edits=0,all_records_require_human_wording_review=True),'Character review scope changed')
    require(m['status']=='PASS' and m['original_records']==m['memory_candidate_records']==1115
            and m['selected_records']==21 and m['untouched_records']==1094 and m['protected_prefixes']==18
            and m['captaiin_key_preserved'] is True and m['no_op_exact_roundtrip'] is True
            and m['candidate_inf_written'] is False and m['serializer_byte_exact_reproduction'] is True,'Character mechanical review changed')
    packages={b['path']:b['sha256'] for b in review['package_binding']}
    require(len(packages)==len(review['package_binding'])==6,'Character package binding scope changed')
    require(packages.get(spec['draft_path'])==spec['draft_sha'] and packages.get(spec['context_path'])==spec['context_sha'],
            'Character package binding mismatch')
    units=review['whole_units'];require(len({u['unit_id'] for u in units})==len(units)==9,'Character unit coverage changed')
    for unit in units:
        unapproved(unit)
        require(unit['name_or_bio_prose_changed'] is False and unit['current_panel_wording_conflicts_with_established_character_relationship'] is False,
                'Character unit conflict')
    view=copy.deepcopy(review)
    for entry in view['entries']:
        unapproved(entry)
        require(entry['confirmed_meaning_error'] is False and entry['mechanical_check']=='PASS'
                and entry['draft_modified'] is False,'Character entry review incomplete')
        entry['source_text']=entry['source_text']['en']
        entry['source_line_sha256']=entry['source_line_sha256']['en']
    require(len(unique_index(view['entries'],'character reviewed ID'))==21,'Character review count changed')
    return view


def review_view(review,spec):
    return character_review_view(review,spec) if spec['kind']=='character' else combat_review_view(review,spec)


def load_current_005(inputs,previous,pins,rows,baseline_sha):
    """Validate future catalogs without treating review hash-only entries as prose."""
    old=[];groups={}
    for record in previous['records']:
        if record.get('independent_review_scope')=='exact_frozen_package_with_complete_source_context':
            groups.setdefault(record['draft_path'],[]).append(record)
        else:old.append(record)
    result=load_current_004(inputs,dict(previous,records=old),pins,rows,baseline_sha)
    verifier=module(inputs,VERIFIER,VERIFIER_SHA)
    source=unique_index(rows,'source ID');positions={r['id']:i for i,r in enumerate(rows)}
    if groups:corrected_context(inputs)
    for path,records in groups.items():
        first=records[0];draft=inputs.document(path,first['draft_sha256'])
        context=inputs.document(first['context_path'],first['context_sha256'])
        review=inputs.document(first['independent_review_report'],first['independent_review_sha256'])
        kind='character' if review.get('review_id')=='character-panel-review-001' else 'combat' if len(records)==16 else 'training'
        spec=dict(kind=kind,count=len(records),tokens=sum(len(scan(e['draft_text'])[0]) for e in draft['entries']),
            quotes=sum(e['draft_text'].count('"') for e in draft['entries']),nbsp=sum(e['draft_text'].count('\xa0') for e in draft['entries']),
            draft_path=path,draft_sha=first['draft_sha256'],context_path=first['context_path'],context_sha=first['context_sha256'],
            review_path=first['independent_review_report'],review_sha=first['independent_review_sha256'],
            review_id=review['review_id'],baseline_sha=baseline_sha)
        view=review_view(review,spec)
        validated,_=append_package({},rows,draft,context,review,spec,view,verifier.token_checks)
        require(set(validated)=={r['id'] for r in records},'Future catalog omits package IDs')
        for record in records:
            identity=record['id'];require(identity not in result,'Duplicate future catalog ID')
            checked=validated[identity]
            for key in checked:
                require(record.get(key)==checked[key],'Future package metadata changed: '+key)
            result[identity]=enrich_record(record,source[identity],checked['draft_text'],positions[identity],spec['review_sha'])
    ordered={r['id']:result[r['id']] for r in rows if r['id'] in result}
    require(list(ordered)==[r['id'] for r in previous['records']],'Future catalog source order changed')
    return ordered
