from pathlib import Path
import json,struct,hashlib,capstone,keystone,random
W=Path(__file__).resolve().parent;R=W.parents[1]
b=(R/'extracted/disc/default.xbe').read_bytes();H=lambda x:hashlib.sha256(x).hexdigest()
assert H(b)=='ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635'
u=lambda p:struct.unpack_from('<I',b,p)[0]
ss=[struct.unpack_from('<9I',b,u(0x120)-u(0x104)+i*56) for i in range(u(0x11c))]
def off(v):
 for s in ss:
  if s[1]<=v<s[1]+s[4]:return s[3]+v-s[1]
 raise ValueError(hex(v))
entry=next(x for x in json.loads((R/'work/remaining_text_population_001/disc_scope.json').read_text()) if x['path']=='default.xbe')
iso=R/'build/poc_integrated_1010_011/KungFuChaos_Integrated1010_HUD62_FallbackPNG_Dev_011.iso'
with iso.open('rb') as f:f.seek(entry['offset']);cur=f.read(entry['size'])
assert H(cur)=='1cea620c68836001d3d193f41085fc6ba8186cd2cd7852a9ccf585b11442f4ce'
md=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32);md.detail=True
ks=keystone.Ks(keystone.KS_ARCH_X86,keystone.KS_MODE_32)
asm={
'producer':(0x198b03,'''push edi; push 3; pop edi; push 0x3f800000; call 0x131170; pop edi; mov edx,dword ptr [0x38d9e4]; mov al,byte ptr [edx+0x64]; test al,al; pushad; mov ebx,dword ptr [esi+0x10]; mov ebx,dword ptr [ebx+0x50]; push 0; pop eax; mov edx,0x3f000000; jz top; mov eax,edx; mov edx,ecx; top: call 0x198b3e; popad; test al,al; je 0x198ba1; jmp 0x198b69'''),
'writer':(0x198b3e,'''mov [ebx+0x28],eax; mov [ebx+0x64],eax; mov [ebx+0x3c],edx; mov [ebx+0x50],edx; ret'''),
'draw_wrapper':(0x198b4b,'''pushad; cmp dword ptr [esi+0xc],3; je done; mov ebx,ecx; xor eax,eax; mov edx,0x3f800000; call 0x198b3e; done: popad; mov eax,dword ptr [0x38da10]; ret'''),
'draw_hook':(0x131325,'''call 0x198b4b''')}
# wrapper's MOV EDX immediate replaces equivalent MOV ECX immediate/MOV EDX,ECX,
# saving an additional two bytes while retaining complete caller GPR preservation.
assembled={}
for name,(a,src) in asm.items():
 raw=bytes(ks.asm(src,a)[0]);ii=list(md.disasm(raw,a));assert sum(i.size for i in ii)==len(raw)
 assembled[name]=dict(start=hex(a),end=hex(a+len(raw)),size=len(raw),asm=src,hex=raw.hex(),instructions=[dict(va=hex(i.address),hex=i.bytes.hex(),text=i.mnemonic+' '+i.op_str) for i in ii])
# Alternative A keeps old ECX temporary sequence to fill exactly102; B above saves2 more.
alt_a=asm['draw_wrapper'][1].replace('mov edx,0x3f800000','mov ecx,0x3f800000; mov edx,ecx')
raw_a=bytes(ks.asm(alt_a,0x198b4b)[0]);assert len(raw_a)==30
assert [assembled[k]['size'] for k in ('producer','writer','draw_wrapper')]==[59,13,28]
# Select exactly-filled A for review; do not use any unexplained padding.
asm['draw_wrapper']=(0x198b4b,alt_a)
assembled['draw_wrapper']=dict(start=hex(0x198b4b),end=hex(0x198b69),size=len(raw_a),asm=alt_a,hex=raw_a.hex(),instructions=[dict(va=hex(i.address),hex=i.bytes.hex(),text=i.mnemonic+' '+i.op_str) for i in md.disasm(raw_a,0x198b4b)])
ranges=[('producer_and_continuation',0x198ad0,0x198be5),('selector',0x131170,0x1311f7),('draw',0x131200,0x131344),('setters',0x14e30,0x14e4a)]
code=[]
for name,a,z in ranges:
 raw=b[off(a):off(z)];assert raw==cur[off(a):off(z)]
 code.append(dict(name=name,start=hex(a),end=hex(z),offset=off(a),hex=raw.hex(),instructions=[dict(va=hex(i.address),hex=i.bytes.hex(),text=i.mnemonic+' '+i.op_str) for i in md.disasm(raw,a)]))
res=dict(source_sha256=H(b),current011_xbe_sha256=H(cur),assembled=assembled,code=code,alternative_b_size=100,alternative_b_note='Same placement except wrapper ends198B67. No installation and no padding proposed; exact-fill A selected for bounded review.')
(W/'evidence.json').write_text(json.dumps(res,indent=2)+'\n')
(W/'disassembly.txt').write_text('\n\n'.join(k+'\n'+'\n'.join(x['va']+' '+x['hex']+' '+x['text'] for x in v['instructions']) for k,v in assembled.items()))
print({k:v['size'] for k,v in assembled.items()})
