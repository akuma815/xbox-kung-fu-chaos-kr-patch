from pathlib import Path
import hashlib,json,platform
import numpy as np
from PIL import Image,ImageDraw,ImageFont,__version__ as pillow_version
from fontTools.ttLib import TTFont
R=Path(__file__).resolve().parents[2];O=Path(__file__).resolve().parent
H=lambda b:hashlib.sha256(b).hexdigest()
e=json.loads((O/'evidence.json').read_text(encoding='utf8'));pins=e['input_pins']
assert all(H((R/p).read_bytes())==h for p,h in pins.items())
a=Image.open(R/'work/sunscreen_label_candidate_001/source_native.png').convert('RGBA');ar=np.array(a)
m=np.array(Image.open(O/'old_domain_710.png'))>0;m[85,18:46]=True
assert m.sum()==738 and not m[:75].any() and not m[:,48:].any()
def boundary(mask):
 b=np.zeros_like(mask)
 for y,x in zip(*np.where(mask)):
  for yy,xx in [(y-1,x),(y+1,x),(y,x-1),(y,x+1)]:
   if not mask[yy,xx]:b[yy,xx]=True
 return b
dm=boundary(m);assert dm.sum()==116
Image.fromarray((m*255).astype('uint8')).save(O/'experiment_domain_738.png');Image.fromarray((dm*255).astype('uint8')).save(O/'experiment_donors_116.png')
# Fixed four-neighbor Dirichlet harmonic system, one model/one asset reference.
def solve(mask):
 pts=list(zip(*np.where(mask)));ids={p:i for i,p in enumerate(pts)};n=len(pts);A=np.eye(n)*4;b=np.zeros((n,3))
 for i,(y,x) in enumerate(pts):
  for q in [(y-1,x),(y+1,x),(y,x-1),(y,x+1)]:
   if q in ids:A[i,ids[q]]=-1
   else:b[i]+=ar[q][:3]
 v=np.linalg.solve(A,b);res=float(np.max(np.abs(A@v-b)));out=ar.copy();out[mask,:3]=np.floor(v+0.5).clip(0,255).astype('uint8')
 return out,res
controls=[]
for box in [(5,78,9,82),(54,78,58,82),(22,101,26,105)]:
 x0,y0,x1,y1=box;c=np.zeros_like(m);c[y0:y1,x0:x1]=True;out,res=solve(c);err=np.abs(out[c,:3].astype(int)-ar[c,:3].astype(int));controls.append({'box':box,'pixel_count':int(c.sum()),'mean_absolute_channel_error':float(err.mean()),'max_absolute_channel_error':int(err.max()),'solver_residual':res})
clean,res=solve(m);assert np.array_equal(clean[~m],ar[~m]) and np.array_equal(clean[:,:,3],ar[:,:,3])
Image.fromarray(clean).save(O/'UNAPPROVED_SYNTHETIC_REFERENCE.png')
fontpath=R.parents[1]/'Font/Galmuri7.ttf';assert H(fontpath.read_bytes())==e['inherited_font_sha256'];font=ImageFont.truetype(str(fontpath),8);cmap=TTFont(fontpath).getBestCmap();ink=np.zeros_like(m);metrics=[]
for t,x,y in [('\uc120\ud06c\ub9bc',21,76),('\uc9c0\uc218',31,88)]:
 assert all(ord(c) in cmap for c in t);im=Image.new('1',a.size);ImageDraw.Draw(im).text((x,y),t,font=font,fill=1);m2=np.asarray(im).astype(bool);assert not (m2&~m).any();ink|=m2;metrics.append({'text':t,'origin':[x,y],'ink_bbox':im.getbbox(),'ink_pixels':int(m2.sum())})
proposal=clean.copy();proposal[ink,:3]=[255,251,239]
assert np.array_equal(proposal[~m],ar[~m]) and np.array_equal(proposal[:,:,3],ar[:,:,3]);assert np.array_equal(proposal[:,48:],ar[:,48:])
Image.fromarray(proposal).save(O/'UNAPPROVED_KOREAN_PNG_PROPOSAL.png');Image.fromarray((ink*255).astype('uint8')).save(O/'complete_korean_ink_mask.png')
# Full native-scale source/reference/proposal on dark and light; enlargement separately labeled.
sheet=Image.new('RGB',(400,340),'#808080');dr=ImageDraw.Draw(sheet)
for yy,bg in [(25,(24,24,24)),(190,(240,240,240))]:
 for xx,img,label in [(10,a,'SOURCE'),(140,Image.fromarray(clean),'SYNTHETIC'),(270,Image.fromarray(proposal),'KOREAN DRAFT')]:
  tile=Image.new('RGBA',a.size,bg+(255,));tile.alpha_composite(img);sheet.paste(tile.convert('RGB'),(xx,yy));dr.text((xx,yy-17),label,fill='white')
