"""Frozen-schema aggregate description review binding and disjoint source append.

Helper003 remains unchanged. Aggregate review entries are scoped per exact draft
and context binding; shared review files are never cached by review path alone.
"""
import copy
import re
from draft_checkpoint import enrich_record,require,review_binding,sha,unique_index
from draft_checkpoint_002 import verify_manifest
from draft_checkpoint_003 import new_record,review_view_003,unapproved,verify_exact_entry
from preflight_draft_text_001 import scan

ROLES=('description','description_at_3','description_at_4','battle_description','championship_description','lock')


def aggregate_review_view(review,draft_path,draft_sha,context_path,context_sha):
    unapproved(review)
    require(review['layout_verified'] is False,'Aggregate review is not layout approval')
    require(review['review_id']=='level-descriptions-independent-review-001','Unknown aggregate review schema')
    require(review['result']=='independent_review_complete_no_confirmed_errors_human_approval_pending', 'Aggregate review incomplete')
    require(not review['confirmed_semantic_issues'] and not review['confirmed_mechanical_issues'],'Aggregate review has confirmed issues')
    require(review['source_guards_unchanged'] is True,'Aggregate review source guard drift')
    scope=review['scope']; checks=review['mechanics']
    require(scope['unique_ids']==110 and scope['whole_units']==23 and scope['descriptions']==88 and scope['locks']==22
            and scope['full_source_records']==1115 and scope['current_catalog_records']==463 and scope['current_catalog_overlap']==0,'Aggregate review scope changed')
    require(checks['status']=='PASS' and checks['changed_records']==110 and checks['source_records_reparsed']==1115
            and checks['protected_token_count']==0 and checks['untouched_records_byte_identical']==1005
            and checks['numeric_sequences_exact']==110 and checks['no_op_exact_roundtrip'] is True
            and checks['memory_only_reparse'] is True and checks['INF_emitted'] is False,'Aggregate mechanical review incomplete')
    packages={}
    all_ids=[]
    for package in review['package_bindings']:
        path=package['draft_path']; ids=package['reviewed_ids']
        require(path not in packages,'Duplicate aggregate package')
        require(len(ids)==len(set(ids))==package['entries'],'Duplicate or missing package review ID')
        packages[path]=package; all_ids.extend(ids)
    require(len(packages)==3 and len(all_ids)==len(set(all_ids))==110,'Aggregate package union mismatch')
    entries=unique_index(review['entry_reviews'],'aggregate reviewed ID')
    require(set(entries)==set(all_ids),'Aggregate entry coverage mismatch')
    unit_reviews={}; unit_ids=[]
    for unit in review['unit_reviews']:
        identity=unit['unit_id']; require(identity not in unit_reviews,'Duplicate reviewed unit')
        require(unit['human_approval'] is False and unit['runtime_verified'] is False,'Unexpected unit approval')
        require(unit['result']=='no_confirmed_semantic_error','Unit has unresolved confirmed error')
        unit_reviews[identity]=unit; unit_ids.extend(unit['reviewed_ids'])
    require(len(unit_reviews)==23 and len(unit_ids)==len(set(unit_ids))==110 and set(unit_ids)==set(all_ids),
            'Aggregate whole-unit coverage mismatch')
    for entry in entries.values():
        require(entry['semantic_result']=='no_confirmed_error' and entry['role'] in ROLES,'Entry review incomplete')
    require(draft_path in packages,'Unbound aggregate draft')
    package=packages[draft_path]
    require(package['draft_sha256']==draft_sha and package['context_path']==context_path
            and package['context_sha256']==context_sha,'Aggregate package hash binding mismatch')
    return dict(reviewed_draft=dict(path=draft_path,sha256=draft_sha),
        reviewed_context=dict(path=context_path,sha256=context_sha),
        entries=[copy.deepcopy(entries[identity]) for identity in package['reviewed_ids']],
        summary=dict(reviewed_entries=package['entries'],complete_units=package['whole_units'],
            mechanical_checks_passed=True,protected_controls=0,confirmed_semantic_issues=0,
            aggregate_review_entries=110,aggregate_review_units=23,human_approval_pending=True),
        package_binding=copy.deepcopy(package),unit_reviews=copy.deepcopy(review['unit_reviews']),
        human_approval=False,selected_for_build=False,distribution_eligible=False,runtime_verified=False)


def verify_aggregate_dependencies(inputs,context,review):
    for label,region in context['input_regions'].items():
        inputs.region(label,region['path'],region['offset'],region['size'],region['sha256'])
    verify_manifest(inputs,context['input_sha256'])
    verify_manifest(inputs,review['source_guards'])


