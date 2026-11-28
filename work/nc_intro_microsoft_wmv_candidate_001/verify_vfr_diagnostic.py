import pathlib,sys,json,hashlib,struct,ast,ctypes,subprocess,math,uuid
from fractions import Fraction
P=pathlib.Path(r'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos');O=P/'work/nc_intro_microsoft_wmv_candidate_001'
sys.path.insert(0,str(P/'work/local_asr_tooling_001/venv/Lib/site-packages'));import av,numpy as np
from PIL import Image,ImageDraw
ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
FPROP=bytes.fromhex('a1dcab8c47a9cf118ee400c00c205365')
tree=ast.parse((P/'work/nc_intro_burnin_feasibility_001/verify.py').read_text('utf-8-sig'));exec(compile(ast.Module(body=[x for x in tree.body if isinstance(x,ast.FunctionDef) and x.name in ['header','inspect']],type_ignores=[]),'inspect','exec'))
paths={'source':P/'work/nc_intro_subtitles_001/source_verified.wmv','failed':P/'work/nc_intro_complete_wmv_diagnostic_002/nine_card_q2.wmv','candidate':O/'nc_intro_microsoft_wmv8.wmv'}
files={k:inspect(p,k) for k,p in paths.items()};checks={}
src=files['source'];out=files['candidate'];checks['all_audio_packets_order_pts_dts_duration_payload_identical']=src['packets']['audio']==out['packets']['audio'];checks['all_audio_pcm_samples_timing_identical']=src['audio_decoded']==out['audio_decoded'];assert all(checks.values())
r=json.loads((O/'final_encoder_result.json').read_text('utf-8'));plan=json.loads((O/'render_plan.json').read_text('utf-8'));frames=plan['frames'];assert len(frames)==693 and len(r['packets'])==555
indices=[round(x['time']*30000/1001/10000000) for x in r['packets']];assert indices[:546]==list(range(546))
assert all(x['time']==round(i*1001*10000000/30000) for i,x in zip(indices,r['packets']))
checks['all_555_encoder_pts_exact_approved_grid']=True
metrics={}
for name,f in files.items():
 v=f['packets']['video'];metrics[name]={'video_frames':len(v),'video_bytes':sum(x['size'] for x in v),'max_compressed_frame_bytes':max(x['size'] for x in v),'peak_one_second_video_bits':max(sum(x['size'] for x in v if t['pts']<=x['pts']<t['pts']+1000)*8 for t in v),'file_bytes':f['size']}
raw=(O/'rendered_i420.yuv').open('rb');c=av.open(str(paths['candidate']));c.streams.video[0].codec_context.thread_count=1;rows=[];shots=[];card_results=[];card_mid={}
for cue in plan['cues']:
 inds=[x['index'] for x in frames if cue['cue_id'] in x['subtitle_ids']];card_mid[(inds[0]+inds[-1])//2]=cue['cue_id'];card_results.append({'cue_id':cue['cue_id'],'lines':cue['proposed_lines'],'first_frame':inds[0],'last_frame':inds[-1],'first_pts':inds[0]*1001/30000,'end_pts':(inds[-1]+1)*1001/30000})
for emitted,f in enumerate(c.decode(video=0)):
 i=indices[emitted];raw.seek(i*353280)
 arr=f.to_ndarray(format='yuv420p');original=np.frombuffer(raw.read(353280),dtype=np.uint8).reshape(552,640);t=float(f.pts*f.time_base);expected=frames[i]['preview_pts'];assert abs(t-expected)<=.000500001
 active=[q['cue_id'] for q in plan['cues'] if q['proposed_extended_media_pts_interval']['start_seconds']<=t<q['proposed_extended_media_pts_interval']['end_seconds']];assert active==frames[i]['subtitle_ids']
 row={'index':i,'pts':f.pts,'time_base':str(f.time_base),'seconds':t,'cue_ids':active,'mse_input_yuv':float(np.mean((arr.astype(np.float32)-original)**2))}
 if i>=545 and not active:print('BLANK',i,int(arr[:368].min()),int(arr[:368].max()),float(arr[:368].mean()),int(arr[368:].min()),int(arr[368:].max()),flush=True)
 if i in card_mid or i in [0,266,545,579,584,585,605,624,625,626,665,685]:
  fn=f'decoded_{i:03d}.png';im=f.to_image();im.save(O/fn);shots.append((fn,im));row['capture']=fn
 rows.append(row)
assert len(rows)==555;raw.close();c.close()
checks['555_frames_decoded_card_intervals_and_final_emitted_blank_pass']=True
checks['fixed_693_frame_gate']=False
F=json.loads((P/'work/non_title_subtitle_plan_001/evidence.json').read_text('utf-8'))['ffmpeg'];rr=subprocess.run([F,'-hide_banner','-nostdin','-threads','1','-xerror','-err_detect','explode','-i',str(paths['candidate']),'-map','0:a','-map','0:v','-threads','1','-f','null','-'],capture_output=True,creationflags=0x08000000|0x4000);(O/'strict_decode.log').write_bytes(rr.stderr);assert rr.returncode==0;checks['strict_full_decode_exit']=0
pins=plan['inputs'];assert all(hashlib.sha256(pathlib.Path(k).read_bytes()).hexdigest()==v for k,v in pins.items());checks['all_frozen_inputs_unchanged']=True
b=paths['candidate'].read_bytes();pos=30;headers=[]
for _ in range(struct.unpack_from('<I',b,24)[0]):
 g=str(uuid.UUID(bytes_le=b[pos:pos+16]));sz=struct.unpack_from('<Q',b,pos+16)[0]
 if g=='b7dc0791-a9b7-11cf-8ee6-00c00c205365':
  ds=struct.unpack_from('<I',b,pos+64)[0];typ=str(uuid.UUID(bytes_le=b[pos+24:pos+40]));data=b[pos+78:pos+78+ds];headers.append({'stream_type':typ,'type_data_hex':data.hex()})
  if typ=='bc19efc0-5b4d-11cf-a8fd-00805f5c442b':
   assert struct.unpack_from('<H',data,25)[0]==24;assert struct.unpack_from('<I',data,31)[0]==706560;assert data[-4:]==bytes.fromhex(r['private_data'])
 pos+=sz
checks['asf_24bpp_706560_genuine_extradata']=True
sheet=Image.new('RGB',(1280,400*math.ceil(len(shots)/2)),(230,230,230));d=ImageDraw.Draw(sheet)
for n,(fn,im) in enumerate(shots):x=n%2*640;y=n//2*400;sheet.paste(im,(x,y));d.text((x+8,y+374),fn,fill='black')
sheet.save(O/'decoded_contact.jpg',quality=93)
result={'checks':checks,'metrics':metrics,'cards':card_results,'cue_bounds':plan['cue_bounds'],'final_pts':rows[-1]['seconds'],'audio_valid_end':plan['source_audio_valid_end'],'headers':headers,'files':files,'frames':rows}
(O/'verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),'utf-8');print(json.dumps({'checks':checks,'metrics':metrics,'sha256':out['sha256'],'final_pts':rows[-1]['seconds'],'audio_valid_end':plan['source_audio_valid_end']},indent=2))

