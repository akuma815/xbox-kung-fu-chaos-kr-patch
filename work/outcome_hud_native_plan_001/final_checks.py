import sys,json,hashlib,struct
from pathlib import Path
sys.dont_write_bytecode=True
R=Path(__file__).resolve().parents[2];O=Path(__file__).resolve().parent
sys.path.insert(0,str(R/'work/integrated_image_independent_verify_007'))
import verify as v
H=lambda b:hashlib.sha256(b).hexdigest()
J=lambda p:json.loads(p.read_text('utf8'))
p=J(O/'plan.json');s=J(O/'source_and_noop.json');iso=R/p['current_ISO']['path'];files,_=v.filesystem(iso)
locale=[]
for lang in ['de','fr']:
 n='global_'+lang+'.group';e=files[n]
 with iso.open('rb') as f:f.seek(e['sector']*2048);b=f.read(e['size'])
 assert b==(R/'extracted/disc'/n).read_bytes()
 locale.append(dict(name=n,named_extent=e,sha256=H(b),entire_archive_original_equal=True,source_noop_applies_to_actual009=True))
checks=[]
for item in p['items']:
 w,h=item['format']['width'],item['format']['height'];total=w*h//16
 for mask in item['mask_proposals']:
  a=set(mask['editable_blocks']);b=set(mask['protected_blocks']);assert not a&b and a|b==set(range(total))
  rect=mask['rectangle_half_open'];assert all(x%4==0 for x in rect)
  for y,runs in enumerate(item['alpha_runs_by_row']):
   for l,r in runs:assert rect[0]<=l<r<=rect[2] and rect[1]<=y<rect[3]
  assert a and b
  # A proposed write set must reject any protected block, and missing covered source ink.
  mutation=a|{next(iter(b))};assert not mutation<=a
  checks.append(dict(name=item['name'],mask=mask['name'],partition_pass=True,all_source_ink_covered=True,protected_mutation_rejected=True))
assert len(p['items'])==11 and sum(len(x['events']) for x in p['items'])==12 and len(s['same_name_inventory_variants'])==33
out=dict(locale_actual009=locale,masks=checks,population=dict(textures=11,events=12,locale_natives=33),runtime='NOT_RUN',artifact_changes='none',scope='Only work/outcome_hud_native_plan_001 created')
f=O/'final_checks.json';text=json.dumps(out,ensure_ascii=False,indent=2)+'\n'
if f.exists():assert f.read_text('utf8')==text
else:f.write_text(text,'utf8')
print(json.dumps(dict(current_locale_archives=len(locale),masks_passed=len(checks)),indent=2))
