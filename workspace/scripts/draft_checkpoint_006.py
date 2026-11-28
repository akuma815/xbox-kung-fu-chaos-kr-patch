"""Exact reviewed epilogue/menu append; no prose mutation, old-helper change or asset output."""
import copy
import re
from pathlib import Path
from draft_checkpoint import enrich_record,json_bytes,require,sha,unique_index
from draft_checkpoint_003 import new_record,unapproved
from draft_checkpoint_005 import PackageInputs,load_current_005,module
from preflight_draft_text_001 import scan

SCOPE='exact_frozen_package_with_per_unit_independent_review_v006'
REVIEW_MANIFESTS={
 'epilogue-rewards-independent-review-001':('work/epilogue_rewards_review_001/bindings.json','089524011968c525a3578b6cbe7ec0affdb7414b69965ce5a9b3bea4db57b9e8'),
 'training-menu-independent-review-001':('work/training_menu_review_001/review_bindings.json','a07f56c548af8af99aaf701bcfbafd83841a87e7b98ed29a9e213209441f3add')}



def verify_flags(value):
    unapproved(value)
    for key in ('wording_approved','layout_approved','presentation_approved','selected_for_product_build',
                'selected_for_development_build','selected_for_release_build','glyph_coverage_verified','layout_verified'):
        require(value.get(key,False) is False,'Unexpected approval/selection: '+key)


def check_text(source,text):
    """Protected shape, not inferred word allocation or target rendering capacity."""
    require(isinstance(text,str) and text,'Empty draft text')
    text.encode('utf-16le')
    require(not any(ord(c)<32 or c in '\u0085\u2028\u2029' for c in text),'Physical control/line separator')
    a,b=scan(source),scan(text)
    require(a==b,'Protected controls or blank segments differ')
    require(re.findall(r'\d+',source)==re.findall(r'\d+',text),'Decimal sequence differs')
    rows=lambda s:s.split(r'\n')
    require([s.count('"') for s in rows(source)]==[s.count('"') for s in rows(text)],'Quote row differs')
    require([s.count('\xa0') for s in rows(source)]==[s.count('\xa0') for s in rows(text)],'NBSP row differs')
    require([len(s)-len(s.lstrip(' ')) for s in rows(source)]==[len(s)-len(s.lstrip(' ')) for s in rows(text)],'Leading spaces differ')
    require([len(s)-len(s.rstrip(' ')) for s in rows(source)]==[len(s)-len(s.rstrip(' ')) for s in rows(text)],'Trailing spaces differ')
    return dict(controls=a[0],blank_segments=a[1],integer_sequence=re.findall(r'\d+',source))


def review_entries(review,spec):
    verify_flags(review)
    require(review['review_id']==spec['review_id'],'Review identity differs')
    require(review['status']=='independently_reviewed_draft_needs_human_judgment'
        and review['independent_semantic_review_completed'] is True,'Independent review incomplete')
    require(review['confirmed_semantic_errors']==[],'Confirmed semantic error unresolved')
    require(review['frozen_package_bindings'][spec['draft_path']]==spec['draft_sha']
        and review['frozen_package_bindings'][spec['context_path']]==spec['context_sha'],'Review package binding differs')
    entries=unique_index(review['per_unit_review'],'independent reviewed ID')
    require(len(entries)==spec['count'],'Review coverage differs')
    m=review['mechanical_verification']
    require(m['status']=='PASS','Mechanical review failed')
    if spec['kind']=='epilogue':
        require(m['source_records']==1115 and m['selected_rows']==64 and m['untouched_source_rows']==1051
            and m['source_noop_exact'] is True and m['candidate_full_reparse_exact'] is True
            and m['candidate_never_written'] is True and m['INF_emitted'] is False,'Epilogue simulation differs')
        require(m['protected_newline_tokens']==58 and m['protected_ascii_quotes']==2,'Epilogue protected totals differ')
    if spec['kind']=='training_menu':
        require(m['source_records']==1115 and m['selected_rows']==21 and m['untouched_source_rows']==1094
            and m['source_noop_exact'] is True and m['candidate_full_reparse_exact'] is True
            and m['candidate_never_written'] is True and m['INF_emitted'] is False,'Menu simulation differs')
        require(m['protected_scale08']==3 and m['protected_scale09']==1 and m['inserted_newlines']==0
            and m['protected_digit360'] is True and m['complete_option_subtitle_pairs']==10,'Menu protected totals differ')
    return entries


