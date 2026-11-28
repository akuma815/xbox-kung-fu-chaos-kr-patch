import pathlib,sys,json,hashlib,struct,uuid,subprocess,ctypes,math
from fractions import Fraction
P=pathlib.Path(r'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos'); C=P/'work/nc_intro_microsoft_wmv_candidate_001'; O=P/'work/nc_intro_microsoft_independent_verify_001'
sys.path.insert(0,str(P/'work/local_asr_tooling_001/venv/Lib/site-packages'))
import av,numpy as np
from PIL import Image,ImageDraw,ImageFont
from fontTools.ttLib import TTFont
ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def J(p):return json.loads(p.read_text('utf-8-sig'))
def dump(n,x):(O/n).write_text(json.dumps(x,ensure_ascii=False,indent=2),'utf-8')
source=P/'work/nc_intro_subtitles_001/source_verified.wmv'; candidate=C/'nc_intro_microsoft_wmv8.wmv'; approval=P/'workspace/text/translation/nc_intro_user_approval_001.json'; cardpath=P/'work/nc_intro_complete_review_draft_002/nine_card_rendering_manifest.json'
pins={str(source):'4584c11f5a3fc02c98a8b9f69942a0d7fa0ca4a6499f77b1d578c80513bdfa91',str(candidate):'b2745afd0c85d8ff0afe8dcfb68f0ba589327d51161d00e2342241365abbb926',str(approval):'38be9723f39eb6fcb74c142a1847ae22d782e815c27939897546feeb895f72b0',str(cardpath):'40d17f3ac6a0e1eaf00cf9cef266e292ccea2f6435829c98e766b21f3c8420c0'}
plan=J(C/'render_plan.json');pins.update(plan['inputs'])
for n,m in J(C/'artifact_manifest.json').items():
 p=C/n;assert p.stat().st_size==m['bytes'];pins[str(p)]=m['sha256']
