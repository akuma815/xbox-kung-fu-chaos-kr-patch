from pathlib import Path
import sys,hashlib,json,struct,importlib.util,ast,math
sys.dont_write_bytecode=True
from PIL import Image
O=Path(__file__).resolve().parent;R=O.parents[1]
H=lambda b:hashlib.sha256(b).hexdigest()
def ck(x,m):
 if not x:raise ValueError(m)
def load(n,p):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
for p,h in json.loads((O/'input_pins.json').read_bytes()).items():ck(H(Path(p).read_bytes())==h,'input '+p)
for p,h in json.loads((O/'output_pins.json').read_bytes()).items():ck(H((O/p).read_bytes())==h,'output '+p)
# Read exact named archive from actual011 image, not a stale009 location.
iso=R/'build/poc_integrated_1010_011/KungFuChaos_Integrated1010_HUD62_FallbackPNG_Dev_011.iso'
ck(iso.stat().st_size==3482644480,'ISO size')
with iso.open('rb') as f:ih=hashlib.file_digest(f,'sha256').hexdigest()
ck(ih=='5f4bd2c681fd367d2873e75a21d3715efc520073cbf06e27cbeb9867f1b71d56','ISO hash')
m=load('iso_read',R/'work/integrated_image_independent_verify_007/verify.py');fs,_=m.filesystem(iso);e=fs['global_en.group']
with iso.open('rb') as f:f.seek(e['sector']*2048);actual=f.read(e['size'])
ck(actual==(R/'work/integrated_development_image_011/global_en.group').read_bytes(),'actual011 archive')
# Fresh independent extent checks:58 records, exact57 shifts; preserve all directory bytes except allowed sizes/sectors.
new=(O/'global_en.group').read_bytes();allowed=set(range(8,12));rows=[]
for i in range(58):
 o=556+28*i;oldrec=struct.unpack_from('<7I',actual,o);newrec=struct.unpack_from('<7I',new,o)
 for q in [0,1,4,5,6]:ck(oldrec[q]==newrec[q],'metadata')
 ck(newrec[2]==oldrec[2]+(0 if i==0 else 2),'shift');ck(newrec[3]==oldrec[3]+(4096 if i==0 else 0),'size')
 allowed.update(range(o+8,o+16));off=newrec[2]*2048;end=off+newrec[3];nextoff=(end+2047)//2048*2048
 ck(new[end:nextoff]==bytes(nextoff-end),'padding')
 if i:ck(new[off:end]==actual[oldrec[2]*2048:oldrec[2]*2048+oldrec[3]],'member data')
 rows.append([off,end,nextoff])
ck(all(rows[i][2]==rows[i+1][0] for i in range(57)) and rows[-1][2]==len(new),'sequential coverage')
ck(all(a==b for k,(a,b) in enumerate(zip(actual[:4096],new[:4096])) if k not in allowed),'protected header')
# Same explicit base-level bilinear wrap model, rerun with newly decoded candidate.
tree=ast.parse((R/'work/lifeup_atlas_proposal_001/prepare.py').read_text('utf8'));func=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='sample');exec(compile(ast.Module(body=[func],type_ignores=[]),'sample','exec'))
im=Image.open(O/'candidate_decode.png').convert('RGBA');mx=0.;boundary=0.
for phase in [-.5,0.,.5]:
 for v in [0.,.5,1.]:boundary=max(boundary,max(sample(im,k/512,v,(phase,phase))[3] for k in range(513)))
 for u in [0.,1.]:boundary=max(boundary,max(sample(im,u,k/256,(phase,phase))[3] for k in range(257)))
 for i in range(2):
  cell=im.crop((0,i*32,128,i*32+32))
  for yi in range(129):
   for xi in range(129):
    a=sample(im,xi/128,(i+yi/128)/2,(phase,phase));b=sample(cell,xi/128,yi/128,(phase,phase));mx=max(mx,abs(a[3]-b[3]),*[abs(a[q]*a[3]-b[q]*b[3])/255 for q in range(3)])
ck(boundary==mx==0,'half UV sampling')
report=dict(status='PASS_STATIC_ONLY',runtime='NOT_RUN',ISO011_sha256=ih,actual_named_group=e,unchanged_member_metadata=True,following_members_shifted_exactly_two_sectors=57,all58_sequential_views_match=True,all_alignment_zero=True,protected_header_exact=True,boundary_alpha_max=boundary,half_domain_sampling_max_premultiplied_difference=mx,half_domain_samples=6*129*129,actual_GPU_sampling_unproven=True)
(O/'audit.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf8');print(json.dumps(report))
