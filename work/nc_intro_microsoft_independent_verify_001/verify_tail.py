import pathlib,sys,json,hashlib,struct,uuid,subprocess,ast
from fractions import Fraction
P=pathlib.Path(r'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos');O=P/'work/nc_intro_microsoft_independent_verify_001';C=P/'work/nc_intro_microsoft_wmv_candidate_001';T=P/'work/nc_intro_microsoft_tail_dummy_002'
sys.path.insert(0,str(P/'work/local_asr_tooling_001/venv/Lib/site-packages'));import av
# Reuse only my own independently written direct parsing helpers, not producer verification.
tree=ast.parse((O/'independent_verify.py').read_text('utf-8-sig'));exec(compile(ast.Module(body=[x for x in tree.body if isinstance(x,ast.FunctionDef) and x.name in ['sha','J','dump','asf','packets','audio']],type_ignores=[]),'own_helpers','exec'))
base=C/'nc_intro_microsoft_wmv8.wmv';tail=T/'nc_intro_microsoft_wmv8_tail7.wmv';source=P/'work/nc_intro_subtitles_001/source_verified.wmv'
expected='68dc6e83cf45b153542a999aaac4f7f2f5d10f81884364a4929adb5ef471d36d';assert sha(tail)==expected and tail.stat().st_size==4261025
bp=packets(base);tp=packets(tail);sp=packets(source);checks={}
assert len(tp['video'])==562 and tp['video'][:555]==bp['video'];checks['all_555_front_packet_payload_pts_dts_duration_order_exact']=True
assert tp['audio']==bp['audio']==sp['audio'];checks['all_65_wma_packets_exact']=True
raw=[]
with av.open(str(tail)) as c:
 for p in c.demux(video=0):
  if p.size:raw.append(bytes(p))
original_dummy=[]
with av.open(str(source)) as c:
 for p in c.demux(video=0):
  if p.size==5:original_dummy.append(bytes(p))
assert len(original_dummy)==143 and set(original_dummy)=={bytes.fromhex('8effffff28')}
rows=[]
for i,pk,data in zip(range(686,693),tp['video'][555:],raw[555:]):
 assert data==original_dummy[0];assert pk['pts']==round(Fraction(i*1001,30))
 bits=''.join(f'{b:08b}' for b in data);assert bits[0]=='1' and int(bits[1:6],2)==3 and bits[6:8]=='10' and bits[8:31]=='1'*23
 rows.append({'grid_index':i,'packet':pk,'hex':data.hex(),'p_picture':True,'qscale':3,'skip_type':'ROW','all_23_rows_skip':True,'remaining_bits':bits[31:]})
assert tp['video'][555]['pts']>tp['video'][554]['pts'];checks['exactly_seven_original_allskip_packets_only_after_last_real_sample']=True
bh=asf(base);th=asf(tail);assert bh==th;checks['asf_type_data_dimensions_buffer_extradata_duration_exact']=True
features={}
for name,h in [('source',asf(source)),('base',bh),('tail',th)]:
 n=int(h['extradata'],16);features[name]={'fps':n>>27,'bitrate':((n>>16)&2047)*1024,'flags':{k:(n>>shift)&1 for k,shift in [('mspel',15),('loop_filter',14),('abt',13),('j_type',12),('top_left_mv',11),('per_mb_rl',10)]},'slice_code':(n>>7)&7}
assert features['source']['flags']==features['base']['flags']==features['tail']['flags'];assert features['source']['slice_code']==1 and features['base']['slice_code']==4
checks['six_flags_equal_source_slice_code_difference_explicit']=True
# Full video hashes, not a representative subset.
def video(p):
 with av.open(str(p)) as c:
  c.streams.video[0].codec_context.thread_count=1
  return [{'pts':f.pts,'time_base':str(f.time_base),'dimensions':[f.width,f.height],'sha256':hashlib.sha256(f.to_ndarray(format='yuv420p').tobytes()).hexdigest()} for f in c.decode(video=0)]
bv=video(base);tv=video(tail);assert len(tv)==555 and tv==bv;checks['all_555_decoded_video_pixels_pts_equal_base']=True
sa=audio(source);ta=audio(tail);assert ta==sa;checks['full_pcm_samples_pts_order_hash_exact']=True
F=J(C/'render_command.json')[0];r=subprocess.run([F,'-hide_banner','-nostdin','-threads','1','-xerror','-err_detect','explode','-i',str(tail),'-map','0:a','-map','0:v','-threads','1','-f','null','-'],capture_output=True,creationflags=0x08000000|0x4000);(O/'tail_strict_decode.log').write_bytes(r.stderr);assert r.returncode==0;checks['tail_strict_full_decode_exit_zero']=True
# Original baseline pins remain intact, and exact tail candidate is rechecked.
for k,v in J(O/'pins_after.json').items():assert sha(pathlib.Path(k))==v
assert sha(tail)==expected;checks['all_baseline_pins_and_exact_tail_rechecked']=True
end=Fraction(0)
for frame in ta['frames']:
 if frame['pts'] is not None:end=Fraction(frame['pts'])*Fraction(frame['time_base'])
 end+=Fraction(frame['samples'],frame['rate'])
assert Fraction(tp['video'][-1]['pts'])*Fraction(tp['video'][-1]['time_base'])>end
result={'candidate_path':str(tail),'sha256':expected,'bytes':tail.stat().st_size,'checks':checks,'features':features,'tail_packets':rows,'headers':th,'decoded_video':tv,'audio':ta,'valid_pcm_end_seconds':float(end),'final_packet_seconds':float(Fraction(tp['video'][-1]['pts'])*Fraction(tp['video'][-1]['time_base'])),'reference':'https://raw.githubusercontent.com/FFmpeg/FFmpeg/master/libavcodec/wmv2dec.c decode_ext_header lines 356-388; picture-header all-skip recognition lines 390-417; secondary header lines 459-495; accessed 2026-11-08','limits':'FFmpeg suppresses allskip packets: 562 packets still decode to 555 pictures. Native allskip execution, middle holds, EOF/drain, skip/re-entry and corruption fix are not proved. Last packet after audio end strengthens temporal representation only; exact 23.1231 endpoint is not proved by duration.'}
dump('tail_independent_audit.json',result);print(json.dumps({'checks':checks,'features':features,'pcm_end':float(end),'last_packet':result['final_packet_seconds']},indent=2))