def verify_review_entry(entry,row,text):
    require(entry.get('human_approval',False) is False and entry.get('distribution_eligible',False) is False,'Reviewed entry approval changed')
    require(entry.get('confirmed_error',False) is False,'Reviewed entry confirmed error')
    require(entry['source_text']==row['raw_value'],'Review source text differs')
    require(entry['source_line_sha256']==sha(bytes.fromhex(row['raw_line_hex'])),'Review source hash differs')
    require(entry['exact_reviewed_draft']==text and entry['draft_utf8_sha256']==sha(text.encode('utf-8')),'Reviewed wording differs')


def append_reviewed_package(current,rows,draft,context,review,spec):
    for label,value in [('draft',draft),('context',context),('review',review)]:
        require(sha(json_bytes(value))==spec[label+'_sha'],'Exact '+label+' content differs')
    verify_flags(draft);verify_flags(context)
    require(draft['source_baseline_sha256']==spec['baseline_sha'],'Source baseline differs')
    require(draft['context_package']==spec['context_path'] and context['draft_path']==spec['draft_path']
        and context['draft_sha256']==spec['draft_sha'],'Context/draft binding differs')
    entries=unique_index(draft['entries'],'package draft ID');contexts=unique_index(context['entries'],'package context ID')
    reviewed=review_entries(review,spec)
    require(len(entries)==spec['count'] and set(entries)==set(contexts)==set(reviewed),'Package review scope differs')
    require(not set(entries)&set(current),'Package overlaps current IDs')
    if spec['kind']=='epilogue':
        require(draft['scope']==dict(original_context_targets=60,explicitly_added_context_keys=[
            'IDS_PAYOFF_EXPLAIN','IDS_LOCK_TYPE_BIO','IDS_LOCK_TYPE_PAYOFF','IDS_LOCK_TYPE_CHARACTER'],total=64),'Explicit60+4 scope differs')
        require(len(context['exact_source_context']['whole_current_biographies'])==9,'Whole biography context missing')
    else:
        require(len(context['complete_ten_menu_lesson_units'])==10,'Complete ten lesson units missing')
        require(context['required_context_erratum']['applied'] is True,'Required citation correction missing')
    source=unique_index(rows,'source ID');positions={r['id']:i for i,r in enumerate(rows)}
    result=copy.deepcopy(current)
    for identity,entry in entries.items():
        row=source[identity];ctx=contexts[identity];text=entry['draft_text'];verify_flags(ctx)
        require(ctx['source_record']==row and ctx['source_record_index']==positions[identity],'Exact raw source identity differs')
        require(ctx['wording_id']==draft['draft_id']+':'+identity and ctx['exact_authored_text']==text,'Exact authored entry differs')
        check_text(row['raw_value'],text);verify_review_entry(reviewed[identity],row,text)
        record=new_record(row,text,draft,spec,positions[identity],ctx)
        record.update(independent_review_scope=SCOPE,source_context_package=spec['context_path'],
            package_kind=spec['kind'],source_row_nbsp_counts=[s.count('\xa0') for s in row['raw_value'].split(r'\n')],
            source_row_quote_counts=[s.count('"') for s in row['raw_value'].split(r'\n')],
            source_row_leading_spaces=[len(s)-len(s.lstrip(' ')) for s in row['raw_value'].split(r'\n')],
            independent_review_entry_sha256=sha(json_bytes(reviewed[identity])),
            open_human_judgment_ids=[q['id'] for q in review['open_human_judgments'] if identity in q.get('affected_ids',[])])
        result[identity]=record
    require(sum(len(scan(e['draft_text'])[0]) for e in entries.values())==spec['tokens'],'Package control count differs')
    require(sum(e['draft_text'].count('"') for e in entries.values())==spec['quotes'],'Package quote count differs')
    require(sum(e['draft_text'].count('\xa0') for e in entries.values())==spec['nbsp'],'Package NBSP count differs')
    batch=dict(draft_path=spec['draft_path'],draft_sha256=spec['draft_sha'],context_path=spec['context_path'],
        context_sha256=spec['context_sha'],independent_review=spec['review_path'],independent_review_sha256=spec['review_sha'],
        current_catalog_records=len(entries),new_primary_ID_delta=len(entries),protected_tokens=spec['tokens'],kind=spec['kind'],
        open_human_judgments=copy.deepcopy(review['open_human_judgments']),human_approval=False,selected_for_build=False,distribution_eligible=False)
    return result,batch