def append_description_batch(current,rows,source,draft,context,review,spec):
    view=aggregate_review_view(review,spec['draft_path'],spec['draft_sha'],spec['context_path'],spec['context_sha'])
    unapproved(draft);unapproved(context)
    require(draft['source_baseline_sha256']==spec['baseline_sha'],'Description baseline mismatch')
    require(draft['context_package']==spec['context_path'] and context['draft_path']==spec['draft_path']
            and context['draft_sha256']==spec['draft_sha'],'Description draft/context binding mismatch')
    entries=unique_index(draft['entries'],'description draft ID')
    contexts=unique_index(context['entries'],'description context ID')
    reviewed=review_binding(view,spec['draft_path'],spec['draft_sha'],draft)
    require(list(entries)==list(contexts)==view['package_binding']['reviewed_ids'],'Description package order/scope mismatch')
    require(len(entries)==spec['count'] and not set(entries)&set(current),'Description append overlap or count mismatch')
    by_id=unique_index(rows,'source ID'); positions={row['id']:i for i,row in enumerate(rows)}
    units=unique_index(context['full_functional_units'],'description unit')
    originals=unique_index(source['functional_units'],'source unit')
    unit_reviews={unit['unit_id']:unit for unit in view['unit_reviews']}
    require(len(units)==spec['units']==view['package_binding']['whole_units'],'Description unit count mismatch')
    expected={}; result=copy.deepcopy(current)
    for identity,unit in units.items():
        require(unit==originals.get(identity),'Description full functional unit changed')
        ids=[]
        for role in ROLES:
            record_id=unit['record_ids'][role]
            if record_id is not None:
                require(record_id not in expected,'Description roles duplicate an ID')
                expected[record_id]=(identity,role);ids.append(record_id)
        require(set(unit_reviews[identity]['reviewed_ids'])==set(ids),'Description semantic unit coverage mismatch')
        for source_record in unit['full_functional_english_context']:
            require(all(source_record[k]==v for k,v in by_id[source_record['id']].items()),'Description full-unit source mismatch')
    require(set(expected)==set(entries),'Description entries do not cover exact whole units')
    for identity,entry in entries.items():
        row=by_id[identity];ctx=contexts[identity]; checked=reviewed[identity];text=entry['draft_text']
        unapproved(ctx)
        require(ctx['source_record']==row and ctx['source_line_sha256']==sha(bytes.fromhex(row['raw_line_hex'])),
                'Description raw source record mismatch')
        unit_id,role=expected[identity]
        require(ctx['full_functional_unit_refs']==[dict(unit_id=unit_id,roles=[role])] and checked['role']==role,
                'Description role/unit join mismatch')
        require(ctx['exact_authored_entry']['id']==identity and ctx['exact_authored_entry']['draft_text']==text
                and ctx['semantic_notes']==ctx['exact_authored_entry']['notes'],'Exact authored description changed')
        wid=draft['draft_id']+':'+identity
        require(ctx['wording_id']==wid,'Description wording identity mismatch')
        require(ctx['authored_text_utf8_sha256']==checked['draft_utf8_sha256']==sha(text.encode('utf-8')),
                'Reviewed description text hash mismatch')
        require(ctx['draft_value_utf16le_hex']==text.encode('utf-16le').hex(),'Description UTF16 bytes changed')
        require(ctx['source_value_utf16le_hex']==row['raw_value'].encode('utf-16le').hex(),'Description source UTF16 changed')
        require(ctx['protected_controls']==checked['protected_tokens']==scan(row['raw_value'])[0]==scan(text)[0]==[],
                'Description adds or loses controls')
        require(ctx['blank_segments']==scan(row['raw_value'])[1]==scan(text)[1]==[False],'Description blank segment changed')
        require(checked['integer_sequence']==re.findall(r'\d+',row['raw_value']),'Reviewed integer sequence mismatch')
        verify_exact_entry(checked,row,text,wid)
        record=new_record(row,text,draft,spec,positions[identity],ctx)
        record.update(functional_role=role,independent_review_scope='exact_package_within_aggregate_110',
                      aggregate_review_cluster=view['package_binding']['cluster'])
        result[identity]=record
    return result,dict(draft_path=spec['draft_path'],draft_sha256=spec['draft_sha'],
        context_path=spec['context_path'],context_sha256=spec['context_sha'],
        independent_review=spec['review_path'],independent_review_sha256=spec['review_sha'],
        current_catalog_records=len(entries),new_primary_ID_delta=len(entries),protected_tokens=0,
        complete_units=list(units),aggregate_review_package_binding=view['package_binding'],review_summary=view['summary'],
        human_approval=False,selected_for_build=False,distribution_eligible=False)


def load_current_004(inputs,previous,pins,rows,baseline_sha):
    """Read legacy and aggregate reviews with cache keys scoped to each draft."""
    source=unique_index(rows,'source ID'); positions={row['id']:i for i,row in enumerate(rows)}
    drafts={}; reviews={}; result={}
    for record in previous['records']:
        identity=record['id'];path=record['draft_path'];rp=record['independent_review_report']
        require(identity not in result,'Duplicate catalog ID')
        if path not in drafts:
            draft=inputs.document(path,record['draft_sha256'])
            require(draft['source_baseline_sha256']==baseline_sha,'Current source baseline mismatch')
            drafts[path]=(draft,unique_index(draft['entries'],'current draft ID'))
        draft,entries=drafts[path]
        cache_key=(rp,path)
        if cache_key not in reviews:
            original=inputs.document(rp,record.get('independent_review_sha256',pins.get(rp)))
            if 'package_bindings' in original and 'entry_reviews' in original:
                view=aggregate_review_view(original,path,record['draft_sha256'],record['context_path'],record['context_sha256'])
            else:
                view=review_view_003(original)
            reviews[cache_key]=review_binding(view,path,record['draft_sha256'],draft)
        text=entries[identity]['draft_text'];wid=draft['draft_id']+':'+identity
        require(record['wording_id']==wid,'Current wording identity mismatch')
        checked=reviews[cache_key][identity]
        verify_exact_entry(checked,source[identity],text,wid)
        if 'draft_utf8_sha256' in checked:
            require(checked['draft_utf8_sha256']==sha(text.encode('utf-8')),'Aggregate reviewed text mismatch')
        result[identity]=enrich_record(record,source[identity],text,positions[identity],inputs.hashes[rp])
    require(list(result)==[row['id'] for row in rows if row['id'] in result],'Current catalog source order changed')
    return result
