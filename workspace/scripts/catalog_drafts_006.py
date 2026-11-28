"""Read-only 240-draft progress catalog; never creates a product selection."""
import json
import hashlib
from pathlib import Path
from catalog_ui_drafts import observed_selection,sha_file

ROOT=Path(__file__).resolve().parents[2]
OUT='workspace/text/reports/draft_worklist_006.json'
DOC='docs/translation_progress_006.md'
EXTRA=[('ui_results_menu_draft_001','ui_results_menu_review_001',48),('character_training_names_draft_001','character_training_names_review_001',22)]
def sha(b):return hashlib.sha256(b).hexdigest()

def main():
    if (ROOT/OUT).exists() or (ROOT/DOC).exists():raise FileExistsError('Historical catalog must not be overwritten')
    oldpath='workspace/text/reports/draft_worklist_005.json';oldraw=(ROOT/oldpath).read_bytes();old=json.loads(oldraw)
    br=(ROOT/'workspace/text/source/global_en_strings.json').read_bytes();base=json.loads(br);index={r['id']:r for r in base['records']}
    if sha(br)!=old['source_baseline_sha256'] or sha_file(ROOT/base['source_path'])!=base['source_sha256']:raise ValueError('Canonical source differs')
    lr=(ROOT/'workspace/text/translation/ko_strings.json').read_bytes();ledger=json.loads(lr)
    if sha(lr)!=old['production_ledger_sha256'] or len(ledger['entries'])!=1115 or any(e['translation'] for e in ledger['entries']):raise ValueError('Canonical untranslated ledger changed')
    batches=list(old['batches'])
    for draft_name,review_name,count in EXTRA:
        dp='workspace/text/translation/'+draft_name+'.json';rp='work/analysis/'+review_name+'.json'
        dr=(ROOT/dp).read_bytes();d=json.loads(dr);rr=(ROOT/rp).read_bytes();r=json.loads(rr)
        pinned=r.get('review_baseline',{}).get(dp,r.get('draft_sha256',r.get('mechanical_verification',{}).get('input_sha256',{}).get(dp)))
        if pinned!=sha(dr):raise ValueError('Review not bound to current draft')
        review_entries=r.get('entries',r.get('mechanical_verification',{}).get('entries',[]))
        if len(d['entries'])!=count or len(review_entries)!=count or {e['id'] for e in review_entries}!={e['id'] for e in d['entries']}:raise ValueError('Review scope mismatch')
        if 'semantic_coverage_ids' in r and set(r['semantic_coverage_ids'])!={e['id'] for e in d['entries']}:raise ValueError('Semantic review scope mismatch')
        batches.append(dict(draft=dp,draft_sha256=sha(dr),draft_id=d['draft_id'],authored=count,independent_review=rp,independent_review_sha256=sha(rr),review_document='docs/'+review_name+'.md'))
    records={};wordings={};hangul=set();inputs={oldpath:sha(oldraw)}
    for b in batches:
        for path,hash_key in ((b['draft'],'draft_sha256'),(b['independent_review'],'independent_review_sha256')):
            if sha_file(ROOT/path)!=b[hash_key]:raise ValueError('Changed batch/review')
            inputs[path]=b[hash_key]
        d=json.loads((ROOT/b['draft']).read_bytes())
        if d['source_baseline_sha256']!=sha(br):raise ValueError('Batch baseline mismatch')
        for e in d['entries']:
            identity=e['id'];text=e['draft_text'];wid=d['draft_id']+':'+identity
            if identity in records or identity not in index:raise ValueError('Duplicate/unknown draft identity')
            wordings[wid]=text;hangul.update(c for c in text if 0xAC00<=ord(c)<=0xD7A3)
            records[identity]=dict(id=identity,source_key=index[identity]['key'],source_line_sha256=sha(bytes.fromhex(index[identity]['raw_line_hex'])),wording_id=wid,draft_path=b['draft'],draft_sha256=b['draft_sha256'],independent_review_report=b['independent_review'],state='draft_independently_reviewed_not_approved',selected_for_product_build=False,selected_for_development_build=False,selected_for_release_build=False,distribution_eligible=False,runtime='NOT_RUN',layout='unverified',human_approval='not_received')
    if len(records)!=240:raise ValueError('Catalog scope must be240')
    observed=old['observed_development_ISO'];vr=(ROOT/observed['report']).read_bytes();v=json.loads(vr)
    if sha(vr)!=observed['report_sha256'] or sha_file(ROOT/observed['path'])!=observed['sha256']:raise ValueError('Historical ISO binding changed')
    selected=observed_selection(v,wordings)
    for e in records.values():e['selected_for_product_build']=e['selected_for_development_build']=e['wording_id'] in selected
    result=dict(schema_version=1,purpose='draft_progress_catalog_not_product_input',previous_catalog=oldpath,previous_catalog_sha256=sha(oldraw),source_baseline_sha256=sha(br),production_ledger_sha256=sha(lr),baseline_primary_records=1115,authored_unique_records=240,authored_unique_UI_records=240,independent_reviewed_records=240,human_approved_records=0,release_eligible_records=0,selected_by_ISO_build_records=len(selected),observed_development_ISO=observed,unique_draft_hangul_syllables=len(hangul),batches=batches,records=[records[r['id']] for r in base['records'] if r['id'] in records],inputs=inputs,limits=['The1115primary records are not the whole-game localization denominator.','240drafts are not completion or playthrough success.','Fontcandidate002 covers pinned170drafts only; no new ISO selection was made.','Name pronunciation/title style and all runtime layout remain unapproved.','Captain Won Ton and Xui four name labels intentionally remain deferred.'])
    data=(json.dumps(result,ensure_ascii=False,indent=2)+'\n').encode('utf-8')
    with (ROOT/OUT).open('xb') as f:f.write(data)
    if (ROOT/OUT).read_bytes()!=data:raise ValueError('Catalog final readback')
    md=['# 한국어 초안 진행표006','','**고유 초안240개, 독립 검토240개, 사람 승인·배포 적격0개입니다.**','','기존170개에 결과·챔피언십 메뉴48개, 인물 이름14개와 훈련 제목8개를 추가했습니다. Xui 및 Captain Won Ton의 전체/짧은 이름4개는 별도 보류입니다.','','원문 표1,115개는 게임 전체 번역 분모가 아닙니다. 이 수치는 전체 완성률이 아닙니다.','',f'기존 ISO003에 선택된 문구는63개뿐이며 나머지177개는 미반영입니다. 폰트 후보002는 이전170개 범위만 검증했습니다. 이번 초안의 폰트 수요·소비 경로는 별도 분석 결과를 따라야 합니다.','',f'고유 한글 음절은{len(hangul)}개입니다. 전체 게임 글리프 수요나 폰트별 확정량이 아닙니다.','']
    for b in batches:
        md+=['## '+b['draft_id'],'','검토: ['+b['review_document'].split('/')[-1]+']('+b['review_document'].split('/')[-1]+')','']
        for identity,e in records.items():
            if e['draft_path']==b['draft']:md+=['- '+index[identity]['key']+': '+index[identity]['raw_value']+' → '+wordings[e['wording_id']]]
        md+=['']
    md+=['## 남은 검토','','원작의 말장난·이름·놀리는 어조, 경고/FC_NONE 구간 의미, 최대 콤보 단위, 훈련 제목 소비 경로, 실제 글리프·잘림·선택 동작은 미확인 또는 미승인입니다. 초안 대안을 자동 채택하거나 정식 원장에 합치지 않았습니다.','']
    with (ROOT/DOC).open('x',encoding='utf-8',newline='\n') as f:f.write('\n'.join(md))
    if sha((ROOT/'workspace/text/translation/ko_strings.json').read_bytes())!=sha(lr):raise ValueError('Ledger changed')
    print(json.dumps({k:result[k] for k in ('authored_unique_records','independent_reviewed_records','human_approved_records','selected_by_ISO_build_records','unique_draft_hangul_syllables')},indent=2))

if __name__=='__main__':main()
