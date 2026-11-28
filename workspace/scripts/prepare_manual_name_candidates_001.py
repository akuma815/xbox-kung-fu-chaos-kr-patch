"""New individually scoped name candidates from inspected Korean manual pages.

No original draft rewrite, no automatic terminology adoption, no product selection.
"""
import json
import hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
OUT='workspace/text/translation/character_manual_candidates_001.json'
DOC='docs/character_manual_candidates_001.md'
URL='https://archive.org/details/Kung_Fu_Chaos_2003_Microsoft_KR'
PDF_SHA='828a0cacca6eccb1fb07a803481f11ebd86516d102b70ddac52165821825307a'
TABLE=[
 ('LAM','마스터 쇼-유','쇼-유',[1,4],'full_name_component_candidate'),
 ('NINJA','닌자 푸 히야','닌자',[1,5],'full_name_component_candidate'),
 ('CHOP','촙 & 스틱스','촙',[1,9],'explicit_short_name_on_printed_page'),
 ('SPANKY','캔디 롤','캔디',[1,10],'explicit_short_name_in_printed_quote'),
 ('LUCY','루시 캐논','루시',[1,7],'explicit_short_name_in_printed_quote'),
 ('CHIKI','손오공','손오공',[1,6],'same_full_and_short_source_identity'),
 ('CAPTAIN','캡틴 원톤','캡틴',[1,11],'explicit_short_name_in_printed_quote'),
 ('XUITAN','쉬탄 사우어','쉬',[1,8],'inferred_split_not_attested_as_standalone_Korean_name'),
 ('ANG_WU','샤오 팅','팅',[4,5,6,7,8,9,10,11],'full_name_component_candidate'),
]
def sha(b):return hashlib.sha256(b).hexdigest()

