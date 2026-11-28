"""Build tcheck_data.js for translation_check.html from workspace/text/translation/character_speech_draft_*.json.
Audio comes from this folder's audio/<id>.wav (built by build_review.py). Read-only on the drafts."""
import json, pathlib, sys
sys.stdout.reconfigure(encoding='utf-8', errors='backslashreplace')
O = pathlib.Path(__file__).resolve().parent
DRAFTS = sorted((O.parents[1] / 'workspace/text/translation').glob('character_speech_draft_*.json'))
NAMES = {'cap': '캡틴 원톤', 'chi': '손오공', 'cho': '촙', 'lam': '마스터 쇼-유', 'luc': '루시 캐논', 'mon': '스님',
         'nin': '닌자', 'spa': '캔디', 'ste': '샤오 팅', 'xui': '쉬탄'}


def main():
    recs, drafts = [], []
    for f in DRAFTS:
        d = json.loads(f.read_bytes()); drafts.append(d['draft_id'])
        for l in d['lines']:
            assert (O / 'audio' / (l['id'] + '.wav')).exists(), l['id']
            recs.append(dict(id=l['id'], who=NAMES.get(l['id'][:3], l['id'][:3]), en=l['en'], ko=l['ko'],
                             check=l.get('check', ''), draft=d['draft_id']))
    data = dict(drafts=drafts, count=len(recs), flagged=sum(1 for r in recs if r['check']), records=recs)
    (O / 'tcheck_data.js').write_text('window.TCHECK = ' + json.dumps(data, ensure_ascii=False) + ';\n', encoding='utf-8')
    print('records', len(recs), 'flagged', data['flagged'])


if __name__ == '__main__':
    main()
