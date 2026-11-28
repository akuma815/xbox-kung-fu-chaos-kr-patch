"""Build the local listening-review page data for character / monk speech (everything except ang_*).

Same page and rules as work/director_speech_listen_review_001 (copied index.html with its own localStorage key,
export schema and file names). Inputs (read-only):
  work/character_speech_asr_001/items.json, transcripts.json, audio/*_source.wav
  newest exports/character_speech_review_*.json (if any)  -> user decisions in the baseline
  workspace/text/translation/character_speech_draft_*.json (if any) -> Korean drafts shown on the page
Outputs (this folder): audio/<id>.wav (22050 Hz PCM), data.js
"""
import json, pathlib, re, sys
sys.stdout.reconfigure(encoding='utf-8', errors='backslashreplace')
O = pathlib.Path(__file__).resolve().parent
W = O.parent
sys.path.insert(0, str(W / 'director_speech_listen_review_001'))
from build_review import sha, decode, caps, REPEAT   # same decoder and auto-confirm helpers
ASR = W / 'character_speech_asr_001'
TRANSLATIONS = sorted((W.parent / 'workspace/text/translation').glob('character_speech_draft_*.json'))
EXPORTS = sorted((O / 'exports').glob('character_speech_review_*.json'))


def drafts():
    out = {}
    for f in TRANSLATIONS:
        d = json.loads(f.read_bytes())
        for l in d['lines']:
            out.setdefault(l['id'], []).insert(0, dict(record=d['draft_id'], source=f.name, korean=[l['ko']], state=d['state']))
    return out


def make_baseline(recs):
    user = {}
    if EXPORTS:
        user = {r['id']: r for r in json.loads(EXPORTS[-1].read_bytes())['records'] if r['status'] != 'todo'}
    base = {i: dict(text=r['confirmed_english'], source=r['source'], memo=r['memo'], status=r['status'], t=r['updated']) for i, r in user.items()}
    n = 0
    for r in recs:
        if r['id'] in base: continue
        if r['agreement'] == 1 and not r['flags'] and r['large_v3'] and not REPEAT.search(r['large_v3'] + ' ' + r['medium_en']):
            a, b = r['large_v3'], r['medium_en']
            pick, src = (a, 'large_v3') if caps(b) and not caps(a) else (b, 'medium_en')
            base[r['id']] = dict(text=pick, source=src, memo='', status='confirmed', auto='identical', t='2026-11-13T12:00:00Z'); n += 1
    print('baseline: user', len(user), 'auto', n)
    src = dict(rule='agreement==1 & no flags & no 8+ repeats; non-caps else medium.en')
    if EXPORTS: src.update(export=EXPORTS[-1].name, export_sha256=sha(EXPORTS[-1]))
    return base, src


def main():
    items = json.loads((ASR / 'items.json').read_text(encoding='utf-8'))['items']
    rows = {r['id']: r for r in json.loads((ASR / 'transcripts.json').read_text(encoding='utf-8'))}
    dr = drafts()
    (O / 'audio').mkdir(exist_ok=True)
    recs = []
    for n, it in enumerate(items):
        dst = O / 'audio' / (it['id'] + '.wav')
        if not dst.exists():
            decode(ASR / 'audio' / (it['id'] + '_source.wav'), dst)
        r = rows[it['id']]
        recs.append(dict(id=it['id'], category=r['category'], seconds=r['seconds'], archive=it['archive'],
                         member=it['member'], also_in=it['also_in'], large_v3=r['large_v3'], medium_en=r['medium_en'],
                         agreement=r['agreement'], min_avg_logprob=r['min_avg_logprob'], max_no_speech=r['max_no_speech'],
                         flags=[f for f in r['review_flags'].split(';') if f], ko_drafts=dr.get(it['id'], [])))
        if n % 100 == 0: print('built', n, '/', len(items), flush=True)
    baseline, bsrc = make_baseline(recs)
    data = dict(generated_from=dict(items_sha256=sha(ASR / 'items.json'), transcripts_sha256=sha(ASR / 'transcripts.json')),
                status='machine_only_unreviewed', count=len(recs), records=recs, baseline=baseline, baseline_source=bsrc)
    (O / 'data.js').write_text('window.REVIEW_DATA = ' + json.dumps(data, ensure_ascii=False) + ';\n', encoding='utf-8')
    print('DONE records', len(recs), 'with_ko_drafts', sum(1 for r in recs if r['ko_drafts']))


if __name__ == '__main__':
    main()
