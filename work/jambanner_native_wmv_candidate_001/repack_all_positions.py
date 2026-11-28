import pathlib,sys,json,struct,hashlib,collections
P=pathlib.Path(r'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos');O=P/'work/jambanner_native_wmv_candidate_001';sys.path.insert(0,str(P/'work/local_asr_tooling_001/venv/Lib/site-packages'));import av
S=O/'jambanner_all_positions_intermediate.wmv';T=O/'jambanner_all_positions_explicit_padding.wmv';assert not T.exists(), "Do not overwrite the frozen diagnostic; reproduce in a fresh output directory."
b=S.read_bytes();assert hashlib.sha256(b).hexdigest()=='d34ecb64e98a9c26529a5af63ac7bb21d9aaab20805d0ba97d38e9b241946394'
r=json.loads((O/'all_positions_mux_audit.json').read_text());header_size=struct.unpack_from('<Q',b,16)[0];header=bytearray(b[:header_size]);packets=[];cur=[];used=14;send=None; packet_map=collections.defaultdict(set);object_map=collections.defaultdict(set);send_end=0
# EC3, flags1, property1, padding2, send4, duration2, payload-count1 =14.
def flush():
 global cur,used,send,send_end
 if not cur:return
 pad=20480-used
 packet=b'\x82\0\0\x11\x5d'+struct.pack('<HIH',pad,send,send_end-send)+bytes([0x80|len(cur)])+b''.join(cur)+bytes(pad)
 assert len(packet)==20480
 packets.append(packet);cur=[];used=14;send=None;send_end=0
for f in r['fragments']:
 assert f['repl']==8
 data=b[f['file_offset']:f['file_offset']+f['size']];offset=f['offset'];pos=0
 if f['stream']==1:
  assert f['offset']==0 and f['size']==f['object_size']
  if len(cur)==63 or 20480-used<17+len(data):flush()
 while pos<len(data):
  if len(cur)==63 or 20480-used<=17:flush()
  take=min(len(data)-pos,20480-used-17)
  raw=bytes([f['stream']|(128 if f['key'] else 0),f['object']])+struct.pack('<IBIIH',offset,8,f['object_size'],f['pts'],take)+data[pos:pos+take]
  assert len(raw)==17+take
  oldpk=r['packets'][f['packet']];send=oldpk['send'] if send is None else min(send,oldpk['send']);send_end=max(send_end,oldpk['send']+oldpk['duration']);object_map[(f['stream'],f['pts'],f['object'])].add(len(packets))
  packet_map[f["packet"]].add(len(packets));cur.append(raw);used+=len(raw);pos+=take;offset+=take
flush()
datahead=bytearray(b[header_size:header_size+50]);struct.pack_into('<Q',datahead,16,50+20480*len(packets));struct.pack_into('<Q',datahead,40,len(packets))
old_index_start=header_size+struct.unpack_from('<Q',b,header_size+16)[0];index=bytearray(b[old_index_start:]);assert index[:16].hex()=='90080033b1e5cf1189f400a0c90349cb';entries=struct.unpack_from('<I',index,52)[0];assert len(index)==56+entries*6
index_map=[]
for j in range(entries):
 old_start,old_count=struct.unpack_from('<IH',index,56+j*6)
 key=next(f for f in r['fragments'] if f['packet']==old_start and f['stream']==2 and f['offset']==0 and f['key']);covered=object_map[(2,key['pts'],key['object'])]
 new_start=min(covered);new_count=max(covered)-new_start+1
 struct.pack_into('<IH',index,56+j*6,new_start,new_count);index_map.append(dict(old_start=old_start,old_count=old_count,new_start=new_start,new_count=new_count))
struct.pack_into('<I',index,48,max(x['new_count'] for x in index_map))
(O/'all_positions_simple_index_mapping.json').write_text(json.dumps(index_map,indent=2))
final_size=header_size+50+20480*len(packets)+len(index)
p=30
while p<header_size:
 sz=struct.unpack_from('<Q',header,p+16)[0]
 if header[p:p+16].hex()=='a1dcab8c47a9cf118ee400c00c205365':struct.pack_into('<Q',header,p+40,final_size);struct.pack_into('<Q',header,p+56,len(packets))
 p+=sz
assert p==header_size
out=bytes(header)+bytes(datahead)+b''.join(packets)+bytes(index);assert len(out)==final_size;T.write_bytes(out)
def inspect(path):
 c=av.open(str(path));ss=[dict(index=s.index,type=s.type,codec=s.codec_context.name,extra=s.codec_context.extradata.hex(),timebase=str(s.time_base)) for s in c.streams];pp=[]
 for x in c.demux():
  if x.size:pp.append(dict(stream=x.stream.index,pts=x.pts,dts=x.dts,duration=x.duration,timebase=str(x.time_base),key=x.is_keyframe,size=x.size,sha256=hashlib.sha256(bytes(x)).hexdigest()))
 c.close();return ss,pp
ss,sp=inspect(S);ts,tp=inspect(T);assert ss==ts;assert sp==tp
manifest=dict(source_sha256=hashlib.sha256(b).hexdigest(),output_sha256=hashlib.sha256(out).hexdigest(),size=len(out),packets=len(packets),source_packets=r['summary']['packet_count'],media_objects=len(sp),all_demux_payload_pts_dts_duration_key_flags_identical=True,stream_codec_data_identical=True,packet_timing_source_envelope=True,trailing_simple_index_omitted=False,simple_index_entries=entries,all_index_entries_keyframe_selection_preserved=True,index_counts_cover_complete_keyframe=True)
(O/'all_positions_repack_manifest.json').write_text(json.dumps(manifest,indent=2));print(json.dumps(manifest,indent=2))
