import pathlib,json,hashlib,ctypes,struct
import av,numpy as np
from PIL import Image,ImageDraw
ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
root=pathlib.Path.cwd(); out=root/'work/nc_intro_complete_independent_verify_001'
paths={'source':root/'work/nc_intro_subtitles_001/source_verified.wmv','mp4':root/'work/nc_intro_complete_preview_003/nc_intro_complete_review.mp4','wmv':root/'work/nc_intro_complete_wmv_diagnostic_002/nine_card_q2.wmv','prior_mp4':root/'work/nc_intro_partial_preview_002/nc_intro_partial_review.mp4'}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
report={'files':{},'audio':{},'video':{},'bindings':{}}
indices=[50,150,280,375,465,515,536,600,645]
for name,p in paths.items():
 report['files'][name]={'bytes':p.stat().st_size,'sha256':sha(p)}
 packets=[]
 with av.open(str(p)) as c:
  s=c.streams.audio[0];s.codec_context.thread_count=1
  for q in c.demux(s):
   if q.size:packets.append({'sha256':hashlib.sha256(bytes(q)).hexdigest(),'pts':str(q.pts*q.time_base) if q.pts is not None else None,'dts':str(q.dts*q.time_base) if q.dts is not None else None,'duration':str(q.duration*q.time_base),'bytes':q.size})
 with av.open(str(p)) as c:
  s=c.streams.audio[0];s.codec_context.thread_count=1;pcm=hashlib.sha256();frames=[]
  for f in c.decode(s):
   pcm.update(f.to_ndarray().tobytes());frames.append({'pts':str(f.pts*f.time_base) if f.pts is not None else None,'samples':f.samples,'rate':f.sample_rate,'format':f.format.name})
 report['audio'][name]={'packets':packets,'pcm_sha256':pcm.hexdigest(),'frames':frames}
 if name=='prior_mp4':continue
 pts=[]; contact=[];last=None;black_tail=[]
 with av.open(str(p)) as c:
  s=c.streams.video[0];s.codec_context.thread_count=1
  info={'codec':s.codec_context.name,'extradata':s.codec_context.extradata.hex(),'width':s.width,'height':s.height,'duration':str(s.duration*s.time_base) if s.duration else None}
  for i,f in enumerate(c.decode(s)):
   pts.append(str(f.pts*f.time_base));a=f.to_ndarray(format='rgb24');last=a
   if i in indices and name!='source':
    im=Image.fromarray(a);im.save(out/f'{name}_{i:03}.png');contact.append((i,im))
   if i>=546:
    crop=a[40:200] if name=='mp4' else a[:200]
    black_tail.append(int(crop.max()))
  info.update(frame_count=len(pts),pts=pts,last_frame_max=int(last.max()),held_tail_upper_picture_max=max(black_tail) if black_tail else None)
  report['video'][name]=info
 if contact:
  sheet=Image.new('RGB',(1280,5*440),(35,35,35));dr=ImageDraw.Draw(sheet)
  for j,(i,im) in enumerate(contact):
   x=(j%2)*640;y=(j//2)*440;sheet.paste(im,(x,y+25));dr.text((x+5,y+5),f'{name} frame {i}',fill='white')
  sheet.save(out/f'{name}_independent_contact.jpg',quality=93)
for name,folder in [('mp4','nc_intro_complete_preview_003'),('wmv','nc_intro_complete_wmv_diagnostic_002')]:
 plan=json.loads((root/'work'/folder/'render_plan.json').read_text('utf-8'));report['bindings'][name]={'input_hashes_match':all(sha(pathlib.Path(k))==v for k,v in plan['inputs'].items())}
 cards=json.loads((root/'work/nc_intro_complete_review_draft_002/nine_card_rendering_manifest.json').read_text('utf-8'))['cards']
 report['bindings'][name]['all_nine_cards_exact']=len(plan['cues'])==9 and all(any(b['cue_id']==a['card_id'] and b['unchanged_original_text']==a['korean_text'] and b['proposed_lines']==a['proposed_lines'] and all(b['proposed_extended_media_pts_interval'][k]==a['presentation_media_pts_interval'][k] for k in ['start_seconds','end_seconds']) for b in plan['cues']) for a in cards)
report['comparisons']={'wmv_packets_exact':report['audio']['source']['packets']==report['audio']['wmv']['packets'],'wmv_pcm_exact':report['audio']['source']['pcm_sha256']==report['audio']['wmv']['pcm_sha256'],'wmv_audio_frame_pts_exact':report['audio']['source']['frames']==report['audio']['wmv']['frames'],'mp4_aac_prior_packets_exact':report['audio']['mp4']['packets']==report['audio']['prior_mp4']['packets'],'mp4_aac_prior_pcm_exact':report['audio']['mp4']['pcm_sha256']==report['audio']['prior_mp4']['pcm_sha256']}
for name in ['source','wmv']:
 b=paths[name].read_bytes();guid=bytes.fromhex('a1dcab8c47a9cf118ee400c00c205365');i=b.index(guid);report['files'][name]['asf_file_properties']={'preroll_ms':struct.unpack_from('<Q',b,i+80)[0],'max_bitrate':struct.unpack_from('<I',b,i+100)[0]}
report['allocation_overflow']=paths['wmv'].stat().st_size-5449728
report['producer_warnings']=[l for l in (root/'work/nc_intro_complete_wmv_diagnostic_002/candidate_encode.log').read_text('utf-8').splitlines() if 'clip' in l.lower()]
old=json.loads((out/'draft_independent_audit.json').read_text('utf-8'));report['previous_inputs_unchanged']=all(sha(root/k)==v for k,v in old['input_hashes'].items())
(out/'media_independent_audit.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),'utf-8')
print(json.dumps({'comparisons':report['comparisons'],'bindings':report['bindings'],'files':report['files'],'video':{k:{a:b for a,b in v.items() if a!='pts'} for k,v in report['video'].items()},'producer_warnings':report['producer_warnings'],'previous_inputs_unchanged':report['previous_inputs_unchanged']},indent=2))

