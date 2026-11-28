import json,hashlib,struct,pathlib,sys
import capstone
R=pathlib.Path(__file__).resolve().parents[2];W=pathlib.Path(__file__).parent
H=lambda b:hashlib.sha256(b).hexdigest()
def read(p):return json.loads((R/p).read_bytes())
e=read('work/remaining_hud_feedback_context_001/evidence.json');a=next(x for x in e['assets'] if x['name']=='hud_donkey');t=a['texture'];src=(R/e['source']).read_bytes();assert H(src)==e['source_sha256']
txd=(R/'extracted/jam/global_en/global_en.txd').read_bytes();native=txd[t['struct_offset']:t['struct_offset']+t['struct_size']];assert H(native)==t['struct_sha256']
png=(R/a['png']).read_bytes();assert H(png)==a['png_sha256']
# Parse actual root XDVDFS tree without trusting build-plan offsets.
def root(f):
 f.seek(0x10000);h=f.read(2048);assert h[:20]==h[-20:]==b'MICROSOFT*XBOX*MEDIA';s,n=struct.unpack_from('<II',h,20);f.seek(s*2048);d=f.read(n);todo=[0];seen=set();out={}
 while todo:
  o=todo.pop();assert o not in seen;seen.add(o);l,r,s,z,attr,n=struct.unpack_from('<HHIIBB',d,o);name=d[o+14:o+14+n].decode('ascii');out[name.lower()]=dict(offset=s*2048,size=z,directory_entry_offset=struct.unpack_from('<I',h,20)[0]*2048+o)
  if l:todo.append(l*4)
  if r:todo.append(r*4)
 return out
def extract(f,r):f.seek(r['offset']);return f.read(r['size'])
def sections(b):
 u=lambda o:struct.unpack_from('<I',b,o)[0]
 return [struct.unpack_from('<9I',b,u(0x120)-u(0x104)+i*56) for i in range(u(0x11c))]
def off(b,v):
 for s in sections(b):
  if s[1]<=v<s[1]+s[4]:return s[3]+v-s[1]
 raise ValueError(hex(v))
regions=e['code']+[dict(e['feedback_table'],name='feedback_table'),dict(e['controller_vtable'],name='controller_vtable')]
results={}
for ver in ['008','009']:
 man=read(f'build/poc_integrated_1010_{ver}/manifest.json');p=R/f'build/poc_integrated_1010_{ver}'/man['artifact']
 with p.open('rb') as f:
  rr=root(f);g=extract(f,rr['global_en.group']);b=extract(f,rr['default.xbe'])
  f.seek(0);iso_hash=hashlib.file_digest(f,'sha256').hexdigest()
 assert iso_hash==man['sha256']
 expected=(R/f'work/integrated_development_image_{ver}/global_en.txd').read_bytes();assert g.count(expected)==1;go=g.index(expected);pos=expected.index(b'hud_donkey\0')-8;size=struct.unpack_from('<I',expected,pos-8)[0];actual=expected[pos:pos+size];assert actual==native
 ranges=[]
 for c in regions:
  start=int(c['start'],16);z=int(c['end_exclusive'],16);o=off(b,start);raw=b[o:o+z-start];assert raw==bytes.fromhex(c['hex']);ranges.append(dict(name=c['name'],start=c['start'],end_exclusive=c['end_exclusive'],file_offset=o,sha256=H(raw),original_equal=True))
 xn=a['xbe_name'];v=int(xn['va'],16);assert b[off(b,v):off(b,v)+xn['size']]==bytes.fromhex(xn['raw_hex'])
 results[ver]=dict(iso=str(p.relative_to(R)),full_iso_sha256=iso_hash,manifest_sha256=H((p.parent/'manifest.json').read_bytes()),filesystem_entries={k:rr[k] for k in ['global_en.group','default.xbe']},group_sha256=H(g),txd_offset_in_group=go,txd_sha256=H(expected),native_offset_in_txd=pos,native_size=size,native_absolute_iso_offset=rr['global_en.group']['offset']+go+pos,native_sha256=H(actual),native_original_equal=True,xbe_sha256=H(b),code_and_tables=ranges)
md=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32)
for c in e['code']:
 raw=src[c['file_offset']:c['file_offset']+c['length']];assert H(raw)==c['sha256'];ds=list(md.disasm(raw,int(c['start'],16)));assert sum(i.size for i in ds)==len(raw)
 assert [dict(va=hex(i.address),bytes=i.bytes.hex(),mnemonic=i.mnemonic,operands=i.op_str) for i in ds]==c['instructions']
data=dict(source_xbe_sha256=H(src),source_asset=a,iso_checks=results,code=e['code'],feedback_table=e['feedback_table'],controller_vtable=e['controller_vtable'],prior_evidence_sha256=H((R/'work/remaining_hud_feedback_context_001/evidence.json').read_bytes()),user_observation=dict(exact='짧게 지나갔는데 1 목숨 다 할 때 donkey 같은 글자가 나왔었어',message_id='Sentinel_b3bd73c4fb308191ba024c2bb112fd69',status='Uncertain word and trigger; not independently observed'),runtime='NOT_RUN',translation='NOT_DRAFTED; NO_PATCH')
raw=(json.dumps(data,ensure_ascii=False,indent=2)+'\n').encode()
if '--write' in sys.argv:
 assert not (W/'evidence.json').exists();(W/'evidence.json').write_bytes(raw);(W/'source_hud_donkey.png').write_bytes(png)
else:assert (W/'evidence.json').read_bytes()==raw
print('PASS',H(raw),json.dumps({v:dict(native_equal=r['native_original_equal'],xbe=r['xbe_sha256'],iso=r['full_iso_sha256']) for v,r in results.items()}))
