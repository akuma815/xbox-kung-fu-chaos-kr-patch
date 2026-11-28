import pathlib,sys,json,hashlib
P=pathlib.Path(r'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos');O=P/'work/nc_intro_blacktail_independent_001';sys.path.append(str(P/'work/local_asr_tooling_001/venv/Lib/site-packages'));import av
src=P/'work/nc_intro_blacktail_diagnostic_002/candidate_blacktail.wmv';data=bytearray(src.read_bytes())
with av.open(str(src)) as c:packet=next(p for p in c.demux(audio=0) if p.size);raw=bytes(packet)
pos=data.find(raw[:32]);assert pos>=0 and data.find(raw[:32],pos+1)<0;data[pos+16]^=1
out=O/'changed_audio.wmv';out.write_bytes(data)
with av.open(str(out)) as c:changed=bytes(next(p for p in c.demux(audio=0) if p.size))
assert raw!=changed
(O/'changed_audio_witness.json').write_text(json.dumps({'physical_mutation_offset':pos+16,'before_packet_sha256':hashlib.sha256(raw).hexdigest(),'after_packet_sha256':hashlib.sha256(changed).hexdigest(),'rejected_by':'exact audio packet equality','file_sha256':hashlib.sha256(data).hexdigest()},indent=2))
r=json.loads((O/'evidence.json').read_text(encoding='utf8'))
print('endpoint',r['audio_endpoint_sample_clock']);print('control vs candidate different frames',sum(a['sha']!=b['sha'] for a,b in zip(r['media']['control']['frames']['video'],r['media']['candidate']['frames']['video'])));print('stream info',[(k,v['streams']) for k,v in r['media'].items()])
