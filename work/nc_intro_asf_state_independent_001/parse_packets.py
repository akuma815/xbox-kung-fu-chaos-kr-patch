from pathlib import Path
import struct,json,hashlib
P=Path(r'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos');O=P/'work/nc_intro_asf_state_independent_001'
files={'original':'nc_intro_subtitles_001/source_verified.wmv','015':'nc_intro_complete_wmv_diagnostic_002/nine_card_q2.wmv','016':'nc_intro_microsoft_tail_dummy_002/nc_intro_microsoft_wmv8_tail7.wmv','corrected':'nc_intro_asf_compatibility_001/nc_intro_016_explicit_padding.wmv'}
result={}
for label,path in files.items():
 b=(P/'work'/path).read_bytes();u64=lambda p:struct.unpack_from('<Q',b,p)[0];u32=lambda p:struct.unpack_from('<I',b,p)[0];header=u64(16);obj=30;size=None
 while obj<header:
  if b[obj:obj+16].hex()=='a1dcab8c47a9cf118ee400c00c205365':size=u32(obj+92);assert size==u32(obj+96);preroll=u64(obj+80)
  obj+=u64(obj+16)
 assert obj==header and size
 n=u64(header+40);st=header+50;last=0;last_index=None;bad=[];packets=[]
 for index in range(n):
  d=b[st+index*size:st+(index+1)*size];pos=0
  if d[0]&128:pos=1+(d[0]&15)
  flags,prop=d[pos:pos+2];pos+=2
  def field(t):
   global pos
   nbytes=(0,1,2,4)[t];x=int.from_bytes(d[pos:pos+nbytes],'little');pos+=nbytes;return x
  length=field((flags>>5)&3) or size;seq=field((flags>>1)&3);pt=(flags>>3)&3;pad=field(pt)
  if pt:last=pad;last_index=index
  send=int.from_bytes(d[pos:pos+4],'little');duration=int.from_bytes(d[pos+4:pos+6],'little');pos+=6
  multi=flags&1
  if multi:count=d[pos]&63;lt=d[pos]>>6;pos+=1
  else:count=1;lt=0
  payloads=[]
  for k in range(count):
   stream=field(prop>>6);number=field((prop>>4)&3);offset=field((prop>>2)&3);rl=field(prop&3);rep=d[pos:pos+rl];pos+=rl
   plen=field(lt) if multi else length-pad-pos
   assert plen>=0
   item=dict(keyframe=bool(stream&128),stream=stream&127,object=number,offset=offset,length=plen,pts=int.from_bytes(rep[4:8],'little') if rl>=8 else None,object_size=int.from_bytes(rep[:4],'little') if rl>=8 else None,replicated_length=rl,file_offset=st+index*size+pos,payload_sha256=hashlib.sha256(d[pos:pos+plen]).hexdigest());payloads.append(item)
   if not multi and not pt and last:bad.append(dict(packet=index,previous_explicit_packet=last_index,stale_padding=last,expected=plen,native=plen-last,**{k:v for k,v in item.items() if k!='length'}))
   pos+=plen
  assert pos+pad==length
  packets.append(dict(send=send,duration=duration,packet=index,padding_type=pt,padding=pad,multiple=bool(multi),payloads=payloads))
 result[label]=dict(sha256=hashlib.sha256(b).hexdigest(),packet_size=size,packet_count=n,preroll=preroll,omitted_padding_packets=sum(x['padding_type']==0 for x in packets),affected_count=len(bad),affected=bad,packets=packets)
(O/'independent_packet_parse.json').write_text(json.dumps(result,indent=2));print(json.dumps({k:{key:val for key,val in v.items() if key!='packets' and (key!='affected' or k=='016')} for k,v in result.items()},indent=2))