def dependencies(inputs,context,review):
    inputs.dependencies(context.get('inputs',context.get('input_sha256',{})))
    inputs.dependencies(review['frozen_package_bindings'])
    path,digest=REVIEW_MANIFESTS[review['review_id']];manifest=inputs.document(path,digest)
    inputs.dependencies(manifest.get('files',manifest.get('input_sha256',{})))
    if review['review_id']=='epilogue-rewards-independent-review-001':
        guards=inputs.document('work/epilogue_rewards_review_001/preservation_guards.json',
            '53d40c6aa49c0a572ea731a7ae20e6dbaf3032ac785ee5e7ee9f807efef2443e')
        # ISO full-stream checks run in independent reproduction and final publication.
        for path,binding in guards.items():
            if not path.lower().endswith('.iso'):
                raw=inputs.read(path,binding['sha256']);require(len(raw)==binding['size'],'Guarded size differs')
    for key in ('authored_binding','context_binding','checker_binding','findings_binding','mandatory_context_erratum_binding','bindings_manifest'):
        if key in review:inputs.read(review[key]['path'],review[key]['sha256'])
    require(not {'README.md','docs/STATUS.md'}&set(inputs.hashes),'Live administrative dependency forbidden')


def reproduce_package(inputs,spec):
    producer=module(inputs,spec['serializer'],spec['serializer_sha'])
    outputs,checks=producer.build()
    require(checks['status']=='PASS','Package producer failed')
    result={}
    for name,raw in outputs.items():
        path=Path(name)
        if path.is_absolute():path=path.relative_to(inputs.root)
        elif len(path.parts)==1:path=Path(spec['draft_path']).parent/path
        relative=path.as_posix()
        require(inputs.read(relative)==raw,'Package byte reproduction differs: '+relative)
        result[relative]=sha(raw)
    require(len(result)==spec['package_outputs'],'Package output count differs')
    return dict(artifacts=result,checks=checks)


def reproduce_review(inputs,spec):
    producer=module(inputs,spec['reviewer'],spec['reviewer_sha'])
    built=producer.build();outputs=built[0] if isinstance(built,tuple) else built;result={}
    for name,raw in outputs.items():
        path=Path(name)
        if path.is_absolute():path=path.relative_to(inputs.root)
        elif len(path.parts)==1:path=Path(spec['review_path']).parent/path
        relative=path.as_posix();require(inputs.read(relative)==raw,'Review byte reproduction differs: '+relative)
        result[relative]=sha(raw)
    require(len(result)==3,'Independent review producer must reproduce three outputs')
    return result


def load_current_006(inputs,previous,pins,rows,baseline_sha):
    """Future reader: preserve old668 contract and revalidate exact64+21 bindings."""
    old=[];groups={}
    for record in previous['records']:
        if record.get('independent_review_scope')==SCOPE:groups.setdefault(record['draft_path'],[]).append(record)
        else:old.append(record)
    result=load_current_005(inputs,dict(previous,records=old),pins,rows,baseline_sha)
    for path,records in groups.items():
        first=records[0];draft=inputs.document(path,first['draft_sha256'])
        context=inputs.document(first['context_path'],first['context_sha256'])
        review=inputs.document(first['independent_review_report'],first['independent_review_sha256'])
        spec=dict(kind=first['package_kind'],count=len(records),tokens=sum(len(scan(e['draft_text'])[0]) for e in draft['entries']),
            quotes=sum(e['draft_text'].count('"') for e in draft['entries']),nbsp=sum(e['draft_text'].count('\xa0') for e in draft['entries']),
            baseline_sha=baseline_sha,draft_path=path,draft_sha=first['draft_sha256'],context_path=first['context_path'],context_sha=first['context_sha256'],
            review_path=first['independent_review_report'],review_sha=first['independent_review_sha256'],review_id=review['review_id'])
        dependencies(inputs,context,review)
        checked,_=append_reviewed_package({},rows,draft,context,review,spec)
        require(set(checked)=={r['id'] for r in records},'Future package membership changed')
        for record in records:
            identity=record['id'];require(identity not in result,'Duplicate future ID')
            require(all(record.get(k)==v for k,v in checked[identity].items()),'Future package metadata changed')
            result[identity]=copy.deepcopy(record)
    ordered={r['id']:result[r['id']] for r in rows if r['id'] in result}
    require(list(ordered)==[r['id'] for r in previous['records']],'Future catalog source order differs')
    return ordered
