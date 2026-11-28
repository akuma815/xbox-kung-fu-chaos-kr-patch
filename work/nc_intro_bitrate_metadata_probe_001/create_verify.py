import pathlib,sys,json,struct,uuid,hashlib,subprocess,ctypes
P=pathlib.Path(r'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos');O=P/'work/nc_intro_bitrate_metadata_probe_001';S=P/'work/nc_intro_complete_wmv_diagnostic_002/nine_card_q2.wmv';T=O/'nine_card_q2_bitrate1727_only.wmv'
ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
sys.path.insert(0,str(P/'work/local_asr_tooling_001/venv/Lib/site-packages'));import av
sha=lambda x:hashlib.sha256(x).hexdigest()
b=S.read_bytes();assert sha(b)=='0f33ed6c4d44a794e13cf6d83c3f217c6b950ee5fd85b3aec91dfbfaed400b39';headsize=struct.unpack_from('<Q',b,16)[0];n=struct.unpack_from('<I',b,24)[0];p=30;matches=[];objects=[]
for i in range(n):
 guid=str(uuid.UUID(bytes_le=b[p:p+16]));size=struct.unpack_from('<Q',b,p+16)[0];assert size>=24 and p+size<=headsize;objects.append(dict(offset=p,guid=guid,size=size))
 if guid=='b7dc0791-a9b7-11cf-8ee6-00c00c205365' and str(uuid.UUID(bytes_le=b[p+24:p+40]))=='bc19efc0-5b4d-11cf-a8fd-00805f5c442b':
  ds=struct.unpack_from('<I',b,p+64)[0];d=p+78;fmt=struct.unpack_from('<H',b,d+9)[0];bi=struct.unpack_from('<I',b,d+11)[0];assert ds==55 and fmt==bi==44;assert b[d+27:d+31]==b'WMV2';assert struct.unpack_from('<H',b,p+72)[0]&127==2;matches.append(d+51)
 p+=size
assert p==headsize and len(matches)==1
pos=matches[0];old=b[pos:pos+4];assert old.hex()=='e8c3b480';oldint=int.from_bytes(old,'big');mask=((1<<11)-1)<<16;newint=(oldint&~mask)|(1727<<16);new=newint.to_bytes(4,'big');assert new.hex()=='eebfb480';assert (oldint^newint)&~mask==0
out=b[:pos]+new+b[pos+4:];diff=[i for i,(x,y) in enumerate(zip(b,out)) if x!=y];assert len(out)==len(b) and diff==[pos,pos+1]
with T.open('xb') as f:f.write(out)
assert T.read_bytes()==out

def inspect(path):
 c=av.open(str(path));packets=[]
 for pkt in c.demux():
  if pkt.size:packets.append(dict(stream=pkt.stream.index,type=pkt.stream.type,pts=pkt.pts,dts=pkt.dts,duration=pkt.duration,time_base=str(pkt.time_base),size=pkt.size,key=pkt.is_keyframe,sha256=sha(bytes(pkt))))
 c.close();c=av.open(str(path))
 for s in c.streams:s.codec_context.thread_count=1
 frames=[]
 for f in c.decode():
  isvideo=isinstance(f,av.VideoFrame);arr=f.to_ndarray(format='yuv420p') if isvideo else f.to_ndarray();frames.append(dict(type='video' if isvideo else 'audio',pts=f.pts,time_base=str(f.time_base),shape=arr.shape,dtype=str(arr.dtype),sha256=sha(arr.tobytes())))
 c.close();return dict(packets=packets,frames=frames)
a=inspect(S);v=inspect(T);assert a==v
F=json.loads((P/'work/non_title_subtitle_plan_001/evidence.json').read_text())['ffmpeg'];cmd=[F,'-hide_banner','-nostdin','-threads','1','-xerror','-err_detect','explode','-i',str(T),'-map','0:a','-map','0:v','-threads','1','-f','null','-'];r=subprocess.run(cmd,capture_output=True,creationflags=0x08000000|0x4000);(O/'variant_full_decode.log').write_bytes(r.stderr);assert r.returncode==0
assert S.read_bytes()==b
res=dict(source=str(S),source_sha256=sha(b),variant=str(T),variant_sha256=sha(out),length=len(out),unique_video_extension_offset=pos,old_hex=old.hex(),new_hex=new.hex(),changed_byte_offsets=diff,bit_mask_hex=hex(mask),all_other_bytes_identical=True,asf_header_objects=objects,all_packets_identical=True,all_decoded_frames_and_timing_identical=True,video_frames=sum(x['type']=='video' for x in a['frames']),audio_frames=sum(x['type']=='audio' for x in a['frames']),audio_packets=sum(x['type']=='audio' for x in a['packets']),strict_ffmpeg_decode_exit=r.returncode,strict_decode_command=cmd,source_unchanged=True,scope='Metadata-only diagnostic; not native Xbox compatibility or fix evidence',verified_packets=a['packets'],verified_frames=a['frames'])
(O/'verification.json').write_text(json.dumps(res,indent=2),'utf-8');print(json.dumps({k:v for k,v in res.items() if k not in ['verified_packets','verified_frames','asf_header_objects']},indent=2))
