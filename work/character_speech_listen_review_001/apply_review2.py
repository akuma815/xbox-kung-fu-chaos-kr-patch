"""Apply the user's 'review candidates round 2' (window.KFC_REVIEW_SUGGESTIONS embedded in translation_check.html,
edited by the user on 2026-11-16) and the user's translation-check export to character_speech_draft_001.json.

Rules
  * adopt a candidate when it is ONE Korean line consistent with the user-confirmed English (punctuation normalised to the
    SIMPLE font: curly quotes -> ', ellipsis char -> ..., Hanja/parenthesised Hanja removed);
  * do NOT adopt when the candidate contradicts the confirmed English, offers 'A면 ... / B면 ...' alternatives, or is a hold;
    those keep the current Korean and get a check note '재청취 필요' so they stay listed on the check page;
  * explicit user edits from exports/character_translation_check_*.json always win.
Idempotent: re-running yields the same draft. Writes draft + exports/review2_apply_report.json.
"""
import json, re, pathlib, sys
sys.stdout.reconfigure(encoding='utf-8', errors='backslashreplace')
O = pathlib.Path(__file__).resolve().parent
DRAFT = O.parents[1] / 'workspace/text/translation/character_speech_draft_001.json'

# candidate conflicts with the confirmed English, gives alternatives, or is a hold -> listening needed, keep current ko
NOT_ADOPT = {
    'cho_shorttaunt_01': '확정 원문은 Pickle Bull, 후보는 Despicable(비열한 놈!) 기준',
    'spa_bat_statst_10': '확정 원문은 Winterville, 후보는 Winnerville(승자 마을, 주민은 우리) 기준',
    'luc_sto_statsc_4star_02': '확정 원문은 Get that quick, 후보는 Get dead quick(빨리 뒈져) 기준',
    'luc_cha_statst_04': '확정 원문은 modified, 후보(기분 끝내주네)는 mighty fine 기준',
    'cho_bat_statsc_08': '확정 원문은 Happy now, so too-, 후보는 sword too(칼도 기쁘다) 기준',
    'ste_bat_statst_09': 'dutiful/beautiful 두 갈래안',
    'ste_bat_statsc_02': 'PITA APA/CHICOLO 뜻 확인 전 교체 금지(후보: 주먹잡이 겸 기둥서방)',
    'xui_bat_statst_08': 'Fun and Furious/fun in funerals 두 갈래안',
    'cho_shorttaunt_07': '보류(비언어 발성일 수 있음)',
    'nin_bat_statsc_05': '후보의 닌자경(忍者境)은 한자를 써서 자막 글꼴에 없음. 기존 닌자 황홀경 유지',
}
# alternatives where the confirmed English picks one branch
PICK = {
    'chi_shorttaunt_02': '네 선물이다!',          # confirmed PRESENT FOR YOU!
    'cho_bat_statst_06': '구이판은 우리가 접수했다!',  # confirmed We rule roasts!
}
# kinds whose adopted text still depends on re-listening -> keep a check note
CONDITIONAL = ('재확인', '조건부', '재청취', '해석 후보')


def norm(s):
    s = s.replace('‘', "'").replace('’', "'").replace('“', "'").replace('”', "'")
    s = s.replace('…', '...').replace('–', '-').replace('—', '-')
    s = re.sub(r'\([一-鿿]+\)', '', s)
    return s


def main():
    html = (O / 'translation_check.html').read_text(encoding='utf-8')
    m = re.search(r'window\.KFC_REVIEW_SUGGESTIONS = (\[.*?\]);\n', html, re.S)
    sugg = {x['id']: x for x in json.loads(m.group(1))}
    user = {}
    for f in sorted((O / 'exports').glob('character_translation_check_*.json')):
        for r in json.loads(f.read_bytes())['records']:
            if r['status'] in ('edit', 'ok'):
                user[r['id']] = dict(ko=r['ko'], src=f.name)
    d = json.loads(DRAFT.read_bytes())
    lines = {l['id']: l for l in d['lines']}
    assert set(sugg) <= set(lines) and set(user) <= set(lines)
    rep = dict(adopted=[], adopted_conditional=[], not_adopted=[], user_edit=[], unchanged_same=[])
    for i, x in sugg.items():
        l = lines[i]
        if i in user:
            continue
        if i in NOT_ADOPT:
            l['check'] = '재청취 필요: ' + NOT_ADOPT[i] + '. 후보: ' + norm(x['ko_candidate'])
            l.pop('review2', None)
            rep['not_adopted'].append(i); continue
        ko = norm(PICK.get(i, x['ko_candidate']))
        assert '/' not in ko and '보류' not in ko, (i, ko)
        if ko == l['ko'] and 'review2' not in l:
            rep['unchanged_same'].append(i)
        l.setdefault('ko_draft1', l['ko']) if ko != l['ko'] else None
        l['ko'] = ko; l['review2'] = x['kind']
        if any(k in x['kind'] for k in CONDITIONAL) or i in PICK:
            l['check'] = '검토 후보 2차 반영(조건부): ' + x['note']
            rep['adopted_conditional'].append(i)
        else:
            l.pop('check', None)
            rep['adopted'].append(i)
    for i, u in user.items():
        l = lines[i]
        if l['ko'] != u['ko']:
            l.setdefault('ko_draft1', l['ko'])
        l['ko'] = norm(u['ko']); l['review2'] = '사용자 직접 수정 (' + u['src'] + ')'; l.pop('check', None)
        rep['user_edit'].append(i)
    for l in d['lines']:
        assert '"' not in l['ko'], l['id']
    d['revision'] = dict(round=2, date='2026-11-16', source='translation_check.html KFC_REVIEW_SUGGESTIONS (user-edited) + exports/character_translation_check_*.json',
                         rule='adopt single-line candidates consistent with confirmed English; conflicts/alternatives/holds -> 재청취 필요')
    DRAFT.write_text(json.dumps(d, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    rep['counts'] = {k: len(v) for k, v in rep.items() if isinstance(v, list)}
    rep['check_total'] = sum(1 for l in d['lines'] if l.get('check'))
    (O / 'exports/review2_apply_report.json').write_text(json.dumps(rep, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print(json.dumps(rep['counts'], ensure_ascii=False), 'check_total', rep['check_total'])


if __name__ == '__main__':
    main()
