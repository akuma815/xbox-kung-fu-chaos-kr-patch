import pathlib,json,hashlib
P=pathlib.Path(r'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos\work');O=P/'nc_intro_transcript_comparison_004'; S=P/'nc_intro_subtitles_001'
models={'small.en':S/'asr_primary.json','medium.en':S/'quality_review_002/asr_medium.json','large-v3':O/'asr_large_v3.json'}
data={n:json.loads(p.read_text(encoding='utf-8-sig')) for n,p in models.items()}
spans=[('comeback/combat',5.4,8.1),('clan/plan; ninjas/ninja; in',8.2,13.2),('on/all',20.7,23.0341875)]
rows=[]
for label,start,end in spans:
 row={'ambiguity':label,'review_start_pcm':start,'review_end_pcm':end,'status':'unresolved_machine_candidates','translation_eligible':False,'models':{}}
 for n,d in data.items():
  words=[w for s in d['segments'] for w in s['words'] if w['end']>start and w['start']<end]
  row['models'][n]={'exact_word_text':''.join(w['word'] for w in words),'words':words,'model_revision':d['model_revision']}
 rows.append(row)
(O/'focused_comparison.json').write_text(json.dumps({'caution':'No acoustic listening or human verification. Probabilities are not calibrated correctness or comparable votes. No source selection or Korean eligibility promotion.','spans':rows},indent=2),encoding='utf-8')
for row in rows:
 print(row['ambiguity'])
 for n,d in row['models'].items():
  print(n,d['exact_word_text'])
  print('; '.join(f"{w['word']!r} {w['start']:.2f}-{w['end']:.2f} p={w['probability']:.6f}" for w in d['words']))
print('elapsed',data['large-v3']['elapsed_seconds'])
