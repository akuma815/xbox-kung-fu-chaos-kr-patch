from pathlib import Path
import json,hashlib,struct,re,sys,capstone
D=Path(__file__).resolve().parent;R=D.parent.parent
sha=lambda b:hashlib.sha256(b).hexdigest()
inputs={}
def read(p):
 b=(R/p).read_bytes();inputs[p]=sha(b);return b
def jr(p):return json.loads(read(p))
b=read('extracted/disc/default.xbe');assert sha(b)=='ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635'
a=jr('work/analysis/ui_font_requirements_018.json');assert inputs['work/analysis/ui_font_requirements_018.json']=='a611d7885dbe05aad607f2c9c3c1d152ee4cc8a672c5ddacfb8d068fab593f55'
assert (a['known_consumer_draft_count'],a['unresolved_consumer_draft_count'])==(1010,22)
cat=read(a['catalog_path']);assert sha(cat)==a['catalog_sha256']=='85298eac111c6227e3f2066fbfb5e56ac615aacf2efd721006f47755bee70ec8'
prior=jr('work/remaining_source_units_context_001/evidence.json')
src=jr('workspace/text/source/global_en_strings.json');inf=read('extracted/jam/global_en/strings.inf');assert len(src['records'])==1115
keys='IDS_TRAIN_WOOD_SUB IDS_ACTION_TITLE IDS_INSTRUCT_TITLE IDS_C_RESULTS_LIFE_STAR'.split()
u=lambda o:struct.unpack_from('<I',b,o)[0];sections=[struct.unpack_from('<9I',b,u(0x120)-u(0x104)+i*56) for i in range(u(0x11c))]
def off(v,n):
 ss=[s for s in sections if s[1]<=v and v+n<=s[1]+s[4]];assert len(ss)==1;return ss[0][3]+v-ss[0][1]
def h(k):
 v=0
 for c in k.encode('ascii'):v=(v*129+(c if c<128 else c-256))&0xffffffff
 return v
md=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32)
ranges=[]
def capture(name,a,z):
 o=off(a,z-a);raw=b[o:o+z-a];ii=list(md.disasm(raw,a));assert sum(i.size for i in ii)==len(raw)
 ranges.append(dict(name=name,va=a,end=z,file_offset=o,bytes_hex=raw.hex(),sha256=sha(raw),instructions=[dict(va=i.address,bytes_hex=i.bytes.hex(),asm=i.mnemonic+' '+i.op_str) for i in ii]))
for name,x,z in [('loader',0x1366a0,0x136932),('sort_unsigned_pairs',0x136940,0x1369db),('key_hash',0x1369e0,0x136a14),('lookup',0x136a20,0x136ae2),('factory',0x137fd0,0x138055),('queued_key',0x16ffe0,0x17003a),('finalcut_separator_and_table_key',0x13a677,0x13a6eb),('percentage_unlock_1',0x145804,0x14585e),('percentage_unlock_2',0x152324,0x15238c),('music_title_key',0x153146,0x153171),('table_key_pair',0x15aec0,0x15af17),('fraction_key',0x1c1416,0x1c1431),('time_key',0x1c14dd,0x1c14f8),('stars_out_of_key',0x1c15b5,0x1c15d1)]:capture(name,x,z)
# Inherit and byte-recheck concrete nearby routes; do not borrow their font assignments.
inherited=[]
for path,field in [('work/analysis/dynamic_training_text_001.json','evidence'),('work/results_statistics_context_001/context.json','bounded_disassembly')]:
 j=jr(path)
 for r in j[field]:
  raw=bytes.fromhex(r.get('bytes_hex',r.get('raw_hex','')));assert raw
  o=r['file_offset'];assert b[o:o+len(raw)]==raw
  inherited.append(dict(path=path,name=r.get('name',r.get('id')),file_offset=o,bytes_hex=raw.hex()))
rows=[]
for k in keys:
 r=next(r for r in src['records'] if r['key']==k);assert not next(x for x in a['unknown_route_entries'] if x['id']==r['id'])['styles']
 old=next(x for x in prior['source_records'] if x['key']==k)['languages']['en'];raw=bytes.fromhex(old['raw_line_hex']);o=old['line_offset'];assert inf[o:o+len(raw)]==raw
 v=h(k);matches=[x['key'] for x in src['records'] if h(x['key'])==v];assert matches==[k]
 hits=[m.start() for m in re.finditer(re.escape(struct.pack('<I',v)),b)];assert not hits
 rows.append(dict(key=k,status='unresolved',styles=[],fonts=[],hash_u32=v,hash_hex=f'{v:08x}',hash_collisions_in_1115=matches,xbe_dword_offsets=hits,source_line_offset=o,source_line_hex=raw.hex(),inherited_literal_scan=prior['literal_scan'][k],not_globally_unused=True))
calls={}
for target in [0x1369e0,0x136a20]:
 candidates=[]
 for s in sections:
  if not s[0]&4:continue
  raw=b[s[3]:s[3]+s[4]]
  for i,c in enumerate(raw[:-4]):
   if c in (0xe8,0xe9) and (s[1]+i+5+struct.unpack_from('<i',raw,i+1)[0])&0xffffffff==target:candidates.append(dict(va=s[1]+i,file_offset=s[3]+i,bytes_hex=raw[i:i+5].hex()))
 calls[hex(target)]=candidates
assert len(calls['0x1369e0'])==1 and len(calls['0x136a20'])==14
literals=[]
for va in [0x2ef854,0x2eed04,0x2ec554,0x2ec544,0x2eb068,0x2d97fc,0x2d97e8,0x2d97bc]:
 o=off(va,1);raw=b[o:b.index(0,o)+1];literals.append(dict(va=va,file_offset=o,bytes_hex=raw.hex(),text=raw[:-1].decode('ascii')))
result=dict(source_xbe_sha256=sha(b),inputs=inputs,entries=rows,ranges=ranges,inherited_ranges=inherited,literals=literals,sections=[dict(flags=s[0],va=s[1],file_offset=s[3],file_size=s[4]) for s in sections],relative_call_candidates=calls,counts=dict(known=1010,unknown=22,new_routes=0),limits=['No runtime execution or font allocation.','E8/E9 candidates enumerate file-backed executable sections only, not indirect calls, interior-entry jumps, overlays, generated code or all upstream key producers.','Numeric search covers every raw byte in this exact XBE, unaligned included; no claim about computed, split or externally loaded hashes.','Collision calculation covers the 1115 English source keys, not all possible strings or later resource overrides.','No new exact-key string search was substituted for tracing. Prior 500-file literal domain is inherited, not enlarged.'])
raw=(json.dumps(result,ensure_ascii=False,indent=2)+'\n').encode()
if '--check' in sys.argv:assert (D/'evidence.json').read_bytes()==raw
else:
 with (D/'evidence.json').open('xb') as f:f.write(raw)
for p,v in inputs.items():assert sha((R/p).read_bytes())==v
print(json.dumps(dict(status='PASS',new_routes=0,unknown=22,ranges=len(ranges),inherited_ranges=len(inherited))))
