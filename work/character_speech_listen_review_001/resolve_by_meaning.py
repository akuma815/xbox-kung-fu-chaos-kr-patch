"""2026-11-28 user decision: the remaining uncertain voice lines cannot be settled by listening, so each one is fixed
to the most plausible meaning (context, character voice, both ASR readings). Every remaining 'check' is resolved:
KO is replaced where listed below (reason kept in 'decision'), otherwise the current KO is confirmed as-is.
Idempotent. Writes the draft and exports/resolve_by_meaning_report.json."""
import json, pathlib, sys
sys.stdout.reconfigure(encoding='utf-8', errors='backslashreplace')
O = pathlib.Path(__file__).resolve().parent
DRAFT = O.parents[1] / 'workspace/text/translation/character_speech_draft_001.json'

FIX = {  # id: (new ko, chosen reading / reason)
    'cap_bat_statsc_09': ('세상에, 이 쫄쫄이 때문에 살이 다 쓸리네!', 'chefe/jiffy -> chafe(살이 쓸리다)로 판단'),
    'chi_cha_statsc_01': ('누가 감히 나를 넘어서겠느냐? 그런 불가능한 자는 아무도 없노라!', '나를 넘어설 자는 없다는 자랑으로 판단'),
    'cho_bat_statsc_03': ('나는 악취보다 강한 사무라이다!', 'BOOTIS는 뜻 불명이라 빼고 핵심 의미만'),
    'cho_bat_statsc_06': ('나는 빛의 속도로 움직인다!', 'soft drink는 뜻 불명이라 빼고 핵심 의미만'),
    'cho_bat_statsc_08': ('나도 기쁘다. 칼도 기쁘다!', 'medium.en의 Me happy now, sword too로 판단'),
    'cho_bat_statst_03': ('나 하나가 곧 우리 모두다!', '팀 승리 대사라 medium.en의 I am all of us alone으로 판단'),
    'cho_bat_statst_05': ('벌은 많아도 벌집은 하나다!', 'many bees, one hive(팀 단결 속담풍)로 판단'),
    'cho_cha_statsc_04': ('만족스러운 생각이 머릿속에 가득하다.', '앞부분이 잘린 문장. 뜻 위주로 다듬음'),
    'cho_cha_statst_04': ('우리가 저들에게 망신을 줬다!', 'We shamed them으로 판단'),
    'cho_shorttaunt_01': ('비열한 놈!', 'Despicable로 판단(촙의 Gloryless/Dishonor 계열 도발)'),
    'cho_shorttaunt_07': ('흐음... 골칫거리로군!', '앞은 신음, 뒤는 trouble로 판단'),
    'lam_bat_statst_05': ('우리는 지배하는 주먹에 쥐어진 창이라네!', 'IJAVINGA -> a javelin in a ruling fist로 판단'),
    'lam_cha_statst_03': ('눈먼 파리조차 우리의 승리를 내다본다네.', 'blind house flag -> blind housefly(눈먼 자도 안다)로 판단'),
    'lam_shorttaunt_06': ('자네가 이불에 지도를 그리게 해 주지!', 'I make you wet the bed often(겁줘서 오줌 싸게)으로 판단'),
    'luc_cha_statst_04': ('기분 끝내주네. 우린 맨날 이기거든!', 'mighty fine(fine/time 운)으로 판단'),
    'luc_sto_statsc_4star_02': ('빨리 뒈져, 애송이!', 'Get dead quick으로 판단'),
    'nin_shorttaunt_05': ('쥐어짜기 기술에 당했지!', 'Beaten by squeezing technique로 판단'),
    'nin_ui_bio': ('닌자는 아무 말도 하지 않는다, 아무것도. 벌새의 날갯짓처럼 가볍게, 속삭임처럼, 한 줄기 바람처럼. 나는 그림자의 그림자다. 그리고 닌자는 멋지다.', 'unlike hands of a hummingbird -> light like a hummingbird로 판단'),
    'spa_bat_statst_10': ('승자 마을에 온 걸 환영해! 주민은 바로 우리!', 'Welcome to Winnerville. Population: us로 판단'),
    'spa_longtaunt_01': ('빙글빙글 트위스트!', '회전 기술 외침(Dizzy yo-yo, Tornado 계열)으로 판단'),
    'ste_bat_statsc_02': ('나는 감독 겸 배우 겸 뭐시기 겸 거시기의 치명적인 조합이다!', 'PITA APA/CHICOLO 뜻 불명. 아무 직함이나 갖다 붙이는 자랑으로 처리'),
    'ste_bat_statst_09': ('저 굴욕적인 패배, 정말 아름답군!', 'dutiful -> beautiful 오용으로 판단'),
    'xui_bat_statsc_02': ('내 발차기는 허벅지에 가시 박힌 당나귀처럼 사납다!', 'donkeys with burrs on their thighs로 판단'),
    'xui_bat_statsc_04': ('날아오르는 독수리 날개처럼! 벌름거리는 내 콧구멍이 압도한다!', 'large-v3의 my nostrils flare dominates로 판단'),
    'xui_bat_statst_08': ('이야! 우린 유쾌하고도 무시무시하지!', 'Fun and Furious(영화 제목 패러디)로 판단'),
    'xui_longtaunt_01': ('이건 내 고생 몫, 가족 몫, 그리고 금붕어 몫이다!', 'troubles and family and goldfish로 판단'),
}


def main():
    d = json.loads(DRAFT.read_bytes())
    L = {l['id']: l for l in d['lines']}
    assert set(FIX) <= set(L)
    rep = dict(changed=[], confirmed=[])
    for l in d['lines']:
        if l['id'] in FIX:
            ko, why = FIX[l['id']]
            if l['ko'] != ko:
                l.setdefault('ko_draft1', l['ko'])
                l['ko'] = ko
            l['decision'] = '의미 기준 확정(2026-11-28): ' + why
            l.pop('check', None); rep['changed'].append(l['id'])
        elif l.get('check'):
            l['decision'] = '의미 기준 확정(2026-11-28), 현 번역 유지: ' + l.pop('check')
            rep['confirmed'].append(l['id'])
        assert '"' not in l['ko']
    d['revision3'] = dict(date='2026-11-28', rule='user cannot settle by listening -> fix each uncertain line to the most plausible meaning; all checks resolved')
    DRAFT.write_text(json.dumps(d, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    rep['counts'] = dict(changed=len(rep['changed']), confirmed=len(rep['confirmed']), check_left=sum(1 for l in d['lines'] if l.get('check')))
    (O / 'exports/resolve_by_meaning_report.json').write_text(json.dumps(rep, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print(rep['counts'])


if __name__ == '__main__':
    main()
