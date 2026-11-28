import sys,json,hashlib
from pathlib import Path
root=Path(r'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos')
sys.path.insert(0,str(root/'work/analysis/short_ui_consumers_001'))
import inspect_xbe as x
out=Path(__file__).parent
rows=[]
for v in x.refs(0x38d9a8):
 a=v-2
 ins=list(x.md.disasm(x.blob(a,200),a))
 rows.append({'ref':hex(v),'instructions':[f'{i.address:08x} {i.bytes.hex()} {i.mnemonic} {i.op_str}' for i in ins]})
p=out/'manager_reference_windows.json'
with p.open('x') as f:json.dump(rows,f,indent=2)
for r in rows:
 print('\nREFERENCE',r['ref']);print('\n'.join(r['instructions']))
