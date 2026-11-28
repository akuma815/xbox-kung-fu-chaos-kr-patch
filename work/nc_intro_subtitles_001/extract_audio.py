import pathlib,json,hashlib,subprocess,wave,re
p=pathlib.Path(__file__).resolve().parents[2];o=p/'work/nc_intro_subtitles_001';e=json.loads((p/'work/non_title_subtitle_plan_001/evidence.json').read_text());v=next(x for x in e['videos'] if x['path']=='video/nc_intro_en.wmv')
with (p/'original/Kung Fu Chaos (USA, Asia) (En,Fr,De).iso').open('rb') as f:f.seek(v['iso_offset']);b=f.read(v['size'])
assert hashlib.sha256(b).hexdigest()==v['sha256']
source=o/'source_verified.wmv'
if source.exists():assert source.read_bytes()==b
else:source.write_bytes(b)
# Output exists protection: never silently overwrite a decoded review input.
if (o/'audio_16k_mono.wav').exists():
 expected=json.loads((o/'audio_metadata.json').read_text())['wav_sha256'];assert hashlib.sha256((o/'audio_16k_mono.wav').read_bytes()).hexdigest()==expected
 print('Existing source copy and decoded audio verified; no files rewritten.');raise SystemExit
cmd=[e['ffmpeg'],'-hide_banner','-nostdin','-threads','2','-i',str(source),'-map','0:a:0','-vn','-af','ashowinfo','-ac','1','-ar','16000','-c:a','pcm_s16le','-threads','2',str(o/'audio_16k_mono.wav')]
r=subprocess.run(cmd,capture_output=True,creationflags=0x08000000|0x00004000);(o/'decode.log').write_bytes(r.stderr);assert r.returncode==0
