from pathlib import Path
import hashlib,json,struct,itertools,subprocess
import keystone,capstone
D=Path(__file__).resolve().parent;R=D.parents[1];H=lambda b:hashlib.sha256(b).hexdigest()
prior={str(p.relative_to(R)):H(p.read_bytes()) for n in ['save_alias_inf_bounds_design_001','save_alias_inf_bounds_independent_review_001','save_alias_inf_loader_context_001','save_alias_inf_allocator_context_001'] for p in (R/'work'/n).iterdir() if p.is_file()}
code=bytes.fromhex('31c9894b0489f039e8731a9090906683380d750a668378020a7503ff430483c00239e872e9');assert H(code)=='a531ccdadecd1555f4342a79be1fb09638accab26f673b09db5c03ceb946a963'
# Sentinel operands are relocated to dynamically allocated private buffers only.
setup='''pushfd
pushad
mov dword ptr [0x11111111], esp
mov esp, 0x22222222
mov eax, 0x12345678
mov ecx, 0x23456789
mov edx, 0x3456789a
mov ebx, 0x33333333
mov ebp, 0x44444444
mov esi, 0x55555555
mov edi, 0x456789ab
push 0x66666666
popfd
jmp 0x100'''
capture='''pushfd
pushad
mov esi, esp
mov edi, 0x77777777
mov ecx, 9
cld
rep movsd dword ptr es:[edi], dword ptr [esi]
mov esp, dword ptr [0x11111111]
popad
popfd
ret'''
k=keystone.Ks(keystone.KS_ARCH_X86,keystone.KS_MODE_32)
head=bytes(k.asm(setup,0)[0]);foot=bytes(k.asm(capture,0x125)[0]);template=head+b'\xcc'*(256-len(head))+code+foot
relocs=[]
for value,kind in [(0x11111111,'control'),(0x22222222,'stack'),(0x33333333,'dictionary'),(0x44444444,'last'),(0x55555555,'start'),(0x66666666,'flags'),(0x77777777,'capture')]:
 key=struct.pack('<I',value)
 for j in range(len(template)-3):
  if template[j:j+4]==key:relocs.append([j,kind])
md=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32)
regions=[]
for name,raw,a in [('setup',head,0),('candidate',code,256),('capture',foot,293)]:
 rows=list(md.disasm(raw,a));assert sum(i.size for i in rows)==len(raw)
 regions.append({'name':name,'offset':a,'hex':raw.hex(),'instructions':[f'{i.address:x}: {i.mnemonic} {i.op_str}' for i in rows]})
(D/'template.bin').write_bytes(template);(D/'assembly.json').write_text(json.dumps({'setup':setup,'capture':capture,'relocations':relocs,'regions':regions},indent=2))
(D/'relocations.tsv').write_text('\n'.join(f'{a}\t{b}' for a,b in relocs)+'\n')
rows=[]
def add(name,u,s):
 assert len(u)>0 and 0<=s<=len(u)
 count=sum(u[i]==13 and u[i+1]==10 for i in range(s,len(u)-1))
 raw=struct.pack('<'+'H'*len(u),*u);rows.append(f'{name}\t{s}\t{count}\t{raw.hex()}')
# First row is the guard negative control: the initial JAE must skip final CR.
add('one_final_CR',[13],0);add('one_pair',[13,10],0)
for n in range(1,7):
 for index,u in enumerate(itertools.product([0,13,10],repeat=n)):
  for s in sorted(set([0,n-1,n])):add(f'exhaustive_{n}_{index}_{s}',u,s)
for n in [7,31,2048,2049]:
 for u in [[13]*n,[10]*n,([13,10]*((n+1)//2))[:n],[65535]*n]:
  for s in [0,n//2,n-1,n]:add(f'large_{len(rows)}',u,s)
ctx=json.loads((R/'work/save_alias_inf_loader_context_001/evidence.json').read_text()); ev=json.loads((R/'work/save_alias_compatibility_design_002/evidence.json').read_text());kr=json.loads((R/'workspace/text/translation/save_alias_authored_001.json').read_text(encoding='utf8'));table=[];seen=set()
for r in ev['source_alias_population']+[{'suffix':'. '+x['draft_text'],'pair':[x['stage'],x['mode']]} for x in kr['entries']]:
 raw=r['suffix'].encode('utf-16le');u=list(struct.unpack('<'+'H'*(len(raw)//2),raw));cid=2*r['pair'][0]+r['pair'][1]//2+1
 if (tuple(u),cid) in seen:continue
 seen.add((tuple(u),cid));table.extend([256+len(u),256+cid]+u)
table.append(256);payload=struct.pack('<'+'H'*len(table),*table);line='KRSC1 = "'.encode('utf-16le')+payload+'"\r\n'.encode('utf-16le');forms=[]
for rel,pin in ctx['inputs'].items():
 if not rel.endswith('/strings.inf'):continue
 raw=(R/rel).read_bytes();assert H(raw)==pin['sha256'];prior[rel]=H(raw)
 for added in [False,True]:
  data=raw+(line if added else b'');u=list(struct.unpack('<'+'H'*(len(data)//2),data));start=next(i+2 for i in range(1,len(u)-1) if u[i:i+2]==[13,10]);name=f'file_{len(forms)}';add(name,u,start);forms.append({'name':name,'path':rel,'added_KRSC1':added,'sha256':H(data),'words':len(u),'start_word':start,'expected':1115+added});assert int(rows[-1].split('\t')[2])==1115+added
(D/'cases.tsv').write_text('\n'.join(rows)+'\n');(D/'fixtures.json').write_text(json.dumps({'cases':len(rows),'forms':forms,'payload_sha256':H(payload)},indent=2))
prior['extracted/disc/default.xbe']=H((R/'extracted/disc/default.xbe').read_bytes());prior['workspace/text/translation/save_alias_authored_001.json']=H((R/'workspace/text/translation/save_alias_authored_001.json').read_bytes())
(D/'prior_pins.json').write_text(json.dumps(prior,indent=2));print({'cases':len(rows),'template_bytes':len(template),'relocations':relocs})
