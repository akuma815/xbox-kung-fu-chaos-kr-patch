from pathlib import Path
import json,hashlib,struct,itertools,random
import capstone,keystone
D=Path(__file__).resolve().parent; R=D.parents[1]; H=lambda b:hashlib.sha256(b).hexdigest()
prior={str(p.relative_to(R)):H(p.read_bytes()) for folder in ['save_alias_inf_bounds_design_001','save_alias_inf_loader_context_001','save_alias_inf_allocator_context_001'] for p in (R/'work'/folder).iterdir() if p.is_file()}
b=(R/'extracted/disc/default.xbe').read_bytes(); assert H(b)=='ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635'
sections=json.loads((R/'work/save_alias_compatibility_design_002/evidence.json').read_text())['source_sections']
def off(a):
 for s in sections:
  if s['va']<=a<s['va']+s['raw_size']:return s['file_offset']+a-s['va']
 raise ValueError(a)
A=0x136722;Z=0x136747
original=bytes.fromhex('33c93bc1894b047e1ceb038d490066833c4e0d750b66837c4e020a7503ff4304413bc87ce9')
code=bytes.fromhex('31c9894b0489f039e8731a9090906683380d750a668378020a7503ff430483c00239e872e9')
assert b[off(A):off(Z)]==original and len(code)==37
md=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32);md.detail=True
k=keystone.Ks(keystone.KS_ARCH_X86,keystone.KS_MODE_32)
ins=list(md.disasm(code,A));assert sum(i.size for i in ins)==37
for i in ins:assert bytes(k.asm(i.mnemonic+' '+i.op_str,i.address)[0])==i.bytes
bounds={i.address for i in ins};branches=[]
for i in ins:
 if i.group(capstone.CS_GRP_JUMP):
  t=i.operands[0].imm;assert t in bounds|{Z};branches.append([hex(i.address),hex(t)])
lines=[]
for label,a,z in [('replacement',A,Z),('allocator_exception_prologue',0x2094b8,0x2094f0)]:
 raw=code if label=='replacement' else b[off(a):off(a)+z-a]
 lines.append(label);lines.extend(f'{i.address:08x} {i.bytes.hex()} {i.mnemonic} {i.op_str}' for i in md.disasm(raw,a))
(D/'disassembly.txt').write_text('\n'.join(lines))
# Independent bounded direct-edge audit; not whole-image reference completeness.
incoming=[]
func=list(md.disasm(b[off(0x1366a0):off(0x136932)],0x1366a0));assert sum(i.size for i in func)==0x292
for i in func:
 if (i.group(capstone.CS_GRP_JUMP) or i.group(capstone.CS_GRP_CALL)) and i.operands[0].type==capstone.x86.X86_OP_IMM:
  t=i.operands[0].imm
  if A<=t<Z:incoming.append([hex(i.address),hex(t)]);assert A<=i.address<Z
# Pure unsigned-pointer arithmetic model, not instruction execution/emulation.
def counter(u,start,base):
 assert len(u)>0 and base+2*len(u)<=0xffffffff and 0<=start<=len(u)
 p=base+2*start;last=base+2*(len(u)-1);c=0;reads=[]
 while p<last:
  j=(p-base)//2;assert 0<=j<len(u);reads.append(j)
  if u[j]==13:
   reads.append(j+1);assert j+1<len(u)
   if u[j+1]==10:c+=1
  p=(p+2)&0xffffffff
 return c,reads,p
cases=0
for n in range(1,8):
 for u in itertools.product([13,10,0],repeat=n):
  for start in range(n+1):
   for base in [0x1000,0x7ffffff8,0xffffffec]:
    got,reads,end=counter(u,start,base)
    assert got==sum(u[j]==13 and u[j+1]==10 for j in range(start,n-1))
    assert all(start<=q<n for q in reads);cases+=1
