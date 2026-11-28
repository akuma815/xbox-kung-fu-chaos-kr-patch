"""Exact authored eight-proposal append. No translation generation or product build."""
import copy
from pathlib import Path
from draft_checkpoint import require, sha, json_bytes, unique_index
from draft_checkpoint_007 import check_text, preflight, make_record

def append_eight(previous, rows, authored, review, review_path, review_sha):
    source=unique_index(rows,'source'); current=unique_index(copy.deepcopy(previous),'previous')
    checked=unique_index(review['entries'],'review'); additions=[]
    require(len(checked)==8 and review['summary']['units']==8,'Review scope')
    for flag in ('human_approval','selected_for_product_build','selected_for_development_build','selected_for_release_build','distribution_eligible','runtime_verified'):
        require(review[flag] is False,'Review approval')
    for path,digest,draft in authored:
        require(draft['human_approval'] is False and draft['selected_for_build'] is False and draft['distribution_eligible'] is False,'Authored approval')
        entries=unique_index(draft['entries'],'authored');require(len(entries)==4,'Four-entry authored scope')
        spec=dict(draft_path=path,draft_sha=digest,context_path=draft['context'],context_sha=draft['context_sha256'],review_path=review_path,review_sha=review_sha,kind='sound_title_individually_authored_proposal')
        identity_draft=dict(draft_id=Path(path).stem)
        for identity,entry in entries.items():
            require(identity not in current,'Existing wording replacement forbidden')
            row=source[identity]; r=checked[identity]; text=entry['draft_text']
            require(r['authored_path']==path and r['authored_sha256']==digest,'Authored binding')
            require(r['draft_text']==text and r['wording_sha256']==sha(text.encode('utf8')),'Reviewed exact wording')
            require(r['source_languages']['en']['source']==row and rows.index(row)==r['source_record_index'],'Full source binding')
            require(set(r['source_languages'])=={'en','fr','de'},'Language review coverage')
            for lang in r['source_languages'].values():require(sha(bytes.fromhex(lang['source']['raw_line_hex']))==lang['raw_line_sha256'],'Reviewed source line hash')
            for flag in ('human_approval','selected_for_product_build','selected_for_development_build','selected_for_release_build','distribution_eligible','runtime_verified'):
                require(r[flag] is False,'Entry approval')
            checks=check_text(identity,row['raw_value'],text)
            require(checks['controls']==r['protected_controls'],'Reviewed controls')
            record=make_record(row,text,identity_draft,spec,rows.index(row),r)
            record.update(state='needs_human_review',independent_review_scope='eight_exact_authored_complete_units_static_review',
                unresolved_human_semantic_choice=r['human_decision_required'],independent_semantic_finding=r['independent_semantic_finding'],
                review_historical_missing_glyph_findings_not_current_font_verdict=True)
            for version in ('003','004'):
                record['historical_ISO'+version+'_ID_membership']=False;record['exact_current_wording_in_ISO'+version]=False
            current[identity]=record;additions.append(record)
    require(set(r['id'] for r in additions)==set(checked) and len(current)==1025,'1025/8 scope')
    return [current[r['id']] for r in rows if r['id'] in current],additions

def load_current_008(inputs,catalog):
    import publish_draft_checkpoint_016 as publisher
    result=publisher.assemble_current(inputs.root)
    require(catalog['records']==result[3],'Catalog016 reconstruction')
    inputs.dependencies(result[0].hashes)
    return unique_index(result[3],'catalog016')
