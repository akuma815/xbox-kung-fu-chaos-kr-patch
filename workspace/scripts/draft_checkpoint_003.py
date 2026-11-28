"""Versioned reviewed level append, explicit draft supersession and ISO lineage.

No wording generation, approval, game-resource publication or historical mutation.
"""
import copy
from draft_checkpoint import (enrich_record, require, review_binding, sha, unique_index, verify_reviewed_entry)
from draft_checkpoint_002 import (review_view, validate_instruction_text, verify_context_dependencies, verify_manifest)
from catalog_ui_drafts import observed_selection
from preflight_draft_text_001 import scan


def unapproved(value, runtime_optional=False):
    require(value.get('human_approval') is False or value.get('human_approval') == 'not_received', 'Unexpected human approval')
    for key in ('selected_for_build','distribution_eligible'):
        require(value.get(key) is False, 'Unexpected build/release state: '+key)
    require(value.get('runtime_verified', False if runtime_optional else None) is False, 'Unexpected runtime state')


def review_view_003(original):
    """Adapt exact known review schemas in memory, preserving original artifacts."""
    review=copy.deepcopy(original)
    if 'semantic_unit_reviews' in review:
        baseline=review['baseline']; checks=review['mechanical_checks']
        require(checks['passed'] is True and not review['confirmed_semantic_issues'], 'Level review incomplete or semantic defect')
        require(review['post_review_input_guards_unchanged'] is True, 'Level review guard drift')
        review['reviewed_draft']={'path':baseline['draft_path'],'sha256':baseline['draft_sha256']}
        review['reviewed_context']={'path':baseline['context_path'],'sha256':baseline['context_sha256']}
        review['entries']=copy.deepcopy(review['reviewed_entries'])
        review['summary']=dict(mechanical_checks_passed=True, reviewed_entries=checks['entry_count'],
            protected_controls=checks['protected_tokens'], complete_units=len(review['semantic_unit_reviews']),
            confirmed_semantic_issues=0, human_judgment_candidates=len(review['human_judgment_candidates']))
    elif 'selection_lineage' in review and 'new_confirmed_semantic_issues' in review.get('summary',{}):
        require(review['summary']['mechanical_checks_pass'] is True and review['summary']['new_confirmed_semantic_issues']==0,
                'Reference review incomplete or semantic defect')
        require(review['input_guards_unchanged'] is True and review['input_hashes_before']==review['input_hashes_after'],
                'Reference review guard drift')
        for entry in review['entries']:
            entry['draft_text']=entry['candidate_text']; entry['wording_id']=entry['new_wording_id']
        review['summary']['mechanical_checks_passed']=True
    elif review.get('review_id')=='training_combo_length_review_002':
        require(review['summary']['confirmed_semantic_mistranslations']==0, 'Combo semantic defect')
        checks=review['mechanical_checks']
        for key in ('draft_and_context_sha256_match_assignment','source_group_order_exact',
                    'all_27_source_records_match_baseline_and_direct_inf','candidate_id_equals_prior_id',
                    'explicit_supersession_present','prior_draft_unchanged','all_linked_input_hashes_match'):
            require(checks[key] is True, 'Combo mechanical check failed: '+key)
        require(review['source_input_immutability_rechecked'] is True, 'Combo review guard drift')
        review['summary']['mechanical_checks_passed']=True
    else:
        return review_view(original)
    unapproved(review)
    return review


def verify_dependencies_003(inputs, context, original_review):
    verify_context_dependencies(inputs,context,original_review)
    if 'input_hashes_before' in original_review:
        require(original_review['input_hashes_before']==original_review['input_hashes_after'], 'Before/after guard drift')
        verify_manifest(inputs,original_review['input_hashes_before'])
    if 'source_guards' in original_review:
        guards=original_review['source_guards']
        verify_manifest(inputs,guards['input_sha256'])
        for check in guards['pointer_checks']:
            require(check['match'] is True, 'Reviewed pointer mismatch')
        for span in guards['source_spans']:
            require(span['match'] is True, 'Reviewed source span mismatch')
            if span['source']=='source-disc:objects.txt':
                region=inputs.regions['source-disc:objects.txt']
                inputs.region('level-review:'+str(span['offset']),region['path'],region['offset']+span['offset'],span['size'],span['sha256'])
            else:
                raw=inputs.read(span['source'])
                require(sha(raw[span['offset']:span['offset']+span['size']])==span['sha256'], 'Source span hash changed')
        disc=guards['source_disc_objects']
        require(inputs.path(disc['path']).stat().st_size==disc['iso_size'], 'Review ISO size changed')
        inputs.region('source-disc:objects.txt',disc['path'],disc['objects_offset'],disc['objects_size'],disc['objects_sha256'])


