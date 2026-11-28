import pathlib,json,hashlib,subprocess,struct,re,importlib.util
import imageio_ffmpeg
P=pathlib.Path(r'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos'); O=P/'work/non_title_subtitle_plan_001'
j=json.loads((P/'work/remaining_translation_inventory_001/media_and_other_populations.json').read_text(encoding='utf-8-sig')); exe=imageio_ffmpeg.get_ffmpeg_exe(); iso=P/'original/Kung Fu Chaos (USA, Asia) (En,Fr,De).iso'
def sha(b):return hashlib.sha256(b).hexdigest()
e={'scope':'Original source only, no title asset or paused output read; metadata/probe only, no render or media conversion.', 'source_recorded_sha256':'3056e92c978abe7a3473b1f4d2833f00437c689690c853487583d74f1c8680f2','ffmpeg':exe,'asr_modules':{m:bool(importlib.util.find_spec(m)) for m in ['whisper','faster_whisper','vosk','torch']},'videos':[],'speech':[]}
e['ffmpeg_version']=subprocess.run([exe,'-version'],capture_output=True,text=True).stdout.splitlines()[0]
with iso.open('rb') as f:
 for x in j['disc_entries']:
  if not x['path'].startswith('video/') or 'kfc_logo' in x['path']:continue
  f.seek(x['offset']); b=f.read(x['size']); assert len(b)==x['size']
  q=subprocess.run([exe,'-hide_banner','-i','pipe:0'],input=b,capture_output=True).stderr.decode('utf8','replace')
  name=pathlib.Path(x['path']).stem; (O/(name+'_probe.txt')).write_text(q,encoding='utf8')
  z={'path':x['path'],'iso_offset':x['offset'],'size':x['size'],'sha256':sha(b),'stream_lines':[l.strip() for l in q.splitlines() if 'Stream #' in l], 'probe_exit_expected':'No output supplied; stream inspection only'}
  g=bytes.fromhex('a1dcab8c47a9cf118ee400c00c205365'); a=b.find(g,0,65536)
  if a>=0:z.update(play_duration_100ns=struct.unpack_from('<Q',b,a+64)[0],preroll_ms=struct.unpack_from('<Q',b,a+80)[0]); z['nominal_seconds']=z['play_duration_100ns']/1e7-z['preroll_ms']/1000
  e['videos'].append(z)
 for x in j['speech_stream_member_metadata']:
  if not x['path'].endswith('_en.streams') and x['path']!='global_common.streams':continue
  f.seek(x['iso_offset']); b=f.read(x['bytes']); z={'path':x['path'],'size':len(b),'sha256':sha(b),'member_count':len(x['members']),'members':[]}
  for m in x['members']:
   f.seek(m['iso_offset']); w=f.read(m['size']); zz={**m,'sha256':sha(w),'magic':w[:12].hex()}
   if w[:4]==b'RIFF':
    a=w.find(b'fmt ')
    if a>=0:
     fmt,ch,sr,br,ba,bits=struct.unpack_from('<HHIIHH',w,a+8);zz.update(wave_format_tag=fmt,channels=ch,sample_rate=sr,average_bytes_per_second=br,block_align=ba,bits_per_sample=bits)
   z['members'].append(zz)
  e['speech'].append(z)
# Exact original XBE hash and printable strings: evidence of potential hooks, not code reachability.
b=(P/'extracted/disc/default.xbe').read_bytes(); e['xbe_sha256']=sha(b)
e['xbe_candidates']=[{'offset':m.start(),'text':m.group().decode('ascii')} for m in re.finditer(rb'[\x20-\x7e]{5,}',b) if re.search(rb'subtitle|nc_intro|\.wmv|speech|dialog|PlayVideo',m.group(),re.I)]
e['frontend_video_declarations']=[]
for p in (P/'extracted/jam/front_end_en').glob('*.fes'):
 if p.name in ['attracttitlemovie.fes','attracttitledemo.fes']:continue
 for n,l in enumerate(p.read_text(errors='replace').splitlines(),1):
  if '<VIDEO' in l:e['frontend_video_declarations'].append({'file':p.name,'line':n,'text':l.strip()})
(O/'evidence.json').write_text(json.dumps(e,indent=2,ensure_ascii=False),encoding='utf8')
print(json.dumps({'videos':e['videos'],'speech_count':len(e['speech']),'xbe_candidates':e['xbe_candidates'],'frontend_video_declarations':e['frontend_video_declarations']},indent=2))
