import json,pathlib,hashlib,sys
sys.dont_write_bytecode=True
O=pathlib.Path(__file__).resolve().parent;R=O.parent.parent
e=json.loads((O/'evidence.json').read_text());p=json.loads((R/'work/cache_excluded_hdd_001/write_plan.json').read_text())
sys.path.insert(0,str(R/'work/original_game_cache_readonly_001'));import probe,inspect_cache
probe.D=R/'work/cache_excluded_hdd_001/xbox_hdd_cache_excluded.qcow2'
assert probe.identity()==e['before'];q=probe.QC();fs=inspect_cache.FATX(q,0x2ee80000)
checks=[]
for row in p['targets']:
 assert q.read(row['entry'],1)==b'\xe5'
 values=[fs.next(c) for c in row['chain']];assert not any(values)
 checks.append({'name':row['name'],'freed_cluster_count':len(values),'all_fat_entries_zero':True,'entry_offset':row['entry'],'chain':row['chain']})
q.f.close();assert probe.identity()==e['before']
with (O/'deleted_chain_check.json').open('x',encoding='utf8') as f:json.dump({'checks':checks,'baseline_after':probe.identity()},f,indent=2)
print(json.dumps({'deleted_chains':[{k:v for k,v in x.items() if k!='chain'} for x in checks],'markers':[{'name':r['name'],'ascii':r.get('ascii')} for r in e['partitions'][1]['rows'] if r['name'].endswith('.id')],'root_target_matches':[x['target_name_matches_anywhere_in_root_directory'] for x in e['partitions']]},indent=2))
