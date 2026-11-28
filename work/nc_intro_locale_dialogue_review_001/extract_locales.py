import os,pathlib,json,hashlib,subprocess,re,wave,ctypes,time
from ctypes import wintypes
P=pathlib.Path(r'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos'); W=P/'work'; O=W/'nc_intro_locale_dialogue_review_001'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(n,d):(O/n).write_text(json.dumps(d,indent=2,ensure_ascii=False),encoding='utf-8')
k=ctypes.WinDLL('kernel32',use_last_error=True);k.GetCurrentProcess.restype=wintypes.HANDLE;k.SetPriorityClass.argtypes=[wintypes.HANDLE,wintypes.DWORD];k.GetPriorityClass.argtypes=[wintypes.HANDLE]
assert k.SetPriorityClass(k.GetCurrentProcess(),0x4000);assert k.GetPriorityClass(k.GetCurrentProcess())==0x4000
pins=json.loads((W/'nc_intro_transcript_comparison_004/input_hashes_before.json').read_text()); assert all(sha(W/n)==h for n,h in pins.items())
extra=[W/'non_title_subtitle_plan_001/evidence.json',W/'analysis/disc_inventory.json',P/'workspace/config/source_profile.json',W/'nc_intro_transcript_comparison_004/model_manifest.json']
before={str(p):sha(p) for p in extra}; save('input_integrity_before.json',{'prior_34_pins_unchanged':True,'pins':pins,'extra':before})
e=json.loads(extra[0].read_text()); rows=[]
with (P/'original/Kung Fu Chaos (USA, Asia) (En,Fr,De).iso').open('rb') as f:
 for lang in ['en','de','fr']:
  v=next(x for x in e['videos'] if x['path']==f'video/nc_intro_{lang}.wmv');f.seek(v['iso_offset']); b=f.read(v['size']);assert hashlib.sha256(b).hexdigest()==v['sha256']
  if lang=='en':continue
  src=O/f'nc_intro_{lang}_source.wmv';src.write_bytes(b);out=O/f'{lang}_16k_mono.wav'
  cmd=[e['ffmpeg'],'-hide_banner','-nostdin','-threads','2','-i',str(src),'-map','0:a:0','-vn','-af','ashowinfo','-ac','1','-ar','16000','-c:a','pcm_s16le','-threads','2',str(out)]
  r=subprocess.run(cmd,capture_output=True,creationflags=0x08004000);(O/f'{lang}_decode.log').write_bytes(r.stderr);assert r.returncode==0
  frames=[];cum=0
  for line in r.stderr.decode(errors='replace').splitlines():
   m=re.search(r'pts_time:([\d.]+).*rate:(\d+) nb_samples:(\d+)',line)
   if m:
    pts,rate,n=float(m[1]),int(m[2]),int(m[3]);frames.append({'pcm_start_seconds':cum,'pcm_end_seconds':cum+n/rate,'media_pts_seconds':pts,'offset_seconds':pts-cum,'samples':n});cum+=n/rate
  with wave.open(str(out)) as a:pcm=a.readframes(a.getnframes()); meta={'rate':a.getframerate(),'channels':a.getnchannels(),'sample_width':a.getsampwidth(),'frames':a.getnframes(),'duration':a.getnframes()/a.getframerate(),'pcm_sha256':hashlib.sha256(pcm).hexdigest()}
  rows.append({'locale_assumed_from_filename':lang,'source':v,'wav_sha256':sha(out),'pcm':meta,'command':cmd,'pts_map':frames,'pts_note':'Decoded samples concatenated; piecewise media timestamps from ashowinfo; resampling boundary precision below one output sample. No runtime synchronization verification.'})
assert len({r['pcm']['pcm_sha256'] for r in rows}|{'2cc0f541668761e1a3747f4fc8426a30239f3dc0be045f8e48493f4eb77ac449'})==3
save('extraction_provenance.json',{'audio_distinct_from_each_other_and_en':True,'members':rows,'whole_iso_rehashed':False,'bounded_member_hashes_verified':True,'priority':k.GetPriorityClass(k.GetCurrentProcess())})
print('Distinct German/French PCM verified; extraction complete',flush=True)
