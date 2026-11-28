"""Append exactly seven source-bound, independently reviewed working proposals."""
import copy
from pathlib import Path
from draft_checkpoint import require,sha,unique_index
from draft_checkpoint_007 import check_text,make_record
IDS=['IDS_TRAIN_WOOD_SUB','IDS_ACTION_TITLE','IDS_INSTRUCT_TITLE','IDS_C_RESULTS_LIFE_STAR','STAT_TOTAL_TIME_STINKY','STAT_NUM_TIMES_STINKY','COMBAT_RULE_STINKY_SUB']
def append_seven(previous,rows,authored,review,review_path,review_sha):
    source=unique_index(rows,'source'); current=unique_index(copy.deepcopy(previous),'previous')
    require(len(current)==1025,'Previous scope')
    require(len(authored)==1,'Authored package scope')
    path,digest,draft=authored[0]; entries=unique_index(draft['entries'],'authored'); checked=unique_index(review['entries'],'review')
    require(set(entries)==set(checked)=={'global_en:'+x for x in IDS},'Exact seven scope')
    require(review['authored_path']==path and review['authored_sha256']==digest,'Authored binding')
    for d in (draft,review):
        for flag in ('human_approval','selected_for_build','distribution_eligible'):require(d[flag] is False,'Approval flag')
    context=next(x for x in draft['inputs'] if x['path']=='work/remaining_source_units_context_001/evidence.json')
    spec=dict(draft_path=path,draft_sha=digest,context_path=context['path'],context_sha=context['sha256'],review_path=review_path,review_sha=review_sha,kind='remaining_source_individually_authored_proposal')
    added=[]
    for identity,e in entries.items():
        require(identity not in current,'Existing wording replacement forbidden')
        row=source[identity];r=checked[identity];text=e['draft_text']
        for d in (e,r):
            require(d['source_record']==row and d['source_text']==row['raw_value'],'Exact source binding')
            require(d['source_raw_line_sha256']==sha(bytes.fromhex(row['raw_line_hex'])),'Source line hash')
            for flag in ('human_approval','selected_for_build'):require(d[flag] is False,'Entry approval')
        for flag in ('distribution_eligible','actual_layout_pass','runtime_verified','confirmed_semantic_defect'):require(r[flag] is False,'Review entry defect or approval')
        require(r['draft_text']==text and r['wording_sha256']==sha(text.encode('utf8')),'Exact reviewed wording')
        unjoined=row['key'] in IDS[:4]
        require(e['consumer_route_status']==('unresolved' if unjoined else 'known_conditional'),'Route status')
        if unjoined:require(r['styles'] is None and r['profiles'] is None and r['unknown_route_actual_width'] is None,'Unjoined routes must stay null')
        else:require(r['styles']==([3] if row['key']=='COMBAT_RULE_STINKY_SUB' else [28,29]),'Conditional styles')
        check_text(identity,row['raw_value'],text)
        record=make_record(row,text,dict(draft_id=Path(path).stem),spec,rows.index(row),r)
        record.update(state='needs_human_review',independent_review_scope='seven_exact_authored_complete_units_static_review',
            unresolved_human_semantic_choice=r['human_choice_and_context_limits'],independent_semantic_finding=r['semantic_review'],
            consumer_route_status=e['consumer_route_status'],styles=copy.deepcopy(r['styles']),profiles=copy.deepcopy(r['profiles']),unknown_route_actual_width=None,
            review_historical_missing_glyph_findings_not_current_font_verdict=True)
        for v in ('003','004'):
            record['historical_ISO'+v+'_ID_membership']=False;record['exact_current_wording_in_ISO'+v]=False
        current[identity]=record;added.append(record)
    for key in ('IDS_INSTRUCT_COMBAT_STINKY_FREE','IDS_INSTRUCT_COMBAT_STINKY_TEAM'):
        require(source['global_en:'+key]['raw_value']=='' and 'global_en:'+key not in current,'Empty English instructions preserved')
    require(len(current)==1032,'Current scope')
    return [current[r['id']] for r in rows if r['id'] in current],added
