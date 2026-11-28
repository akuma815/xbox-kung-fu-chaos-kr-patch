from pathlib import Path
import struct,json,hashlib,sys
P=Path(r'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos');O=P/'work/nc_intro_asf_state_independent_001';r=json.loads((O/'independent_packet_parse.json').read_text());paths={'016':P/'work/nc_intro_microsoft_tail_dummy_002/nc_intro_microsoft_wmv8_tail7.wmv','corrected':P/'work/nc_intro_asf_compatibility_001/nc_intro_016_explicit_padding.wmv'}
objects={};index={};metadata={};intervals={}
for label,path in paths.items():
 b=path.read_bytes();objs={};ranges=[];order=[]
 for pk in r[label]['packets']:
  for f in pk['payloads']:
   assert f['replicated_length']==8
   key=(f['stream'],f['object'],f['pts']);off=f['offset'];length=f['length'];start=f['file_offset'];chunk=b[start:start+length]
   if key not in objs:objs[key]=bytearray();order.append(key)
   assert len(objs[key])==off,(label,key,off,len(objs[key]));objs[key].extend(chunk);assert len(objs[key])<=f['object_size']
   ranges.append((pk['packet'],key,off,off+length,f['object_size']))
 for pk,key,a,z,total in ranges:assert len(objs[key])==total
 objects[label]=[(key,bytes(objs[key])) for key in order];intervals[label]=ranges
 h=struct.unpack_from('<Q',b,16)[0];ds=struct.unpack_from('<Q',b,h+16)[0];assert ds==50+r[label]['packet_count']*r[label]['packet_size'];q=h+ds;assert b[q:q+16].hex()=='90080033b1e5cf1189f400a0c90349cb';isz=struct.unpack_from('<Q',b,q+16)[0];assert q+isz==len(b);count=struct.unpack_from('<I',b,q+52)[0];assert isz==56+count*6
 index[label]=[struct.unpack_from('<IH',b,q+56+i*6) for i in range(count)]
 p=30
 while p<h:
  s=struct.unpack_from('<Q',b,p+16)[0]
  if b[p:p+16].hex()=='a1dcab8c47a9cf118ee400c00c205365':assert struct.unpack_from('<Q',b,p+40)[0]==len(b);assert struct.unpack_from('<Q',b,p+56)[0]==r[label]['packet_count'];assert b[p+24:p+40]==b[h+24:h+40]==b[q+24:q+40]
  p+=s
 assert p==h
 metadata[label]=dict(bytes=len(b),header_size=h,data_size=ds,index_offset=q,index_size=isz,index_entries=count,objects=len(objs),affected=r[label]['affected_count'],omitted_padding=r[label]['omitted_padding_packets'])
assert objects['016']==objects['corrected']
maps=[]
for i,((start,count),(newstart,newcount)) in enumerate(zip(index['016'],index['corrected'])):
 matches=[]
 for oldpk,key,a,z,total in intervals['016']:
  if start<=oldpk<start+count:
   matches.extend(pk for pk,k,c,d,t in intervals['corrected'] if k==key and c<z and a<d)
 if count:
  assert matches;assert (newstart,newcount)==(min(matches),max(matches)-min(matches)+1),(i,(newstart,newcount),(min(matches),max(matches)))
 else:assert newcount==0
 maps.append(dict(entry=i,old=[start,count],new=[newstart,newcount],verified=True))
output=dict(metadata=metadata,ordered_raw_objects_and_pts_equal=True,index_mapping=maps)
(O/'corrected_independent_validation.json').write_text(json.dumps(output,indent=2));print(json.dumps(metadata,indent=2))
