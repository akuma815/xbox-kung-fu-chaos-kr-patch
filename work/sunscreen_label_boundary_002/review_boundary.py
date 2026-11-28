from pathlib import Path
import hashlib,json
import numpy as np
from PIL import Image,ImageDraw
R=Path(__file__).resolve().parents[2]; O=Path(__file__).resolve().parent; P=R/'work/sunscreen_label_candidate_001'
H=lambda b:hashlib.sha256(b).hexdigest()
e=json.loads((P/'evidence.json').read_text(encoding='utf8'))
pins=e['input_pins'].copy()
for p in P.iterdir():
 if p.is_file(): pins[str(p.relative_to(R))]=H(p.read_bytes())
assert all(H((R/p).read_bytes())==h for p,h in pins.items())
a=Image.open(P/'source_native.png').convert('RGBA'); ar=np.array(a)
assert H(a.tobytes())=='85914a3f30199badbc2f8ed771fa956acc5a61a66d868bf02ec050f4d8408deb'
d=json.loads((P/'donor_evidence.json').read_text())
old=np.array(Image.open(P/'exact_710_pixel_domain_mask.png'))>0
add=np.array(Image.open(P/'rejected_donor_subset_mask.png'))>0
new=old|add
assert old.sum()==710 and add.sum()==17 and new.sum()==727 and not (old&add).any()
# One finite revision, no iteration or widening.
donor=np.zeros_like(new)
for y,x in zip(*np.where(new)):
 for yy,xx in [(y-1,x),(y+1,x),(y,x-1),(y,x+1)]:
  if 0<=yy<128 and 0<=xx<64 and not new[yy,xx]: donor[yy,xx]=True
assert donor.sum()==127
uncertain_x=[18,19,22,23,26,27,28,36,37,40,41]
u=np.zeros_like(new);u[85,uncertain_x]=True
assert np.all(donor[u])
for name,mask in [('old_domain_710',old),('added_text_associated_17',add),('trial_domain_727_REJECTED',new),('trial_donors_127_REJECTED',donor),('unresolved_remaining_row85_11',u)]:
 Image.fromarray((mask*255).astype('uint8')).save(O/(name+'.png'))
def context(x,y):
 return {'x':int(x),'y':int(y),'rgba':ar[y,x].tolist(),'vertical_y83_to87':[ar[yy,x].tolist() for yy in range(83,88)],'neighborhood_3x3':ar[y-1:y+2,x-1:x+2].tolist(),'bc3_grid_cell':[int(x//4*4),int(y//4*4),int(x//4*4+4),int(y//4*4+4)]}
changes=[]
for y,x in zip(*np.where(add)):
 q=context(x,y);q.update(old_role='Protected exterior donor; text/background ambiguous',trial_role='Text-associated mixed fringe; eligible cleanup only, not pure letter ownership',reason='At the top of FACTOR: RGB is lighter than row84 at same x and leads to a still lighter source stroke at row86. Repeated segments follow lower lettering, not the distant sun silhouette or numeral15.',rgba_delta_from_row84=(ar[y,x].astype(int)-ar[y-1,x].astype(int)).tolist(),exclusive_text_ownership_proven=False)
 assert np.all(ar[y,x,:3]>ar[y-1,x,:3]) and np.all(ar[y+1,x,:3]>ar[y,x,:3])
 changes.append(q)
unc=[]
for x in uncertain_x:
 q=context(x,85);q.update(trial_role='Protected and unresolved, not accepted as clean donor',reason='Equals row84 at same x, which supports orange-background interpretation, but abuts or underlies FACTOR stroke/fringe in same 4x4 cell. Flattening/quantization can hide low-contrast mixing. No independent text-free source separates those explanations.',equals_row84=bool(np.array_equal(ar[85,x],ar[84,x])))
 assert q['equals_row84'];unc.append(q)
samples=[]
for y,x in zip(*np.where(donor)):
 samples.append({'x':int(x),'y':int(y),'rgba':ar[y,x].tolist(),'status':'unresolved_row85_do_not_use' if u[y,x] else 'retained_previous_source_sample_not_newly_certified'})
# Diagnostic images only. No source-colored proposal or interpolation is produced.
s=20;origin=(40,40);img=Image.new('RGB',(64*s+40,30*s+40),'#202020');img.paste(a.crop((0,72,64,102)).resize((64*s,30*s),Image.Resampling.NEAREST),origin);dr=ImageDraw.Draw(img)
for x in range(64):dr.text((40+x*s,20),str(x),fill='white')
for y in range(72,102):dr.text((8,40+(y-72)*s),str(y),fill='white')
for y,x in zip(*np.where(add|u)):
 xx,yy=40+x*s,40+(y-72)*s;dr.rectangle((xx,yy,xx+s-1,yy+s-1),outline='#ff00ff' if add[y,x] else '#00ffff',width=2)
img.save(O/'row85_ownership_review_20x.png')
a.crop((12,82,50,89)).resize((1140,210),Image.Resampling.NEAREST).save(O/'unannotated_rows82_to88_30x.png')
se=json.loads((R/'work/sunscreen_label_proposal_001/evidence.json').read_text(encoding='utf8')); unit=se['authored_entries'][0];native=[]
for key in ['source_iso','current014_iso']:
 p=Path(se[key]);before=p.stat()
 with p.open('rb') as f:
  f.seek(unit['source_asset']['iso_offset']+unit['native_struct_offset']);raw=f.read(unit['native_struct_size']);assert H(raw)==unit['native_struct_sha256']
  for mip in se['mips']:
   f.seek(mip['iso_payload_offset']);assert H(f.read(mip['bytes']))==mip['bc3_sha256']
 after=p.stat();assert (before.st_size,before.st_mtime_ns)==(after.st_size,after.st_mtime_ns)
 native.append({'source_key':key,'native_sha256':H(raw),'all_seven_mips_match':True,'size_mtime_unchanged':True,'whole_iso_hash_recomputed':False})
assert all(H((R/p).read_bytes())==h for p,h in pins.items())
result={'status':'ONE_EXACT_BOUNDARY_REVISION_REJECTED_NO_SYNTHESIS','source_rgba_sha256':H(a.tobytes()),'input_pins':pins,'domain_old':710,'domain_trial':727,'added':17,'removed':0,'trial_donors':127,'unresolved_donors':11,'ownership_changes':changes,'unresolved':unc,'trial_donor_samples':samples,'clean_donor_set_established':False,'native_checks':native,'all_prior_pins_unchanged':True,'actual_modified_source_pixels':0,'outside_domain_rgba_alpha_exact':True,'sun_and_all_x_ge_48_unchanged':True,'source_numeral15_unchanged':True,'interpolation_generated':False,'korean_proposal_generated':False,'bc3_test_generated':False,'native_container_iso_generated':False,'product_selection_changed':False,'runtime':False,'human_final_approval':False,'inherited_font_sha256':e['font_sha256'],'inherited_mixed_span':[26,10]}
(O/'evidence.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps({k:result[k] for k in ['status','domain_trial','trial_donors','unresolved_donors','all_prior_pins_unchanged']}))
