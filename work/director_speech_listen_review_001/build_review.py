"""Build the local listening-review page data for director (ang_*) speech.

Inputs (read-only):
  work/director_speech_asr_001/items.json, transcripts.json, audio/*_source.wav
  work/conditional_outro_translation_002/drafts.json, work/global_4star_translation_draft_001/drafts.json
Outputs (this folder):
  audio/<id>.wav   native-rate (22050 Hz) 16-bit PCM decode of the original Xbox ADPCM member
  data.js          window.REVIEW_DATA = {...}
All English text stays machine_only_unreviewed; Korean drafts are unapproved conditional samples.
"""
import json, pathlib, re, wave, hashlib, sys
sys.stdout.reconfigure(encoding='utf-8', errors='backslashreplace')
O = pathlib.Path(__file__).resolve().parent
W = O.parent
ASR = W / 'director_speech_asr_001'
DRAFTS = [W / 'conditional_outro_translation_002/drafts.json', W / 'global_4star_translation_draft_001/drafts.json']
TRANSLATIONS = [W.parent / 'workspace/text/translation/director_intro_speech_draft_001.json',
                W.parent / 'workspace/text/translation/director_speech_draft_002.json',
                W.parent / 'workspace/text/translation/director_speech_draft_003.json']


def sha(p):
    with open(p, 'rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def decode(src, dst):
    import av
    pcm = []; rate = ch = None
    with av.open(str(src)) as c:
        s = c.streams.audio[0]
        assert s.codec_context.name == 'adpcm_ima_xbox', src
        rate = s.rate; ch = s.channels
        res = av.AudioResampler(format='s16', layout=s.layout.name, rate=rate)
        for p in c.demux(s):
            for f in p.decode():
                for q in res.resample(f): pcm.append(q.to_ndarray().tobytes())
        for q in res.resample(None): pcm.append(q.to_ndarray().tobytes())
    tmp = dst.with_suffix('.tmp')
    with wave.open(str(tmp), 'wb') as w:
        w.setnchannels(ch); w.setsampwidth(2); w.setframerate(rate); w.writeframes(b''.join(pcm))
    tmp.replace(dst)
    return rate


def drafts():
    out = {}
    for f in DRAFTS:
        d = json.loads(f.read_text(encoding='utf-8'))
        for r in d['records']:
            names = sorted(set(re.findall(r'ang_[a-z0-9_]+', json.dumps(r))))
            names = [n for n in names if not n.endswith('_asr_raw')]
            ko = [c.get('korean_conditional_draft') for c in r.get('clauses', []) if c.get('korean_conditional_draft')]
            if len(names) != 1 or not ko:
                print('SKIP_DRAFT', f.name, r.get('id'), names); continue
            out.setdefault(names[0], []).append(dict(record=r.get('id'), source=f.parent.name, korean=ko, state=r.get('state')))
    # current subtitle translation drafts (one line per speech id); shown first
    for f in TRANSLATIONS:
        d = json.loads(f.read_bytes())
        for l in d['lines']:
            out.setdefault(l['id'], []).insert(0, dict(record=d['draft_id'], source=f.name, korean=[l['ko']], state=d['state']))
    return out


EXPORT = O / 'exports/director_speech_review_20261113_1020.json'   # user's full review (752 confirmed, 13 nospeech)
REPEAT = re.compile(r'(.)\1{7,}')


def caps(s):
    a = [c for c in s if c.isalpha()]
    return bool(a) and sum(c.isupper() for c in a) > 0.7 * len(a)


def make_baseline(recs):
    """Baseline review state merged into the page on load (entries the viewer already has win).
    1) every record the user reviewed in EXPORT (kept as-is);
    2) auto: both models identical after normalisation (agreement 1.0), no flags, non-empty, no 8+ char runs.
       Text choice: the non-all-caps version; if both or neither, medium.en."""
    user = {r['id']: r for r in json.loads(EXPORT.read_bytes())['records'] if r['status'] != 'todo'}
    base = {}
    for i, r in user.items():
        base[i] = dict(text=r['confirmed_english'], source=r['source'], memo=r['memo'], status=r['status'], t=r['updated'])
    n = 0
    for r in recs:
        if r['id'] in base: continue
        if r['category'] != 'anm' and r['agreement'] == 1 and not r['flags'] and r['large_v3'] and not REPEAT.search(r['large_v3'] + ' ' + r['medium_en']):
            a, b = r['large_v3'], r['medium_en']
            pick, src = (a, 'large_v3') if caps(b) and not caps(a) else (b, 'medium_en')
            base[r['id']] = dict(text=pick, source=src, memo='', status='confirmed', auto='identical', t='2026-11-11T12:00:00Z'); n += 1
    print('baseline: user', len(user), 'auto', n)
    return base, dict(export=EXPORT.name, export_sha256=sha(EXPORT), rule='not anm & agreement==1 & no flags & no 8+ repeats; non-caps else medium.en')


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
    unmatched = sorted(set(dr) - {r['id'] for r in recs})
    baseline, bsrc = make_baseline(recs)
    data = dict(generated_from=dict(items_sha256=sha(ASR / 'items.json'), transcripts_sha256=sha(ASR / 'transcripts.json')),
                status='machine_only_unreviewed', count=len(recs), records=recs, baseline=baseline, baseline_source=bsrc)
    (O / 'data.js').write_text('window.REVIEW_DATA = ' + json.dumps(data, ensure_ascii=False) + ';\n', encoding='utf-8')
    print('DONE records', len(recs), 'with_ko_drafts', sum(1 for r in recs if r['ko_drafts']), 'unmatched_drafts', unmatched)


if __name__ == '__main__':
    main()
