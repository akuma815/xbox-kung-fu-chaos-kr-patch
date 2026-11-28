exec((W/'probe.py').read_text().split('strings=[]')[0])
def dump(a,z):
 return '\n'.join(f'{i.address:08X} {i.mnemonic} {i.op_str}' for i in md.disasm(b[off(a):off(z)],a))
for a,z in [(0x103830,0x103940),(0x149ae0,0x149c40)]:
 t=dump(a,z);print(t);(W/f'dis_{a:x}.txt').write_text(t)
hits=[]
for p in (R/'extracted/jam').rglob('*.fes'):
 t=p.read_text(errors='replace')
 if 'lockedtexture' in t.lower() or 'LOCK_DEMO' in t:
  lines=t.splitlines(); match=[{'line':i+1,'text':'\n'.join(lines[max(0,i-3):i+4])} for i,l in enumerate(lines) if 'lockedtexture' in l.lower() or 'LOCK_DEMO' in l]
  hits.append({'path':str(p.relative_to(R)),'sha256':H(p.read_bytes()),'hits':match})
(W/'fes_candidates.json').write_text(json.dumps(hits,indent=2)); print(json.dumps(hits[:10],indent=2))