def main():
    if (ROOT/OUT).exists() or (ROOT/DOC).exists():raise FileExistsError('Use new versioned evidence')
    bp='workspace/text/source/global_en_strings.json';br=(ROOT/bp).read_bytes();base=json.loads(br);source={r['key']:r for r in base['records']}
    dp='workspace/text/translation/character_training_names_draft_001.json';dr=(ROOT/dp).read_bytes();prior=json.loads(dr);previous={e['id']:e for e in prior['entries']}
    if sha(br)!=prior['source_baseline_sha256']:raise ValueError('Original baseline differs')
    entries=[];changed=[];equal=[];new=[]
    for token,full,short,pages,short_kind in TABLE:
        for kind,text,key,evidence in [('full',full,'PLAYER_'+token,'explicit_Korean_manual_display_name'),('short',short,'IDS_PLAYER_'+token+'_SHORT',short_kind)]:
            row=source[key];old=previous.get(row['id']);relation='new_candidate_for_previously_deferred_id' if old is None else ('same_as_existing_candidate' if old['draft_text']==text else 'alternative_to_existing_unapproved_candidate')
            entry=dict(id=row['id'],wording_id='character-manual-candidate-001:'+row['id'],source_record=row,source_line_sha256=sha(bytes.fromhex(row['raw_line_hex'])),candidate_text=text,name_kind=kind,evidence_kind=evidence,manual_printed_pages=pages,source_url=URL,manual_pdf_sha256=PDF_SHA,previous_wording_id=prior['draft_id']+':'+row['id'] if old else None,previous_text=old['draft_text'] if old else None,relation=relation,selected_for_build=False,human_approved=False,distribution_eligible=False,runtime_verified=False)
            if token=='XUITAN' and kind=='short':entry['question']='매뉴얼은 Xui Tan을 쉬탄으로 붙여 쓴다. 쉬는 Xui에 대응시킨 파생 후보이며, 문서에 단독으로 인쇄된 한국어 이름이라고 주장하지 않는다.'
            elif 'component' in evidence:entry['question']='전체 한국어 이름에서 원문 짧은 이름에 대응하는 성분을 택한 후보이며, 짧은 UI 필드의 공식 한국어 표기까지 확인한 것은 아니다.'
            if token=='CHIKI':entry['note']='이전 신화 추측과 달리 한국어 매뉴얼이 Monkey와 손오공을 명시적으로 병기한다.'
            if token=='LAM':entry['note']='인쇄된 쇼-유의 하이픈을 보존한다.'
            if token=='CHOP':entry['note']='촙의 받침과 & 양쪽 공백을 보존한다.'
            if token=='LUCY':entry['note']='인쇄 표기는 캐논이며 이전 후보 캐넌과 다르다.'
            entries.append(entry)
            (new if old is None else equal if old['draft_text']==text else changed).append(row['id'])
    if len(entries)!=18 or len(changed)!=8 or len(equal)!=6 or len(new)!=4:raise ValueError('Expected explicit comparison changed')
    report=dict(schema_version=1,package_id='character-manual-candidates-001',purpose='manual_sourced_alternatives_not_merged_drafts_or_product_inputs',source_baseline=bp,source_baseline_sha256=sha(br),previous_draft_path=dp,previous_draft_sha256=sha(dr),manual=dict(url=URL,part_number='X09-42043',pdf_sha256=PDF_SHA,document_identity='Korean Microsoft Xbox Kung Fu Chaos manual scan; third-party Internet Archive hosting',pages_visually_inspected=[1,4,5,6,7,8,9,10,11],nine_full_names_supported=True),entries=entries,changed_existing_candidate_ids=changed,unchanged_existing_candidate_ids=equal,new_candidate_ids=new,proposed_name_entries=18,counted_in_worklist_006=False,previous_draft_edited=False,prior_selection_changed=False,source_name_ambiguity_reassessment='Eight prior candidate labels now have different documented Korean manual counterparts. Their old semantic review must not substitute for this new evidence.',pending=['Human adoption of terminology and inferred short names','Re-review affected existing and future name-bearing strings','Recompute demand before selecting these different wordings','Actual layout/renderer/runtime validation'],human_approval=False,distribution_eligible=False,runtime_verified=False)
    data=(json.dumps(report,ensure_ascii=False,indent=2)+'\n').encode('utf-8')
    with (ROOT/OUT).open('xb') as f:f.write(data)
    if (ROOT/OUT).read_bytes()!=data or (ROOT/dp).read_bytes()!=dr:raise ValueError('Final readback/preservation')
    md=['# 한국어 매뉴얼 기반 인물 이름 후보001','','한국어 Microsoft 매뉴얼(표지 부품 번호 X09-42043)의 인쇄면을 확인했습니다. 현재 호스팅은 Microsoft가 아니라 [Internet Archive]('+URL+')입니다. 게임 원문의 동일한 아홉 이름과 그림이 대응하며, 그 한국어 표기를 확인한 자료이지 사용자 승인이나 한국어 게임 실행 증거는 아닙니다.','','## 전체 이름의 명시적 근거','']
    for token,full,short,pages,kind in TABLE:md+=['- '+source['PLAYER_'+token]['raw_value']+' → '+full+' (인쇄 '+', '.join(map(str,pages))+'쪽)']
    md+=['','## 기존 초안과의 관계','','기존14개 인물 이름 중8개와 다르고6개는 같습니다. 이전에 보류한4개 ID도 이 별도 패키지에 후보로 기록했습니다. 원래 초안을 덮어쓰거나 문구를 자동 교체하지 않았습니다. 이18개 대안은 진행표006의240개 집계에 더하지 않습니다.','','- Master Sho-Yu: 마스터 쇼유/쇼유 → 마스터 쇼-유/쇼-유 후보.','- Ninja Fu Hiya: 닌자 푸 하이야 → 닌자 푸 히야 후보.','- Chop & Styx: 찹 앤 스틱스/찹 → 촙 & 스틱스/촙 후보.','- Lucy Cannon: 루시 캐넌 → 루시 캐논 후보.','- Monkey: 몽키/몽키 → 손오공/손오공 후보.','','## 짧은 이름의 근거를 구분','',
    '촙(9쪽), 캔디(10쪽 인용문), 루시(7쪽 인용문), 캡틴(11쪽 인용문)은 독립된 짧은 표기도 읽을 수 있습니다. Monkey는 원문 전체·짧은 이름이 동일하므로 같은 손오공 후보입니다. 쇼-유·닌자·팅은 전체 이름의 해당 성분에서 연결한 후보입니다. 쉬는 쉬탄에서 Xui를 분리해 대응시킨 추론이며, 단독으로 인쇄된 한국어 이름을 확인한 것은 아닙니다.','',
    '공식 표기를 찾지 못했다는 이전 조사 상태는 이 문서로 갱신됩니다. 기존 조사 당시의 제한된 검색 기록은 역사로 남깁니다. 관련 문구 전체의 재검토, 용어 채택, 레이아웃 및 폰트 수요 검증은 따로 진행해야 합니다. 폰트002·ISO003·기존 초안은 바꾸지 않았습니다.','']
    with (ROOT/DOC).open('x',encoding='utf-8',newline='\n') as f:f.write('\n'.join(md))
    print(json.dumps(dict(candidates=18,changed_old=8,unchanged_old=6,formerly_deferred=4,sha256=sha(data)),indent=2))

if __name__=='__main__':main()
