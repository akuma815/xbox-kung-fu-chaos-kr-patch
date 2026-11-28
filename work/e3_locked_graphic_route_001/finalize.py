from pathlib import Path
W=Path(__file__).parent
exec((W/'probe.py').read_text().split('strings=[]')[0])
assert H(b)=='ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635'
assets=json.loads((R/'work/remaining_scene_text_scope_001/assets.json').read_text());assets=[r for r in assets if r['identity']['name'] in ['fe_level_locked','fe_level_locked_icon']]
with (R/'original/Kung Fu Chaos (USA, Asia) (En,Fr,De).iso').open('rb') as f:
 for r in assets:
  a=r['source_asset'];t=r['identity'];f.seek(a['iso_offset']);v=f.read(a['size']);assert H(v)==a['sha256'];n=v[t['struct_offset']:t['struct_offset']+t['struct_size']];assert H(n)==t['struct_sha256']
(W/'verified_assets.json').write_text(json.dumps(assets,indent=2))
ranges=[(0xff483,0xff4ab),(0xff4d0,0xff4f5),(0x103885,0x1038e1),(0x149b2d,0x149b8b),(0x19e7f0,0x19e818),(0x19e820,0x19e87e),(0x1f00a0,0x1f00de),(0x1efd20,0x1efd69),(0x160450,0x1605cd)]
evidence=[]
for a,z in ranges:
 raw=b[off(a):off(z)];ins=list(md.disasm(raw,a));assert sum(i.size for i in ins)==len(raw)
 evidence.append({'start':hex(a),'end':hex(z),'file_offset':off(a),'sha256':H(raw),'hex':raw.hex(),'instructions':[f'{i.address:x} {i.mnemonic} {i.op_str}' for i in ins]})
(W/'aligned_evidence.json').write_text(json.dumps(evidence,indent=2))
# Source-verify all FES against original container members, then extract supplied lock-related texture bindings.
survey=json.loads((R/'work/analysis/text_population_survey_001.json').read_text());files=[];attrs=[]
with (R/'original/Kung Fu Chaos (USA, Asia) (En,Fr,De).iso').open('rb') as f:
 for c in survey['containers']:
  for m in c['members']:
   if not m['name'].lower().endswith('.fes'):continue
   f.seek(c['iso_offset']+m['offset']);raw=f.read(m['size']);t=raw.decode('latin1');files.append({'container':c['container'],'member':m['name'],'sha256':H(raw),'size':len(raw)})
   for mt in re.finditer(r'<[^>]+>',t):
    d=dict(re.findall(r'(\w+)\s*=\s*"([^"]*)"',mt.group()))
    if any('lockedtexture'==k.lower() for k in d) or 'LOCK_DEMO' in d.values():attrs.append({'container':c['container'],'member':m['name'],'offset':mt.start(),'attrs':d})
(W/'source_fes_bindings.json').write_text(json.dumps({'files':files,'bindings':attrs},indent=2))
print('assets',len(assets),'FES',len(files),'bindings',len(attrs),'lockedtexture values',sorted({v for r in attrs for k,v in r['attrs'].items() if k.lower()=='lockedtexture'}))
