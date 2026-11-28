exec(compile(open(__file__.replace('verify.py','build.py'),encoding='utf-8-sig').read().split('commands={};')[0],'setup','exec'))
# Import read-only header and media inspection functions only, not prior executable code.
FPROP=bytes.fromhex('a1dcab8c47a9cf118ee400c00c205365')
tree=ast.parse((P/'work/nc_intro_burnin_feasibility_001/verify.py').read_text('utf-8-sig'));node=ast.Module(body=[x for x in tree.body if isinstance(x,ast.FunctionDef) and x.name in ['header','inspect']],type_ignores=[]);code=ast.unparse(node).replace('thread_count = 2','thread_count = 1');exec(compile(code,'readonly_inspect','exec'))
paths={'source':S,'control':B/'control_q2.wmv','candidate':O/'nine_card_q2.wmv'};files={k:inspect(v,k) for k,v in paths.items()};src=files['source'];checks={}
for k in ['control','candidate']:
 f=files[k];a=next(s for s in src['streams'] if s['type']=='audio');b=next(s for s in f['streams'] if s['type']=='audio');fields=['codec','codec_tag','bit_rate','time_base','extradata_hex','sample_rate','channels','format']
 checks[k]={'all_audio_packets_and_timing_identical':src['packets']['audio']==f['packets']['audio'],'all_pcm_and_decoded_timing_identical':src['audio_decoded']==f['audio_decoded'],'audio_parameters_identical':all(a[x]==b[x] for x in fields)};assert all(checks[k].values())
cs={k:av.open(str(p)) for k,p in paths.items()}
for c in cs.values():c.streams.video[0].codec_context.thread_count=1
its={k:iter(c.decode(video=0)) for k,c in cs.items()};rows=[];mse=[];changedframes=0;outside=0;shots=[];lastsrc=None
chosen={0,50,150,242,243,280,329,330,375,416,417,465,515,536,550,570,600,645,690,692}
for i in range(693):
 if i<546:lastsrc=next(its['source']);sa=lastsrc.to_ndarray(format='yuv420p')
 cf=next(its['control']);nf=next(its['candidate']);ca=cf.to_ndarray(format='yuv420p');na=nf.to_ndarray(format='yuv420p');t=float(nf.pts*nf.time_base);assert cf.pts==nf.pts and cf.time_base==nf.time_base
 active=plan['frames'][i]['subtitle_ids'];expected=[cue['cue_id'] for cue in cues if cue['proposed_extended_media_pts_interval']['start_seconds']<=t<cue['proposed_extended_media_pts_interval']['end_seconds']];assert active==expected,(i,active,expected)
 if i<546:mse.append(float(np.mean((sa.astype(np.float64)-ca)**2)))
 else:assert np.all(ca[:368]==16) and np.all(ca[368:]==128)
 if i>=545 and not active:assert np.all(na[:368]==16) and np.all(na[368:]==128)
 different=np.any(ca!=na);changedframes+=int(different)
 mask=np.array(masks[active[0]])[:,:,3]>0 if active else np.zeros((368,640),dtype=bool)
 diff_y=ca[:368]!=na[:368];outside_count=int(np.count_nonzero(diff_y & ~mask));outside+=outside_count
 row={'index':i,'source_index':min(i,545),'source_pts':float(lastsrc.pts*lastsrc.time_base),'output_pts':t,'output_raw_pts':nf.pts,'output_time_base':str(nf.time_base),'added_hold':i>=546,'cues':active,'candidate_yuv_sha256':hashlib.sha256(na.tobytes()).hexdigest(),'control_yuv_sha256':hashlib.sha256(ca.tobytes()).hexdigest(),'luma_differences_outside_alpha_mask':outside_count}
 if i in chosen:
  fn=f'actual_candidate_{i:03d}.png';nf.to_image().save(O/fn);shots.append((fn,nf.to_image()));row['capture']=fn
 rows.append(row)
assert all(next(it,None) is None for it in its.values())
for c in cs.values():c.close()
maxdelta=max(abs(r['source_pts']-r['output_pts']) for r in rows[:546]);assert maxdelta<=.0010000001
assert rows[-1]['output_pts']>=plan['source_audio_valid_end'];assert len({cue for r in rows for cue in r['cues']})==9
held=[]
for h in plan['held']:
 rr=[r for r in rows if h['start_media_pts_estimate']<=r['output_pts']<h['end_media_pts_estimate']];assert rr and all(not r['cues'] for r in rr);held.append({'cue_id':h['cue_id'],'blank_frame_count':len(rr)})
for k in ['control','candidate']:
 r=subprocess.run([F,'-hide_banner','-nostdin','-threads','1','-xerror','-err_detect','explode','-i',str(paths[k]),'-map','0:a','-map','0:v','-threads','1','-f','null','-'],capture_output=True,creationflags=0x08000000|0x4000);(O/(k+'_full_decode.log')).write_bytes(r.stderr);assert r.returncode==0;checks[k]['strict_full_decode_exit']=r.returncode
assert all(sha(pathlib.Path(k))==v for k,v in pins.items())
# Read only the named original extent; never write game media.
with (P/'original/Kung Fu Chaos (USA, Asia) (En,Fr,De).iso').open('rb') as f:f.seek(3472615424); extent=f.read(5448871)
assert extent==S.read_bytes()
summary={'audio_checks':checks,'source_pictures':546,'candidate_pictures':693,'held_added_pictures':147,'first_added_pts':rows[546]['output_pts'],'final_picture_pts':rows[-1]['output_pts'],'audio_valid_end':plan['source_audio_valid_end'],'maximum_source_picture_pts_delta_ms':maxdelta*1000,'control_source_aggregate_yuv_psnr_db':10*math.log10(255**2/np.mean(mse)),'control_candidate_differing_frames':changedframes,'control_candidate_luma_differences_outside_caption_alpha_pixels':outside,'source_bytes':S.stat().st_size,'source_allocated_bytes':2661*2048,'candidate_bytes':paths['candidate'].stat().st_size,'candidate_sectors':math.ceil(paths['candidate'].stat().st_size/2048),'candidate_sha256':sha(paths['candidate']),'fits_original_extent':paths['candidate'].stat().st_size<=5448871,'fits_original_allocation':paths['candidate'].stat().st_size<=2661*2048,'source_extent_and_all_pins_unchanged':True,'blank_group_checks':held,'input_glyph_coverage_and_bounds_pass':True,'limits':['Nine review cards cover eight groups; no final whole-meaning or timing approval.','Lossy re-encode changes pixels outside captions. No source pixel identity claim.','Actual WMA packets and PCM preserved, including untimestamped decoder flush frame.','Changed WMV2 codec extradata and ASF metadata/preroll/duration are not target compatibility evidence.','File-only decode, not game/ISO insertion, playback, audio-drain, skip/re-entry or transition verification.']}
(O/'verification.json').write_text(json.dumps({'summary':summary,'files':files,'frames':rows,'control_source_frame_mse':mse},ensure_ascii=False,indent=2),'utf-8')
sheet=Image.new('RGB',(1280,400*math.ceil(len(shots)/2)),(235,235,235));dr=ImageDraw.Draw(sheet)
for i,(fn,img) in enumerate(shots):x=i%2*640;y=i//2*400;sheet.paste(img,(x,y));dr.text((x+8,y+372),fn,fill='black')
sheet.save(O/'actual_candidate_contact.jpg',quality=92)
print(json.dumps(summary,indent=2),flush=True)
