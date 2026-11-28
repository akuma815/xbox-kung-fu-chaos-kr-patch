import pathlib,sys,json,hashlib,ctypes
from fractions import Fraction
O=pathlib.Path(__file__).parent;P=O.parents[1];sys.path.insert(0,str(P/'work/local_asr_tooling_001/venv/Lib/site-packages'));import av
ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
sha=lambda b:hashlib.sha256(b).hexdigest();T=O/'jambanner_corrected_explicit_padding.wmv';analysis=json.loads((O/'corrected_input_and_tail_analysis.json').read_text());test=json.loads((O/'synthetic_tail_test.json').read_text());payload=bytes.fromhex(test['synthetic_tail_hex'])
c=av.open(str(T));extra=c.streams.video[0].codec_context.extradata;packets=[(bytes(p),p.pts,p.dts,p.duration,p.time_base) for p in c.demux(video=0) if p.size];c.close();assert len(packets)==215
hold=[(payload,x['pts_ms'],x['pts_ms'],x['duration_ms'],Fraction(1,1000)) for x in analysis['hold_no_picture_objects']];assert len(hold)==17
following=[p for p in packets if 7033<=int(p[1]*p[4]*1000)<=7500];assert len(following)==15 and all((p[0][0]>>7)==0 for p in following)
def decode(ps):
 d=av.CodecContext.create('wmv2','r');d.width=640;d.height=480;d.extradata=extra;d.thread_count=1;rows=[];no=[]
 for data,pts,dts,dur,tb in ps:
  p=av.Packet(data);p.pts=pts;p.dts=dts;p.duration=dur;p.time_base=tb;fs=d.decode(p)
  if not fs:no.append(int(pts*tb*1000))
  rows.extend([dict(pts=str(f.pts*f.time_base),sha256=sha(f.to_ndarray(format='yuv420p').tobytes())) for f in fs])
 assert not d.decode(None);return rows,no
baseline,_=decode(packets);new,no=decode(sorted(packets+hold,key=lambda p:p[1]*p[4]));assert baseline==new and len(new)==209;assert no==[x['pts_ms'] for x in analysis['no_picture_objects']]
r=dict(status='BOUNDED_17_POSITION_INSERTION_PASS',source_variant_sha256=sha(T.read_bytes()),inserted_pts_ms=[x['pts_ms'] for x in analysis['hold_no_picture_objects']],all232_video_object_pts_preservable=True,all209_decoded_picture_hashes_and_pts_identical=True,no_picture_pts_exact=no,following15_payloads_picture_type_zero_I=True,following_picture_pts_ms=[int(p[1]*p[4]*1000) for p in following],native_state_bound={'P_rounding_toggle':'0x291102 XOR codec+0x144,1;17 injections would invert state before next packet','next_real_I_reset':'0x290F63 tests picture type;type0 takes I branch ending0x291085 MOV codec+0x144,1 before returning','no_predicted_real_pictures_after_hold':'All15actual payload first bits0;no later real P consumes changed rounding. Terminal skips follow final black only.','scope':'This isolates observed rounding/prediction risk;not a complete native decoder-state equivalence proof.'},selection_recommendation='Prefer remux with all23no-picture positions, retaining original object PTS;no further video encode.',runtime_limit='Native scheduling,video lifetime/audio drain and transition still require exact-artifact test.')
(O/'middle_hold_insertion_test.json').write_text(json.dumps(r,indent=2));print(json.dumps(r,indent=2))
