exec((__import__('pathlib').Path(r'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos\work\nc_intro_asf_state_independent_001')/'verify_corrected.py').read_text())
sys.path.insert(0,str(P/'work/local_asr_tooling_001/venv/Lib/site-packages'));import av
out={}
for label,path in paths.items():
 c=av.open(str(path));demux=[(p.stream.index,p.pts,p.dts,p.duration,p.is_keyframe,hashlib.sha256(bytes(p)).hexdigest()) for p in c.demux() if p.size];c.close()
 c=av.open(str(path));frames=[]
 for fr in c.decode():
  arr=fr.to_ndarray(format='yuv420p') if isinstance(fr,av.VideoFrame) else fr.to_ndarray()
  frames.append((type(fr).__name__,fr.pts,str(fr.time_base),arr.shape,str(arr.dtype),hashlib.sha256(arr.tobytes()).hexdigest()))
 c.close();out[label]=dict(demux=demux,frames=frames)
assert out['016']==out['corrected'];(O/'decoded_identity.json').write_text(json.dumps(dict(equal=True,demux_count=len(out['016']['demux']),decoded_frames=len(out['016']['frames']),video_frames=sum(f[0]=='VideoFrame' for f in out['016']['frames']),audio_frames=sum(f[0]=='AudioFrame' for f in out['016']['frames']),details=out['016']),indent=2));print('Decoded identity PASS',len(out['016']['frames']))