def load_package(inputs,spec,baseline_sha):
    draft=inputs.document(spec['draft_path'],spec['draft_sha'])
    context=inputs.document(spec['context_path'],spec['context_sha'])
    original=inputs.document(spec['review_path'],spec['review_sha'])
    review=review_view_003(original)
    unapproved(draft,runtime_optional=spec['kind']=='combo')
    unapproved(review)
    require(draft['source_baseline_sha256']==baseline_sha, 'Package source baseline mismatch')
    require(draft['context_package']==spec['context_path'], 'Draft context mismatch')
    require(context['draft_path']==spec['draft_path'] and context['draft_sha256']==spec['draft_sha'], 'Context draft mismatch')
    require(review['reviewed_context']=={'path':spec['context_path'],'sha256':spec['context_sha']}, 'Reviewed context mismatch')
    require(review['summary'].get('mechanical_checks_passed') is True, 'Review not mechanically complete')
    reviewed=review_binding(review,spec['draft_path'],spec['draft_sha'],draft)
    verify_dependencies_003(inputs,context,original)
    return draft,context,review,reviewed


def verify_exact_entry(checked,row,text,wording_id):
    verify_reviewed_entry(checked,row,text,wording_id)
    if 'source_raw_line_sha256' in checked:
        require(checked['source_raw_line_sha256']==sha(bytes.fromhex(row['raw_line_hex'])), 'Review source raw hash mismatch')
    if 'source_value_utf16le_hex' in checked:
        require(checked['source_value_utf16le_hex']==row['raw_value'].encode('utf-16le').hex(), 'Review source UTF16 mismatch')
    if 'candidate_utf8_sha256' in checked:
        require(checked['candidate_utf8_sha256']==sha(text.encode('utf-8')), 'Candidate text hash mismatch')
    validate_instruction_text(row['raw_value'],text)


def new_record(row,text,draft,spec,position,context):
    record=dict(id=row['id'],source_key=row['key'],source_line_sha256=sha(bytes.fromhex(row['raw_line_hex'])),
        wording_id=draft['draft_id']+':'+row['id'],draft_path=spec['draft_path'],draft_sha256=spec['draft_sha'],
        context_path=spec['context_path'],context_sha256=spec['context_sha'],independent_review_report=spec['review_path'],
        state='development_working_draft_independently_reviewed_not_approved',selected_for_product_build=False,
        selected_for_development_build=False,selected_for_release_build=False,distribution_eligible=False,
        runtime='NOT_RUN',layout='unverified',human_approval='not_received',
        working_draft_choice_not_human_acceptance=True)
    record.update(validate_instruction_text(row['raw_value'],text))
    if 'full_functional_unit_refs' in context:
        record['full_functional_unit_refs']=copy.deepcopy(context['full_functional_unit_refs'])
    return enrich_record(record,row,text,position,spec['review_sha'])


def batch_report(spec,review,entries,delta):
    return dict(draft_path=spec['draft_path'],draft_sha256=spec['draft_sha'],context_path=spec['context_path'],
        context_sha256=spec['context_sha'],independent_review=spec['review_path'],independent_review_sha256=spec['review_sha'],
        current_catalog_records=len(entries),new_primary_ID_delta=delta,
        protected_tokens=sum(len(scan(e['draft_text'])[0]) for e in entries),review_summary=copy.deepcopy(review['summary']),
        human_approval=False,selected_for_build=False,distribution_eligible=False)


