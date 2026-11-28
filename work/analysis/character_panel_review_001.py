"""Independent, file-only panel review. Creates only new JSON/MD review reports.

The per-entry language assessments are review judgments, not automated prose
selection. Recomposition is memory-only and the serializer is reproduced only
after independent parsing and raw-source validation.
"""
from pathlib import Path
import argparse
import hashlib
import json
import re
import runpy

ROOT = Path(__file__).resolve().parents[2]
SELF = 'work/analysis/character_panel_review_001.py'
JSON_OUT = 'work/analysis/character_panel_review_001.json'
MD_OUT = 'docs/character_panel_review_001.md'
PKG = 'work/character_panel_package_001'
AUTH = 'workspace/text/translation/character_panel_authored_001.json'
CTX = 'work/analysis/character_panel_context_001/context.json'
CAT = 'workspace/text/source/global_en_strings.json'
PINS = {
    AUTH: 'f0d2182e43371d890d5dc112812e64b2823d76ede89d09015699660a4b8c4751',
    CTX: 'e05f7da03405ed82e2023e747ad56323af640925a31b11ab41fb183866b53b40',
    CAT: '96b91e6ff7ed23badcce6ec275e83284fa0bd3517dae1e3662432cbdcc5ea149',
}
PACKAGE_PINS = {
    'draft.json': '34890b1d0200920b4cf82435cc10c73aa4abb11572bf3dc41a77b8128dbfa6b4',
    'context.json': '494a88659ed3eef73376d652f4778b8ed0c624b3a1ceb3c9883404a7becd7595',
    'README.md': '48909c136f40fc48b2cbedf43967ef6d2cb0d34024e43eb557b8b5e47559477c',
    'serialize_package.py': 'ca14a99d4dcc384eff7c3ed182fa5ee8073952cd02fb8d07ca1e3cc7d7c4f025',
    'test_package.py': 'd3173896d0e24c956cb49bc99f6a908f96378961d9409bb8e9ce0e81243ff854',
    'frozen_code.json': '3cdae2251b6ff1fcc382028afc9eaffb014dde4f2d3330768d9d2de30797c922',
}
FALSE_FLAGS = dict(human_approval=False, wording_approved=False,
    terminology_approved=False, presentation_approved=False,
    selected_for_build=False, selected_for_product_build=False,
    selected_for_development_build=False, selected_for_release_build=False,
    distribution_eligible=False, runtime_verified=False,
    glyph_coverage_verified=False, layout_verified=False)

