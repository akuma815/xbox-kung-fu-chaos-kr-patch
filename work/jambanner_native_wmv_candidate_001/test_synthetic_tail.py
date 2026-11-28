import pathlib,sys,json,hashlib,ctypes
from fractions import Fraction
O=pathlib.Path(__file__).parent;P=O.parents[1];sys.path.insert(0,str(P/'work/local_asr_tooling_001/venv/Lib/site-packages'))
import av
ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
sha=lambda b:hashlib.sha256(b).hexdigest()
def fields(h):
 b=f'{int(h,16):032b}';return dict(fps=int(b[:5],2),bitrate_field=int(b[5:16],2),features=b[16:22],slice_code=int(b[22:25],2),reserved=b[25:])
def repeat(q,rows):
 # Source-proven field construction: P, quantizer, ROW skip selector, full row bitmap, table/mspel/ABT/RL/DC/MV choices.
 b='1'+format(q,'05b')+'10'+'1'*rows+'10'+'0'+'1'+'0'+'1'+'0'+'0';b+='0'*((-len(b))%8);return int(b,2).to_bytes(len(b)//8,'big')
analysis=json.loads((O/'corrected_input_and_tail_analysis.json').read_text());source_tail=analysis['terminal_no_picture_objects'];assert repeat(2,30).hex()=='8afffffffe50' and all(x['payload_hex']==repeat(2,30).hex() for x in source_tail)
candidate=O/'jambanner_development_explicit_padding.wmv';c=av.open(str(candidate));stream=c.streams.video[0];extra=stream.codec_context.extradata.hex();assert extra=='f6e8ae00';assert fields(extra)['features']==fields('f410ac80')['features']=='101011'
packets=[]
for p in c.demux(stream):
 if p.size:packets.append((bytes(p),p.pts,p.dts,p.duration,p.time_base))
c.close();assert len(packets)==209
payload=repeat(3,30);assert payload.hex()=='8efffffffe50';(O/'synthetic_480_terminal_repeat.bin').write_bytes(payload)
def test(tail):
 d=av.CodecContext.create('wmv2','r');d.width=640;d.height=480;d.extradata=bytes.fromhex(extra);d.thread_count=1;decoded=[];counts=[]
 for data,pts,dts,dur,tb in packets+tail:
  p=av.Packet(data);p.pts=pts;p.dts=dts;p.duration=dur;p.time_base=tb;fs=d.decode(p);counts.append(len(fs))
  decoded.extend([dict(pts=f.pts,timebase=str(f.time_base),sha256=sha(f.to_ndarray(format='yuv420p').tobytes())) for f in fs])
 fs=d.decode(None);decoded.extend([dict(pts=f.pts,timebase=str(f.time_base),sha256=sha(f.to_ndarray(format='yuv420p').tobytes())) for f in fs]);return decoded,counts
baseline,_=test([]);tail=[(payload,x['pts_ms'],x['pts_ms'],x['duration_ms'],Fraction(1,1000)) for x in source_tail];result,counts=test(tail);assert result==baseline and len(result)==209 and counts[-6:]==[0]*6
r=dict(status='BOUNDED_SYNTHETIC_TERMINAL_TEST_PASS_NOT_NATIVE_RUNTIME',candidate_sha256=sha(candidate.read_bytes()),source_features=fields('f410ac80'),candidate_features=fields(extra),reference017_features=fields('eee8be00'),source_tail_reproduced_from_fields=True,source_tail_hex=repeat(2,30).hex(),synthetic_tail_hex=payload.hex(),synthetic_tail_sha256=sha(payload),rows=30,columns=40,terminal_pts_ms=[x['pts_ms'] for x in source_tail],durations_ms=[x['duration_ms'] for x in source_tail],all_209_preexisting_decoded_picture_hashes_and_pts_unchanged=True,terminal_packets_produce_zero_new_pictures=True,no_following_real_picture=True,native_static_evidence={'row_selector':'0x2904D7..0x290510 mode2 maps to ROW state1','row_bitmap':'0x29040F..0x29046A consumes one row bit across codec+0x64 rows; all1 sets every macroblock skip','slice':'0x290E6D..0x290ED9 computes rows/slice-code for WMV2; bitmap loop independently uses full row count','features':'Source and candidate six syntax feature bits101011 identical; only nominal bitrate and slice-code differ','source_xbe_sha256':'ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635'},limits=['Software decoder recognizes all-skip before later fields; complete native execution not performed.','Native rounding state may change; only terminal use prevents later predicted picture impact.','No native EOF/audio-drain/transition acceptance proven.','Rejected base retains range defect; synthetic test tests repeat semantics only.'])
(O/'synthetic_tail_test.json').write_text(json.dumps(r,indent=2));print(json.dumps(r,indent=2))
