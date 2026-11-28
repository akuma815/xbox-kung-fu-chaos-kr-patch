"""Two complete, individually authored biography prose drafts, not runtime rows."""
import json
import hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
BASE='workspace/text/source/frontend_en_longtext_001.json'
BASE_SHA='d69e1fe98619208069358ccc2ac28f4526df8332c21780d7bade09e70d77478f'
CONTEXT='work/analysis/character_bio_context_001.json'
CONTEXT_SHA='a3904392a1a7c75bbdff4062e20a48e21538ecbd328edbc94a6fa4add58e6667'
NAMES='workspace/text/translation/character_names_draft_002.json'
NAMES_SHA='086a0d2027358fb0ff2b1b69e1fdb5f47db2e73059d01a4375574352f0489764'
WORDING={
 'shao':{
  'display_name':'샤오 팅',
  'age_label':'나이:', 'age_value':'중년의 위기.',
  'born_label':'출생:', 'born_value':'쥐띠.',
  'sign_label':'별자리:', 'sign_value':'처녀자리.',
  'hobbies_label':'취미:', 'hobbies_value':'남 비판하기, 치료받기, 여자 밝히기.',
  'possession_label':'세상에서 가장 소중한 소유물:',
  'possession_value':'"최고의 자막 색상 선정" 부문 원더링 아이 영화상.',
  'film_history_label':'출연·제작 영화:',
  'film_history_value':'팅의 홍콩 액션 영화에는 줄거리라고는 전혀 없는 "쿵푸 영화: 쿵푸에 관한 영화", 7세기 전사왕 우 팅의 흥망성쇠를 그린 대서사극 "절규하는 주먹: 역사의 전설"이 있다. 우 팅은 모든 백성을 자신과 함께 묻으라는 명령을 내려 제국의 몰락을 자초한다. 또 우아한 만찬이 폭력과 뒤엎어진 그릇들로 끝나는 "부러진 지팡이가 아버지를 집에 붙잡아 두다"와, 귀신 들린 웍을 가진 요리사가 주인공인 아시아 서부극 "불발과 규율의 날개를 단 분노"도 있다.',
 },
 'candi':{
  'display_name':'캔디 롤',
  'age_label':'나이:', 'age_value':'22세.',
  'born_label':'출생:', 'born_value':'토끼띠.',
  'sign_label':'별자리:', 'sign_value':'물병자리.',
  'hobbies_label':'취미:', 'hobbies_value':'롤러스케이트 데이트, 친목 다지기, 요요 놀이.',
  'possession_label':'세상에서 가장 소중한 소유물:',
  'possession_value':'요요, 롤러스케이트, 작은 검은 수첩.',
  'film_history_label':'출연 영화:',
  'film_history_value':'캔디는 불과 다섯 살 때 "꼬마 태미와 마법의 버섯"에 주연으로 출연하며 배우 생활을 시작했다. 이 영화에서 태미(캔디)는 동네 히피의 정원에 우연히 발을 들인다. 최신 장편영화 "여대생 사교클럽 도살장"에서는 언제나 축축함을 유지하는 영문 모를 힘을 지닌 귀신 들린 티셔츠를 입은 룸메이트들이 귀신에 들린다. 이 작품은 제작 과정이 난항을 겪었고, 끝내 개봉되지 않았다. 캔디는 운동 및 자기계발 비디오에도 여러 편 출연했는데, 크게 성공한 "성질머리 피트니스: 분노 조절과 탄탄한 복근"도 그중 하나다.',
 }
}
QUESTIONS={
 'shao':{
  'hobbies_value':['Therapy는 구체적 치료 종류나 진단이 없어 치료받기로 넓게 옮겼다. Womanizing의 희화화된 어조는 사람 검토 대상이다.'],
  'possession_value':['상은 자막 전체나 번역의 우수성이 아니라 자막 색상 선정 부문이다. Wandering Eye는 원더링 아이라는 고유명 음차 후보이며 의도된 여성 편력 말장난은 확정하지 않았다.'],
  'film_history_label':['Film History를 감독 프로필에 맞게 옮긴 임시 라벨이다. 이 라벨만으로 네 작품의 출연 또는 제작 직무를 새로 단정하지 않도록 검토해야 한다.'],
  'film_history_value':['우 팅은 영화 속7세기 전사왕이며 감독 샤오 팅의 별명이나 명시된 배역이 아니다. 독립된 음차 후보로 표시한다.','영화 제목 네 개는 공식 한국어 표기가 없는 개별 번역 후보다. 실제 영화의 패러디라고 단정하거나 불어판에 추가된 부러진 팔을 옮기지 않았다.','사람을 산 채로 묻었다거나 이미 매장이 실행됐다고 단정하지 않는다. 명령과 제국 몰락의 인과를 유지했다.','이 초안은 논리 문단이며 한 물리 행으로 삽입하면 안 된다. 원문 영화 순서를 유지한 별도 줄 배치가 필요하다.']
 },
 'candi':{
  'hobbies_value':['Roller-dating은 롤러스케이트 데이트, schmoozing은 친목 다지기로 옮긴 후보다. 사교·수다·아첨의 어감 차이는 검토 대상이다.'],
  'possession_value':['Little black book의 관용적 연락처 의미는 가능하지만 내용이 명시되지 않아 작은 검은 수첩으로 두었다. 뜻풀이 후보는 별도 검토한다.'],
  'film_history_label':['후속 문단에는 영화뿐 아니라 운동·자기계발 비디오 출연도 있다. 원문 Film History 범위와 라벨의 자연스러움을 함께 검토한다.'],
  'film_history_value':['다섯 살은 배우 생활을 시작한 나이이며 현재 나이는22세다. 태미는 캔디의 배역이다.','마법의 버섯·히피 정원이라는 암시는 보존하되 섭취·중독·약물 사용을 새로 진술하지 않았다.','티셔츠를 입어 귀신에 들리는 룸메이트들은 영화 속 인물이며 배우의 실제 사건이 아니다. 영원히 축축한 힘과 미개봉 사실을 유지했다.','Hissyfitness의 hissy fit/fitness 결합을 성질머리 피트니스로 살린 의역 후보다. 공식 제목이 아니며 사람 검토가 필요하다.','캔디가 비디오에 출연했다는 원문을 지켰으며 감독 또는 제작자로 바꾸지 않았다.']
 }
}
def sha(b):return hashlib.sha256(b).hexdigest()

