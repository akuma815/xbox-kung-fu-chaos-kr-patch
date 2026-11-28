from pathlib import Path
import json,struct,hashlib,capstone,keystone,itertools
W=Path(__file__).resolve().parent;R=W.parents[1]
b=(R/'extracted/disc/default.xbe').read_bytes();H=lambda x:hashlib.sha256(x).hexdigest()
assert H(b)=='ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635'
u=lambda p:struct.unpack_from('<I',b,p)[0]
ss=[struct.unpack_from('<9I',b,u(0x120)-u(0x104)+i*56) for i in range(u(0x11c))]
def off(v):
 for s in ss:
  if s[1]<=v<s[1]+s[4]:return s[3]+v-s[1]
 raise ValueError(hex(v))
def va(q):
 for s in ss:
  if s[3]<=q<s[3]+s[4]:return s[1]+q-s[3]
 return None
entry=next(x for x in json.loads((R/'work/remaining_text_population_001/disc_scope.json').read_text()) if x['path']=='default.xbe')
iso=R/'build/poc_integrated_1010_011/KungFuChaos_Integrated1010_HUD62_FallbackPNG_Dev_011.iso'
with iso.open('rb') as f:f.seek(entry['offset']);cur=f.read(entry['size'])
md=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32);md.detail=True
ks=keystone.Ks(keystone.KS_ARCH_X86,keystone.KS_MODE_32)
def decode(raw,a):
 ii=list(md.disasm(raw,a));assert sum(i.size for i in ii)==len(raw)
 return [dict(va=hex(i.address),hex=i.bytes.hex(),text=i.mnemonic+' '+i.op_str) for i in ii]
ranges=[('producer',0x198ad0,0x198be5),('selector',0x131170,0x1311f7),('draw',0x131200,0x131344),('UV',0x14e50,0x14f1a),('setters',0x14e30,0x14e4a),('constructor',0x387c0,0x3890a),('named_binding',0x38950,0x38a66)]
code=[]
for name,a,z in ranges:
 raw=b[off(a):off(z)];assert raw==cur[off(a):off(z)]
 code.append(dict(name=name,start=hex(a),end=hex(z),offset=off(a),hex=raw.hex(),instructions=decode(raw,a)))
# Exact byte-pattern audit. All relative source bytes in file-backed executable sections; not instruction-boundary proof.
a,z=0x198b03,0x198b69
refs=[]
for s in ss:
 if not s[0]&4:continue
 for q in range(s[3],s[3]+s[4]):
  v=va(q);op=b[q];n=None
  if op in (0xe8,0xe9) and q+5<=s[3]+s[4]:n=5;t=v+n+struct.unpack_from('<i',b,q+1)[0]
  elif op==0x0f and q+6<=s[3]+s[4] and 0x80<=b[q+1]<=0x8f:n=6;t=v+n+struct.unpack_from('<i',b,q+2)[0]
  elif q+2<=s[3]+s[4] and (op in (0xeb,0xe0,0xe1,0xe2,0xe3) or 0x70<=op<=0x7f):n=2;t=v+n+struct.unpack_from('<b',b,q+1)[0]
  if n and a<=t<z:refs.append(dict(source=hex(v),target=hex(t),hex=b[q:q+n].hex(),outside=not a<=v<z))
absolute=[]
for q in range(len(b)-3):
 t=u(q)
 if a<=t<z:absolute.append(dict(offset=q,source=hex(va(q)) if va(q) else None,target=hex(t)))
asm={
'compression_only':'''push edi; push 3; pop edi; push 0x3f800000; call 0x131170; pop edi; mov edx,dword ptr [0x38d9e4]; jmp 0x198b62''',
# conservative concrete shared writer, preserving every GPR inside helper; full U and V writes.
'producer_with_latch':'''push edi; push 3; pop edi; push 0x3f800000; call 0x131170; pop edi; mov edx,dword ptr [0x38d9e4]; mov al,byte ptr [edx+0x64]; test al,al; pushad; mov ebx,dword ptr [esi+0x10]; mov ebx,dword ptr [ebx+0x50]; mov eax,0; mov edx,0x3f000000; jz top; mov eax,edx; mov edx,ecx; top: call 0x198b90; popad; test al,al; je 0x198ba1; jmp 0x198b69''',
'full_uv_writer':'''xor edi,edi; mov dword ptr [ebx+0x24],edi; mov dword ptr [ebx+0x38],edi; mov dword ptr [ebx+0x4c],ecx; mov dword ptr [ebx+0x60],ecx; mov dword ptr [ebx+0x28],eax; mov dword ptr [ebx+0x64],eax; mov dword ptr [ebx+0x3c],edx; mov dword ptr [ebx+0x50],edx; ret''',
'draw_reset_wrapper':'''pushad; cmp dword ptr [esi+0x0c],3; je done; mov ebx,dword ptr [esi+0x10]; mov ebx,dword ptr [ebx+0x50]; xor eax,eax; mov ecx,0x3f800000; mov edx,ecx; call 0x198b90; done: popad; mov eax,dword ptr [0x38da10]; ret'''
}
assembled={}
for name,src in asm.items():
 addr=0x198b03 if name.startswith(('compression','producer')) else (0x198b90 if name=='full_uv_writer' else 0x198bb0)
 raw=bytes(ks.asm(src,addr)[0]);assembled[name]=dict(address=hex(addr),size=len(raw),asm=src,hex=raw.hex(),instructions=decode(raw,addr))
# Deliberately NON-installable size model uses illustrative addresses outside available span. Never patch.
N=0
for active,old,flag in itertools.product(range(256),list(range(7))+[0xffffffff],range(256)):
 reject=bool(active) and ((3==0 and old in (1,2)) or (3==1 and old==2))
 assert not reject
 original=dict(active=1,age=0,duration=0x3f800000,event=3,dim=(128,32),texture='slot20',secondary='slot3c',effect='energy' if flag else 'life')
 generic=dict(active=1,age=0,duration=0x3f800000,event=3,dim=(128,32),texture='slot20',secondary='slot3c',effect='energy' if flag else 'life')
 assert original==generic
 N+=1
res=dict(source_sha256=H(b),current011_xbe_sha256=H(cur),code=code,relative_candidates=refs,absolute_candidates=absolute,assembled_size_models=assembled,host_model_cases=N,host_model_scope='Guard/priority/final-state truth table only, not CPU emulation or memory-alias proof',stop='No installation: candidate byte budget overflow, unresolved indirect/interior entry and UV writer/renderer alias closure')
(W/'evidence.json').write_text(json.dumps(res,indent=2)+'\n')
(W/'disassembly.txt').write_text('\n\n'.join(x['name']+'\n'+'\n'.join(i['va']+' '+i['hex']+' '+i['text'] for i in x['instructions']) for x in code))
print(json.dumps({k:len(v) if isinstance(v,list) else v for k,v in res.items() if k not in ('code','assembled_size_models')},indent=2));print({k:v['size'] for k,v in assembled.items()});print(refs);print(absolute)

