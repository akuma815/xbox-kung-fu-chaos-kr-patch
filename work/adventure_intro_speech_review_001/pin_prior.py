import pathlib,json,hashlib
O=pathlib.Path(__file__).resolve().parent;P=O.parents[1]
h=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
files=[]
for name in ['adventure_4star_speech_transcription_001','adventure_remaining_speech_transcription_002','global_5star_speech_transcription_001','global_midstar_speech_transcription_001','remaining_subtitle_scope_002','closing_speech_path_001']:
 files.extend(x for x in (P/'work'/name).rglob('*') if x.is_file())
files.extend([P/'README.md',P/'extracted/disc/default.xbe'])
files.extend(P.rglob('STATUS.md'))
(O/'preservation_before.json').write_text(json.dumps({str(f):h(f) for f in files},indent=2))
