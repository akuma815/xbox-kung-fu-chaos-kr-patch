import pathlib,json,subprocess,hashlib,struct,uuid,ctypes
from PIL import Image,ImageDraw
ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
P=pathlib.Path(r'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos');O=P/'work/nc_intro_burnin_feasibility_001';E=json.loads((P/'work/non_title_subtitle_plan_001/evidence.json').read_text());F=E['ffmpeg'];a=json.loads((O/'verification.json').read_text());b=json.loads((O/'verification_bitrate.json').read_text());extra={}
for n in ['control','candidate','control_bitrate','candidate_bitrate']:
 r=subprocess.run([F,'-hide_banner','-nostdin','-threads','2','-i',str(O/(n+'.wmv')),'-map','0:v:0','-map','0:a:0','-f','null','-'],capture_output=True,creationflags=0x08000000|0x00004000);(O/(n+'_full_decode.log')).write_bytes(r.stderr);assert r.returncode==0;extra[n]={'ffmpeg_full_decode_returncode':r.returncode}
for name,doc in [('q2',a),('bitrate',b)]:
 for n,item in doc['files'].items():
  raw=pathlib.Path(item['file']).read_bytes(); count=struct.unpack_from('<I',raw,24)[0];off=30;objects=[]
  for _ in range(count):
   size=struct.unpack_from('<Q',raw,off+16)[0];objects.append({'guid':str(uuid.UUID(bytes_le=raw[off:off+16])),'offset':off,'size':size});off+=size
  item['asf_header_objects']=objects
  item['audio_payload_bytes']=sum(p['size'] for p in item['packets']['audio']);item['video_payload_bytes']=sum(p['size'] for p in item['packets']['video'])
  print(name,n,'lastframe',item['video_decoded_frames'][-1],'lastaudio',item['audio_decoded']['frames'][-1],'metadata',item['metadata'],'payload',item['video_payload_bytes'])
 (O/('verification.json' if name=='q2' else 'verification_bitrate.json')).write_text(json.dumps(doc,indent=2))
ims=[]
for n in ['source','control_bitrate','candidate_bitrate']:
 for idx in ['045_1.502','545_18.185' if n!='source' else '545_18.184']:
  f=next(O.glob(f'{n}_frame_{idx[:3]}_*.png'));im=Image.open(f).convert('RGB');tile=Image.new('RGB',(640,392),'white');tile.paste(im,(0,24));ImageDraw.Draw(tile).text((8,6),f.name,fill='black');ims.append(tile)
sheet=Image.new('RGB',(1280,1176),'white')
for i,im in enumerate(ims):sheet.paste(im,((i%2)*640,(i//2)*392))
sheet.save(O/'decoded_comparison.png')
v=next(x for x in E['videos'] if x['path']=='video/nc_intro_en.wmv')
with (P/'original/Kung Fu Chaos (USA, Asia) (En,Fr,De).iso').open('rb') as f:f.seek(v['iso_offset']);original=f.read(v['size'])
assert hashlib.sha256(original).hexdigest()==v['sha256'];assert original==(P/'work/nc_intro_subtitles_001/source_verified.wmv').read_bytes()
extra['original_extent_and_source_copy_unchanged']=True;(O/'completion_checks.json').write_text(json.dumps(extra,indent=2))

