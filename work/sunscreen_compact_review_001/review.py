from pathlib import Path
import hashlib,json
import numpy as np
from PIL import Image,ImageFont,ImageDraw
from fontTools.ttLib import TTFont
R=Path(r'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos')
O=R/'work/sunscreen_compact_review_001'
H=lambda b:hashlib.sha256(b).hexdigest()
inputs=list((R/'work/sunscreen_label_proposal_001').glob('*'))+list((R/'work/sunscreen_label_proposal_002').glob('*'))
draft=R/'workspace/graphics/translated/sunscreen_compact_wording_001.json'
inputs += [draft,R/'workspace/text/translation/environment_graphics_authored_001.json',R/'work/integrated_development_image_014/PACKAGE_FREEZE.json']
pins={str(p.relative_to(R)):H(p.read_bytes()) for p in inputs if p.is_file()}
assert pins[str(draft.relative_to(R))]=='4f40a551cb79d10698e53cc43145c5c24cac6bf964c3d09167c229a4be042e6d'
d=json.loads(draft.read_text(encoding='utf8'))
assert d['source_unit_id']=='graphics-env-001:suncream_factor' and d['source_text']=='FACTOR 15'
assert d['proposed_text']=='지수 15' and d['context_required']['proposed_header']=='선크림'
assert not d['human_approval'] and not d['selected_for_product_build']
ev=json.loads((R/'work/sunscreen_label_proposal_001/evidence.json').read_text(encoding='utf8'))
fp=R.parents[1]/'Font/Galmuri7.ttf'; fontsha=H(fp.read_bytes())
assert fontsha=='3882bd35066c26b0392cd4963ff9b3c151041dec34adc9d5633d137d1d9b9855'
f=ImageFont.truetype(str(fp),8); cmap=TTFont(fp).getBestCmap(); metrics=[]
for t in ['선크림','차단지수 15','지수 15','지수']:
 assert all(ord(c) in cmap for c in t)
 im=Image.new('1',(128,20));ImageDraw.Draw(im).text((0,0),t,font=f,fill=1)
 bb=im.getbbox();metrics.append(dict(text=t,bbox=bb,ink_size=[bb[2]-bb[0],bb[3]-bb[1]],advance=f.getlength(t),ink_pixels=int(np.asarray(im).sum()),glyphs={c:cmap[ord(c)] for c in t}))
src=Image.open(R/'work/sunscreen_label_proposal_001/source_mip0.png').convert('RGBA')
assert src.size==(64,128) and H(src.tobytes())==ev['mips'][0]['rgba_sha256']
# Verify immutable source and current selected native bytes independently, read-only.
native_checks=[];unit=ev['authored_entries'][0]
for key in ['source_iso','current014_iso']:
 p=Path(ev[key]);before=p.stat()
 with p.open('rb') as q:
  q.seek(unit['source_asset']['iso_offset']+unit['native_struct_offset']);raw=q.read(unit['native_struct_size'])
  assert H(raw)==unit['native_struct_sha256']
  mip_checks=[]
  for mip in ev['mips']:
   q.seek(mip['iso_payload_offset']); b=q.read(mip['bytes']);assert H(b)==mip['bc3_sha256']
   mip_checks.append(dict(level=mip['level'],bytes=len(b),sha256=H(b)))
 after=p.stat();assert (before.st_size,before.st_mtime_ns)==(after.st_size,after.st_mtime_ns)
 native_checks.append(dict(path=str(p),size=before.st_size,mtime_ns=before.st_mtime_ns,native_sha256=H(raw),mips=mip_checks,full_iso_hash_recomputed=False))
regions={'header':[13,75,48,85],'factor':[18,86,48,98]}
a=np.asarray(src);mask=np.zeros((128,64),bool);region_stats={}
for name,(x0,y0,x1,y1) in regions.items():
 mask[y0:y1,x0:x1]=True
 crop=a[y0:y1,x0:x1];core=(crop[:,:,0]>=230)&(crop[:,:,1]>=215)&(crop[:,:,2]>=165)
 region_stats[name]=dict(envelope=[x0,y0,x1,y1],area=(x1-x0)*(y1-y0),bright_core_count=int(core.sum()),noncore_count=int(core.size-core.sum()),safe_ownership_mask=False)
# List source-only immediate Dirichlet boundary donor coordinates, not cleaned pixels.
donors=[]
for y,x in zip(*np.where(mask)):
 for xx,yy in [(x-1,y),(x+1,y),(x,y-1),(x,y+1)]:
  if 0<=xx<64 and 0<=yy<128 and not mask[yy,xx]:donors.append((int(xx),int(yy)))
donors=sorted(set(donors),key=lambda p:(p[1],p[0]))
donor_records=[dict(x=x,y=y,rgba=a[y,x].tolist()) for x,y in donors]
(O/'boundary_donors.json').write_text(json.dumps(dict(status='SOURCE_SAMPLES_ONLY_NOT_ADOPTED_DONORS',coordinates=donor_records),indent=2),encoding='utf8')
res=dict(status='INDEPENDENT_REVIEW_CONDITIONAL_TECHNICAL_PASS_PRODUCT_HOLD',source_unit_id=d['source_unit_id'],draft_sha256=H(draft.read_bytes()),source_rgba_sha256=H(src.tobytes()),font_sha256=fontsha,font_size=8,metrics=metrics,regions=region_stats,envelope_total_area=int(mask.sum()),boundary_donor_count=len(donors),native_checks=native_checks,input_pins=pins,wording_selected=False,human_approved=False,clean_reference_generated=False,native_generated=False,runtime='NOT_RUN',exact_text_background_ownership='UNRESOLVED')
assert all(H((R/p).read_bytes())==h for p,h in pins.items())
(O/'evidence.json').write_text(json.dumps(res,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps(dict(metrics=metrics,regions=region_stats,donors=len(donors)),ensure_ascii=True))