sheet.save(O/'native_source_reference_proposal_dark_light.png')
large=Image.new('RGB',(64*8*3,128*8+30),'#202020');dd=ImageDraw.Draw(large)
for i,(im,label) in enumerate([(a,'SOURCE'),(Image.fromarray(clean),'SYNTHETIC REFERENCE'),(Image.fromarray(proposal),'ONE UNAPPROVED KOREAN PROPOSAL')]):
 large.paste(im.resize((512,1024),Image.Resampling.NEAREST).convert('RGB'),(i*512,30));dd.text((i*512+8,8),label,fill='white')
large.save(O/'source_reference_proposal_8x.png')
samples=[{'x':int(x),'y':int(y),'rgba':ar[y,x].tolist()} for y,x in zip(*np.where(dm))]
added=[{'x':x,'y':85,'source_rgba':ar[85,x].tolist(),'ownership':'text-associated mixture' if x not in [18,19,22,23,26,27,28,36,37,40,41] else 'ambiguous orange/background mixture; expressly included, not proven text'} for x in range(18,46)]
# Quantify discontinuities without equating them to authenticity or quality approval.
def edge_stats(img):
 vals=[]
 for y,x in zip(*np.where(m)):
  for yy,xx in [(y-1,x),(y+1,x),(y,x-1),(y,x+1)]:
   if not m[yy,xx]: vals.append(np.abs(img[y,x,:3].astype(int)-img[yy,xx,:3].astype(int)))
 z=np.array(vals);return {'mean_absolute_channel_step':float(z.mean()),'max_absolute_channel_step':int(z.max()),'edge_count':len(z)}
assert all(H((R/p).read_bytes())==h for p,h in pins.items())
result={'status':'ONE_UNINTEGRATED_SYNTHETIC_VISUAL_EXPERIMENT','supersedes_for_experiment_only':'727-pixel trial rejected in evidence.json; remains preserved','authorization':'Parent allowed exactly full x18..45 inclusive row85 synthetic reconstruction, including 11 ambiguous samples. Not human final quality or product approval.','old_domain':710,'new_domain':738,'new_donors':116,'added_pixels':added,'donor_samples':samples,'donor_visual_assessment':'Source viewed at native and coordinate enlargement. Remaining row85 exterior x13..17 and46..47 is orange, continuous with flank material, without repeated pale letter-top segments. Top y74 and side/bottom sample bands have no identifiable source-letter strokes. Source compression/lighting is retained, not a claim of authentic hidden-background recovery.','solver':'numpy.linalg.solve, four-neighbor discrete harmonic RGB, float64; floor(value+0.5) uint8, source alpha','versions':{'python':platform.python_version(),'numpy':np.__version__,'Pillow':pillow_version},'solver_max_residual':res,'controls':controls,'source_boundary_steps':edge_stats(ar),'synthetic_boundary_steps':edge_stats(clean),'font_sha256':e['inherited_font_sha256'],'font_em_px':8,'font_metrics':metrics,'source_digit_region':[49,88,57,98],'mixed_layout_bbox':[31,88,57,98],'mixed_layout_size':[26,10],'text_rgb':[255,251,239],'source_rgba_sha256':H(ar.tobytes()),'reference_rgba_sha256':H(clean.tobytes()),'proposal_rgba_sha256':H(proposal.tobytes()),'changed_reference_pixels':int(np.any(clean!=ar,axis=2).sum()),'changed_proposal_pixels':int(np.any(proposal!=ar,axis=2).sum()),'outside_domain_changed_pixels':0,'all_alpha_changed_pixels':0,'all_x_ge_48_changed_pixels':0,'all_y_lt_75_changed_pixels':0,'all_prior_pins_unchanged':True,'bc3_test_generated':False,'native_container_iso_generated':False,'product_selected':False,'human_final_approval':False,'runtime':False}
(O/'experiment_evidence.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8');print(json.dumps({k:result[k] for k in ['status','new_domain','new_donors','solver_max_residual','controls','changed_proposal_pixels','outside_domain_changed_pixels']}))
