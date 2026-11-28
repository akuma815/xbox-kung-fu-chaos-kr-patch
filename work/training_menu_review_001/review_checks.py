"""Independent review guards. No UI, game-asset writes, or package producer import.
Run --write only for absent review outputs, then --check for exact reproduction.
"""
from pathlib import Path
import argparse, copy, hashlib, importlib.util, json, re, sys
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parents[2]
HERE=Path(__file__).resolve().parent
AUTH='workspace/text/translation/training_menu_authored_001.json'
BASE='workspace/text/source/global_en_strings.json'
CTX='work/combat_training_context_001/combat_training_context_001.json'
ERR='work/combat_training_context_erratum_001/erratum.json'
CAT='workspace/text/reports/draft_worklist_013.json'
EPI='work/epilogue_rewards_package_001/draft.json'
PKG='work/training_menu_package_001/'
REVIEW='work/training_menu_review_001/'
def need(ok,msg):
    if not ok:raise ValueError(msg)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def jb(d):return (json.dumps(d,ensure_ascii=False,indent=2)+'\n').encode('utf-8')
def unique(pairs):
    out={}
    for k,v in pairs:
        need(k not in out,'Duplicate JSON member: '+k);out[k]=v
    return out
def strict(raw):return json.loads(raw,object_pairs_hook=unique)
def parse_inf(raw,lang='en',count=1115):
    need(raw[:2]==b'\xff\xfe','Missing UTF16LE BOM')
    text=raw[2:].decode('utf-16le',errors='strict'); rows=[];seen=set(); offset=2
    for line in text.splitlines(keepends=True):
        b=line.encode('utf-16le')
        m=re.fullmatch(r'(?P<prefix>(?P<key>[A-Z][A-Z0-9_]*)[ \t]*=[ \t]*")(?P<value>[^\r\n]*)(?P<suffix>"[ \t]*(?:\r\n|\n|))',line)
        if m:
            k=m['key'];need(k not in seen,'Duplicate source key: '+k);seen.add(k)
            rows.append(dict(id='global_'+lang+':'+k,key=k,line_offset=offset,line_size=len(b),raw_line_hex=b.hex(),raw_value=m['value'],prefix=m['prefix'],suffix=m['suffix']))
        else:
            clean=line.strip();need(not clean or clean.startswith(('[',';','//')),'Unparsed source line: '+clean[:60])
        offset+=len(b)
    need(offset==len(raw),'Source byte coverage differs');need(len(rows)==count,'Source denominator differs')
    return rows
def guards(source,target):
    need(type(target) is str and bool(target),'Empty or non-string target')
    need(not any(ord(c)<32 for c in target),'Physical control inserted')
    need('\\' not in target,'Escaped newline or control inserted')
    src=re.findall(r'<[^>]*>',source);dst=re.findall(r'<[^>]*>',target)
    need(src==dst,'Scale token order/arguments differ')
    need(not src or target.startswith(src[0]),'Scale prefix moved')
    clean=re.sub(r'<[^>]*>','',target)
    need('<' not in clean and '>' not in clean,'Malformed scale token')
    need(re.findall(r'\d+',source)==re.findall(r'\d+',target),'Numeric information differs')
    need(source.count('"')==target.count('"'),'Quote count differs')
    need(source.count('\xa0')==target.count('\xa0'),'NBSP count differs')
    need(len(source)-len(source.rstrip(' '))==len(target)-len(target.rstrip(' ')),'Trailing spaces differ')
    need(len(source)-len(source.lstrip(' '))==len(target)-len(target.lstrip(' ')),'Leading spaces differ')
    target.encode('utf-16le',errors='strict')
def validate_author(a,scope,byid):
    need(set(a)=={'schema_version','authored_by','purpose','context','context_sha256','mandatory_context_erratum','mandatory_context_erratum_sha256','human_approval','selected_for_build','notes','entries'},'Authored schema differs')
    need(a['schema_version']==1,'Authored schema version differs')
    need(a['human_approval'] is False and a['selected_for_build'] is False,'Authored approval promotion')
    es=a['entries'];need(type(es) is list and len(es)==21,'Authored denominator differs')
    out={}
    for e in es:
        need(type(e) is dict and set(e)=={'id','draft_text'},'Entry schema differs')
        need(type(e['id']) is str and e['id'] in scope and e['id'] not in out,'Unknown or duplicate authored ID')
        guards(byid[e['id']]['raw_value'],e['draft_text']);out[e['id']]=e['draft_text']
    need(set(out)==scope,'Missing authored ID');return out
