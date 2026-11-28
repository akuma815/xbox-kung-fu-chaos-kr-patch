from pathlib import Path
import sys,json,hashlib,struct,capstone
P=Path(__file__).resolve().parent;R=P.parents[1]
sys.path.insert(0,str(P.parent/'save_alias_inf_loader_context_001'))
from source_windows import b,e,off,dump
sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha(b)=='ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635'
old={str(f.relative_to(R)):sha(f.read_bytes()) for f in (P.parent/'save_alias_inf_loader_context_001').iterdir() if f.is_file()}
ranges=[('CRT_allocate_alias',0x208315,0x208323),('CRT_allocate_redirect',0x20832c,0x208336),('CRT_rounding_retry',0x208c74,0x208cc7),('process_heap_get',0x1d8da6,0x1d8dac),('process_heap_create_call',0x1dbd11,0x1dbd68),('heap_creation',0x1da1ba,0x1da5de),('heap_allocate_complete',0x1da5de,0x1dad95),('mode_comparison_false_positive',0x211af3,0x211b0e),('member_type7_copy',0x1948bd,0x1948c9),('member_copy_return',0x1948dd,0x1948fd)]
windows=[]
for name,a,z in ranges:
 raw=b[off(a):off(a)+z-a];ins=list(capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32).disasm(raw,a));assert sum(i.size for i in ins)==len(raw)
 windows.append({'name':name,'start':hex(a),'end_exclusive':hex(z),'file_offset':off(a),'sha256':sha(raw),'bytes_hex':raw.hex(),'instructions':dump(a,z).splitlines()})
(P/'disassembly.txt').write_text('\n\n'.join(x['name']+'\n'+'\n'.join(x['instructions']) for x in windows),encoding='utf8')
refs={}
for target in [0x397a00,0x38e774]:
 hits=[]
 for s in e['source_sections']:
  raw=b[s['file_offset']:s['file_offset']+s['raw_size']];start=0
  while (q:=raw.find(struct.pack('<I',target),start))>=0:
   hits.append({'section':s['name'],'operand_byte_va':hex(s['va']+q),'context_hex':raw[max(0,q-8):q+12].hex()});start=q+1
 refs[hex(target)]={'literal_hits':hits,'warning':'Raw literal scan is discovery/audit, not exhaustive indirect-writer exclusion.'}
prior=json.loads((P.parent/'save_alias_inf_loader_context_001/evidence.json').read_text(encoding='utf8'))
cases=[]
for rel,pin in prior['inputs'].items():
 if not rel.endswith('/strings.inf'):continue
 raw=(R/rel).read_bytes();assert sha(raw)==pin['sha256']
 for added in [False,True]:
  logical=len(raw)+(2596 if added else 0);q=(logical+15)&~15
  for mode in [1,0]:
   request=logical if mode==1 else q;total=(request+31)&~15;payload=total-16
   assert payload==q
   cases.append({'source':rel,'source_sha256':pin['sha256'],'added_KRSC1':added,'CRT_mode':mode,'logical_bytes':logical,'heap_request':request,'normal_block_total':total,'payload_without_absorbed_remainder':payload,'payload_with_one_unit_absorbed':payload+16,'tail_without_absorption':payload-logical,'tail_with_absorption':payload+16-logical,'22_byte_read_fits_nominal_payload':payload>=logical+22,'24_byte_read_fits_nominal_payload':payload>=logical+24,'22_byte_read_fits_absorbed_payload':payload+16>=logical+22,'24_byte_read_fits_absorbed_payload':payload+16>=logical+24,'regular_branch_units':total//16,'default_virtual_threshold_units':0xff00})
result={'source_xbe_sha256':sha(b),'prior_report_pins':old,'windows':windows,'raw_reference_audit':refs,'size_cases':cases,'header_heap_reserve':struct.unpack_from('<I',b,0x134)[0],'header_heap_commit':struct.unpack_from('<I',b,0x138)[0],'heap_global_storage':[{'address':hex(a),'section':s['name'],'virtual_offset':a-s['va'],'raw_size':s['raw_size'],'virtual_size':s['virtual_size'],'zero_fill_tail_not_raw_bytes':a>=s['va']+s['raw_size']} for a in [0x397a00,0x38e774] for s in e['source_sections'] if s['va']<=a<s['va']+s['virtual_size']],'limits':['Source interpretation and host arithmetic only; no XBE instructions or allocator executed.','Actual block selection, heap state, segment commitment, adjacent block content, load-time zero fill and runtime mode not observed.','No global indirect-write exclusion or full teardown proof.']}
(P/'evidence.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf8')
for rel,pin in old.items():assert sha((R/rel).read_bytes())==pin
print(json.dumps([{'source':x['source'],'added':x['added_KRSC1'],'logical':x['logical_bytes'],'tail':x['tail_without_absorption'],'tail_if_absorbed':x['tail_with_absorption']} for x in cases if x['CRT_mode']==0],indent=2))
