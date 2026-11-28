exec(compile(open(__file__.replace('inspect_audio.py','render.py'),encoding='utf-8-sig').read().split('inputs={')[0],'setup','exec'))
for file in [S,O/'nc_intro_partial_review.mp4']:
 c=av.open(str(file)); print(str(file),[(s.type,str(s.time_base),s.start_time,s.duration,s.codec_context.name) for s in c.streams]); fs=list(c.decode(audio=0));print('audio',len(fs),[(f.pts,str(f.time_base),f.samples,f.format.name,f.layout.name) for f in fs[:3]],[(f.pts,str(f.time_base),f.samples) for f in fs[-2:]])