def recompose(raw,rows,values):
    need(set(values)<=set(r['id'] for r in rows),'Unknown writer ID')
    pieces=[];end=0
    for r in rows:
        start=r['line_offset'];stop=start+r['line_size']
        need(start>=end,'Overlapping source spans');need(raw[start:stop].hex()==r['raw_line_hex'],'Source span mismatch')
        pieces.append(raw[end:start])
        pieces.append((r['prefix']+values[r['id']]+r['suffix']).encode('utf-16le') if r['id'] in values else raw[start:stop]);end=stop
    pieces.append(raw[end:]);return b''.join(pieces)
def validate_roundtrip(raw,rows,values):
    need(recompose(raw,rows,{})==raw,'No-op byte identity failed')
    candidate=recompose(raw,rows,values);after=parse_inf(candidate);need([r['id'] for r in rows]==[r['id'] for r in after],'Reparse record order differs')
    unchanged=0
    for a,b in zip(rows,after):
        need(b['prefix']==a['prefix'] and b['suffix']==a['suffix'],'Record framing changed')
        need(b['raw_value']==values.get(a['id'],a['raw_value']),'Roundtrip value differs')
        if a['id'] not in values:
            need(b['raw_line_hex']==a['raw_line_hex'],'Unselected source row changed');unchanged+=1
    need(unchanged==1094,'Unchanged denominator differs');return candidate
BAD_FLAGS=['human_approval','wording_approved','layout_approved','presentation_approved','independent_review_completed','selected_for_build','selected_for_product_build','selected_for_development_build','selected_for_release_build','distribution_eligible','runtime_verified','glyph_coverage_verified','layout_verified']
def package_entries(draft,context,auth,rows,corrected):
    values={e['id']:e['draft_text'] for e in auth['entries']};byid={r['id']:r for r in rows};bykey={r['key']:r for r in corrected['records']}
    need(draft['entries']==auth['entries'],'Packaged prose/order differs')
    for obj in [draft,context]+context['entries']:
        for field in BAD_FLAGS:need(obj.get(field) is False,'Package approval flag changed: '+field)
    need(len(context['entries'])==21,'Package row denominator differs')
    need([e['id'] for e in context['entries']]==[r['id'] for r in rows if r['id'] in values],'Package physical order differs')
    for e in context['entries']:
        id=e['id'];need(e['source_record']==byid[id],'Packaged source metadata differs')
        need(e['same_disc_comparison']==bykey[byid[id]['key']]['languages'],'Packaged multilingual source differs')
        need(e['exact_authored_text']==values[id],'Packaged exact prose differs')
        need(e['exact_authored_text_utf8_sha256']==sha(values[id].encode('utf-8')),'Packaged target hash differs')
        need(e['wording_id']=='training-menu-draft-001:'+id,'Wording identity differs')
    need(context['corrected_source_context']==corrected,'Corrected context differs')
    need(context['required_context_erratum']['applied'] is True,'Mandatory erratum not applied')
