import pathlib,json,hashlib,collections
R=pathlib.Path('.');W=R/'work/remaining_translation_inventory_001';g=json.loads((W/'graphics_physical_inventory_1737.json').read_bytes());proof=json.loads((W/'baseline_proof.json').read_bytes())
for ver in ['008','009']:
 with (R/proof[ver]['iso']).open('rb') as f:
  for row in g:
   t=row['identity'];a=row['source_asset']
   if t['asset_index']==58:continue
   pos=a['iso_offset']+t['struct_offset'];f.seek(pos);b=f.read(t['struct_size']);h=hashlib.sha256(b).hexdigest();row['native_'+ver]={'iso_offset':pos,'struct_size':len(b),'sha256':h};row['status'+ver]='original_unchanged_direct_iso_bound' if h==t['struct_sha256'] else 'modified_direct_iso_bound'
print('changed non-global',[(x['identity']['asset_index'],x['identity']['name']) for x in g if x['identity']['asset_index']!=58 and x['status008'].startswith('modified')])
(W/'graphics_physical_inventory_1737.json').write_text(json.dumps(g,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
# Preserve a standalone read-only follow-up script.
