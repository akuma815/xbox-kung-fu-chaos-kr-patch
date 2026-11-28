import sys
sys.dont_write_bytecode=True
from probe import *
old=json.loads((O/'evidence.json').read_text('utf8'))
ranges=[('startup_cache_gate',0x174ac0,0x174db7),('language_cache_delete',0x174dd0,0x174fac),('source_cache_selection',0x175c60,0x175d8c),('file_attributes_wrapper',0x1d54b4,0x1d5536),('source_sector_query',0x1d8179,0x1d8214),('cache_reset_wrapper',0x1d80eb,0x1d8179),('source_prefix_init',0x176b80,0x176c2a),('strings_parser_lookup',0x1366a0,0x1366bf)]
rows=[]
for label,a,z in ranges:
 q=off(a);raw=b[q:q+z-a];ins=list(md.disasm(raw,a));assert sum(i.size for i in ins)==len(raw),label
 rows.append(dict(label=label,va=hex(a),file_offset=q,size=len(raw),raw_hex=raw.hex(),sha256=H(raw),instructions=[dict(va=hex(i.address),mnemonic=i.mnemonic,operands=i.op_str) for i in ins],current008_binding='source only for new bytes; previous report binds overlapping ranges, not automatically entire new slice'))
strings=[]
for a in [0x2e47fc,0x2e47f8,0x2fed74,0x2fa0f0,0x2e4818,0x2e4808,0x2f9fa0,0x2e4800,0x2fa0ec,0x2fa0e0,0x2fa0e4,0x2e4848]:
 q=off(a);raw=b[q:b.index(0,q)+1];strings.append(dict(va=hex(a),file_offset=q,value=raw[:-1].decode('ascii'),raw_hex=raw.hex(),sha256=H(raw)))
j=(R/'extracted/disc/global_en.group').read_bytes();n=struct.unpack_from('<I',j,544)[0];members=[]
for k in range(n):
 p=556+28*k;v=struct.unpack_from('<7I',j,p);a=p+v[1];name=j[a:j.index(0,a)].decode('ascii')
 if name in ['strings.inf','global_en.txd']:
  raw=j[v[2]*2048:v[2]*2048+v[3]];members.append(dict(name=name,index=k,type=struct.unpack_from('<h',j,p+20)[0],offset=v[2]*2048,size=v[3],sha256=H(raw),record_hex=j[p:p+28].hex()))
prior_paths=['work/save_alias_inf_loader_context_001/REPORT.md','work/menu_title_asset_context_001/REPORT.md']
out=dict(original_xbe_sha256=H(b),scope='Original XBE and existing records only; no live HDD, EEPROM, process or runtime access',code=rows,strings=strings,source_group_sha256=H(j),source_members=members,prior_reports={p:H((R/p).read_bytes()) for p in prior_paths})
p=O/'cache_addendum_evidence.json'
if p.exists():assert json.loads(p.read_text('utf8'))==json.loads(json.dumps(out))
else:
 with p.open('x',encoding='utf8') as f:json.dump(out,f,indent=2)
print('PASS',H(p.read_bytes()))