def negative_tests(auth,scope,byid,raw,rows,draft,context,corrected):
    tested=[]
    def reject(name,fn):
        try:fn()
        except (ValueError,KeyError,UnicodeError,TypeError):tested.append(name)
        else:raise ValueError('Negative fixture accepted: '+name)
    reject('duplicate_json_member',lambda:strict('{"id":1,"id":2}'))
    def change(name,mutate):
        a=copy.deepcopy(auth);mutate(a);reject(name,lambda:validate_author(a,scope,byid))
    change('missing_entry',lambda a:a['entries'].pop())
    change('duplicate_id',lambda a:a['entries'].__setitem__(1,a['entries'][0]))
    change('unknown_entry_field',lambda a:a['entries'][0].update(unrecognized=True))
    change('approval_promotion',lambda a:a.update(human_approval=True))
    change('raw_newline',lambda a:a['entries'][0].update(draft_text='x\ny'))
    change('literal_newline',lambda a:a['entries'][0].update(draft_text='x\\ny'))
    change('new_action_token',lambda a:a['entries'][0].update(draft_text='x\\a'))
    change('new_scale',lambda a:a['entries'][0].update(draft_text='<0.8>x'))
    for name,value in [('lost_scale','x'),('changed_scale','<0.9>x'),('moved_scale','x<0.8>'),('malformed_scale','<0.8>x<')]:
        change(name,lambda a,v=value:next(e for e in a['entries'] if e['id'].endswith('BUTTON_RECOVER')).update(draft_text=v))
    change('changed360',lambda a:next(e for e in a['entries'] if e['id'].endswith('SUBTITLE_THREESIXTY')).update(draft_text='361도'))
    change('new_quote',lambda a:a['entries'][0].update(draft_text='"x"'))
    d=copy.deepcopy(draft);d['entries'][0]['draft_text']+='x';reject('packaged_prose_changed',lambda:package_entries(d,context,auth,rows,corrected))
    c=copy.deepcopy(context);c['entries'][0]['source_record']['raw_value']+='x';reject('packaged_source_changed',lambda:package_entries(draft,c,auth,rows,corrected))
    c=copy.deepcopy(context);c['corrected_source_context']['semantic_questions']=copy.deepcopy(strict((ROOT/CTX).read_bytes())['semantic_questions']);reject('old_taunt_citation',lambda:package_entries(draft,c,auth,rows,corrected))
    reject('duplicate_source_key',lambda:parse_inf(raw+bytes.fromhex(rows[0]['raw_line_hex']),count=1116))
    reject('missing_source_BOM',lambda:parse_inf(raw[2:]))
    reject('truncated_utf16',lambda:parse_inf(raw[:-1]))
    fixture=copy.deepcopy(rows);fixture[1]['line_offset']=fixture[0]['line_offset'];reject('overlapping_writer_spans',lambda:recompose(raw,fixture,{}))
    reject('out_of_scope_writer',lambda:recompose(raw,rows,{'global_en:NOT_REAL':'x'}))
    return tested

