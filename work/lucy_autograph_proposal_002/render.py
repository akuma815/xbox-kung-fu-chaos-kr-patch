from pathlib import Path
import json,hashlib,math,io
from PIL import Image,ImageDraw
O=Path(__file__).resolve().parent;P=O.parent/'lucy_autograph_proposal_001';H=lambda b:hashlib.sha256(b).hexdigest()
frozen={p.name:H(p.read_bytes()) for p in P.iterdir() if p.is_file()}
assert H((P/'lucy_korean_proposal.png').read_bytes())=='a35edf1294600525a4b5127da49fc28df6fc38c13a3d1481c3739d6833fce900'
src=Image.open(P/'source.png').convert('RGBA');flat=Image.open(P/'lucy_korean_proposal.png').convert('RGBA');clean=Image.open(P/'synthetic_transparent_reference.png').convert('RGBA');env=(28,48,236,200)
params=[];out=clean.copy();alpha=Image.new('L',(256,256))
for label,sy0,sy1,dy0,dy1 in [('upper',50,142,48,124),('lower',142,198,124,200)]:
 pts=[(x,y,src.getpixel((x,y))) for y in range(sy0,sy1) for x in range(28,236) if src.getpixel((x,y))[3]>0]
 x0=min(p[0] for p in pts);x1=max(p[0] for p in pts)+1
 bins=[]
 for i in range(3):
  group=[p for p in pts if min(2,int((p[0]-x0)*3/(x1-x0)))==i];a=sorted(p[2][3] for p in group)
  bins.append({'bin':i,'normalized_x_center':(i+.5)/3,'count':len(group),'alpha_p90':a[math.ceil(.9*len(a))-1],'alpha_min':a[0],'alpha_max':a[-1]})
 # Least-squares straight line through three equal-width bin-center alpha percentiles.
 u=[b['normalized_x_center'] for b in bins];v=[b['alpha_p90'] for b in bins];mean=sum(v)/3
 slope=sum((x-.5)*(y-mean) for x,y in zip(u,v))/sum((x-.5)**2 for x in u);intercept=mean-slope*.5
 amin=min(p[2][3] for p in pts);amax=max(p[2][3] for p in pts)
 rgb=[round(sum(p[2][k]*p[2][3] for p in pts)/sum(p[2][3] for p in pts)) for k in range(3)]
 dst=[(x,y) for y in range(dy0,dy1) for x in range(28,236) if flat.getpixel((x,y))[3]>0];dx0=min(x for x,y in dst);dx1=max(x for x,y in dst)+1
 for x,y in dst:
  norm=(x-dx0)/(dx1-dx0-1);material=max(amin,min(amax,intercept+slope*norm));a=max(1,round(flat.getpixel((x,y))[3]/235*material))
  out.putpixel((x,y),(*rgb,a));alpha.putpixel((x,y),a)
 params.append({'line':label,'source_y_interval':[sy0,sy1],'source_x_interval':[x0,x1],'destination_y_interval':[dy0,dy1],'destination_x_interval':[dx0,dx1],'source_nonzero_alpha_pixel_count':len(pts),'bins':bins,'alpha_ramp_intercept':intercept,'alpha_ramp_slope':slope,'ramp_clamp_to_source_line_alpha_range':[amin,amax],'rgb_alpha_weighted_mean':rgb,'destination_rule':'u=(x-dx0)/(dx1-dx0-1); A=max(1,round(A001/235*clamp(intercept+slope*u,source_line_alpha_min,source_line_alpha_max))). RGB=line alpha-weighted source RGB mean.'})
def save(im,name):
 b=io.BytesIO();im.save(b,format='PNG',compress_level=9);(O/name).write_bytes(b.getvalue())
changed=Image.new('L',(256,256));outside=0
for y in range(256):
 for x in range(256):
  if out.getpixel((x,y))!=src.getpixel((x,y)):
   changed.putpixel((x,y),255)
   if not (28<=x<236 and 48<=y<200):outside+=1
assert outside==0
assert [p[3]>0 for p in out.getdata()]==[p[3]>0 for p in flat.getdata()]
for im,name in [(out,'lucy_korean_material_proposal.png'),(alpha,'material_alpha.png'),(changed,'exact_rgba_difference_mask.png'),(clean,'synthetic_transparent_reference.png'),(Image.open(P/'maximum_write_envelope.png'),'maximum_write_envelope.png')]:save(im,name)
for bg,label in [((24,24,24),'dark'),((128,128,128),'gray'),((240,240,240),'light')]:
 board=Image.new('RGB',(816,296),bg);d=ImageDraw.Draw(board)
 for im,x,title in [(src,8,'SOURCE'),(flat,280,'FLAT 001'),(out,552,'MATERIAL 002')]:
  d.text((x,8),title,fill=(255,80,80));board.paste(im,(x,32),im)
 save(board,'comparison_'+label+'_native_scale.png')
assert frozen=={p.name:H(p.read_bytes()) for p in P.iterdir() if p.is_file()}
proof={'status':'local_only_unintegrated_PNG_proposal','human_approval':'not_received','distribution_eligible':False,'source_and_font_geometry_authority':'../lucy_autograph_proposal_001/verification.json','frozen001_files_sha256':frozen,'maximum_envelope':env,'material_parameters':params,'outside_envelope_changed_RGBA_pixels':outside,'nonzero_alpha_support_exactly_equals_001':True,'proposal_alpha_bounds':alpha.getbbox(),'proposal_alpha_max':max(alpha.getdata()),'native_ISO_or_other_signature_writes':False,'output_sha256':{p.name:H(p.read_bytes()) for p in sorted(O.glob('*.png'))}}
(O/'verification.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding='utf8');print(json.dumps(params,indent=2))

