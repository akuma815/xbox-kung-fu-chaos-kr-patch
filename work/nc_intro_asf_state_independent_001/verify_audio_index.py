# Additional independent packet-integrity checks, invoked after verify_final.py.
exec((__import__('pathlib').Path(r'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos\work\nc_intro_asf_state_independent_001')/'verify_final.py').read_text())
checks={}
for label,path in paths.items():
 b=path.read_bytes();q=metadata[label]['index_offset'];maxcount=struct.unpack_from('<I',b,q+48)[0];interval=struct.unpack_from('<Q',b,q+40)[0];assert maxcount==max(x[1] for x in index[label])
 audio=[f for pk in r[label]['packets'] for f in pk['payloads'] if f['stream']==1]
 checks[label]=dict(audio_fragments=len(audio),audio_continuations=sum(f['offset']!=0 for f in audio),audio_split_objects=sum(f['offset']==0 and f['length']!=f['object_size'] for f in audio),index_max_packet_count=maxcount,index_interval=interval)
assert checks['corrected']['audio_continuations']==0 and checks['corrected']['audio_split_objects']==0
assert checks['016']['index_interval']==checks['corrected']['index_interval']
(O/'final_audio_index_checks.json').write_text(json.dumps(checks,indent=2));print(checks)
