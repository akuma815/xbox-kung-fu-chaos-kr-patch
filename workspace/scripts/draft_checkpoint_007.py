"""Strict immutable draft integration. No prose generation, assets, or approval."""
import copy
import re
from pathlib import Path
from draft_checkpoint import require, sha, json_bytes, unique_index
from draft_checkpoint_005 import module
from draft_checkpoint_006 import verify_flags
from preflight_draft_text_001 import scan, verify_parse

SCOPE='exact_frozen_package_per_record_review_v007'
DECADES={'global_en:FILM_EFFECT_50S':('Fifties','50년대'), 'global_en:FILM_EFFECT_70S':('Seventies','70년대')}
PERCENT_IDS={'global_en:'+x for x in ('STAT_STUNTMEN_ACCURACY','STAT_NINJA_KNOCK_ACCURACY','STAT_GOLD_STOLEN','STAT_NINJA_SAVE_ACCURACY','STAT_PIRANHA_HIT_ACCURACY','STAT_TAUNT_SUCCESS')}

def scan_record(identity,text):
    require(not any(ord(c)<32 or c in '\u0085\u2028\u2029' for c in text),'Physical control')
    if '%' in text:
        require(identity in PERCENT_IDS and text.count('%')==1,'Undeclared literal percent')
        tokens,_=scan(text.replace('%',''))
        return tokens,[s=='' for s in text.split(r'\n')]
    return scan(text)

def check_text(identity,source,text):
    require(isinstance(text,str) and text,'Empty text')
    a,b=scan_record(identity,source),scan_record(identity,text)
    require(a==b,'Controls/blank segments differ')
    exception=identity in DECADES
    if exception:require((source,text)==DECADES[identity],'Exact decade correspondence differs')
    else:require(re.findall(r'\d+',source)==re.findall(r'\d+',text),'Numeric sequence differs')
    source_rows,target_rows=source.split(r'\n'),text.split(r'\n')
    for char in ('"','\xa0','%'):
        require([s.count(char) for s in source_rows]==[s.count(char) for s in target_rows],'Protected row punctuation differs')
    for side in ('lstrip','rstrip'):
        require([len(s)-len(getattr(s,side)(' ')) for s in source_rows]==[len(s)-len(getattr(s,side)(' ')) for s in target_rows],'Boundary spaces differ')
    # Champion composite columns are source-defined; ordinary prose spaces are not columns.
    if identity=='global_en:IDS_CHAMP_INTRO':
        require([re.findall(r' {2,}',s) for s in source_rows]==[re.findall(r' {2,}',s) for s in target_rows],'Champion columns differ')
    return dict(controls=a[0],blank_segments=a[1],integer_sequence=re.findall(r'\d+',source),exact_numeric_correspondence=exception)

def preflight(raw,rows,records):
    proposals={r['id']:r['draft_text'] for r in records}
    require(len(proposals)==len(records),'Duplicate proposal')
    require(set(proposals)<=set(r['id'] for r in rows),'Unknown proposal')
    def compose(values):
        out=bytearray();pos=0;plan=[]
        for row in rows:
            start=row['line_offset'];end=start+row['line_size']
            require(start>=pos and raw[start:end]==bytes.fromhex(row['raw_line_hex']),'Source overlap/raw mismatch')
            out.extend(raw[pos:start]);newstart=len(out)
            if row['id'] in values:
                check_text(row['id'],row['raw_value'],values[row['id']])
                part=(row['prefix']+values[row['id']]+row['suffix']).encode('utf-16le')
            else:part=raw[start:end]
            out.extend(part);plan.append((row,newstart,len(part)));pos=end
        out.extend(raw[pos:]);return bytes(out),plan
    noop,plan=compose({});require(noop==raw and verify_parse(noop,rows,{},plan)==1115,'No-op mismatch')
    blob,plan=compose(proposals);untouched=verify_parse(blob,rows,proposals,plan)
    require(untouched==len(rows)-len(records),'Untouched mismatch')
    return dict(status='PASS',canonical_records=len(rows),proposal_records=len(records),untouched_records=untouched,
      protected_token_count=sum(len(scan_record(r['id'],r['draft_text'])[0]) for r in records),
      internal_quotes=sum(r['draft_text'].count('"') for r in records),NBSP=sum(r['draft_text'].count('\xa0') for r in records),
      literal_percent_glyphs=sum(r['draft_text'].count('%') for r in records),no_op_exact_roundtrip=True,
      proposal_simulation_size=len(blob),proposal_simulation_sha256=sha(blob),simulated_INF_saved=False,
      human_approval=False,distribution_eligible=False,runtime_verified=False,semantic_or_layout_approval=False)

