import pathlib,json,mmap,bisect,re
R=pathlib.Path('.');O=R/'work/character_name_image_scope_001';inv=json.loads((R/'work/analysis/disc_inventory.json').read_bytes());files=sorted([e for e in inv['entries'] if e['kind']=='file'],key=lambda x:x['offset']);starts=[e['offset'] for e in files];out=[]
with next((R/'original').glob('*.iso')).open('rb') as f:
 with mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as mm:
  for m in re.finditer(rb'(?:ninja|candi|master|xui|chop|lucy|monkey|captain|shao)_sign',mm,re.I):
   p=m.start();e=files[bisect.bisect_right(starts,p)-1];out.append({'name':m.group().decode(),'offset':p,'disc_file':e['path'],'offset_in_file':p-e['offset']})
(O/'signature_disc_string_refs.json').write_text(json.dumps(out,indent=2));print(out)
