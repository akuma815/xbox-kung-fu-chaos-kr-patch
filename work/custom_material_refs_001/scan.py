import pathlib,json,hashlib,struct,collections,argparse
P=pathlib.Path(__file__).resolve().parents[2]; O=pathlib.Path(__file__).resolve().parent
H=lambda b:hashlib.sha256(b).hexdigest()
J=lambda p:json.loads((P/p).read_text(encoding='utf8'))
def save(n,x): (O/n).write_text(json.dumps(x,indent=2,ensure_ascii=False),encoding='utf8')
class Unsupported(ValueError):pass
class Malformed(ValueError):pass
# Exact consumer-supported source profile; do not treat other nonzero versions as known.
def parse(d):
 p=0; spans=[]
 def take(n,label):
  nonlocal p
  if p+n>len(d):raise Malformed(f'{label}: [{p},{p+n}) exceeds {len(d)}')
  q=p;p+=n;spans.append({'kind':label,'start':q,'end':p});return d[q:p]
 v=int.from_bytes(take(2,'version'),'little')
 if v==0:
  if p!=len(d):raise Malformed('empty extension trailing bytes')
  return v,[],spans
 if v!=3:raise Unsupported(f'unknown version {v}')
 h=take(20,'material_header')
 take(h[13]*8,'aux8');take(h[14]*20,'aux20a');take(h[15]*20,'aux20b')
 slots=[]
 for i in range(h[12]):
  q=p;raw=take(32,f'name[{i}]');name=raw.split(b'\0',1)[0]
  try:name=name.decode('ascii')
  except UnicodeDecodeError:raise Unsupported('non-ASCII texture name')
  desc=take(24,f'descriptor[{i}]');take(desc[0]*8,f'entries[{i}]')
  slots.append({'slot':i,'name':name,'name_payload_offset':q,'name32_hex':raw.hex(),'descriptor24_hex':desc.hex(),'end_payload_offset':p})
 if p!=len(d):raise Malformed(f'trailing bytes: consumed {p} of {len(d)}')
 return v,slots,spans
# Independent random-access boundary check, no parse/take use.
def verify(d,slots):
 v=struct.unpack_from('<H',d,0)[0]
 if v==0:assert len(d)==2 and slots==[];return
 assert v==3
 counts=struct.unpack_from('4B',d,14)
 end=22+8*counts[1]+20*counts[2]+20*counts[3]
 got=[]
 for i in range(counts[0]):
  start=end;assert start+56<=len(d)
  raw=d[start:start+32];end=start+56+8*d[start+32];assert end<=len(d)
  got.append((i,raw.hex(),start,end))
 assert end==len(d)
 assert got==[(s['slot'],s['name32_hex'],s['name_payload_offset'],s['end_payload_offset']) for s in slots]
