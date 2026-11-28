import pathlib,json,hashlib,re
p=pathlib.Path(r'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos\work');o=p/'nc_intro_subtitles_001';t=p/'local_asr_tooling_001'
a=json.loads((o/'asr_primary.json').read_text());b=json.loads((o/'asr_comparison.json').read_text());frames=json.loads((o/'pcm_media_pts_map.json').read_text())['frames']
def media(x):
 r=next((r for r in frames if r['pcm_start_seconds']<=x<r['pcm_end_seconds']),frames[-1]);return x+r['offset_seconds']
def stamp(x):
 n=round(x*1000);return f'{n//3600000:02}:{n//60000%60:02}:{n//1000%60:02},{n%1000:03}'
notes={2:['make combat: uncertain acoustic reading; do not silently change to comeback','Kung Fu Chaos spelling matches game title, but individual token scores are below .8'],3:['star versus stars unresolved','plan of ninja: plan probability .399; clan is only a linguistic possibility, not verified','in picturesque agony: reduced word probabilities; punctuation and delivery unreviewed'],5:['Camera word interval only .2 s; alignment needs listening'],6:['turn all the lights: all probability .416; on is only a linguistic possibility, not verified','Final idiot duration .06 s is implausibly narrow; end alignment needs listening']}
rows=[]
for i,s in enumerate(a['segments'],1):
 rows.append({'cue_id':f'NCINTRO-{i:03}','speaker':'unverified; single narrator hypothesis only','start_pcm_seconds':s['start'],'end_pcm_seconds':s['end'],'start_media_pts_seconds_estimate':media(s['start']),'end_media_pts_seconds_estimate':media(s['end']),'english_asr_verbatim':s['text'].strip(),'comparison_english':b['segments'][i-1]['text'].strip(),'review_state':'machine_only_unreviewed','translation_eligible':False,'notes':notes.get(i,[]),'minimum_word_probability':min(w['probability'] for w in s['words'])})
(o/'transcript_review.json').write_text(json.dumps({'source_sha256':'4584c11f5a3fc02c98a8b9f69942a0d7fa0ca4a6499f77b1d578c80513bdfa91','status':'ASR hypotheses only; not release or translation eligible by default','confidence_warning':'Token probabilities are model scores, not calibrated accuracy. Agreement between two settings of the same model is not independent verification.','cues':rows},indent=2,ensure_ascii=False),encoding='utf-8')
for clock in ['pcm','media_pts']:
 def tm(r,side):return r[f'{side}_pcm_seconds'] if clock=='pcm' else r[f'{side}_media_pts_seconds_estimate']
 (o/f'english_machine_draft_{clock}.srt').write_text('\n\n'.join(f"{i}\n{stamp(tm(r,'start'))} --> {stamp(tm(r,'end'))}\n{r['english_asr_verbatim']}" for i,r in enumerate(rows,1))+'\n',encoding='utf-8')
(o/'english_machine_draft.txt').write_text('MACHINE-ONLY, UNREVIEWED. PCM-relative seconds. No silent corrections.\n\n'+'\n\n'.join(f"{r['cue_id']} [{r['start_pcm_seconds']:.2f}–{r['end_pcm_seconds']:.2f}] {r['english_asr_verbatim']}\n"+'\n'.join('REVIEW: '+n for n in r['notes']) for r in rows),encoding='utf-8')
packages=json.loads((t/'install_report.json').read_text(encoding='utf-8'))['install'];(t/'package_hash_lock.json').write_text(json.dumps([{'name':r['metadata']['name'],'version':r['metadata']['version'],'source_url':r['download_info']['url'],'archive_info':r['download_info']['archive_info'],'license':r['metadata'].get('license_expression') or r['metadata'].get('license'),'project_urls':r['metadata'].get('project_url')} for r in packages],indent=2))
print('primary wall',a['elapsed_seconds'],'comparison',b['elapsed_seconds']); print('model license',json.loads((t/'model_manifest.json').read_text())['cardData']); print('files done')