def build():
    bindings=strict((HERE/'review_bindings.json').read_bytes());need(bindings['reviewer_code_sha256']==sha(Path(__file__).read_bytes()),'Reviewer code changed')
    pins=bindings['input_sha256'];need('README.md' not in pins and 'docs/STATUS.md' not in pins,'Live README/STATUS dependency')
    inputs={}
    for path,h in pins.items():
        raw=(ROOT/path).read_bytes();need(sha(raw)==h,'Frozen input changed: '+path);inputs[path]=raw
    def load(path):return strict(inputs[path])
    authored=load(AUTH);baseline=load(BASE);original=load(CTX);erratum=load(ERR)
    helper='work/combat_training_context_erratum_001/build_erratum.py';spec=importlib.util.spec_from_file_location('training_menu_review_erratum',ROOT/helper);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    corrected=module.apply_erratum(original,erratum);module.validate_corrected_context(corrected)
    expected=copy.deepcopy(original);idx=next(i for i,q in enumerate(expected['semantic_questions']) if q['id']=='taunt_threshold');expected['semantic_questions'][idx]=copy.deepcopy(erratum['replacement_question'])
    need(corrected['semantic_questions']==expected['semantic_questions'],'Erratum changed unrelated questions')
    need('IDS_INSTRUCT_VAR_NINJA_3' in corrected['semantic_questions'][idx]['evidence_keys'] and 'IDS_INSTRUCT_VAR_LAM_3' not in corrected['semantic_questions'][idx]['evidence_keys'],'Five-taunt citation wrong')
    langrows={lang:parse_inf(inputs['extracted/jam/global_'+lang+'/strings.inf'],lang) for lang in ['en','fr','de']};rows=langrows['en'];byid={r['id']:r for r in rows};raw=inputs['extracted/jam/global_en/strings.inf']
    need(rows==baseline['records'] and len(rows)==baseline['record_count'],'Independent1115 baseline parse differs')
    for lang in langrows:
        parsed={r['key']:r for r in langrows[lang]}
        for cr in corrected['records']:
            r=cr['languages'][lang]
            if r['presence']=='missing_named_key':need(cr['key'] not in parsed,'Missing-key marker is false');continue
            need(all(r[k]==v for k,v in parsed[cr['key']].items()),'Corrected multilingual row differs')
    units=[u for u in corrected['training_units'] if u.get('menu_option')];need(len(units)==10,'Lesson unit denominator differs')
    scope={'global_en:IDS_COMBAT_TITLE'}
    for u in units:
        need([s['role'] for s in u['sequence']]==['initial','fail','win'],'Incomplete stage unit')
        scope.update('global_en:'+u['menu_option']['attributes'][k] for k in ['text','subtitle'])
    values=validate_author(authored,scope,byid);candidate=validate_roundtrip(raw,rows,values)
    catalog=load(CAT);epilogue=load(EPI);catids={r['id'] for r in catalog['records']};epiids={r['id'] for r in epilogue['entries']}
    need(len(catids)==len(catalog['records'])==668 and len(epiids)==len(epilogue['entries'])==64,'Other scope denominator differs')
    need(not (scope&catids or scope&epiids or catids&epiids),'Scope overlap')
    draft=load(PKG+'draft.json');package=load(PKG+'context.json');package_entries(draft,package,authored,rows,corrected)
    need(package['draft_sha256']==sha(inputs[PKG+'draft.json']),'Draft package binding differs')
    need(package['exact_authored_input']==authored and package['exact_erratum']==erratum,'Package authored/erratum object changed')
    need(len(package['complete_ten_menu_lesson_units'])==10,'Packaged whole-unit count differs')
    for u,pu in zip(units,package['complete_ten_menu_lesson_units']):need(pu['complete_lesson']==u,'Packaged lesson unit differs')
    catmap={r['id']:r for r in catalog['records']}
    for r in package['complete_unchanged_lesson_references']:
        need(r['source_record']==byid[r['id']],'Lesson source changed');need(r['current_catalog_record']==catmap.get(r['id']),'Current lesson wording changed')
    need(package['mechanical_checks']['in_memory_serialized_sha256']==sha(candidate),'Independent candidate hash disagrees')
    need(package['mechanical_checks']['in_memory_serialized_size']==len(candidate),'Independent candidate size disagrees')
    tested=negative_tests(authored,scope,byid,raw,rows,draft,package,corrected)
    semantic=load(REVIEW+'semantic_findings.json');need({r['id'] for r in semantic['per_record_review']}==scope,'Semantic review incomplete')
    reviewed=[]
    for r in semantic['per_record_review']:
        id=r['id'];need(r['source_text']==byid[id]['raw_value'] and r['draft_text']==values[id],'Semantic reviewed text differs')
        reviewed.append(dict(id=id,source_text=r['source_text'],exact_reviewed_draft=r['draft_text'],source_line_sha256=sha(bytes.fromhex(byid[id]['raw_line_hex'])),draft_utf8_sha256=sha(values[id].encode('utf-8')),assessment=r['independent_assessment'],open_human_judgments=r['open_human_judgments'],confirmed_error=False))
    verify=dict(schema_version=1,status='PASS',implementation='Independent stdlib INF parser, text guards and composer; package producer not imported. Exact pinned erratum helper applies the mandatory correction.',source_records=1115,selected_rows=21,untouched_source_rows=1094,complete_option_subtitle_pairs=10,catalog013_rows=668,pending_epilogue_rows=64,catalog_overlap=0,epilogue_overlap=0,hypothetical_disjoint_union=753,catalog_changed=False,source_noop_exact=True,candidate_full_reparse_exact=True,candidate_size=len(candidate),candidate_sha256=sha(candidate),candidate_never_written=True,source_language_records_each=1115,corrected_context_records=len(corrected['records']),selected_multilingual_rows=63,protected_scale08=3,protected_scale09=1,protected_digit360=True,inserted_newlines=0,preserved_frozen_inputs_rehashed=len(inputs),negative_tests_passed=len(tested),negative_tests=tested,INF_emitted=False,JAM_emitted=False,XBE_emitted=False,font_emitted=False,ISO_emitted=False,UI_or_emulator_used=False,runtime_verified=False,human_approved_rows=0,release_eligible_rows=0)
    review=dict(schema_version=1,review_id='training-menu-independent-review-001',status='independently_reviewed_draft_needs_human_judgment',frozen_package_bindings=bindings['frozen_package_bindings'],authored_binding=dict(path=AUTH,sha256=pins[AUTH]),context_binding=dict(path=CTX,sha256=pins[CTX]),mandatory_context_erratum_binding=dict(path=ERR,sha256=pins[ERR],applied=True),checker_binding=dict(path=REVIEW+'review_checks.py',sha256=bindings['reviewer_code_sha256']),findings_binding=dict(path=REVIEW+'semantic_findings.json',sha256=pins[REVIEW+'semantic_findings.json']),bindings_manifest=dict(path=REVIEW+'review_bindings.json',sha256=sha((HERE/'review_bindings.json').read_bytes())),independent_semantic_review_completed=True,mechanical_verification=verify,confirmed_semantic_errors=[],open_human_judgments=semantic['open_human_judgments'],per_unit_review=reviewed,functional_units=semantic['functional_units'],manual_visual_check=semantic['manual_visual_check'],source_consumer_limits=semantic['consumer_limits'],human_approval=False,selected_for_build=False,distribution_eligible=False,runtime_verified=False,all_frozen_inputs_unchanged=True,limits=['No translation or old artifact was edited. Package and catalog are still unapproved development drafts.','This review does not grant prose, terminology, layout, font or distribution approval.','753 is only the disjoint potential union; this checker neither appends a catalog nor produces a patched game.','Source-bound routes are inherited context checked against exact frozen inputs, not a new runtime proof.','No whole-ISO rehash or live README/STATUS read is required by this review.'])
    md=['# Training menu independent review001','','No confirmed semantic errors found in21 authored records, reviewed as one heading plus ten whole label/subtitle pairs. All remain unapproved drafts.','','## Mechanical verification','-1115 source records;21 selected and1094 byte-identical unselected records.','-Independent no-op and full memory-only reparse passed. No game assets emitted.','-Three0.8 prefixes, one0.9 prefix and360 retained; no new line breaks or scope overlap.','-Catalog013668 and epilogue64 remain separate. Potential union753 is not a merge or completion claim.',f'-{len(tested)} controlled negative fixtures rejected.','-Mandatory taunt-citation correction applied: FIVE belongs to NINJA_3; training remains THREE.','','## Open human judgments']
    for q in semantic['open_human_judgments']:md+=['',q['id']+' '+q['topic'],q['finding']]
    md+=['','## Per-record review']
    for r in reviewed:md+=['',r['id'],'Source: '+r['source_text'],'Draft: '+r['exact_reviewed_draft'],r['assessment']]
    md+=['','## Limits']+semantic['consumer_limits']+['','## Reproduction','python -B -X utf8 work/training_menu_review_001/review_checks.py --check','Exact package/input/checker SHA256 bindings are in review.json and review_bindings.json.','']
    return {'verification.json':jb(verify),'review.json':jb(review),'review.md':'\n'.join(md).encode('utf-8')},verify

def main():
    p=argparse.ArgumentParser();g=p.add_mutually_exclusive_group();g.add_argument('--write',action='store_true');g.add_argument('--check',action='store_true');a=p.parse_args();out,v=build()
    if a.write:
        need(not any((HERE/n).exists() for n in out),'Refuse overwrite of review outputs')
        for n,raw in out.items():
            with (HERE/n).open('xb') as f:f.write(raw)
    if a.check or a.write:
        for n,raw in out.items():need((HERE/n).read_bytes()==raw,'Review reproduction differs: '+n)
    print(json.dumps(dict(status='PASS',checks=v,outputs={REVIEW+n:sha(b) for n,b in out.items()},byte_exact_reproduction_verified=a.check or a.write),indent=2))
if __name__=='__main__':main()