def main():
    br=(ROOT/BASE).read_bytes();cr=(ROOT/CONTEXT).read_bytes();nr=(ROOT/NAMES).read_bytes()
    if (sha(br),sha(cr),sha(nr))!=(BASE_SHA,CONTEXT_SHA,NAMES_SHA):raise ValueError('Pinned input changed')
    base=json.loads(br);ctx=json.loads(cr);names={e['id']:e['draft_text'] for e in json.loads(nr)['entries']}
    profiles={'shao':ctx['logical_units'],'candi':ctx['additional_profiles'][0]['logical_units']}
    asset_names={'shao':'specialcasttextang.inf','candi':'specialcasttextspa.inf'}
    assets={a['name']:a for a in base['assets']}
    planned=[];summaries=[]
    for actor,units in profiles.items():
        asset=assets[asset_names[actor]];raw=(ROOT/'extracted/jam/front_end_en'/asset['name']).read_bytes()
        if sha(raw)!=asset['sha256']:raise ValueError('Source asset changed')
        byrow={r['id']:r for r in asset['rows']};seen=set();entries=[]
        if len(units)!=13 or {u['context_unit_id'].split('/')[-1] for u in units}!=set(WORDING[actor]):raise ValueError('Logical scope changed')
        for unit in units:
            key=unit['context_unit_id'].split('/')[-1];text=WORDING[actor][key]
            if any(ord(c)<32 or c in '{}\\<>' for c in text):raise ValueError('Prose must not author controls or physical lines')
            text.encode('utf-16le')
            original=b''.join(bytes.fromhex(byrow[i]['raw_hex']) for i in unit['original_row_ids'])
            if original.hex()!=unit['raw_hex'] or sha(original)!=unit['raw_sha256']:raise ValueError('Protected row group mismatch')
            if seen.intersection(unit['original_row_ids']):raise ValueError('Overlapping reading unit')
            seen.update(unit['original_row_ids'])
            entries.append(dict(context_unit_id=unit['context_unit_id'],wording_id=f'bio-{actor}-draft-001:'+key,original_row_ids=unit['original_row_ids'],source_raw_sha256=unit['raw_sha256'],draft_prose=text,questions=QUESTIONS[actor].get(key,[]),target_physical_rows=None,layout_state='NOT_AUTHORED_OR_APPROVED'))
        if entries[0]['draft_prose']!=names['global_en:PLAYER_'+('ANG_WU' if actor=='shao' else 'SPANKY')]:raise ValueError('Current name draft differs')
        draft=dict(schema_version=1,draft_id=f'bio-{actor}-draft-001',purpose='complete_profile_prose_proposals_with_original_physical_row_links_not_reinsertion_input',source_baseline=BASE,source_baseline_sha256=BASE_SHA,source_asset=asset['name'],source_asset_sha256=asset['sha256'],source_context=CONTEXT,source_context_sha256=CONTEXT_SHA,name_draft=NAMES,name_draft_sha256=NAMES_SHA,entries=entries,logical_units=13,source_physical_rows=len(asset['rows']),physical_rows_selected_for_product_build=0,source_reflow_performed=False,source_controls_preserved_in_context=True,prose_contains_runtime_controls=False,consumer_followup='work/analysis/character_bio_consumer_001.json',independent_review='pending',human_approval=False,distribution_eligible=False,runtime_verified=False,selected_for_build=False,known_gates=['Raw original declarations, style controls, blank rows and exact CRLF are untouched.','Logical reading groups are not adopted runtime rows.','A separate renderer-aware target layout is required before insertion; no automatic wrapping assumed.','Film names, wordplay, narrator register and new role names are unapproved.'])
        dp=f'workspace/text/translation/bio_{actor}_draft_001.json';doc=f'docs/bio_{actor}_draft_001.md'
        data=(json.dumps(draft,ensure_ascii=False,indent=2)+'\n').encode('utf-8')
        md=['# '+('샤오 팅' if actor=='shao' else '캔디 롤')+' 소개문 초안001','','전체 소개문을13개 논리 단위로 번역한 미승인 초안입니다. 원본 물리 행을 바꾸거나 한 행으로 합쳐 삽입하지 않았습니다. 제목·라벨·본문의 글꼴과 물리 줄 배치는 별도 검증 단계입니다.','']
        for e in entries:md+=['## '+e['context_unit_id'].split('/')[-1],'',e['draft_prose']]+['- 검토: '+q for q in e['questions']]+['']
        md+=['정식 원문과 모든 기존 초안·폰트·ISO003은 변경하지 않았습니다. 실제 화면·스크롤·행 길이·전체 플레이는 미확인입니다. 이13개 논리 단위는 주 문자열 표의 고유 항목 수에 더하지 않습니다.','']
        planned.extend([(dp,data),(doc,'\n'.join(md).encode('utf-8'))]);summaries.append(dict(actor=actor,logical_units=13,original_physical_rows=len(asset['rows']),draft_sha256=sha(data)))
    if any((ROOT/path).exists() for path,_ in planned):raise FileExistsError('Use new versioned output')
    for path,data in planned:
        with (ROOT/path).open('xb') as f:f.write(data)
        if (ROOT/path).read_bytes()!=data:raise ValueError('Final readback')
    if (ROOT/BASE).read_bytes()!=br or (ROOT/CONTEXT).read_bytes()!=cr:raise ValueError('Input changed concurrently')
    print(json.dumps(summaries,ensure_ascii=False,indent=2))

if __name__=='__main__':main()