# All assessments are individually authored by the independent reviewer.
# No alternate Korean output is selected or substituted.
ASSESSMENTS = [
('IDS_SC_TITLE_NAME',
 'Name/Nom/Name와 기존 전체 인명 표시 역할에 맞는다. 이름 자체나 식별자를 바꾸지 않는다.',
 '표제의 최종 표기와 화면 어조는 사람 검토 대상이다.'),
('IDS_SC_TITLE_STYLE',
 'Martial Art Style의 무술과 스타일 의미를 모두 남긴다. 실재 유파로 단정하지 않는다.',
 '무술 스타일이라는 혼용 어휘의 간결성·어조를 사람이 선택해야 한다. 원문 길이는 한국어 폭 제한이 아니다.'),
('IDS_SC_TITLE_SPECIAL',
 'Special Move의 역할과 한국어 매뉴얼 20~21쪽의 일반 필살기 용어에 부합한다.',
 '매뉴얼은 이 패널 표제의 정확한 현지화나 개별 18개 기술명을 보증하지 않는다. 패널 용례의 최종 용어 승인이 남는다.'),
('IDS_SC_LAM_STYLE',
 'Agile의 날렵함과 Panda의 동물 이미지를 보존한다. 기존 이름 마스터 쇼-유나 명상·정신 수양 약력과 충돌하지 않는다.',
 '비유적인 무술명으로서 말맛과 자연스러움은 미승인이다. 실제 판다권 유파 또는 특정 작품의 인용으로 확정할 근거는 없다.'),
('IDS_SC_LAM_SPECIAL',
 '불타는 구체의 복수성과 Righteousness의 도덕적 수식어를 남긴다. FR의 진리, DE의 불만 따라 구체를 지우지 않았다.',
 '정의라는 어휘와 구슬들의 거창하고 우스운 어감을 사람이 검토한다. 그림 속 구체의 개수·유도·피해량은 번역문이 보증하지 않는다.'),
('IDS_SC_NINJA_STYLE',
 'Studied를 학생 또는 공부의 뜻이 아니라 의도적으로 갈고닦은 침묵으로 옮겼다. FR étudié와 DE Einstudierte, 거울 앞 기술 연습 약력과 일치한다.',
 '훈련된 침묵이라는 은유의 최종 표현은 미승인이다. 침묵 효과나 기술 시전 조건을 뜻한다고 볼 증거는 없다.'),
('IDS_SC_NINJA_SPECIAL',
 '별은 매뉴얼 5쪽의 수리검 이미지로 뒷받침되는 무기 의미로 옮겼고, EN Invincible 수식어와 Destruction을 모두 남겼다. 플레이어가 무적이 된다고 쓰지 않았다.',
 '수리검이라는 구체화와 수식어 배열의 자연스러움을 검토해야 한다. 그림은 특정 애니메이션·공격 횟수·무적 상태 검증이 아니다.'),
('IDS_SC_CHOP_STYLE',
 'Iron Destiny의 강인한 금속 이미지와 운명을 보존한다. 철/강철의 문자적 차이는 이 비유적 명칭에서 확인된 사실 오류로 보지 않는다.',
 '강철의 수식어 강도와 최종 무술명 어조는 미승인이다. 실재 검술 유파로 바꾸거나 포스터 영화명을 끌어오지 않는다.'),
('IDS_SC_CHOP_SPECIAL',
 '날개, 포효, Youth의 세 성분을 남긴다. 젊음을 추상 개념으로 골랐으며 촙과 스틱스 중 누가 울거나 나는지 명시하지 않았다. 기존 약력의 부자 관계·50세와 2세는 유지한다.',
 'Youth가 젊음인가 어린 인물인가에 따라 농담이 달라질 수 있다. 현재 추상화가 의도된 아들 암시를 약화하는지는 확인되지 않았으므로 확정 오역이 아니라 지시 대상 선택으로 남긴다.'),
('IDS_SC_SPANKY_STYLE',
 '작은 고양이, 요람, 불굴의 의지라는 세 이미지를 남긴다. DE도 이를 지지한다. FR의 호랑이 용기는 EN과 달라 지배 근거로 쓰지 않았다. 캔디의 요요 약력을 아기 고양이의 실제 존재로 바꾸지 않는다.',
 '반복되는 의와 추상적인 불굴의 요람은 한국어가 뻣뻣하다. Cat\'s cradle/실뜨기/요요 연상은 가능한 언어유희이나 확정되지 않았다. 뜻을 고치는 자동 교정과 별개로 사람이 리듬·유머 손실을 결정해야 한다.'),
('IDS_SC_SPANKY_SPECIAL',
 'Pink와 회전하는 폭풍 이미지를 남긴다. 회오리는 자연스러운 기술명 후보이며 스케이트·요요 캐릭터를 유지한다.',
 'Tornado보다 회오리의 범위가 넓다는 어휘 차이와 분홍빛의 어조를 검토한다. 실제 회전 동작·토네이도 소환을 검증한 이름은 아니다.'),
('IDS_SC_LUCY_STYLE',
 'EN/FR/DE에 같은 Busta Chop을 음차한다. 버스타 촙 전체가 루시의 무술 스타일이며 별도 배우 촙 & 스틱스를 지칭한다는 주장을 하지 않는다.',
 'Bust a chop 또는 음악계 이름 패러디가 존재할 가능성과 음차로 잃는 유머를 검토해야 한다. Busta Rhymes와의 대응은 미확인이다. 촙이라는 겹치는 음절만으로 인물 혼동을 확정하지 않는다.'),
('IDS_SC_LUCY_SPECIAL',
 'Mowdown의 쓸어버림과 Sound의 소리·음악 어감을 싹쓸이 사운드로 남긴다. 루시의 산탄총·강경한 액션 인물 약력과 충돌하지 않는다.',
 'Motown Sound의 패러디 가능성은 미확인이다. 음차/의역으로 라임이나 문화적 인용이 약해질 수 있으나 확인된 의미 오류로 단정하지 않는다. 음파 공격이라는 기전을 추가하지 않는다.'),
('IDS_SC_MONKEY_STYLE',
 'Mad, Monkey, Kung Fu의 거친 원숭이 무술 이미지를 보존한다. 기존 공식 매뉴얼 기반 이름 손오공을 원숭이로 대체한 인명 번역이 아니라 스타일 이름이다.',
 '광란의 강도와 원숭이의 인물 연상을 사람이 검토한다. 손오공 이름만으로 실제 신화의 무공·설정을 새로 도입하지 않는다.'),
('IDS_SC_MONKEY_SPECIAL',
 'Thunderbolt와 Immortality를 불사의 벼락으로 옮겼다. 약력은 손오공이 벌로 불사신이 되었음을 설명하므로 인물과의 연결은 있으나 기술이 불사 버프를 준다는 주장은 없다.',
 '불사라는 기술명 수식어와 벼락의 어감을 승인해야 한다. 지속시간·공격 방식·불사 효과는 미검증이다.'),
('IDS_SC_CAPTAIN_STYLE',
 'Los Carnes Muertos의 비표준 스페인어를 음차하여 남긴다. 문법적 성 일치를 고치거나 실재 레슬링 유파라고 만들지 않았다. 원톤의 음식·레슬링 약력과 모순되지 않는다.',
 '죽은 고기/곤죽 위협/음식 농담이 한국어 독자에게 전달되지 않는 손실은 사람 선택 대상이다. 이 음차를 의미가 완전히 전달된 번역이라고 승인할 수 없으며, 원문의 비문이 의도적인지도 미확인이다.'),
('IDS_SC_CAPTAIIN_SPECIAL',
 'Shadow, Shaking, Rump의 그림자·흔들림·엉덩이를 모두 남긴다. FR croupe와 DE Hinterteil도 신체 부위를 뒷받침한다. 구조 키 CAPTAIIN의 오타를 보존한다.',
 '우스꽝스러운 거창함과 흔들리는 엉덩이의 어감을 검토한다. 실제 엉덩방아 공격·그림자 소환·착지 효과는 미검증이다.'),
('IDS_SC_XUI_STYLE',
 'Vengeful와 Charity/mercy의 모순을 복수심 어린 자비로 남긴다. FR charité와 DE Barmherzigkeit가 자비 해석을 뒷받침한다. Charity라는 인물을 만들지 않았으며 기존 복수 동기와 맞는다.',
 '자선보다 자비를 택한 어감과 역설의 강도는 사람이 결정해야 한다. 모순을 순수한 복수로 단순화하지 않는다.'),
('IDS_SC_XUI_SPECIAL',
 '복수, 광적 열의, 복수의 칼날을 유지한다. 매뉴얼에 칼날 부채가 그려져 있고 약력에 복수 동기가 있지만, fanatical 안의 fan 언어유희를 확정하거나 새 한국어 농담을 덧붙이지 않았다.',
 '부채/열성 팬 말장난이 실제 의도인지, 직역이 유머를 얼마나 잃는지 미결정이다. 약력의 Her fans 모호성과 별도로 판단하며 칼날 개수·투척 효과를 확정하지 않는다.'),
('IDS_SC_SHAO_STYLE',
 '거품 문 입과 휘젓는 팔이라는 희극적 신체 묘사를 남긴다. 샤오 팅 감독의 과장된 인물상을 유지하며 다른 Ang Wu 인물이나 의학적 진단을 만들지 않는다.',
 '휘젓기의 동작 강도가 Flailing의 마구 휘두름을 충분히 살리는지, 목록형 말맛이 기술명에 맞는지는 사람 어조 판단이다. FR의 다른 입 묘사로 EN을 대체하지 않는다.'),
('IDS_SC_SHAO_SPECIAL',
 'Ego의 자만·자기 중요성을 자뻑으로, Blast의 폭발 이미지를 폭발로 옮긴다. 영혼·초능력 또는 검증된 광역 공격으로 바꾸지 않았다.',
 '자뻑은 강한 현대 구어이므로 다른 거창한 기술명 및 건조한 제3자 약력과의 어조 균형을 사람이 승인해야 한다. 의미 오류로 자동 정정할 항목은 아니지만 최종 목소리 선택은 남는다.'),
]