def make_record(row,text,draft,spec,position,review_entry):
    checks=check_text(row['id'],row['raw_value'],text)
    return dict(id=row['id'],source_key=row['key'],source_line_sha256=sha(bytes.fromhex(row['raw_line_hex'])),
      source_text=row['raw_value'],source_record_index=position,source_line_offset=row['line_offset'],source_line_size=row['line_size'],
      wording_id=draft['draft_id']+':'+row['id'],draft_text=text,draft_text_utf8_sha256=sha(text.encode('utf8')),
      draft_path=spec['draft_path'],draft_sha256=spec['draft_sha'],context_path=spec['context_path'],context_sha256=spec['context_sha'],
      independent_review_report=spec['review_path'],independent_review_sha256=spec['review_sha'],
      independent_review_entry_sha256=sha(json_bytes(review_entry)),independent_review_scope=SCOPE,package_kind=spec['kind'],
      state='development_working_draft_independently_reviewed_not_approved',selected_for_product_build=False,
      selected_for_development_build=False,selected_for_release_build=False,distribution_eligible=False,runtime='NOT_RUN',
      layout='unverified',human_approval='not_received',working_draft_choice_not_human_acceptance=True,**checks)

def semantic_entries(review,kind):
    if kind=='settings_control':
        require(review['mechanical_checks']=='PASS' and review['unresolved_confirmed_meaning_errors_in_current53']==0,'Settings review incomplete')
        return review['reviewer_findings']['records']
    if kind=='remaining_rewards':
        require(review['summary']['confirmed_unresolved_source_or_mechanical_defects']==0,'Reward review incomplete')
        return review['records']
    require(review.get('confirmed_semantic_errors',review.get('confirmed_defects'))==[],'Confirmed semantic errors')
    return review['entries']

