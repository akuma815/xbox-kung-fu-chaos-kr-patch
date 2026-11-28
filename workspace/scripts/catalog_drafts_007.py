"""Resolve explicit reviewed name-draft replacements without changing product input."""
import json
import hashlib
from pathlib import Path
from catalog_ui_drafts import observed_selection,sha_file
ROOT=Path(__file__).resolve().parents[2]
OLD='workspace/text/reports/draft_worklist_006.json'
DRAFT='workspace/text/translation/character_names_draft_002.json'
REVIEW='work/analysis/character_names_review_002.json'
OUT='workspace/text/reports/draft_worklist_007.json'
DOC='docs/translation_progress_007.md'
def sha(b):return hashlib.sha256(b).hexdigest()

def main():
    if (ROOT/OUT).exists() or (ROOT/DOC).exists():raise FileExistsError('Use new output revision')
    oldraw=(ROOT/OLD).read_bytes();old=json.loads(oldraw);dr=(ROOT/DRAFT).read_bytes();draft=json.loads(dr);rr=(ROOT/REVIEW).read_bytes();review=json.loads(rr)
    if review['draft_sha256']!=sha(dr) or {e['id'] for e in review['entries']}!={e['id'] for e in draft['entries']}:raise ValueError('Review does not bind current18entries')
    br=(ROOT/'workspace/text/source/global_en_strings.json').read_bytes();base=json.loads(br);by={r['id']:r for r in base['records']}
    if sha(br)!=old['source_baseline_sha256'] or draft['source_baseline_sha256']!=sha(br):raise ValueError('Baseline changed')
    ledger=(ROOT/'workspace/text/translation/ko_strings.json').read_bytes()
    if sha(ledger)!=old['production_ledger_sha256']:raise ValueError('Ledger changed')
    current={r['id']:r for r in old['records']};texts={};loaded={}
    for entry in current.values():
        path=entry['draft_path']
        if path not in loaded:
            data=(ROOT/path).read_bytes()
            if sha(data)!=entry['draft_sha256']:raise ValueError('Historical wording source changed')
            loaded[path]={e['id']:e['draft_text'] for e in json.loads(data)['entries']}
        texts[entry['id']]=loaded[path][entry['id']]
    if len(current)!=240:raise ValueError('Previous scope')
    lineage={e['id']:e for e in draft['explicit_supersession_for_future_draft_catalog']}
    if len(lineage)!=14:raise ValueError('Explicit replacement count')
    replacements=[];new_ids=[]
    for e in draft['entries']:
        identity=e['id'];row=by[identity];wid=draft['draft_id']+':'+identity
        if identity in current:
            prior=current[identity];link=lineage[identity]
            if link['prior_wording_id']!=prior['wording_id'] or link['new_wording_id']!=wid or e['supersedes_unapproved_wording_id']!=prior['wording_id']:raise ValueError('Unresolved conflicting wording')
            if prior['selected_for_development_build'] or prior['selected_for_release_build']:raise ValueError('Do not silently change a built wording')
            replacements.append(dict(id=identity,previous_wording_id=prior['wording_id'],current_wording_id=wid,previous_draft_path=prior['draft_path'],previous_text=texts[identity],current_text=e['draft_text'],text_changed=texts[identity]!=e['draft_text'],authority='explicit new draft based on inspected Korean manual; not human release approval'))
        else:
            if identity in lineage:raise ValueError('Replacement target missing')
            new_ids.append(identity)
        texts[identity]=e['draft_text']
        current[identity]=dict(id=identity,source_key=row['key'],source_line_sha256=sha(bytes.fromhex(row['raw_line_hex'])),wording_id=wid,draft_path=DRAFT,draft_sha256=sha(dr),independent_review_report=REVIEW,state='draft_independently_reviewed_not_approved',selected_for_product_build=False,selected_for_development_build=False,selected_for_release_build=False,distribution_eligible=False,runtime='NOT_RUN',layout='unverified',human_approval='not_received',short_name_inference=e['evidence_kind'] in ('full_name_component_candidate','inferred_split_not_attested_as_standalone_Korean_name'))
    if len(current)!=244 or len(new_ids)!=4 or sum(e['text_changed'] for e in replacements)!=8:raise ValueError('Explicit revised scope')
    observed=old['observed_development_ISO'];vr=(ROOT/observed['report']).read_bytes();v=json.loads(vr)
    if sha(vr)!=observed['report_sha256'] or sha_file(ROOT/observed['path'])!=observed['sha256']:raise ValueError('Historical ISO changed')
    selected=observed_selection(v,{r['wording_id']:texts[i] for i,r in current.items()})
    for r in current.values():
        if r['selected_for_development_build']!=(r['wording_id'] in selected):raise ValueError('Observed product selection mismatch')
    hangul={c for value in texts.values() for c in value if 0xAC00<=ord(c)<=0xD7A3}
    batches=[]
    for path in dict.fromkeys(r['draft_path'] for r in current.values()):
        members=[r for r in current.values() if r['draft_path']==path]
        batches.append(dict(draft_path=path,draft_sha256=members[0]['draft_sha256'],current_catalog_records=len(members),independent_review=members[0]['independent_review_report']))
    report=dict(schema_version=1,purpose='current_draft_wording_catalog_not_product_input',previous_catalog=OLD,previous_catalog_sha256=sha(oldraw),source_baseline_sha256=sha(br),production_ledger_sha256=sha(ledger),baseline_primary_records=1115,authored_unique_primary_records=244,independent_reviewed_primary_records=244,human_approved_records=0,release_eligible_records=0,selected_by_ISO_build_records=63,observed_development_ISO=observed,unique_draft_hangul_syllables=len(hangul),explicit_draft_replacements=replacements,new_primary_ids=new_ids,batches=batches,records=[current[r['id']] for r in base['records'] if r['id'] in current],new_name_review_path=REVIEW,new_name_review_sha256=sha(rr),limits=['Earlier14namewordings remain preserved in their files and worklist006.','Explicit draft replacement is not product build selection, human approval or a rule-based rewrite of source prose.','Separate biography logical units are not included in the1115primary-table denominator.','Font demand007 was computed for historical240wordings, not these244currentwordings.','Inferred short names and all wording/layout/runtime remain unapproved.'])
    data=(json.dumps(report,ensure_ascii=False,indent=2)+'\n').encode('utf-8')
    with (ROOT/OUT).open('xb') as f:f.write(data)
    if (ROOT/OUT).read_bytes()!=data:raise ValueError('Catalog readback')
    md=['# 한국어 초안 진행표007','','주 문자열 표의 현재 고유 초안은244개입니다. 기존240개 중 인물 이름14개의 문구 관계를 명시적으로 대체하고, 이전 보류4개 ID를 새로 더했습니다. 두 이름판을 중복 집계하지 않습니다. 사람 승인·배포 적격은0개이며 실제 게임 선택은기존63개 그대로입니다.','','샤오 팅·캔디 롤 소개문의 별도 논리단위 초안은 이244개에 포함하지 않습니다. 원문 표1,115개는 전체 게임 번역 분모가 아닙니다.','',f'현재 주 문자열 초안의 고유 한글 음절은{len(hangul)}개입니다. 이전 수요007·폰트002의 지원 범위로 자동 확대하지 않습니다.','','## 새 이름 초안18개','']
    for e in draft['entries']:md+=['- '+e['id'].split(':',1)[1]+': '+e['draft_text']]
    md+=['','## 대체 관계','','14개 중8개 철자가 바뀌고6개 표기는 같습니다. 모든 이전 문구는 원래 파일과 진행표006에 보존돼 있습니다. 이름002의 검토는 [character_names_review_002.md](character_names_review_002.md)를 참조하세요.','',
         '쇼-유·닌자·쉬·팅의 단축형은 전체 이름에서 대응시킨 후보로 표시합니다. 특히 쉬는 매뉴얼의 쉬탄을 나누어 대응시킨 것이지, 단독 공식 표기를 인용한 것이 아닙니다.','']
    with (ROOT/DOC).open('x',encoding='utf-8',newline='\n') as f:f.write('\n'.join(md))
    print(json.dumps(dict(current_primary_records=244,replaced_prior_ids=14,new_ids=4,text_changes=8,unique_hangul=len(hangul),iso_selected=63),indent=2))

if __name__=='__main__':main()
