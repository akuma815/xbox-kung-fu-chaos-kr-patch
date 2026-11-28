import pathlib,json,hashlib,collections
P=pathlib.Path(r'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos');O=P/'work/nc_intro_asf_compatibility_001';r=json.loads((O/'asf_packet_audit.json').read_text());files={'source':P/'work/nc_intro_subtitles_001/source_verified.wmv','failed015':P/'work/nc_intro_complete_wmv_diagnostic_002/nine_card_q2.wmv','failed016':P/'work/nc_intro_microsoft_tail_dummy_002/nc_intro_microsoft_wmv8_tail7.wmv'}
res={}
for name,v in r.items():
 b=files[name].read_bytes();active={};objects=[];compressed=[]
 for f in v['fragments']:
  blob=b[f['file_offset']:f['file_offset']+f['size']];s=f['stream']
  if f['repl']==1:
   pos=0;n=0
   while pos<len(blob):
    ln=blob[pos];pos+=1;data=blob[pos:pos+ln];pos+=ln;assert len(data)==ln
    objects.append(dict(stream=s,size=ln,sha256=hashlib.sha256(data).hexdigest()));n+=1
   compressed.append(dict(packet=f['packet'],subpayload_count=n,timestamp_start=f['offset'],timestamp_delta=int(f['replhex'],16)));continue
  if f['offset']==0:
   assert s not in active;active[s]=(f,bytearray())
  st,acc=active[s];assert f['offset']==len(acc);assert f['object']==st['object'] and f['pts']==st['pts'] and f['object_size']==st['object_size'];acc.extend(blob)
  assert len(acc)<=st['object_size']
  if len(acc)==st['object_size']:
   objects.append(dict(stream=s,size=len(acc),sha256=hashlib.sha256(acc).hexdigest()));del active[s]
 assert not active
 # Per-stream compare since complete-object completion can alter cross-stream order.
 for s in [1,2]:
  assert [x for x in objects if x['stream']==s]==[{k:x[k] for k in ['stream','size','sha256']} for x in v['demux'] if x['stream']==s]
 res[name]=dict(all_fragment_ranges_contiguous=True,all_complete_object_hashes_match_demux=True,objects=len(objects),compressed_groups=compressed)
(O/'object_reassembly_verification.json').write_text(json.dumps(res,indent=2));print(json.dumps(res,indent=2))