def digest(raw):
    return hashlib.sha256(raw).hexdigest()

def encoded(obj):
    return (json.dumps(obj, ensure_ascii=False, indent=2, allow_nan=False) + '\n').encode('utf-8')

def require(ok, message):
    if not ok:
        raise ValueError(message)

def parse_independently(raw):
    require(raw[:2] == b'\xff\xfe', 'UTF-16LE BOM changed')
    text = raw[2:].decode('utf-16le')
    parts = text.split('\r\n')
    require(parts[0] == '[strings]' and parts[-1] == '', 'Header/trailer changed')
    rows = []
    offset = 2 + len((parts[0] + '\r\n').encode('utf-16le'))
    for content in parts[1:-1]:
        require('\r' not in content and '\n' not in content, 'Unexpected physical row break')
        left, delim, rest = content.partition('=')
        require(delim == '=' and re.fullmatch(r'[A-Za-z0-9_]+', left.strip()), 'Invalid key')
        first, last = rest.find('"'), rest.rfind('"')
        require(first >= 0 and last > first and not rest[last + 1:].strip(), 'Quote framing changed')
        prefix = left + '=' + rest[:first + 1]
        suffix = rest[last:] + '\r\n'
        line = content + '\r\n'
        rows.append(dict(key=left.strip(), prefix=prefix, raw_value=rest[first + 1:last],
                         suffix=suffix, line_offset=offset, line_size=len(line.encode('utf-16le')),
                         raw_line_hex=line.encode('utf-16le').hex()))
        offset += len(line.encode('utf-16le'))
    require(offset == len(raw), 'Full input not consumed')
    require(len({r['key'] for r in rows}) == len(rows), 'Duplicate keys')
    return rows