def append_package(current,rows,draft,context,review,spec):
    for label,value in [('draft',draft),('context',context),('review',review)]:
        require(sha(json_bytes(value))==spec[label+'_sha'],'Exact '+label+' content mismatch')
    verify_flags(draft);verify_flags(context)
    require(draft['source_baseline_sha256']==spec['baseline_sha'],'Baseline mismatch')
    require(draft['context_package']==spec['context_path'] and context['draft_path']==spec['draft_path'] and context['draft_sha256']==spec['draft_sha'],'Package cross-binding mismatch')
    entries=unique_index(draft['entries'],'draft');contexts=unique_index(context['entries'],'context')
    reviewed=unique_index(semantic_entries(review,spec['kind']),'review')
    require(len(entries)==spec['count'] and set(entries)==set(contexts)==set(reviewed),'Exact scope mismatch')
    require(not set(entries)&set(current),'Overlapping IDs')
    source=unique_index(rows,'source');positions={r['id']:i for i,r in enumerate(rows)};result=copy.deepcopy(current)
    for identity,entry in entries.items():
        row=source[identity];ctx=contexts[identity];checked=reviewed[identity];text=entry['draft_text']
        verify_flags(ctx)
        require(ctx['source_record']==row and ctx['source_record_index']==positions[identity],'Source identity mismatch')
        require(ctx['exact_authored_text']==text and ctx['wording_id']==draft['draft_id']+':'+identity,'Authored identity mismatch')
        require(checked.get('reviewed_draft_text',checked.get('draft_text'))==text,'Reviewed wording mismatch')
        for flag in ('human_approval','runtime_verified','distribution_eligible','selected_for_build'):
            require(checked.get(flag,False) is False,'Reviewed entry approval/selection')
        require(not checked.get('confirmed_error',False) and not checked.get('confirmed_unresolved_defect',False),'Entry defect')
        if 'source_text' in checked:require(checked['source_text']==row['raw_value'],'Reviewed source mismatch')
        if 'source_line_sha256' in checked:require(checked['source_line_sha256']==sha(bytes.fromhex(row['raw_line_hex'])),'Review source hash mismatch')
        if 'draft_text_utf8_sha256' in checked:require(checked['draft_text_utf8_sha256']==sha(text.encode('utf8')),'Reviewed text hash mismatch')
        if 'draft_utf8_sha256' in checked:require(checked['draft_utf8_sha256']==sha(text.encode('utf8')),'Reviewed text hash mismatch')
        if 'semantic_verdict' in checked:require(checked['semantic_verdict']=='no_confirmed_error_in_bounded_independent_review','Frontend semantic verdict')
        result[identity]=make_record(row,text,draft,spec,positions[identity],checked)
    return result,dict(draft_path=spec['draft_path'],draft_sha256=spec['draft_sha'],context_path=spec['context_path'],context_sha256=spec['context_sha'],
      independent_review=spec['review_path'],independent_review_sha256=spec['review_sha'],current_catalog_records=len(entries),new_primary_ID_delta=len(entries),
      kind=spec['kind'],human_approval=False,selected_for_build=False,distribution_eligible=False)

def reproduce_package(inputs,spec):
    producer=module(inputs,spec['serializer'],spec['serializer_sha']);outputs,checks=producer.build();result={}
    require(checks.get('status')=='PASS','Producer failed')
    for name,raw in outputs.items():
        path=Path(name)
        if path.is_absolute():path=path.relative_to(inputs.root)
        elif len(path.parts)==1:path=Path(spec['draft_path']).parent/path
        path=path.as_posix();require(inputs.read(path)==raw,'Package replay differs: '+path);result[path]=sha(raw)
    require(len(result)==spec['package_outputs'],'Replay output count')
    return dict(outputs=result,checks=checks)

def iso_accounting(records,built):
    current=unique_index(records,'current');historical=unique_index(built,'ISO')
    require(set(historical)<=set(current),'ISO ID missing')
    exact=[i for i,b in historical.items() if current[i]['wording_id']==b['wording_id'] and current[i]['draft_text']==b['text']]
    return dict(historical_selected_ID_count=len(historical),exact_current_wording_matches=len(exact),
      current_wordings_absent_from_ISO=len(current)-len(exact),exact_current_wording_IDs=sorted(exact),
      superseded_historical_IDs=sorted(set(historical)-set(exact)),historical_wordings=built,
      new_build_created=False,human_approval=False,distribution_eligible=False,runtime_verified=False)

def load_current_007(inputs,catalog):
    """Future readers must reconstruct exact package selection, not trust appended metadata."""
    import publish_draft_checkpoint_015 as publisher
    result=publisher.assemble_current(inputs.root,replay=False)
    require(catalog['records']==result[3],'Future catalog records differ')
    require(catalog['explicit_current_wording_supersessions']==result[1]['explicit_current_wording_supersessions']+[result[6]],'Future supersession differs')
    require(catalog['selection_accounting_by_ISO']=={'ISO003':result[7],'ISO004':result[8]},'Future ISO accounting differs')
    inputs.dependencies(result[0].hashes);inputs.dependencies(result[0].external_hashes)
    for label,b in result[0].regions.items():inputs.region(label,b['path'],b['offset'],b['size'],b['sha256'])
    return unique_index(result[3],'reconstructed catalog')
