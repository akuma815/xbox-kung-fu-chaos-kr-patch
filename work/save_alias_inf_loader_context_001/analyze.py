from pathlib import Path
import json,struct,hashlib,capstone
from source_windows import P,R,b,e,off,dump
sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha(b)=='ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635'
inputs={}
def read(rel):
 data=(R/rel).read_bytes();inputs[rel]={'sha256':sha(data),'bytes':len(data)};return data
for rel in ['extracted/disc/default.xbe','work/save_alias_compatibility_design_002/DESIGN.md','work/save_alias_compatibility_design_002/evidence.json','work/save_alias_compatibility_design_002/matcher_proposal.asm','work/save_alias_machinecode_verify_001/verification.json','work/save_alias_native_harness_001/REPORT.md','docs/jam_loading_constraints_001.md','work/analysis/jam_loading_constraints_001.json']:
 if (R/rel).exists():read(rel)
kr=json.loads(read('workspace/text/translation/save_alias_authored_001.json'))
assert inputs['workspace/text/translation/save_alias_authored_001.json']['sha256']=='05ff0976b99d94ee467212cfde56cfc916596630e0a363cff50aee10df1e1b97'
windows=[('parser',0x1366a0,0x136932),('sort',0x136940,0x1369db),('hash',0x1369e0,0x136a14),('lookup',0x136a20,0x136ae2),('resource_lookup',0x194a60,0x194add),('resource_type_dispatch',0x1947a0,0x194914),('resource_release',0x194930,0x1949f7),('key_wcslen',0x20886c,0x208882),('allocator_aliases',0x208310,0x208336),('allocator_rounding',0x208c74,0x208cc7),('normal_member_load',0x175775,0x17582f),('staging_consume_free',0x175169,0x175237),('header_load',0x175522,0x17568d),('transfer',0x175a70,0x175c59)]
evidence=[]
for name,a,z in windows:
 raw=b[off(a):off(a)+z-a];ins=list(capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32).disasm(raw,a));assert sum(i.size for i in ins)==len(raw)
 evidence.append({'name':name,'start':hex(a),'end_exclusive':hex(z),'file_offset':off(a),'sha256':sha(raw),'bytes_hex':raw.hex(),'instructions':dump(a,z).splitlines()})