def append_level_batch(current,rows,full_source,draft,context,review,reviewed,spec):
    entries=unique_index(draft['entries'],'level draft ID'); contexts=unique_index(context['entries'],'level context ID')
    source=unique_index(rows,'source ID'); positions={row['id']:i for i,row in enumerate(rows)}
    require(len(entries)==spec['count'] and set(entries)==set(contexts)==set(reviewed), 'Level scope mismatch')
    require(not set(entries)&set(current), 'Level append overlaps current IDs')
    original_units=unique_index(full_source['functional_units'],'source unit')
    selected=unique_index(context['full_functional_units'],'selected unit')
    semantic={unit['unit_id']:unit for unit in review['semantic_unit_reviews']}
    require(len(selected)==spec['units'] and set(selected)==set(semantic), 'Level semantic whole-unit coverage mismatch')
    expected=set()
    for identity,unit in selected.items():
        require(unit==original_units[identity], 'Full level functional unit changed')
        checked=semantic[identity]
        require(checked['record_ids']==unit['record_ids'] and checked['exact_pointer_rows']==unit['exact_pointer_rows']
                and checked['configuration_block_names']==unit['configuration_block_names'], 'Semantic unit evidence changed')
        for record in unit['full_functional_english_context']:
            require(all(record[k]==v for k,v in source[record['id']].items()), 'Full unit source record mismatch')
        expected.update(unit['record_ids'][role] for role in ('ordinary_instruction','ninja_instruction') if unit['record_ids'][role])
    require(set(entries)==expected, 'Instruction union differs from whole units')
    result=copy.deepcopy(current)
    for identity,entry in entries.items():
        row,ctx=source[identity],contexts[identity]; text=entry['draft_text']; wid=draft['draft_id']+':'+identity
        unapproved(ctx)
        require(ctx['source_record']==row and ctx['source_line_sha256']==sha(bytes.fromhex(row['raw_line_hex'])), 'Level protected source mismatch')
        require(ctx['wording_id']==wid and ctx['exact_authored_entry']['draft_text']==text, 'Level authored wording mismatch')
        require(ctx['protected_controls']==scan(row['raw_value'])[0] and ctx['blank_segments']==scan(row['raw_value'])[1], 'Level controls mismatch')
        verify_exact_entry(reviewed[identity],row,text,wid)
        result[identity]=new_record(row,text,draft,spec,positions[identity],ctx)
    report=batch_report(spec,review,list(entries.values()),len(entries))
    require(report['protected_tokens']==spec['tokens'], 'Level token count mismatch')
    report['complete_units']=list(selected)
    return result,report


def replace_reviewed_wordings(current,rows,draft,context,review,reviewed,spec,expected_ids):
    entries=unique_index(draft['entries'],'replacement ID'); source=unique_index(rows,'source ID')
    require(set(entries)==set(expected_ids)==set(reviewed), 'Explicit replacement scope mismatch')
    require(set(entries)<=set(current), 'Replacement would add a new ID')
    positions={row['id']:i for i,row in enumerate(rows)}
    contexts=unique_index(context['entries'],'replacement context ID') if spec['kind']=='reference' else {context['source_record']['id']:context}
    require(set(contexts)==set(entries), 'Replacement context scope mismatch')
    result=copy.deepcopy(current); lineage=[]
    for identity,entry in entries.items():
        old=current[identity]; row=source[identity]; ctx=contexts[identity]; checked=reviewed[identity]
        unapproved(ctx)
        text=entry['draft_text']; wid=draft['draft_id']+':'+identity
        require(ctx['source_record']==row and ctx['source_line_sha256']==sha(bytes.fromhex(row['raw_line_hex'])), 'Replacement source mismatch')
        require(old['wording_id']==expected_ids[identity], 'Replacement prior identity mismatch')
        require(old['draft_text']!=text and old['wording_id']!=wid, 'Replacement must change one current wording')
        require(old['human_approval']=='not_received' and old['distribution_eligible'] is False, 'Cannot supersede approved wording')
        if spec['kind']=='reference':
            require(ctx['previous_catalog_record']==old, 'Reference prior catalog record changed')
            require(ctx['new_text']==text and ctx['wording_id']==wid, 'Reference proposed wording mismatch')
            require(checked['previous_wording_id']==old['wording_id'] and checked['previous_text']==old['draft_text']
                    and checked['previous_draft_path']==old['draft_path'] and checked['previous_draft_sha256']==old['draft_sha256'],
                    'Reviewed reference prior wording changed')
        else:
            links=unique_index(draft['explicit_supersession_for_future_draft_catalog'],'combo supersession ID'); link=links[identity]
            require(link['prior_wording_id']==old['wording_id'] and link['new_wording_id']==wid
                    and link['prior_draft_path']==old['draft_path'] and link['prior_draft_sha256']==old['draft_sha256'], 'Combo lineage mismatch')
            require(entry['supersedes_unapproved_wording_id']==old['wording_id']
                    and ctx['prior_wording_id']==old['wording_id'] and ctx['prior_wording']['draft_text']==old['draft_text']
                    and ctx['proposed_wording_id']==wid and checked['prior_wording_id']==old['wording_id'], 'Combo prior wording mismatch')
            for original in ctx['complete_wood2_source_group']:
                require(all(original[k]==v for k,v in source[original['id']].items()), 'Combo complete source group changed')
        verify_exact_entry(checked,row,text,wid)
        replacement=new_record(row,text,draft,spec,positions[identity],ctx)
        replacement['supersedes_unapproved_wording_id']=old['wording_id']
        result[identity]=replacement
        lineage.append(dict(id=identity,prior_wording_id=old['wording_id'],current_wording_id=wid,
            prior_catalog_record=copy.deepcopy(old),current_draft_path=spec['draft_path'],current_draft_sha256=spec['draft_sha'],
            current_context_path=spec['context_path'],current_context_sha256=spec['context_sha'],
            independent_review=spec['review_path'],independent_review_sha256=spec['review_sha'],
            source_record=copy.deepcopy(row),prior_text=old['draft_text'],current_text=text,new_primary_ID_delta=0,
            current_selected_for_build=False,human_approval=False,distribution_eligible=False,
            decision_scope='latest_development_working_draft_only_not_human_acceptance_or_game_build'))
    require(len(result)==len(current), 'Replacement changed unique ID denominator')
    return result,lineage,batch_report(spec,review,list(entries.values()),0)


