from pathlib import Path
import json,hashlib
D=Path(__file__).resolve().parent;R=D.parents[1];h=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
for rel,v in json.loads((D/'prior_pins.json').read_text()).items():assert h(R/rel)==v
for name in ['full_result','second_full_result']:
 o=json.loads((D/(name+'.json')).read_text());assert o['returncode']==0 and 'cases=3351 executions=13404' in o['stdout']
a=json.loads((D/'mutant_count_result.json').read_text());assert a['returncode']==1 and 'dictionary one_pair byte 132' in a['stderr']
a=json.loads((D/'mutant_guard_result.json').read_text());assert a['returncode']==0xc0000005 and 'INVOKE mutant_guard one_final_CR' in a['stdout']
manifest={p.name:h(p) for p in D.iterdir() if p.is_file() and p.name!='final_manifest.json'};(D/'final_manifest.json').write_text(json.dumps(manifest,indent=2));print('Final integrity verified; '+str(len(manifest))+' artifacts pinned.')
