import pathlib,struct,json,hashlib,collections,sys
P=pathlib.Path(r'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos');O=P/'work/jambanner_native_wmv_candidate_001'
sys.path.insert(0,str(P/'work/local_asr_tooling_001/venv/Lib/site-packages'))
import av
files={'source':P/'work/nc_intro_subtitles_001/source_verified.wmv','failed015':P/'work/nc_intro_complete_wmv_diagnostic_002/nine_card_q2.wmv','failed016':P/'work/nc_intro_microsoft_tail_dummy_002/nc_intro_microsoft_wmv8_tail7.wmv'}
def audit(path):
 b=path.read_bytes();hs=struct.unpack_from('<Q',b,16)[0];assert b[hs:hs+16].hex()=='3626b2758e66cf11a6d900aa0062ce6c';n=struct.unpack_from('<Q',b,hs+40)[0];rows=[];frags=[]
 for pi in range(n):
  st=hs+50+pi*20480;d=b[st:st+20480];p=0
  ec=d[p];p+=1
  if ec&128:p+=ec&15
  else:p-=1
  flags,prop=d[p:p+2];p+=2
  def val(t):
   nonlocal p
   z=[0,1,2,4][t];v=int.from_bytes(d[p:p+z],'little');p+=z;return v
  plen=val((flags>>5)&3);seq=val((flags>>1)&3);pad=val((flags>>3)&3);send=int.from_bytes(d[p:p+4],'little');dur=int.from_bytes(d[p+4:p+6],'little');p+=6
  multi=flags&1;pf=d[p] if multi else 1;p+=int(bool(multi));cnt=pf&63;pt=(pf>>6)&3
  row=dict(packet=pi,flags=flags,property=prop,sequence=seq,padding=pad,send=send,duration=dur,payload_count=cnt,payload_flags=pf)
  for j in range(cnt):
   stream=val((prop>>6)&3);obj=val((prop>>4)&3);offset=val((prop>>2)&3);repl=val(prop&3);r=d[p:p+repl];p+=repl
   ln=val(pt) if multi else (plen or 20480)-pad-p
   blob=d[p:p+ln];p+=ln
   assert len(blob)==ln
   frags.append(dict(packet=pi,payload=j,stream=stream&127,key=bool(stream&128),object=obj,offset=offset,repl=repl,replhex=r.hex(),object_size=int.from_bytes(r[:4],'little') if repl>=8 else None,pts=int.from_bytes(r[4:8],'little') if repl>=8 else None,size=ln,file_offset=st+p-ln,sha256=hashlib.sha256(blob).hexdigest()))
  assert p+pad==(plen or 20480),(pi,p,pad,plen)
  rows.append(row)
 c=av.open(str(path));dem=[dict(stream=x.stream.index+1,pts=x.pts,size=x.size,sha256=hashlib.sha256(bytes(x)).hexdigest()) for x in c.demux() if x.size];c.close()
 summary={'sha256':hashlib.sha256(b).hexdigest(),'packet_count':n,'packet_flags':dict(collections.Counter(x['flags'] for x in rows)),'property_flags':dict(collections.Counter(x['property'] for x in rows)),'payload_flags':dict(collections.Counter(x['payload_flags'] for x in rows)),'sequence_range':[min(x['sequence'] for x in rows),max(x['sequence'] for x in rows)],'send_range':[rows[0]['send'],rows[-1]['send']],'max_payloads':max(x['payload_count'] for x in rows),'replicated_lengths':dict(collections.Counter(x['repl'] for x in frags)),'stream_stats':{s:{'fragments':len(f:=[x for x in frags if x['stream']==s]),'continuations':sum(x['offset']>0 for x in f),'max_offset':max(x['offset'] for x in f),'max_object':max(x['object_size'] or 0 for x in f),'object_numbers':[min(x['object'] for x in f),max(x['object'] for x in f)]} for s in [1,2]}}
 return dict(summary=summary,packets=rows,fragments=frags,demux=dem)

r=audit(O/'jambanner_all_positions_intermediate.wmv');(O/'all_positions_mux_audit.json').write_text(json.dumps(r,indent=2));print(json.dumps(r['summary'],indent=2))
