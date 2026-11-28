import pathlib,json,hashlib
D=pathlib.Path(__file__).parent;R=D.parent.parent
H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
checks=[]
for n in ['intro_graphic_text_inventory_001','intro_graphic_text_inventory_002']:
 p=D.parent/n;manifest=json.loads((p/'artifact_hashes.json').read_text(encoding='utf-8'));bad=[k for k,v in manifest.items() if H(p/k)!=v];assert not bad
 checks.append({'package':n,'manifest_sha256':H(p/'artifact_hashes.json'),'checked_files':len(manifest),'unchanged':True})
(D/'prior_packages_preservation.json').write_text(json.dumps(checks,indent=2),encoding='utf-8')
names=json.loads((D.parent/'intro_graphic_text_inventory_002/names/mapping.json').read_text(encoding='utf-8'))
(D/'selected_names.json').write_text(json.dumps([{'video_source_name':r['video_source_name'],'selected_name_id':r['selected_name_id'],'selected_korean_name':r['selected_korean_name'],'limit':r['menu_video_relation']} for r in names],ensure_ascii=False,indent=2),encoding='utf-8')
print('prior packages unchanged',checks)
