from pathlib import Path
import hashlib,json,sys
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from fontTools.ttLib import TTFont
R=Path(r'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos'); O=R/'work/sunscreen_label_candidate_001'
H=lambda b:hashlib.sha256(b).hexdigest()
review=R/'work/sunscreen_compact_review_001'
assert H((review/'REPORT.md').read_bytes())=='c4084ffbe0fc9287947ad2e8e9fa0dd9ea9411c5ca795ed47996b2379924e142'
assert H((review/'evidence.json').read_bytes())=='88820bf43822d9a8159855ce581492a73fb16719c31b2a577f42f54237bb5703'
e=json.loads((review/'evidence.json').read_text(encoding='utf8'));pins=e['input_pins'].copy()
for p in review.iterdir():
 if p.is_file():pins[str(p.relative_to(R))]=H(p.read_bytes())
assert all(H((R/p).read_bytes())==h for p,h in pins.items())
a=Image.open(R/'work/sunscreen_label_proposal_001/source_mip0.png').convert('RGBA'); ar=np.asarray(a)
assert H(a.tobytes())==e['source_rgba_sha256'];a.save(O/'source_native.png')
m=np.zeros((128,64),bool);m[75:85,13:48]=1;m[86:98,18:48]=1
Image.fromarray((m*255).astype('uint8')).save(O/'exact_710_pixel_domain_mask.png')
d=json.loads((review/'boundary_donors.json').read_text())['coordinates'];dm=np.zeros_like(m)
for p in d:
 x,y=p['x'],p['y'];assert ar[y,x].tolist()==p['rgba'];dm[y,x]=1
assert int(dm.sum())==144
Image.fromarray((dm*255).astype('uint8')).save(O/'exact_144_donor_mask.png')
# This is an explicit ambiguous/contaminated set, not an exhaustive text ownership claim.
suspect_x=[20,21,24,25,*range(29,36),38,39,42,43,44,45]
suspects=[p for p in d if p['y']==85 and p['x'] in suspect_x]
assert len(suspects)==17
sm=np.zeros_like(m);sm[85,suspect_x]=1
Image.fromarray((sm*255).astype('uint8')).save(O/'rejected_donor_subset_mask.png')
s=16; out=Image.new('RGB',(64*s+40,30*s+40),'#202020');out.paste(a.crop((0,72,64,102)).resize((64*s,30*s),Image.Resampling.NEAREST),(40,40));draw=ImageDraw.Draw(out)
for x in range(64):draw.text((40+x*s,20),str(x),fill='white')
for y in range(72,102):draw.text((10,40+(y-72)*s),str(y),fill='white')
for p in d:
 x,y=p['x'],p['y'];xx,yy=40+x*s,40+(y-72)*s;draw.rectangle((xx,yy,xx+s-1,yy+s-1),outline='#ff00ff' if sm[y,x] else '#00ffff')
out.save(O/'donor_coordinates_16x.png')
a.crop((0,72,64,102)).resize((1024,480),Image.Resampling.NEAREST).save(O/'source_boundary_crop_16x.png')
# Native-scale whole asset on dark and light backgrounds, no resized image.
sheet=Image.new('RGB',(360,180),'#808080');dd=ImageDraw.Draw(sheet)
for x,bg,title in [(8,(24,24,24),'Source dark'),(128,(240,240,240),'Source light')]:
 tile=Image.new('RGBA',a.size,bg+(255,));tile.alpha_composite(a);sheet.paste(tile.convert('RGB'),(x,30));dd.text((x,8),title,fill='white')
dd.text((240,40),'No proposal:',fill='white');dd.text((240,56),'donor gate failed',fill='white');sheet.save(O/'native_dark_light_gate.png')
fp=R.parents[1]/'Font/Galmuri7.ttf';assert H(fp.read_bytes())==e['font_sha256'];f=ImageFont.truetype(str(fp),8);cmap=TTFont(fp).getBestCmap();metrics=[]
for text,x,y in [('\uc120\ud06c\ub9bc',21,76),('\uc9c0\uc218',31,88)]:
 assert all(ord(c) in cmap for c in text)
 im=Image.new('1',a.size);ImageDraw.Draw(im).text((x,y),text,font=f,fill=1)
 metrics.append(dict(text=text,ink_bbox=im.getbbox(),ink_count=int(np.asarray(im).sum())))
# Source numerals remain a source region, not freshly rendered font characters.
mixed_bbox=[31,88,57,98]
se=json.loads((R/'work/sunscreen_label_proposal_001/evidence.json').read_text(encoding='utf8'));unit=se['authored_entries'][0];native=[]
for key in ['source_iso','current014_iso']:
 p=Path(se[key]);st=p.stat()
 with p.open('rb') as q:
  q.seek(unit['source_asset']['iso_offset']+unit['native_struct_offset']);raw=q.read(unit['native_struct_size']);assert H(raw)==unit['native_struct_sha256']
  for mip in se['mips']:
   q.seek(mip['iso_payload_offset']);assert H(q.read(mip['bytes']))==mip['bc3_sha256']
 assert (st.st_size,st.st_mtime_ns)==(p.stat().st_size,p.stat().st_mtime_ns)
 native.append(dict(path=str(p),native_sha256=H(raw),all_seven_mips_match=True,whole_iso_hash_recomputed=False))
assert all(H((R/p).read_bytes())==h for p,h in pins.items())
res=dict(status='REJECTED_AT_FIXED_DONOR_GATE_NO_SYNTHESIS',domain_area=int(m.sum()),donor_count=int(dm.sum()),suspect_donors=suspects,donor_verdict='Pale letter-aligned fringe or unresolved text/background mixture at protected interline y=85; source-only donors not certifiably clean.',input_pins=pins,font_sha256=e['font_sha256'],font_metrics=metrics,mixed_source_digit_region=[49,88,57,98],mixed_span_bbox=mixed_bbox,mixed_span_size=[26,10],native_checks=native,clean_reference_generated=False,proposal_generated=False,bc3_test_generated=False,native_generated=False,human_final_approval=False,runtime=False,source_changed_pixels=0,all_source_alpha_preserved=True,product_selection_changed=False)
(O/'evidence.json').write_text(json.dumps(res,ensure_ascii=False,indent=2),encoding='utf8')
(O/'donor_evidence.json').write_text(json.dumps(dict(all_donors=d,rejected_subset=suspects,all_samples_match_pinned_source=True),indent=2),encoding='utf8')
print(json.dumps(dict(status=res['status'],font_metrics=metrics,mixed_span_size=[26,10],suspect_count=len(suspects)),ensure_ascii=True))
