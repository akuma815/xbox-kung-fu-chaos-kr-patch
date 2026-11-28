from pathlib import Path
import sys,json,hashlib,struct,ast,random
import capstone as cs,keystone as ks
P=Path(__file__).resolve().parent;R=P.parents[1];OLD=P.parent/'save_alias_inf_loader_context_001'
sys.path.insert(0,str(OLD))
from source_windows import b,e,off,dump
sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha(b)=='ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635'
prior={str(f.relative_to(R)):sha(f.read_bytes()) for folder in [OLD,P.parent/'save_alias_inf_allocator_context_001'] for f in folder.iterdir() if f.is_file()}
A,Z=0x136722,0x136747
original=b[off(A):off(A)+Z-A]
source='\n'.join(l.split(';')[0] for l in (P/'count_bounds_proposal.asm').read_text(encoding='utf-8-sig').splitlines())
k=ks.Ks(ks.KS_ARCH_X86,ks.KS_MODE_32);code=bytes(k.asm(source,A)[0]);assert len(code)==37
md=cs.Cs(cs.CS_ARCH_X86,cs.CS_MODE_32);md.detail=True
ins=list(md.disasm(code,A));assert sum(i.size for i in ins)==37
boundaries={i.address for i in ins};rows=[]
for i in ins:
 assert i.mnemonic in {'xor','mov','cmp','jae','nop','jne','inc','add','jb'}
 if i.group(cs.CS_GRP_JUMP):assert i.operands[0].imm in boundaries|{Z}
 re=bytes(k.asm(i.mnemonic+' '+i.op_str,i.address)[0]);assert re==bytes(i.bytes)
 rows.append({'va':hex(i.address),'bytes':i.bytes.hex(),'instruction':i.mnemonic+' '+i.op_str})
assert [(i.address,i.op_str) for i in ins if any(o.type==cs.x86.X86_OP_MEM and o.access&cs.CS_AC_WRITE for o in i.operands)]==[(0x136724,'dword ptr [ebx + 4], ecx'),(0x13673d,'dword ptr [ebx + 4]')]
(P/'proposed_disassembly.txt').write_text('\n'.join(f"{r['va']} {r['bytes']} {r['instruction']}" for r in rows)+'\n')
(P/'source_disassembly.txt').write_text(dump(0x1366a0,0x136932)+'\n',encoding='utf8')
# Bounded actual-function incoming direct control flow.
parser_ins=list(md.disasm(b[off(0x1366a0):off(0x1366a0)+0x292],0x1366a0));assert sum(i.size for i in parser_ins)==0x292
edges=[]
for i in parser_ins:
 if (i.group(cs.CS_GRP_JUMP) or i.group(cs.CS_GRP_CALL)) and i.operands[0].type==cs.x86.X86_OP_IMM:
  t=i.operands[0].imm
  if A<=t<Z:edges.append({'source':hex(i.address),'target':hex(t),'inside_owned':A<=i.address<Z,'instruction':i.mnemonic+' '+i.op_str})
assert all(x['inside_owned'] for x in edges)
# Raw direct-rel32 and pointer discovery is not a whole-program instruction-boundary proof.
raw_edges=[];pointers=[]
for s in e['source_sections']:
 raw=b[s['file_offset']:s['file_offset']+s['raw_size']];base=s['va']
 for j in range(len(raw)-5):
  n=5 if raw[j] in (0xe8,0xe9) else (6 if raw[j]==0x0f and 0x80<=raw[j+1]<=0x8f else 0)
  if not n or j+n>len(raw) or not s['flags']&4:continue
  t=base+j+n+struct.unpack_from('<i',raw,j+n-4)[0]
  if A<=t<Z and not 0x1366a0<=base+j<0x136932:raw_edges.append({'source':hex(base+j),'target':hex(t),'section':s['name'],'bytes_hex':raw[j:j+n].hex()})
 for j in range(len(raw)-3):
  t=struct.unpack_from('<I',raw,j)[0]
  if A<=t<Z:pointers.append({'storage':hex(base+j),'target':hex(t),'section':s['name']})
# Load only previously reviewed pure functions, never run prior analysis scripts/top-level writes.
node=ast.parse((OLD/'analyze.py').read_text(encoding='utf8'))
pure=[n for n in node.body if isinstance(n,ast.FunctionDef) and n.name in ['words','pack','kh','parse']]
namespace={'struct':struct};exec(compile(ast.Module(body=pure,type_ignores=[]),'previous_pure_parser_model','exec'),namespace)
oldparse=namespace['parse'];words=namespace['words'];pack=namespace['pack'];kh=namespace['kh']
# This copy retains all unchanged parser semantics and replaces only the count-loop bound.
parse_node=next(n for n in pure if n.name=='parse')
class FixBound(ast.NodeTransformer):
 def visit_For(self,n):
  if isinstance(n.iter,ast.Call) and isinstance(n.iter.func,ast.Name) and n.iter.func.id=='range' and ast.unparse(n.iter.args[0])=='count_bound':
   n.iter.args[0]=ast.parse('max(0, end - s)',mode='eval').body
  return self.generic_visit(n)
