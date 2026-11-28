from pathlib import Path
W=Path(__file__).parent
exec((W/'probe.py').read_text().split('strings=[]')[0])
for a,z in [(0xff500,0xff650),(0x103700,0x1038e1),(0x19e7f0,0x19e880)]:
 t='\n'.join(f'{i.address:08X} {i.mnemonic} {i.op_str}' for i in md.disasm(b[off(a):off(z)],a));(W/f'dis_{a:x}.txt').write_text(t)
rows=json.loads((R/'work/graphics_text_consumer_routes_001/text_instructions.json').read_text());print(type(rows));print(str(rows)[:300])
# Decode full text for candidate field writes, contextual not a CFG proof.
s=next(s for s in ss if s[1]<=0x1038a9<s[1]+s[4]);md.skipdata=True
ins=list(md.disasm(b[s[3]:s[3]+s[4]],s[1]));hits=[]
for n,i in enumerate(ins):
 if '+ 0x8b]' in i.op_str and i.mnemonic in ['mov','and','or'] and i.op_str.startswith(('byte ptr','dword ptr')):
  hits.append({'address':hex(i.address),'context':[f'{x.address:x} {x.mnemonic} {x.op_str}' for x in ins[max(0,n-8):n+9]]})
(W/'field8b_candidates.json').write_text(json.dumps(hits,indent=2));print(json.dumps(hits,indent=2))
fes=[]
for p in (R/'extracted/jam/front_end_en').glob('*.fes'):
 for n,l in enumerate(p.read_text(errors='replace').splitlines()):
  if 'LOCK_DEMO' in l:fes.append({'file':p.name,'line':n+1,'text':l.strip()})
(W/'english_lock_demo.json').write_text(json.dumps(fes,indent=2));print('LOCK_DEMO',[(x['file'],x['line']) for x in fes])