def build():
    input_bindings = {}
    def read(path, expected=None, size=None):
        raw = (ROOT / path).read_bytes()
        sha = digest(raw)
        require(expected is None or sha == expected, 'Input hash mismatch: ' + path)
        require(size is None or len(raw) == size, 'Input size mismatch: ' + path)
        require(path not in input_bindings or input_bindings[path]['sha256'] == sha, 'Input changed during review')
        input_bindings[path] = dict(path=path, sha256=sha, size=len(raw))
        return raw
    def load(path, expected=None):
        return json.loads(read(path, expected))
    a, c, cat = [load(p, PINS[p]) for p in (AUTH, CTX, CAT)]
    require(len(a['entries']) == 21 and len(c['whole_units']) == 9, 'Scope changed')
    require([e['id'] for e in a['entries']] == ['global_en:' + s[0] for s in ASSESSMENTS], 'Assessment scope/order changed')
    for item in c['inputs']:
        read(item['path'], item['sha256'], item['size'])
    require(len(c['inputs']) == 93, 'Context dependency count changed')
    raw_by_language = {l:read(f'extracted/jam/global_{l}/strings.inf') for l in ('en','fr','de')}
    source_by_id = {r['id']:r for r in c['source_records']}
    for record in c['source_records']:
        for lang, r in record['languages'].items():
            b = raw_by_language[lang][r['line_offset']:r['line_offset']+r['line_size']]
            require(b.hex() == r['raw_line_hex'] and digest(b) == r['raw_line_sha256'], 'Panel source raw mismatch')
            require(b.decode('utf-16le') == r['prefix'] + r['raw_value'] + r['suffix'], 'Panel source decode mismatch')
            v = r['raw_value'].encode('utf-16le')
            require(v.hex() == r['value_utf16le_hex'] and digest(v) == r['value_utf16le_sha256'], 'Value hash mismatch')
            f = r['source_file']; group = read('extracted/disc/' + f['container'], f['container_sha256'])
            require(group[f['container_offset']:f['container_offset']+f['size']] == raw_by_language[lang], 'Container bytes mismatch')
    for u in c['whole_units']:
        for lang,r in u['name_source_by_language'].items():
            require(raw_by_language[lang][r['line_offset']:r['line_offset']+r['line_size']].hex() == r['raw_line_hex'], 'Name raw mismatch')
    for bio in c['existing_context']['biographies'].values():
        for lang,r in bio['source_by_language'].items():
            f=r['source']; require(read(f['path'],f['sha256'],f['size']).hex()==r['raw_hex'], 'Complete bio mismatch')
        for field in ('draft','review'):
            r=bio[field]; f=r['reference']
            require(load(f['path'],f['sha256'])==r['artifact'], 'Embedded bio draft/review differs')
    for styles in c['font_styles'].values():
        for s in styles.values():
            raw=read(s['source']['path'],s['source']['sha256']); b=raw[s['byte_offset']:s['byte_offset']+len(bytes.fromhex(s['raw_hex']))]
            require(b.hex()==s['raw_hex'] and digest(b)==s['sha256'], 'Style bytes mismatch')
    xbe=read('extracted/disc/default.xbe',c['xbe']['source_sha256'])
    xbe_rows=[c['xbe'][k] for k in ('actor_table','label_table','panel_x_offset_table','cursor_vtable')]+c['xbe']['instruction_evidence']
    for r in xbe_rows:
        b=xbe[r['file_offset']:r['file_offset']+len(bytes.fromhex(r['raw_hex']))]
        require(b.hex()==r['raw_hex'] and digest(b)==r['sha256'], 'XBE slice mismatch')
    original=raw_by_language['en']; parsed=parse_independently(original)
    require(len(parsed)==len(cat['records'])==cat['record_count']==1115, 'Original denominator changed')
    for actual, baseline in zip(parsed,cat['records']):
        require(all(actual[k]==baseline[k] for k in actual), 'Independent baseline parse differs')
        require(baseline['id']=='global_en:'+actual['key'], 'Stable ID differs')
    noop=original[:24]+b''.join(bytes.fromhex(r['raw_line_hex']) for r in parsed)
    require(noop==original, 'Independent no-op differs')
    targets={e['id'].split(':',1)[1]:e['draft_text'] for e in a['entries']}
    candidate=bytearray(original[:24])
    for row in parsed:
        if row['key'] in targets:
            value=targets[row['key']]
            prefix='<0.9>' if row['raw_value'].startswith('<0.9>') else ''
            require(value.startswith(prefix), 'Protected prefix absent')
            body=value[len(prefix):]
            require(body and not any(ch in body for ch in '<>{}\\\r\n\x00"%'), 'New control/quote markup')
            require(value.count('<0.9>')==(1 if prefix else 0), 'Protected prefix count changed')
            candidate.extend((row['prefix']+value+row['suffix']).encode('utf-16le'))
        else:
            candidate.extend(bytes.fromhex(row['raw_line_hex']))
    candidate=bytes(candidate); reparsed=parse_independently(candidate)
    require(len(reparsed)==1115, 'Candidate denominator changed')
    unchanged=0; changed=[]
    for before,after in zip(parsed,reparsed):
        require(all(before[k]==after[k] for k in ('key','prefix','suffix')), 'Source order or framing changed')
        if before['key'] in targets:
            require(after['raw_value']==targets[before['key']], 'Candidate prose changed')
            changed.append('global_en:'+before['key'])
        else:
            require(before['raw_line_hex']==after['raw_line_hex'], 'Unselected raw record changed'); unchanged+=1
    require(len(changed)==21 and unchanged==1094, 'Selected/untouched denominator changed')
    require(sum(t.startswith('<0.9>') for t in targets.values())==18, 'Control count changed')
    require('IDS_SC_CAPTAIIN_SPECIAL' in targets and 'IDS_SC_CAPTAIN_SPECIAL' not in targets, 'CAPTAIIN normalized')
    require(len(candidate)==166480 and digest(candidate)=='b70e2d9aa7cd2b982c77eb64af22d9777749438aedb4e2dab94fa424a405e04c', 'Memory candidate changed')

    # Exact immutable package binding and distinct serializer reproduction.
    package_files=('serialize_package.py','test_package.py','frozen_code.json','draft.json','context.json','README.md')
    package_binding=[]
    for name in package_files:
        path=PKG+'/'+name;read(path,PACKAGE_PINS[name]);package_binding.append(input_bindings[path])
    package=load(PKG+'/context.json');draft=load(PKG+'/draft.json');freeze=load(PKG+'/frozen_code.json')
    require(package['exact_source_context']==c and package['exact_authored_input']==a, 'Embedded complete context/authoring differs')
    require(draft['entries']==a['entries'] and draft['notes']==a['notes'], 'Serialized prose/notes changed')
    require(package['draft_sha256']==input_bindings[PKG+'/draft.json']['sha256'], 'Draft binding differs')
    for path,sha in package['input_sha256'].items():read(path,sha)
    for path,sha in freeze['files'].items():read(path,sha)
    for obj in (package,draft):
        require(all(obj[k] is False for k in FALSE_FLAGS if k in obj), 'Package approval/build claim changed')
    require(package['mechanical_checks']['simulation_sha256']==digest(candidate), 'Package memory result differs from independent parse')
    require(package['mechanical_checks']['untouched_source_records']==unchanged, 'Untouched comparison differs')
    mod=runpy.run_path(str(ROOT/PKG/'serialize_package.py'),run_name='independent_review_serializer_reproduction')
    outputs,checks=mod['build']();mod['check_existing'](outputs)
    require(len(outputs)==3, 'Reproduction output set changed')

    entries=[]
    for draft_entry,assessment in zip(a['entries'],ASSESSMENTS):
        key,meaning,pending=assessment;src=source_by_id[draft_entry['id']]
        entries.append(dict(id=draft_entry['id'],wording_id='character-panel-draft-001:'+draft_entry['id'],
            draft_text=draft_entry['draft_text'],source_text={l:r['raw_value'] for l,r in src['languages'].items()},
            source_line_sha256={l:r['raw_line_sha256'] for l,r in src['languages'].items()},
            reviewed_as='shared_label' if key.startswith('IDS_SC_TITLE_') else 'whole_actor_panel_detail',
            assessment_ko=meaning,pending_human_judgment_ko=pending,
            confirmed_meaning_error=False,mechanical_check='PASS',
            review_result='no_confirmed_meaning_error_identified_with_human_judgment_pending',
            draft_modified=False,**FALSE_FLAGS))
    units=[]
    for u in c['whole_units']:
        bio=c['existing_context']['biographies'][u['biography_link']]
        units.append(dict(unit_id=u['unit_id'],actor_index=u['actor_index'],consumption_order=u['consumption_order'],
            existing_full_name_draft=u['existing_name_draft']['draft_text'],
            existing_short_name_draft=u['existing_short_name_draft']['draft_text'],
            biography_draft_binding=bio['draft']['reference'],biography_review_binding=bio['review']['reference'],
            complete_english_biography_read=True,complete_korean_biography_draft_read=True,
            source_panel_languages_compared=['en','fr','de'],name_or_bio_prose_changed=False,
            current_panel_wording_conflicts_with_established_character_relationship=False,
            existing_unapproved_bio_decisions_remain_separate=True,**FALSE_FLAGS))
    read(SELF)
    result=dict(schema_version=1,review_id='character-panel-review-001',
        scope='Independent review of exact 21 panel drafts as nine complete actor units and three shared labels',
        state='needs_human_review',independent_review_completed=True,
        reviewer_independence='Reviewer did not author, select or modify the Korean draft wording or package serializer.',
        review_method=['Read all 21 exact EN/FR/DE panel strings and nine complete name/style/special units.',
            'Read all nine complete raw English biographies and current Korean biography drafts; retain existing name decisions and separate pending bio judgments.',
            'Visually inspected local Korean manual scans of printed pages 2-11 and 20-21 without any game/UI/window/input action.',
            'Independently parsed original UTF-16LE INF using equals/quote boundaries, checked raw source and containers, recomposed only in memory, and reparsed all 1115 records.',
            'Compared all package files and frozen code hashes, then reproduced all three serializer outputs byte-for-byte in memory.'],
        summary=dict(reviewed_records=21,complete_actor_units=9,shared_labels=3,confirmed_new_meaning_errors=0,
            mechanical_violations=0,prose_edits=0,all_records_require_human_wording_review=True),
        package_binding=package_binding,authored_binding=input_bindings[AUTH],context_binding=input_bindings[CTX],
        source_baseline_binding=input_bindings[CAT],review_script_binding=input_bindings[SELF],
        mechanical_verification=dict(status='PASS',source_context_input_hashes_checked=93,
            original_records=1115,memory_candidate_records=1115,selected_records=21,untouched_records=1094,
            multilingual_panel_raw_records=63,multilingual_name_raw_records=27,complete_biography_raw_assets=27,
            font_style_slices=9,xbe_evidence_slices=27,xbe_verification_scope='Raw byte slices checked, not new disassembly or runtime proof',
            no_op_exact_roundtrip=True,keys_order_prefixes_suffixes_preserved=True,protected_prefixes=18,
            captaiin_key_preserved=True,simulation_size=len(candidate),simulation_sha256=digest(candidate),
            candidate_inf_written=False,serializer_byte_exact_reproduction=True,serializer_reproduced_files=3),
        entries=entries,whole_units=units,
        manual_evidence=dict(source_url=c['manual']['source_url'],pdf_sha256=c['manual']['pdf_sha256'],
            inspected_printed_pages=[2,3,4,5,6,7,8,9,10,11,20,21],
            scope='Cast names, depicted objects and generic 필살기 only; no inspected poster title is treated as an individual panel technique translation.',
            limitations='Archival reproduction; exact revision equivalence and individual technique names not established. Still artwork does not prove target-runtime animation, count, damage or buffs.'),
        unresolved_semantic_decisions=[
            'Youth abstractness versus a young-person allusion, without assigning a verified actor attack.',
            'Kitten/cradle/fortitude naturalness and possible cat\'s-cradle or yo-yo wordplay.',
            'Busta Chop phonetic treatment and unconfirmed music/name reference; distinct from actor Chop.',
            'Mowdown sound joke and unconfirmed Motown allusion.',
            'Nonstandard Spanish phonetics versus dead-meat/food/wrestling joke accessibility.',
            'Monkey animal-style image alongside the manual-based 손오공 name.',
            'Revenge/charity contrast and possible fanatical/hand-fan/admirer wordplay.',
            'Pompous technique style, repeated possessive wording, physical-comedy intensity and 자뻑 register.',
            'Final generic labels and all individual wording remain unapproved even where no substantive ambiguity was found.'],
        consumer_boundary=dict(font='FONT_ORNATE',style_indices=[34,35,36],source_scales=[0.55,0.8,0.6],
            detail_prefix_scale_multiplier=0.9,source_initial_rectangle=[0,0,640,480],
            source_placement='Six positioned text objects with fixed offsets; stored cursor texture width 512 is not a proven text-width limit.',
            observed_source_usage_is_not_capacity=True,korean_safe_width_established=False,
            no_automatic_word_wrap_or_shrink_claim=True,
            pending=['Korean ORNATE glyph coverage and measured fit','Overlap, clipping, transitions and all relevant lock/selection states','Human layout/wording decisions','Target-runtime behavior and visual QA']),
        preservation=dict(canonical_modified=False,old_prose_modified=False,source_context_modified=False,
            immutable_package_modified=False,readme_status_modified=False,game_assets_modified=False,iso_modified=False,
            ui_emulator_process_window_focus_input_actions=False),
        current_input_bindings=list(input_bindings.values()),
        reproduction=dict(commands=['python -B work/analysis/character_panel_review_001.py --check',
            'python -B work/character_panel_package_001/serialize_package.py --check',
            'python -B work/character_panel_package_001/test_package.py'],
            meaning='Reproducing reports preserves recorded semantic judgments; it is not an automated new semantic review.'),
        **FALSE_FLAGS)
    for path,record in input_bindings.items():require(digest((ROOT/path).read_bytes())==record['sha256'],'Input changed before final report: '+path)
    md=['# Character panel independent review 001','',
        '21개 문구(공통 표제 3개, 9명분 무술/필살기 18개)를 완전한 인물 단위로 검토했다. 확인된 새 의미 오류나 구조 위반은 없었다. 모든 문구·말장난·어조는 사람의 승인을 기다리며, 이 결과는 빌드/배포/화면 표시 승인이 아니다.','',
        '## 검증 결과','',
        '- 원문 1115개 전체 독립 파싱 및 메모리 재구성·재파싱. 선택 21개 외 1094개 원문 행 바이트 불변.',
        '- 18개 `<0.9>` 접두와 `CAPTAIIN` 키 보존. 새 INF/게임 자산/ISO는 만들지 않았다.',
        '- EN/FR/DE 패널 63개와 이름 27개 원시 행, 약력 27개 원시 자산, 문맥 입력 93개 확인.',
        '- 실제 ORNATE 스타일 9개와 XBE 증거 27개 바이트 조각 확인. 독립 역어셈블리나 실행 검증을 했다는 뜻은 아니다.',
        '- 고정 패키지의 초안/문맥/README 3개를 메모리에서 재생성하여 바이트 일치를 확인.',
        '- 한국어 매뉴얼의 포스터와 필살기 설명을 직접 보았지만, 영화 포스터 제목을 개별 기술 번역으로 채택하지 않았다.','',
        '## 정확한 검토 대상','']
    for item in package_binding:md.append('- '+item['path']+'\n  - SHA-256: '+item['sha256'])
    md+=['','- 작성본 SHA-256: '+PINS[AUTH],'- 원문 문맥 SHA-256: '+PINS[CTX],
        '- 메모리 재구성 SHA-256: '+digest(candidate),'','## 21개 개별 검토','']
    for e in entries:
        md.extend(['### '+e['id'],'','- EN: '+e['source_text']['en'],'- KR 초안: '+e['draft_text'],
            '- 검토: '+e['assessment_ko'],'- 미승인 판단: '+e['pending_human_judgment_ko'],''])
    md+=['## 표시·출시 경계','',
        '실제 스타일은 ORNATE 34/35/36이며 원문 스케일은 0.55/0.8/0.6, 상세 문구 접두는 0.9배다. 초기 텍스트 사각형 640×480과 고정 배치가 확인된 것과 한국어 안전 폭·가독성이 입증된 것은 다르다. 512픽셀 커서 텍스처를 글자 폭 한도로 쓰지 않는다. 글리프 공급, 겹침·잘림, 선택 상태·전환, 실제 화면 검증이 남는다.','',
        '독립 검토 완료만 참이다. 사람 승인, 용어/문구/레이아웃 승인, 빌드 선택, 실행 검증, 배포 적격은 모두 거짓이다. 기술명은 실제 공격 횟수·유도·피해·버프·애니메이션을 보증하지 않는다.','',
        '이 검토는 기존 번역·정본·이전 결과물·프로젝트 README/STATUS·게임 자산·ISO를 바꾸지 않았다. UI·에뮬레이터·창·포커스·입력 조작을 하지 않았다.','',
        '## 재현','',*result['reproduction']['commands'],'',result['reproduction']['meaning'],'']
    return {ROOT/JSON_OUT:encoded(result),ROOT/MD_OUT:'\n'.join(md).encode('utf-8')},result['summary']

if __name__=='__main__':
    parser=argparse.ArgumentParser();group=parser.add_mutually_exclusive_group()
    group.add_argument('--write',action='store_true');group.add_argument('--check',action='store_true');args=parser.parse_args()
    outputs,summary=build()
    if args.write:
        require(not any(p.exists() for p in outputs),'Refusing to overwrite existing review')
        for path,raw in outputs.items():
            with path.open('xb') as f:f.write(raw)
            require(path.read_bytes()==raw,'Review readback differs')
    if args.check:
        for path,raw in outputs.items():require(path.read_bytes()==raw,'Review reproduction differs: '+str(path))
    print(json.dumps(dict(summary=summary,artifacts={str(p.relative_to(ROOT)):digest(raw) for p,raw in outputs.items()},byte_exact_review_reproduction=args.check),ensure_ascii=False,indent=2))