parse_node=FixBound().visit(parse_node);ast.fix_missing_locations(parse_node)
fixed_namespace={'struct':struct,'pack':pack,'kh':kh};exec(compile(ast.Module(body=[parse_node],type_ignores=[]),'count_bound_only_model','exec'),fixed_namespace);newparse=fixed_namespace['parse']
kr=json.loads((R/'workspace/text/translation/save_alias_authored_001.json').read_text(encoding='utf8'));table=[];seen=set()
for r in e['source_alias_population']+[{'suffix':'. '+x['draft_text'],'pair':[x['stage'],x['mode']]} for x in kr['entries']]:
 w=words(r['suffix']);codeid=2*r['pair'][0]+r['pair'][1]//2+1
 if (tuple(w),codeid) in seen:continue
 seen.add((tuple(w),codeid));table +=[256+len(w),256+codeid]+w
table+=[256];payload=pack(table);line='KRSC1 = "'.encode('utf-16le')+payload+'"\r\n'.encode('utf-16le');assert len(line)==2596
prev=json.loads((OLD/'evidence.json').read_text(encoding='utf8'))
rng=random.Random(0x136722)
tails={'no_tail':[],'zeros':[0]*12,'crlf':[13,10]*6,'cr_last':[0]*10+[13,10],'ffff':[65535]*12,'random':[rng.randrange(65536) for _ in range(12)]}
comparisons=[]
for rel,pin in prev['inputs'].items():
 if not rel.endswith('/strings.inf'):continue
 raw=(R/rel).read_bytes();assert sha(raw)==pin['sha256']
 for added in [False,True]:
  data=raw+(line if added else b'');base=oldparse(data,[0]*12);reference=newparse(data,[])
  assert reference['count']==1115+added and reference['values']==base['values'] and reference['writes']==base['writes'] and not reference['out_of_extent_read_words']
  if added:assert reference['values'][kh(words('KRSC1'))]==payload
  for name,tail in tails.items():
   fixed=newparse(data,tail);assert fixed==reference
   old=None
   if tail:old=oldparse(data,tail)
   comparisons.append({'input':rel,'source_sha256':pin['sha256'],'added_KRSC1':added,'logical_bytes':len(data),'tail_fixture':name,'new_count':fixed['count'],'new_outside_reads':fixed['out_of_extent_read_words'],'all_value_bytes_equal_zero_tail_baseline':fixed['values']==base['values'],'all_mutation_offsets_equal_zero_tail_baseline':fixed['writes']==base['writes'],'old_count':old['count'] if old else None,'old_outside_reads':len(old['out_of_extent_read_words']) if old else None})
# Independent pointer-form count model, with no parser dependency and strict source bounds.
def bounded_count(u,start):
 end=len(u)-1;p=start;count=0;reads=[]
 while p<end:
  assert 0<=p<len(u);reads.append(p)
  if u[p]==13:
   assert p+1<len(u);reads.append(p+1)
   if u[p+1]==10:count+=1
  p+=1
 return count,reads
fixtures=[]
for n in range(0,65):
 for start in range(n+1):
  for label,u in [('cr',[13]*n),('lf',[10]*n),('crlf',([13,10]*((n+1)//2))[:n]),('random',[rng.choice([0,13,10,34,256,32,0xffff]) for _ in range(n)])]:
   count,reads=bounded_count(u,start);want=sum(u[j:j+2]==[13,10] for j in range(start,max(start,n-1)))
   assert count==want and all(start<=j<n for j in reads)
   fixtures.append((n,start,label,count,len(reads)))
# Isolate malformed-file limits: count correction is not a complete parser hardening.
malformed=[]
for name,raw in [('header_only','\ufeff[strings]\r\n'.encode('utf-16le')),('header_final_CR','\ufeff[strings]\r'.encode('utf-16le')),('odd_byte',b'\xff')]:
 try:o=newparse(raw,[]);malformed.append({'name':name,'outcome':'host_parser_return','count':o['count']})
 except Exception as ex:malformed.append({'name':name,'outcome':'host_guard_or_format_reject','exception':repr(ex)})
result={'source_xbe_sha256':sha(b),'prior_files_pins':prior,'owned_span':{'start':hex(A),'end_exclusive':hex(Z),'file_offset':off(A),'original_hex':original.hex(),'original_sha256':sha(original),'proposal_hex':code.hex(),'proposal_sha256':sha(code),'size':len(code),'changed_byte_count':sum(a!=b for a,b in zip(original,code))},'proposal_instructions':rows,'bounded_function_incoming_edges':edges,'raw_external_rel32_candidates':raw_edges,'raw_absolute_pointer_candidates':pointers,'full_file_semantic_comparisons':comparisons,'independent_count_fixtures':{'count':len(fixtures),'min_words':0,'max_words':64,'all_start_positions':True,'forms':['CR','LF','CRLF','deterministic_random'],'passed':True},'malformed_file_limits':malformed,'table_sha256':sha(payload),'limitations':['No original or candidate machine instructions executed.','Pure prior parser model is reused with only count bound modified; independent pointer count model supplies separate count evidence.','External indirect entries and whole-program computed references are not excluded.','Count-loop safety does not fix the header scanner, malformed record parsing, allocation failure, empty dictionary sort or lifetime.']}
(P/'evidence.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf8')
for rel,pin in prior.items():assert sha((R/rel).read_bytes())==pin
print(json.dumps({'span':result['owned_span'],'incoming':edges,'raw_external_rel32':raw_edges,'raw_pointer':pointers,'comparisons':len(comparisons),'independent_count':len(fixtures),'malformed':malformed},indent=2))