def bind_iso_selection(current,historical_records,report):
    """Keep historical ID membership distinct from current wording matches."""
    historical=unique_index(historical_records,'historical catalog ID')
    known={}
    for record in historical_records:
        candidates=[dict(wording_id=record['wording_id'],text=record['draft_text'])]
        if 'historical_ISO003_wording' in record:
            candidates.append(record['historical_ISO003_wording'])
        for candidate in candidates:
            wid=candidate['wording_id']; value=dict(id=record['id'],text=candidate['text'])
            require(wid not in known or known[wid]==value, 'Conflicting historical ISO wording')
            known[wid]=value
    selected=observed_selection(report,{wid:value['text'] for wid,value in known.items()})
    built={known[wid]['id']:dict(wording_id=wid,text=known[wid]['text']) for wid in selected}
    require(len(built)==63, 'Historical ISO unique ID scope changed')
    result=copy.deepcopy(current); exact=[]; superseded=[]
    for identity,record in result.items():
        match=built.get(identity)
        exact_match=bool(match and record['wording_id']==match['wording_id'] and record['draft_text']==match['text'])
        require(record['selected_for_development_build']==exact_match and record['selected_for_product_build']==exact_match,
                'Current build flags disagree with exact ISO wording')
        record.update(historical_ISO003_ID_membership=match is not None, exact_current_wording_in_ISO003=exact_match)
        if match:
            record['historical_ISO003_wording']=copy.deepcopy(match)
            (exact if exact_match else superseded).append(identity)
    require(set(built)<=set(result), 'Historically built ID missing from current catalog')
    return result,dict(historical_selected_ID_count=len(built),historical_selected_wording_count=len(selected),
        exact_current_wording_matches=len(exact),current_wordings_absent_from_ISO=len(result)-len(exact),
        superseded_historical_IDs=sorted(superseded),exact_current_wording_IDs=sorted(exact),
        historical_wording_bindings=copy.deepcopy(report['wording_bindings']),
        historical_ISO_manifest_changed=False,new_build_created=False,human_approval=False,distribution_eligible=False)


def load_current_003(inputs,previous,pins,rows,baseline_sha):
    source=unique_index(rows,'source ID'); positions={r['id']:i for i,r in enumerate(rows)}
    result={}; drafts={}; reviews={}
    for record in previous['records']:
        identity=record['id']; path=record['draft_path']; rp=record['independent_review_report']
        require(identity not in result, 'Duplicate catalog ID')
        if path not in drafts:
            d=inputs.document(path,record['draft_sha256']); require(d['source_baseline_sha256']==baseline_sha,'Catalog baseline changed')
            drafts[path]=(d,unique_index(d['entries'],'draft ID'))
        draft,entries=drafts[path]
        if rp not in reviews:
            r=review_view_003(inputs.document(rp,record.get('independent_review_sha256',pins.get(rp))))
            reviews[rp]=review_binding(r,path,record['draft_sha256'],draft)
        text=entries[identity]['draft_text']; require(record['wording_id']==draft['draft_id']+':'+identity,'Catalog wording identity changed')
        verify_exact_entry(reviews[rp][identity],source[identity],text,record['wording_id'])
        result[identity]=enrich_record(record,source[identity],text,positions[identity],inputs.hashes[rp])
    require(list(result)==[r['id'] for r in rows if r['id'] in result], 'Catalog source order changed')
    return result
