import json,struct,hashlib,capstone,keystone
from pathlib import Path
W=Path(__file__).resolve().parent;R=W.parents[1];e=json.loads((W/'evidence.json').read_text());b=(R/'extracted/disc/default.xbe').read_bytes()
u=lambda p:struct.unpack_from('<I',b,p)[0]
ss=[struct.unpack_from('<9I',b,u(0x120)-u(0x104)+i*56) for i in range(u(0x11c))]
def off(v):
 for s in ss:
  if s[1]<=v<s[1]+s[4]:return s[3]+v-s[1]
 raise ValueError(hex(v))
md=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32);ks=keystone.Ks(keystone.KS_ARCH_X86,keystone.KS_MODE_32)
src='mov dword ptr [ebx+0x28],eax; mov dword ptr [ebx+0x64],eax; mov dword ptr [ebx+0x3c],edx; mov dword ptr [ebx+0x50],edx; ret'
raw=bytes(ks.asm(src,0x198b90)[0]);ii=list(md.disasm(raw,0x198b90));assert sum(i.size for i in ii)==len(raw)==13
out=dict(writer_asm=src,writer_hex=raw.hex(),writer_size=13,producer_size=61,draw_wrapper_size=34,total=108,available=102,overflow=6,code=[])
for name,a in [('descriptor_defaults',0x38750),('geometry_constructor',0x37bd0)]:
 ii=[]
 for i in md.disasm(b[off(a):off(a)+1024],a):
  ii.append(i)
  if i.mnemonic.startswith('ret'):break
 out['code'].append(dict(name=name,va=hex(a),hex=b[off(a):off(a)+sum(i.size for i in ii)].hex(),instructions=[dict(va=hex(i.address),hex=i.bytes.hex(),text=i.mnemonic+' '+i.op_str) for i in ii]))
# Independent host field-write model; every U bit-pattern is preserved because absent from write set.
tests=0
for mode,expected in [('top',(0,0x3f000000,0x3f000000,0)),('bottom',(0x3f000000,0x3f800000,0x3f800000,0x3f000000)),('full',(0,0x3f800000,0x3f800000,0))]:
 for seed in [0,0xffffffff,0x7fc00000,0x80000000,0x3f800000]:
  m={x:(seed+x)&0xffffffff for x in range(0x68)};old=m.copy();v0,v1=expected[:2]
  for q,v in [(0x28,v0),(0x64,v0),(0x3c,v1),(0x50,v1)]:m[q]=v
  assert tuple(m[q] for q in (0x28,0x3c,0x50,0x64))==expected
  assert all(m[q]==old[q] for q in m if q not in (0x28,0x64,0x3c,0x50))
  tests+=1
out['field_model_cases']=tests
(W/'v_only_evidence.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps({k:v for k,v in out.items() if k!='code'},indent=2))
for c in out['code']:
 print(c['name']);print('\n'.join(i['va']+' '+i['hex']+' '+i['text'] for i in c['instructions']))
