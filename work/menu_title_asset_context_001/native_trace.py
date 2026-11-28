import struct,json,hashlib
from pathlib import Path
import capstone
R=Path(__file__).resolve().parents[2]
b=(R/'extracted/disc/default.xbe').read_bytes()
assert hashlib.sha256(b).hexdigest()=='ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635'
u=lambda o:struct.unpack_from('<I',b,o)[0]
ss=[struct.unpack_from('<9I',b,u(0x120)-u(0x104)+i*56) for i in range(u(0x11c))]
def off(v):
 for s in ss:
  if s[1]<=v<s[1]+s[4]:return s[3]+v-s[1]
 raise ValueError(hex(v))
md=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32)
ranges=[('title_attribute_parser',0x14fa2f,0x14fa5e),('root_menu_type_parser',0x14fa90,0x14faac),('localized_text_factory',0x137fd0,0x138055),('localized_key_lookup',0x136a20,0x136ae2),('text_object_constructor_start',0x136af0,0x136b90),('title_layout',0x14f4b0,0x14f583),('screen_draw_title',0x14cbb0,0x14cc1a),('text_renderer',0x136f60,0x137023),('root_progress_suffix',0x1522a0,0x15243c)]
result={'xbe_sha256':hashlib.sha256(b).hexdigest(),'runtime_observed':False,'ranges':[],'strings':[]}
for label,a,z in ranges:
 raw=b[off(a):off(z)]
 result['ranges'].append({'label':label,'start_va':hex(a),'end_va_exclusive':hex(z),'file_offset':off(a),'length':len(raw),'sha256':hashlib.sha256(raw).hexdigest(),'instructions':[f'{i.address:08x} {i.mnemonic} {i.op_str}' for i in md.disasm(raw,a)]})
for v in [0x2eb37c,0x2eb358,0x2ec544,0x2ec554]:
 p=off(v);z=b.index(0,p)
 result['strings'].append({'va':hex(v),'file_offset':p,'string':b[p:z].decode('ascii'),'raw_hex':b[p:z+1].hex()})
Path(__file__).with_name('native_evidence.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print('Verified original XBE; wrote',len(ranges),'static native ranges.')
