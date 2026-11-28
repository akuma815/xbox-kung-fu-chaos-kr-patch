from pathlib import Path
import sys,json,struct
P=Path(__file__).resolve().parents[2];sys.path.insert(0,str(P/'work/analysis/short_ui_consumers_001'))
from inspect_xbe import blob,off,dis,dw
out=Path(__file__).with_name('return_route_evidence.json')
regions=[]
for a,z in [(0x1a1680,0x1a17d5),(0x146cd0,0x146df5)]:
 ins=dis(a,z);regions.append(dict(start=hex(a),end=hex(z),file_offset=off(a),hex=blob(a,z-a).hex(),instructions=[dict(va=hex(i.address),hex=i.bytes.hex(),mnemonic=i.mnemonic,operands=i.op_str) for i in ins]))
type_indices=[i for i in range(65) if dw(0x1a1aec+blob(0x1a1b10+i,1)[0]*4)==0x1a16aa]
assert type_indices==[1]
assert blob(0x1a16c4,3)==bytes.fromhex('ff521c')
raw=blob(0x1a1793,5);assert raw[0]==0xe8 and 0x1a1798+struct.unpack('<i',raw[1:])[0]==0x146cd0
value=dict(code=regions,dispatch_map_hex=blob(0x1a1b10,65).hex(),jump_table_hex=blob(0x1a1aec,36).hex(),matched_state8_values=type_indices)
text=json.dumps(value,indent=2)+'\n'
if '--write' in sys.argv:
 with out.open('x',encoding='utf8') as f:f.write(text)
else:assert out.read_text('utf8')==text
print('PASS: 2 return-route regions, original state dispatch, independent rel32')