CONTAINERS={0x10,0x1a,0xf,8,7,6,0x14,0xe,3}
def walk(b,a,z,path,chunks,extensions):
 while a<z:
  if a+12>z:raise Malformed(f'chunk header {a} exceeds parent {z}')
  t,n,v=struct.unpack_from('<III',b,a);end=a+12+n
  if end>z:raise Malformed(f'chunk {a} ends {end} beyond parent {z}')
  cur={'type':hex(t),'offset':a,'payload_start':a+12,'payload_size':n,'end':end,'rw_version':hex(v)};chunks.append(dict(cur,parent_offset=path[-1]['offset'] if path else None))
  if t==0x31e4b03:
   e={'chunk_path':path+[cur],'payload_sha256':H(b[a+12:end]),'payload_hex':b[a+12:end].hex()}
   try:
    if len(path)<2 or [x['type'] for x in path[-2:]]!=['0x7','0x3']:raise Unsupported('plugin outside immediate MATERIAL/EXTENSION')
    ver,slots,spans=parse(b[a+12:end]);verify(b[a+12:end],slots)
    e.update(status='processed',version=ver,texture_slots=slots,field_spans=spans)
    for s in slots:s['name_member_offset']=a+12+s['name_payload_offset']
   except (Unsupported,Malformed) as ex:e.update(status='unsupported' if isinstance(ex,Unsupported) else 'malformed',reason=str(ex))
   extensions.append(e)
  if t in CONTAINERS:walk(b,a+12,end,path+[cur],chunks,extensions)
  a=end
 assert a==z

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--iso',type=pathlib.Path);ap.add_argument('--current014',type=pathlib.Path);args=ap.parse_args()
 sur=J('work/analysis/text_population_survey_001.json');iso=args.iso or P/sur['source']['path'];cur=args.current014 or next((P/'build/poc_integrated_1014_014').glob('*.iso'))
 pins={str(p.relative_to(P)):H(p.read_bytes()) for dn in ['crate_texture_consumer_001','graphics_text_population_006'] for p in (P/'work'/dn).glob('*') if p.is_file()}
 pins['work/analysis/text_population_survey_001.json']=H((P/'work/analysis/text_population_survey_001.json').read_bytes());save('input_pins_before.json',pins)
 # Full identities freshly calculated, read-only.
 def filehash(p):
  h=hashlib.sha256()
  with p.open('rb') as f:
   for b in iter(lambda:f.read(8*1024*1024),b''):h.update(b)
  return h.hexdigest()
 assert filehash(iso)=='3056e92c978abe7a3473b1f4d2833f00437c689690c853487583d74f1c8680f2'
 assert filehash(cur)=='0be0e23a3783a11c7baa636680d16bee37fe45bca0017ab57d5f5892b18be307'
 # Exact pinned XBE region comparison establishes code applicability, not cache/data residency.
 entry=next(x for x in J('work/analysis/disc_inventory.json')['entries'] if x['path']=='default.xbe')
 with iso.open('rb') as f:f.seek(entry['offset']);orig=f.read(entry['size'])
 assert H(orig)=='ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635'
 with cur.open('rb') as f:f.seek(entry['offset']);current=f.read(entry['size'])
 ev=J('work/crate_texture_consumer_001/disassembly_evidence.json');comparisons=[]
 for x in ev:
  off=x['file_offset'];raw=bytes.fromhex(x['raw_hex']);assert orig[off:off+len(raw)]==raw
  comparisons.append({'va':x['va'],'end':x['end'],'file_offset':off,'original_sha256':H(raw),'current014_sha256':H(current[off:off+len(raw)]),'equal':current[off:off+len(raw)]==raw})
 assert all(x['equal'] for x in comparisons)
 save('source_applicability.json',{'original_sha256':sur['source']['sha256_before'],'current014_sha256':filehash(cur),'full_image_hashes_fresh':True,'source_xbe_sha256':H(orig),'current014_xbe_sha256':H(current),'code_comparisons':comparisons,'limit':'Compared code slices only; current014 DFF/TXD/cache residency and execution not established'})
 members=[];extensions=[];chunk_records=[]
 with iso.open('rb') as f:
  for c in sur['containers']:
   f.seek(c['iso_offset']);assert H(f.read(c['header_bytes_read']))==c['header_sha256']
   for m in c['members']:
    if not m['name'].endswith('.dff'):continue
    f.seek(m['iso_offset']);b=f.read(m['size']);assert len(b)==m['size']
    identity={'id':f"cmr001:{c['container']}:{m['index']}",'container':c['container'],'container_header_sha256':c['header_sha256'],'member':m['name'],'member_index':m['index'],'member_iso_offset':m['iso_offset'],'size':m['size'],'sha256':H(b)}
    ch=[];ex=[];status='processed';reason=None
    try:walk(b,0,len(b),[],ch,ex)
    except Malformed as error:status='malformed';reason=str(error)
    if status=='processed' and any(x['status']=='malformed' for x in ex):status='malformed'
    elif status=='processed' and any(x['status']=='unsupported' for x in ex):status='unsupported'
    members.append(dict(identity,status=status,reason=reason,extension_count=len(ex)))
    chunk_records.append({'member_id':identity['id'],'chunks':ch})
    for i,e in enumerate(ex):extensions.append(dict(identity,extension_id=identity['id']+f':ext{i}',**e))
 save('members.json',members);save('chunk_boundaries.json',chunk_records);save('extensions.json',extensions)
 # Exact requested names plus source-reviewed related environmental label names.
 targets={'isl_suncream','isl_theend','scics_exit','sci_exit','sci_billboard3','fe_level_locked_icon','fe_level_locked','din_crate','sta_test','sta_bump','sta_bump_reflect','sta_flippy'}
 refs=[]
 for e in extensions:
  if e['status']!='processed':continue
  for s in e['texture_slots']:
   if s['name']:refs.append({'reference_id':e['extension_id']+':slot'+str(s['slot']),'member_id':e['id'],'extension_id':e['extension_id'],'container':e['container'],'member':e['member'],'member_index':e['member_index'],'member_iso_offset':e['member_iso_offset'],'member_sha256':e['sha256'],'name':s['name'],'slot':s['slot'],'name_member_offset':s['name_member_offset'],'name_iso_offset':e['member_iso_offset']+s['name_member_offset'],'chunk_path':e['chunk_path']})
 save('material_references.json',refs);save('priority_references.json',[r for r in refs if r['name'].lower() in targets])
 summary={'dff_denominator':len(members),'member_status':dict(collections.Counter(x['status'] for x in members)),'extension_status':dict(collections.Counter(x['status'] for x in extensions)),'versions':dict(collections.Counter(str(x.get('version')) for x in extensions)),'nonempty_slot_references':len(refs),'distinct_names':len({x['name'] for x in refs}),'priority_counts':{n:sum(r['name'].lower()==n for r in refs) for n in sorted(targets)}}
 save('coverage.json',summary)
 # Positive fixture and adversarial boundaries: failures are not partial accepted records.
 d=bytearray(78);d[0]=3;d[14]=1;d[22:25]=b'abc';cases=[('valid',bytes(d),'ok'),('empty',b'\0\0','ok'),('unknown_version',b'\4\0','unsupported'),('truncated_header',bytes(d[:21]),'malformed'),('truncated_name',bytes(d[:50]),'malformed'),('truncated_descriptor',bytes(d[:-1]),'malformed'),('trailing',bytes(d)+b'x','malformed'),('empty_trailing',b'\0\0x','malformed')]
 bad=bytearray(d);bad[54]=255;cases.append(('entry_count_overrun',bytes(bad),'malformed'));bad=bytearray(d);bad[15]=255;cases.append(('aux_count_overrun',bytes(bad),'malformed'))
 tests=[]
 for name,b,expected in cases:
  try:v,s,_=parse(b);verify(b,s);got='ok'
  except (Malformed,Unsupported) as ex:got='unsupported' if isinstance(ex,Unsupported) else 'malformed'
  assert got==expected;(tests.append({'case':name,'expected':expected,'actual':got}))
 save('boundary_tests.json',tests)
 after={p:H((P/p).read_bytes()) for p in pins};assert pins==after;save('input_pins_after.json',after)
 print(json.dumps(summary,indent=2))
if __name__=='__main__':main()
