"""Read-only verification. No audio libraries, decoding, ASR or rendering."""
import json, hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
OUT=Path(__file__).resolve().parent
def load(p): return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
pins=load(OUT/'input_pins.json')
assert all(sha(ROOT/p)==h for p,h in pins.items()), 'Input changed'
d=load(OUT/'drafts.json'); v=load(OUT/'verification.json')
assert all(sha(ROOT/r['path'])==r['sha256'] for r in v['outputs'])
flags=['source_verified','human_approval','human_approved','subtitle_eligible','game_selection','selected_for_build','translation_eligible','distribution_eligible','auditory_review']
assert len(d['records'])==8
for item in [d,d['inherited_4star02'],d['excluded_4star01']]+d['records']:
    assert all(item[k] is False for k in flags)
for r in d['records']:
    raw=load(ROOT/r['source']['raw_asr']['path'])
    assert raw==r['raw_asr_verbatim_object']
    assert sha(ROOT/r['source']['source_riff']['path'])==r['source']['member']['source']['sha256']
    covered=set()
    for c in r['clauses']:
        assert all(c[k] is False for k in flags)
        si=int(c['segment_json_pointer'].split('/')[-1]); s=raw['segments'][si]
        a,b=c['word_indices_zero_based_half_open']; words=s['words'][a:b]
        assert c['exact_machine_clause']==''.join(w['word'] for w in words)
        assert [c['asr_word_start_seconds'],c['asr_word_end_seconds']]==[words[0]['start'],words[-1]['end']]
        assert [c['segment_start_seconds'],c['segment_end_seconds']]==[s['start'],s['end']]
        for wi in range(a,b):
            assert (si,wi) not in covered
            covered.add((si,wi))
    assert covered=={(si,wi) for si,s in enumerate(raw['segments']) for wi in range(len(s['words']))}
old=load(ROOT/d['inherited_4star02']['source']['path'])
assert sha(ROOT/d['inherited_4star02']['source']['path'])==d['inherited_4star02']['source']['sha256']
gold=old['hypotheses'][int(d['inherited_4star02']['json_pointer'].split('/')[-1])]
assert gold['hypothesis_id']=='ENDING-02-GOLD'
assert next(x for x in old['hypotheses'] if x['hypothesis_id']=='ENDING-01-JOKE-HOLD')['korean_conditional_draft'] is None
assert '\ufffd' not in (OUT/'WORKSHEET.md').read_text(encoding='utf-8')
print(json.dumps({'pass':True,'input_files_unchanged':len(pins),'clips':8,'clauses':sum(len(r['clauses']) for r in d['records']),'full_nonoverlapping_word_coverage':True,'all_flags_false':True,'null_clauses':v['null_clauses']},ensure_ascii=True))