for k,v in pins.items():assert sha(pathlib.Path(k))==v,(k,'pin mismatch')
dump('pins_before.json',pins)
checks={}; cards=J(cardpath)['cards']; assert len(cards)==9 and len(set(c['group_number'] for c in cards))==8
# Rebuild all masks from fixed approved lines, independently calculating their geometry.
fontpath=pathlib.Path(r'C:\Windows\Fonts\malgunbd.ttf');font=ImageFont.truetype(str(fontpath),32);cmap=TTFont(str(fontpath)).getBestCmap()
masks={};geometry=[]; approved_cues=J(P/'work/nc_intro_complete_wmv_diagnostic_002/render_plan.json')['cues']
for card in cards:
 lines=card['proposed_lines'];assert ' '.join(lines)==card['korean_text'];im=Image.new('RGBA',(640,368));d=ImageDraw.Draw(im);details=[]
 for j,line in enumerate(lines):
  assert all(ord(ch) in cmap for ch in line)
  b=font.getbbox(line,stroke_width=2);x=(round((640-(b[2]-b[0]))/2) if card['card_id'] in ['NCINTRO-M-003a','NCINTRO-M-003b'] else (640-(b[2]-b[0]))//2)-b[0];y=321-(len(lines)-1-j)*40-b[3]
  approved_line=next(c for c in approved_cues if c['cue_id']==card['card_id'])['line_details'][j]; assert approved_line['text']==line; x,y=approved_line['draw_xy']; assert abs((x+b[0]+x+b[2])/2-320)<=1; d.text((x,y),line,font=font,fill='white',stroke_width=2,stroke_fill='black');details.append({'text':line,'draw_xy':[x,y]})
 cue=next(c for c in plan['cues'] if c['cue_id']==card['card_id']);assert [{k:v for k,v in x.items() if k in ['text','draw_xy']} for x in cue['line_details']]==details and cue['proposed_lines']==lines, (card['card_id'],details,cue['line_details'])
 assert im.tobytes()==Image.open(C/(card['card_id']+'_mask.png')).convert('RGBA').tobytes()
 b=im.getbbox();assert b[0]>=32 and b[2]<=608 and b[1]>=18 and b[3]<=342
 masks[card['card_id']]=im;geometry.append({'card':card['card_id'],'lines':details,'bounds':b})
checks['nine_independently_rendered_masks_font_glyphs_geometry_match']=True
schedule=[]
for i in range(693):
 t=float(Fraction(i*1001,30000));ids=[c['card_id'] for c in cards if c['presentation_media_pts_interval']['start_seconds']<=t<c['presentation_media_pts_interval']['end_seconds']]
 assert ids==plan['frames'][i]['subtitle_ids'];assert len(ids)<=1;schedule.append(ids)
for c in cards:
 rg=c['calculated_preview_frame_range'];assert [i for i,a in enumerate(schedule) if c['card_id'] in a]==list(range(rg['first_inclusive'],rg['end_exclusive']))
# Fresh source decode and original filter graph, using our own recreated masks; no producer verification code executed.
args=J(C/'render_command.json');args[args.index('-n')]='-y';assert args[-1]==str(C/'rendered_i420.yuv');args[-1]=str(O/'independently_rendered_i420.yuv');dump('rerender_command.json',args)
blank=Image.new('RGBA',(640,368)).tobytes()
with (O/'rerender.log').open('wb') as log:
 proc=subprocess.Popen(args,stdin=subprocess.PIPE,stdout=subprocess.DEVNULL,stderr=log,creationflags=0x08000000|0x4000)
 for ids in schedule:proc.stdin.write(masks[ids[0]].tobytes() if ids else blank)
 proc.stdin.close();assert proc.wait()==0
assert sha(O/'independently_rendered_i420.yuv')==sha(C/'rendered_i420.yuv');checks['all_693_raw_inputs_reproduced_from_source_and_approved_cards']=True
print('All 693 raw frames independently reproduced; masks, wording and timing exact.',flush=True)
def asf(p):
 b=p.read_bytes();assert b[:16]==uuid.UUID('75b22630-668e-11cf-a6d9-00aa0062ce6c').bytes_le
 pos=30;result={}
 for _ in range(struct.unpack_from('<I',b,24)[0]):
  guid=str(uuid.UUID(bytes_le=b[pos:pos+16]));size=struct.unpack_from('<Q',b,pos+16)[0];assert size>=24 and pos+size<=len(b)
  if guid=='b7dc0791-a9b7-11cf-8ee6-00c00c205365':
   kind=str(uuid.UUID(bytes_le=b[pos+24:pos+40]));n=struct.unpack_from('<I',b,pos+64)[0];data=b[pos+78:pos+78+n]
   if kind=='bc19efc0-5b4d-11cf-a8fd-00805f5c442b':
    w,h=struct.unpack_from('<II',data);bi,w2,h2,planes,bpp,fourcc,image=struct.unpack_from('<IiiHH4sI',data,11)
    result.update(width=w,height=h,bitmap_width=w2,bitmap_height=h2,biSize=bi,planes=planes,bpp=bpp,fourcc=fourcc.decode(),biSizeImage=image,extradata=data[51:].hex())
  if guid=='8cabdca1-a947-11cf-8ee4-00c00c205365':result['play_duration_100ns']=struct.unpack_from('<Q',b,pos+64)[0];result['preroll_ms']=struct.unpack_from('<Q',b,pos+80)[0]
  pos+=size
 return result
headers={k:asf(p) for k,p in [('source',source),('candidate',candidate)]};h=headers['candidate'];assert (h['width'],h['height'],h['bpp'],h['biSizeImage'],h['extradata'])==(640,368,24,706560,'eee8be00')
checks['direct_asf_parse_dimensions_buffer_private_data']=True
# Direct demux, independent from producer logs. Preserve exact bytes, rational timestamps and order.
def packets(p):
 rows={'video':[],'audio':[]}
 with av.open(str(p)) as con:
  for pk in con.demux():
   if pk.size:rows[pk.stream.type].append({'size':pk.size,'sha256':hashlib.sha256(bytes(pk)).hexdigest(),'pts':pk.pts,'dts':pk.dts,'duration':pk.duration,'time_base':str(pk.time_base)})
 return rows
sp=packets(source);cp=packets(candidate);assert sp['audio']==cp['audio'] and len(sp['audio'])==65;checks['65_audio_packets_payload_pts_dts_duration_order_identical']=True
indices=[]
for pk in cp['video']:
 t=Fraction(pk['pts'])*Fraction(pk['time_base']);i=round(t*30000/1001);assert abs(t-Fraction(i*1001,30000))<=Fraction(1,2000);indices.append(i)
assert len(indices)==555 and len(set(indices))==555 and indices[:546]==list(range(546))
raw=np.memmap(O/'independently_rendered_i420.yuv',dtype=np.uint8,mode='r',shape=(693,552,640));omitted=[];hold=[];prev=None
for i in range(693):
 if i in indices:prev=i
 else:
  assert np.array_equal(raw[i],raw[prev]);omitted.append({'input':i,'prior_emitted':prev,'sha256':hashlib.sha256(raw[i].tobytes()).hexdigest()})
 assert schedule[i]==schedule[prev];hold.append({'input':i,'held_emitted':prev,'cards':schedule[i]})
assert len(omitted)==138
transitions=[i for i in range(1,693) if schedule[i]!=schedule[i-1]];assert all(i in indices for i in transitions)
checks['555_actual_packets_all_546_motion_indices_retained']=True;checks['138_omitted_inputs_byte_identical_to_prior_emitted']=True;checks['693_sample_hold_positions_all_caption_transitions_match']=True
# Full decoded audio includes codec drain/flush, hashed exact array data and presentation metadata.
def audio(p):
 rows=[];whole=hashlib.sha256()
 with av.open(str(p)) as con:
  con.streams.audio[0].codec_context.thread_count=1
  for f in con.decode(audio=0):
   b=f.to_ndarray().tobytes();whole.update(b);rows.append({'pts':f.pts,'time_base':str(f.time_base),'samples':f.samples,'rate':f.sample_rate,'format':f.format.name,'layout':f.layout.name,'sha256':hashlib.sha256(b).hexdigest()})
 return {'frames':rows,'full_pcm_sha256':whole.hexdigest(),'samples':sum(r['samples'] for r in rows)}
sa=audio(source);ca=audio(candidate);assert sa==ca;checks['full_pcm_including_flush_samples_pts_order_exact']=True
# Read original frame population; compare geometry and temporal mapping with raw source decode.
source_rows=[]
with av.open(str(source)) as con:
 con.streams.video[0].codec_context.thread_count=1
 for i,f in enumerate(con.decode(video=0)):
  assert (f.width,f.height)==(640,368);assert f.pts==int(Fraction(i*1001,30)) and str(f.time_base)=='1/1000'
  source_rows.append({'index':i,'pts':f.pts,'time_base':str(f.time_base),'sha256_yuv420p':hashlib.sha256(f.to_ndarray(format='yuv420p').tobytes()).hexdigest()})
assert len(source_rows)==546
midpoints={};shots=[]
for c in cards:
 a=[i for i,s in enumerate(schedule) if c['card_id'] in s];midpoints[(a[0]+a[-1])//2]=c['card_id']
representatives=set(midpoints)|{0,545,579,584,585,605,624,625,626,665,685};decoded=[];decoded_frames={}
with av.open(str(candidate)) as con:
 con.streams.video[0].codec_context.thread_count=1
 for n,f in enumerate(con.decode(video=0)):
  i=indices[n];assert (f.width,f.height)==(640,368);assert f.pts==cp['video'][n]['pts'];arr=f.to_ndarray(format='yuv420p');delta=arr.astype(np.float32)-raw[i].astype(np.float32)
  row={'emitted_index':n,'input_index':i,'pts':f.pts,'time_base':str(f.time_base),'cards':schedule[i],'mse_vs_raw':float(np.mean(delta**2))}
  if i>=545 and not schedule[i]:row['clear_luma']={'min':int(arr[:368].min()),'max':int(arr[:368].max()),'mean':float(arr[:368].mean())};row['clear_chroma']=[int(arr[368:].min()),int(arr[368:].max())]
  if i in representatives:
   im=f.to_image();im.save(O/f'decoded_{i:03}.png');shots.append((i,im));decoded_frames[i]=im
  decoded.append(row)
assert len(decoded)==555;checks['555_actual_decoded_frames_geometry_pts_verified']=True
# Contact sheets compare freshly decoded output on left and independently reconstructed raw on right.
for offset in range(0,len(shots),5):
 subset=shots[offset:offset+5];sheet=Image.new('RGB',(1280,len(subset)*392),'#dddddd');dr=ImageDraw.Draw(sheet)
 for n,(i,im) in enumerate(subset):
  frame=av.VideoFrame.from_ndarray(np.array(raw[i]),format='yuv420p').to_image();sheet.paste(im,(0,n*392));sheet.paste(frame,(640,n*392));dr.text((8,n*392+370),f'Decoded input {i}, cards {schedule[i]}',fill='black');dr.text((648,n*392+370),'Independent pre-encode reconstruction',fill='black')
 sheet.save(O/f'comparison_{offset//5+1}.jpg',quality=94)
F=args[0];strict=subprocess.run([F,'-hide_banner','-nostdin','-threads','1','-xerror','-err_detect','explode','-i',str(candidate),'-map','0:a','-map','0:v','-threads','1','-f','null','-'],capture_output=True,creationflags=0x08000000|0x4000);(O/'strict_decode.log').write_bytes(strict.stderr);assert strict.returncode==0;checks['strict_ffmpeg_full_decode_exit_zero']=True
# Encoder provenance is inspected as a pinned record, not treated as independent execution proof.
er=J(C/'final_encoder_result.json');assert er['private_data']==h['extradata'];assert len(er['packets'])==555
for i,pk in zip(indices,er['packets']):assert pk['time']==round(Fraction(i*1001*10000000,30000));assert pk['duration']==round(Fraction((i+1)*1001*10000000,30000))-round(Fraction(i*1001*10000000,30000))
assert er['packets'][-1]['duration'] in [333666,333667]
for k,v in pins.items():assert sha(pathlib.Path(k))==v,(k,'final pin mismatch')
checks['all_input_and_producer_artifact_pins_rechecked']=True
result={'disposition':'DIAGNOSTIC_INTERMEDIATE_ONLY; NATIVE_EOF_HOLD_AND_CORRUPTION_FIX_UNPROVED','checks':checks,'headers':headers,'packets':{'source':sp,'candidate':cp},'audio':{'source':sa,'candidate':ca},'source_frames':source_rows,'decoded_frames':decoded,'cards_geometry':geometry,'transitions':transitions,'omitted':omitted,'sample_hold':hold,'last_real_sample_input':indices[-1],'last_real_sample_exact_seconds':str(Fraction(indices[-1]*1001,30000)),'approved_end_seconds':str(Fraction(693*1001,30000)),'recorded_dmo_last_sample':er['packets'][-1]}
dump('independent_audit.json',result);dump('pins_after.json',pins)
print(json.dumps({'checks':checks,'headers':headers,'last_input':indices[-1],'audio_samples':sa['samples'],'audio_sha':sa['full_pcm_sha256'],'transitions':transitions},indent=2),flush=True)