# Independent literal translation of record mutation; allocator/sort not modeled.
def parser(raw,stale=False,tail=()):
 assert len(raw)%2==0
 u=list(struct.unpack('<'+'H'*(len(raw)//2),raw));n=len(u);u+=list(tail);end=n-1;s=1;writes=[];reads=[]
 def rd(p):
  assert 0<=p<len(u),('read_guard',p,n)
  reads.append(p);return u[p]
 def wr(p):
  assert 0<=p<n,('write_guard',p,n)
  writes.append(p);u[p]=0
 # Header scans and trims.
 q=s
 while q<=end:
  if rd(q)==13 and rd(q+1)==10:
   nxt=q+2
   while rd(q-1) in (9,32):q-=1
   wr(q);s=nxt;break
  q+=1
 count=0
 for q in range(s,s+n-1 if stale else end):
  if rd(q)==13 and rd(q+1)==10:count+=1
 records=[]
 for _ in range(count):
  while s<=end:
   if rd(s) in (9,32):s+=1
   elif rd(s)==13 and rd(s+1)==10:s+=2
   else:break
  q=s;h=0;ptr=None
  while q<=end and rd(q)!=61:q+=1
  if q<=end:
   while rd(q-1) in (9,32):q-=1
   wr(q);t=s
   while rd(t)!=0:
    v=rd(t)&255
    if v==0:break
    h=(h*129+(v if v<128 else v-256))&0xffffffff;t+=1
   s=q
  q=s
  while q<=end:
   if rd(q)==34:ptr=q+1;break
   q+=1
  q=s
  while q<=end:
   if rd(q)==13 and rd(q+1)==10:
    while rd(q-1) in (9,32):q-=1
    wr(q-1);s=q;break
   q+=1
  value=[]
  if ptr is not None:
   t=ptr
   while rd(t):value.append(rd(t));t+=1
  records.append((h,ptr,struct.pack('<'+'H'*len(value),*value).hex()))
 return {'count':count,'records':records,'writes':writes,'outside':sorted(set(p for p in reads if p>=n))}
def oracle(raw):
 text=raw.decode('utf-16le');assert text[0]=='\ufeff';lines=text[1:].split('\r\n');assert lines[-1]==''
 out=[]
 for row in lines[1:-1]:
  key,sep,rest=row.partition('=');assert sep and key.strip() and rest.lstrip().startswith('"') and rest.rstrip(' \t').endswith('"')
  value=rest.lstrip()[1:];value=value.rstrip(' \t')[:-1];h=0
  for c in key.strip(' \t'):
   v=ord(c)&255;assert v;h=(h*129+(v if v<128 else v-256))&0xffffffff
  out.append((h,value.encode('utf-16le').hex()))
 return out
ctx=json.loads((R/'work/save_alias_inf_loader_context_001/evidence.json').read_text()); evidence=json.loads((R/'work/save_alias_compatibility_design_002/evidence.json').read_text()); kr=json.loads((R/'workspace/text/translation/save_alias_authored_001.json').read_text(encoding='utf8'))
table=[];seen=set()
for row in evidence['source_alias_population']+[{'suffix':'. '+x['draft_text'],'pair':[x['stage'],x['mode']]} for x in kr['entries']]:
 w=list(struct.unpack('<'+'H'*(len(row['suffix'].encode('utf-16le'))//2),row['suffix'].encode('utf-16le')));cid=2*row['pair'][0]+row['pair'][1]//2+1;key=(tuple(w),cid)
 if key in seen:continue
 seen.add(key);table.extend([256+len(w),256+cid]+w)
table.append(256);packed=struct.pack('<'+'H'*len(table),*table);assert len(packed)==2572
line='KRSC1 = "'.encode('utf-16le')+packed+'"\r\n'.encode('utf-16le')
results=[]
for rel,pin in ctx['inputs'].items():
 if not rel.endswith('/strings.inf'):continue
 raw=(R/rel).read_bytes();assert H(raw)==pin['sha256']
 for extra in [b'',line]:
  data=raw+extra;new=parser(data);old=parser(data,True,[0]*12);want=oracle(data)
  assert [(h,v) for h,p,v in new['records']]==want
  assert new['records']==old['records'] and new['writes']==old['writes'] and not new['outside']
  for tail in [[13,10]*6,[65535]*12,[0]*11+[13],[]]:assert parser(data,False,tail)==new
  results.append({'input':rel,'added':bool(extra),'sha256':H(data),'count':new['count'],'all_ordered_values_and_pointers_match_original_zero_tail':True,'all_values_match_independent_line_oracle':True,'mutation_offsets_equal':True,'count_outside_old_words':len(old['outside'])})
# Variable header sizes, CR-only final word, and high address sign boundary tested separately.
synthetic=[]
for header in ['[x]','[strings]'+' '*25,'H'*1000]:
 for body in ['K = "a"\r\n','K = "a"\r\nJ = "x"\r\n']:
  data=('\ufeff'+header+'\r\n'+body).encode('utf-16le');out=parser(data);assert [(h,v) for h,p,v in out['records']]==oracle(data);assert not out['outside'];synthetic.append({'header_words':len(header),'count':out['count']})
malformed=[]
for name,s in [('header_only','\ufeff[H]\r\n'),('bare_header_CR','\ufeff[H]\r'),('bare_record_CR','\ufeff[H]\r\nK = "a"\r'),('blank_record','\ufeff[H]\r\n\r\n'),('missing_final_quote','\ufeff[H]\r\nK = "abc\r\n')]:
 try:
  out=parser(s.encode('utf-16le'));malformed.append({'name':name,'outcome':'model_return_only','count':out['count'],'records':out['records']})
 except AssertionError as ex:malformed.append({'name':name,'outcome':'model_guard','error':str(ex)})
for rel,h in prior.items():assert H((R/rel).read_bytes())==h
result={'source_xbe_sha256':H(b),'prior_pins':prior,'original_hex':original.hex(),'candidate_hex':code.hex(),'candidate_sha256':H(code),'branches':branches,'local_incoming_edges':incoming,'exhaustive_pointer_cases':cases,'full_file_forms':results,'variable_header_cases':synthetic,'malformed_demonstrations':malformed,'table_sha256':H(packed),'scope':'Independent static decoding and host arithmetic/semantic models only; no game machine instructions executed, no XBE patched.'}
(D/'evidence.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({'pointer_cases':cases,'full_file_forms':len(results),'malformed':malformed},indent=2))
