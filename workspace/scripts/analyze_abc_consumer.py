"""Static evidence only for the fixed XBE's ABC lookup consumer."""
import json,struct
import capstone
from analyze_jam import ROOT,sha
b=(ROOT/'extracted/disc/default.xbe').read_bytes()
m=json.loads((ROOT/'work/analysis/extraction_manifest.json').read_text(encoding='utf-8'))
assert sha(b)==next(x['sha256'] for x in m['files'] if x['member']=='default.xbe')
base=struct.unpack_from('<I',b,0x104)[0];n,sv=struct.unpack_from('<II',b,0x11c)
sections=[struct.unpack_from('<9I',b,sv-base+56*i) for i in range(n)]
def off(va):
 for s in sections:
  if s[1]<=va<s[1]+s[4]:return s[3]+va-s[1]
 raise ValueError('Unmapped VA')
md=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32)
ranges=[('filename_table_use',0x136bf6,0x136c25),('abc_constructor',0x136150,0x1361c8),('word_input_and_lookup_call',0x136240,0x136265),('glyph_binary_search',0x136330,0x136389)]
evidence=[]
for name,start,end in ranges:
 raw=b[off(start):off(start)+end-start]
 evidence.append(dict(name=name,va=start,file_offset=off(start),bytes_hex=raw.hex(),instructions=[dict(va=x.address,bytes=x.bytes.hex(),mnemonic=x.mnemonic,operands=x.op_str) for x in md.disasm(raw,start)]))
report=dict(source_sha256=sha(b),runtime_verified=False,conclusion='Static consumer uses uint16 character codes and binary search over ABC records 1..count-1, stride 24, code field +22. Missing code returns record 0. It is not direct indexing by character minus 32.',font_filename_table_va=0x3608d0,font_filename_table_values=struct.unpack_from('<4I',b,off(0x3608d0)),glyph_vtable_va=0x2ef3e8,glyph_vtable=struct.unpack_from('<4I',b,off(0x2ef3e8)),constructor_fields=dict(abc_first_code=20,abc_last_code=22,abc_record_count=24,abc_records_start=28),evidence=evidence,limits=['No runtime verification','Does not establish complete UTF-16 semantics, surrogate handling, every renderer, texture size limits, encoding token rules, or Hangul patch feasibility by itself'])
(ROOT/'work/analysis/jam_abc_consumer.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
print(report['conclusion'])
