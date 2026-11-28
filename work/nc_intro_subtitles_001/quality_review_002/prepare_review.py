import pathlib,json,hashlib
p=pathlib.Path(r'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos\work\nc_intro_subtitles_001');q=p/'quality_review_002';m=json.loads((q/'asr_medium.json').read_text());s=json.loads((p/'asr_primary.json').read_text());frames=json.loads((p/'pcm_media_pts_map.json').read_text())['frames']
def media(x):
 f=next((f for f in frames if f['pcm_start_seconds']<=x<f['pcm_end_seconds']),frames[-1]);return x+f['offset_seconds']
def ts(x):
 n=round(1000*x);return f'{n//3600000:02}:{n//60000%60:02}:{n//1000%60:02},{n%1000:03}'
rows=[]
for i,r in enumerate(m['segments'],1):
 text=r['text'].strip();marked=text
 for token in ['comeback','clan','ninjas',' in ',' on ']:
  if token in marked:marked=marked.replace(token,(' [in?] ' if token==' in ' else ' [on?] ' if token==' on ' else '['+token+'?]'))
 rows.append({'cue_id':f'NCINTRO-M-{i:03}','english_raw':text,'english_marked_review':marked,'start_pcm':r['start'],'end_pcm':r['end'],'start_media_pts_estimate':media(r['start']),'end_media_pts_estimate':media(r['end']),'status':'machine_only_unreviewed','translation_eligible':False,'speaker':'not verified','words':r['words']})
(q/'review_transcript.json').write_text(json.dumps({'status':'Machine candidate, no auditory or human verification. Brackets are review annotations, not spoken words.','cues':rows},indent=2),encoding='utf-8')
(q/'review_transcript.txt').write_text('UNREVIEWED MEDIUM.EN CANDIDATE; PCM-relative time; [?] denotes unresolved reading.\n\n'+'\n\n'.join(f"{r['cue_id']} {r['start_pcm']:.2f}–{r['end_pcm']:.2f}\n{r['english_marked_review']}" for r in rows),encoding='utf-8')
for clock in ['pcm','media_pts_estimate']:
 for marked in [False,True]:
  name=f"english_{'marked_review' if marked else 'raw_medium'}_{clock}.srt"
  (q/name).write_text('\n\n'.join(f"{i}\n{ts(r['start_'+clock])} --> {ts(r['end_'+clock])}\n{r['english_marked_review'] if marked else r['english_raw']}" for i,r in enumerate(rows,1))+'\n',encoding='utf-8')
old=json.loads((p/'artifact_hashes.json').read_text());checks={name:hashlib.sha256((p/name).read_bytes()).hexdigest()==digest for name,digest in old.items()};assert all(checks.values());(q/'prior_artifact_integrity.json').write_text(json.dumps(checks,indent=2))
print(len(rows),'cues; all prior artifacts unchanged')