(P/'disassembly.txt').write_text('\n\n'.join(x['name']+'\n'+'\n'.join(x['instructions']) for x in evidence),encoding='utf8')
def words(s):
 v=s.encode('utf-16le');return list(struct.unpack('<'+'H'*(len(v)//2),v))
def pack(w):return struct.pack('<'+'H'*len(w),*w)
def kh(w):
 h=0
 for v in w:
  v &=255
  if not v:break
  h=(h*129+(v if v<128 else v-256))&0xffffffff
 return h
# Independent translation of the reviewed parser's word-pointer loops, not x86 execution.
# External allocator and resource lookup are explicit assumptions; tail is caller-specified.
def parse(raw,tail):
 u=list(struct.unpack('<'+'H'*(len(raw)//2),raw));n=len(u);u+=tail;end=n-1;s=1;count_bound=n-1;reads=[];writes=[]
 def get(i):
  if i>=n:reads.append(i)
  assert 0<=i<len(u),('guard',i,len(u))
  return u[i]
 def put(i,v):
  assert 0<=i<n
  u[i]=v;writes.append(i)
 c=0
 while s+c<=end:
  if get(s+c)==13 and get(s+c+1)==10:
   nxt=s+c+2
   while get(s+c-1) in (9,32):c-=1
   put(s+c,0);s=nxt;break
  c+=1
 count=0
 for c in range(count_bound):
  if get(s+c)==13 and get(s+c+1)==10:count+=1
 records=[]
 for j in range(count):
  while s<=end:
   v=get(s)
   if v in (9,32):s+=1
   elif v==13 and get(s+1)==10:s+=2
   else:break
  length=0;h=0;ptr=None
  if s<=end:
   while s+length<=end and get(s+length)!=61:length+=1
   if s+length<=end:
    while get(s+length-1) in (9,32):length-=1
    put(s+length,0)
    h=kh(u[s:s+length])
    s+=length
  c=0
  while s+c<=end:
   if get(s+c)==34:ptr=s+c+1;break
   c+=1
  c=0
  while s+c<=end:
   if get(s+c)==13 and get(s+c+1)==10:
    while get(s+c-1) in (9,32):c-=1
    put(s+c-1,0);s+=c;break
   c+=1
  records.append((h,ptr))
 vals={}
 for h,ptr in records:
  if ptr is not None:
   q=ptr
   while get(q)!=0:q+=1
   vals[h]=pack(u[ptr:q])
 return {'count':count,'array_bytes':8*count,'out_of_extent_read_words':sorted(set(reads)),'highest_read_byte_exclusive':2*(max(reads)+1) if reads else n*2,'zero_records':sum(p is None for h,p in records),'values':vals,'writes':writes}
rows=e['source_alias_population']

table=[];seen=set()
for r in rows+[{'suffix':'. '+x['draft_text'],'pair':[x['stage'],x['mode']]} for x in kr['entries']]:
 w=words(r['suffix']);code=2*r['pair'][0]+r['pair'][1]//2+1
 if (tuple(w),code) in seen:continue
 seen.add((tuple(w),code));table += [256+len(w),256+code]+w
table +=[256];payload=pack(table);assert len(payload)==2572
line=('KRSC1 = "'.encode('utf-16le')+payload+'"\r\n'.encode('utf-16le'));assert len(line)==2596
results=[]
for lang in ['en','fr','de']:
 raw=read('extracted/jam/global_'+lang+'/strings.inf')
 for added in [False,True]:
  data=raw+(line if added else b'')
  for tail_name,tail in [('zero', [0]*12),('crlf',[13,10]*6)]:
   out=parse(data,tail);vals=out.pop('values');out.pop('writes')
   if added:assert vals[kh(words('KRSC1'))]==payload
   results.append({'language':lang,'added':added,'tail_fixture':tail_name,'file_bytes':len(data),'table_exact': vals.get(kh(words('KRSC1')))==payload if added else None,**out})
 # Verify every source alias against loaded value directly and source raw line evidence.
 base=parse(raw,[0]*12)['values']
 for row in rows:
  if row.get('language')==lang:
   pass
# Current development INF comparisons; these are read-only inputs, never adopted.
for rel in ['work/expanded_text_resources_005/strings.inf','work/text_ui_candidate_001/strings.inf','work/ui667_resource_candidate_004/strings.inf']:
 if not (R/rel).exists():continue
 raw=read(rel)
 for added in [False,True]:
  data=raw+(line if added else b'')
  for tail_name,tail in [('zero',[0]*12),('crlf',[13,10]*6)]:
   out=parse(data,tail);vals=out.pop('values');out.pop('writes')
   if added:assert vals[kh(words('KRSC1'))]==payload
   results.append({'input':rel,'added':added,'tail_fixture':tail_name,'file_bytes':len(data),'table_exact':vals.get(kh(words('KRSC1')))==payload if added else None,**out})
hash_checks=[]
for rel,pin in list(inputs.items()):
 if not rel.endswith('/strings.inf'):continue
 keys=[x.split('=')[0].strip() for x in (R/rel).read_bytes()[2:].decode('utf-16le').splitlines() if '=' in x]
 collision=[k for k in keys if kh(words(k))==kh(words('KRSC1'))]
 assert not collision
 hash_checks.append({'input':rel,'key_count':len(keys),'KRSC1_collisions':collision})
# Preserve source alias byte evidence regardless of field naming.
source_records=[]
for lang in ['en','fr','de']:
 raw=(R/('extracted/jam/global_'+lang+'/strings.inf')).read_bytes();loaded=parse(raw,[0]*12)['values'];offset=2
 for line0 in raw[2:].decode('utf-16le').splitlines(keepends=True):
  if '=' in line0 and line0.split('=')[0].strip() in {r['key'] for r in rows}:
   key=line0.split('=')[0].strip();value=line0[line0.index('"')+1:line0.rfind('"')];assert loaded[kh(words(key))]==value.encode('utf-16le')
   source_records.append({'language':lang,'key':key,'file_offset':offset,'line_hex':line0.encode('utf-16le').hex(),'value':value,'value_hex':value.encode('utf-16le').hex()})
  offset+=len(line0.encode('utf-16le'))
assert len(source_records)==42
result={'scope':'Static source analysis and independent host semantic parser only. No game instructions executed. Supplied post-allocation tails are synthetic assumptions, not observed heap data.','inputs':inputs,'evidence':evidence,'type7_dispatch':hex(struct.unpack_from('<I',b,off(0x194914)+24)[0]),'type7_release_dispatch':hex(struct.unpack_from('<I',b,off(0x1949f8)+24)[0]),'literal_resource_name_hex':b[off(0x2ef854):off(0x2ef854)+12].hex(),'table':{'records':len(seen),'bytes':len(payload),'sha256':sha(payload),'line_bytes':len(line),'key_hash':hex(kh(words('KRSC1')))},'hash_checks':hash_checks,'synthetic_parser_tests':results,'original_aliases':source_records,'conclusion':'Value transformation accepts exact table conditionally; full loader acceptance remains unproven due existing out-of-logical-extent count reads, allocator/lifetime/caller conditions and no runtime test.'}
(P/'evidence.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
for rel,pin in inputs.items():assert sha((R/rel).read_bytes())==pin['sha256']
print(json.dumps({'table':result['table'],'test_count':len(results),'current':[{k:v for k,v in r.items() if k!='out_of_extent_read_words'} for r in results if 'input' in r]},indent=2))

