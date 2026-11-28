from pathlib import Path
O=Path(r'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos\work\nc_intro_asf_state_independent_001')
s=(O/'verify_corrected.py').read_text();s=s[:s.index('maps=[]')]
exec(s)
assert r['corrected']['sha256']=='04a0962b2f8f3140b26b32fb86de6f195a070863fcdcc5324a7e17511689e4fc'
maps=[]
for i,((start,count),(newstart,newcount)) in enumerate(zip(index['016'],index['corrected'])):
 keys=[(f['stream'],f['object'],f['pts']) for f in r['016']['packets'][start]['payloads'] if f['stream']==2 and f['keyframe'] and f['offset']==0]
 assert len(keys)==1,(i,keys)
 key=keys[0];pkts=[pk for pk,k,a,z,total in intervals['corrected'] if k==key]
 assert (newstart,newcount)==(min(pkts),max(pkts)-min(pkts)+1)
 maps.append(dict(entry=i,old=[start,count],new=[newstart,newcount],object=key,verified=True))
timing=[]
for p in r['corrected']['packets']:
 oldset=set()
 for newpk,k,a,z,t in intervals['corrected']:
  if newpk==p['packet']:
   oldset.update(oldpk for oldpk,key,c,d,total in intervals['016'] if k==key and c<z and a<d)
 expected_start=min(r['016']['packets'][n]['send'] for n in oldset);expected_end=max(r['016']['packets'][n]['send']+r['016']['packets'][n]['duration'] for n in oldset)
 assert p['send']==expected_start and p['duration']==expected_end-expected_start
 timing.append(dict(packet=p['packet'],contributors=sorted(oldset),send=p['send'],duration=p['duration']))
output=dict(corrected_sha256=r['corrected']['sha256'],metadata=metadata,ordered_raw_objects_and_pts_equal=True,index_keyframe_mapping=maps,packet_timing_envelopes=timing)
(O/'final_corrected_validation.json').write_text(json.dumps(output,indent=2));print('FINAL PACKET/RAW/INDEX/TIMING PASS')

