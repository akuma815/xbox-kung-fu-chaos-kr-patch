from pathlib import Path
O=Path(r'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos\work\graphics_text_population_002')
exec((O/'trace_priority.py').read_text(encoding='utf-8-sig').split('for name in')[0])
out=[]
for start,end in [(0x1d0e59,0x1d0e80),(0x1a11ae,0x1a12bb)]:
 out.append(dict(start=hex(start),instructions=[f'{i.address:08x} {i.mnemonic} {i.op_str}' for i in md.disasm(b[off(start):off(end)],start)]))
# Report data-table neighborhoods without assigning semantics to unproven fields.
tables=[]
for v in [0x35d714,0x35d78c,0x35d7b4,0x35d82c,0x2d8320,0x2d8368]:
 p=off(v); raw=b[p-4:p+36];tables.append(dict(pointer_va=hex(v),raw_record_hex=raw.hex(),preceding_dword=u(p-4),following_floats=struct.unpack_from('<2f',b,p+4)))
(O/'priority_disassembly.json').write_text(json.dumps(dict(ranges=out,table_candidates=tables),indent=2),encoding='utf8'); print(json.dumps(out,indent=2))


