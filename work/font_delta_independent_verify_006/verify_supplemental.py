import sys
sys.dont_write_bytecode=True
import verify006 as q
import subprocess,copy,struct
import PIL,fontTools
from PIL import Image,ImageDraw,ImageFont,features
from pathlib import Path
protected=[]
for name in ('expanded_font_dictionary_005_three_font','expanded_font_dictionary_005_parent_verify','expanded_text_resources_005','expanded_text_resources_independent_verify_005'):
 protected.extend(p for p in (q.ROOT/'work'/name).rglob('*') if p.is_file())
protected.extend(p for p in q.PROD.rglob('*') if p.is_file())
before={str(p):q.sha(p.read_bytes()) for p in protected};q.emit('supplemental_protected_before.json',before)
tests=[]
for f in q.PROFILE:
 an='fe_font_'+f+'.abc';nn='fe_font_'+f+'.native_texture.bin';oldh=q.PROFILE[f][5];abc=(q.A/f/an).read_bytes();nat=(q.A/f/nn).read_bytes();pix=(q.A/f/'atlas.bc3').read_bytes();rs=q.v.parse_abc(abc)[1];mp={q.v.record_cp(r):r for r in rs[1:]}
 original=q.v.parse_abc((q.ROOT/f'extracted/jam/global_en/{an}').read_bytes())[1]
 for i,r in enumerate(original):q.req(q.v.sample_support(r,512,oldh)==q.v.sample_support(rs[0] if i==0 else mp[q.v.record_cp(r)],512,2048),'Original actual positions and support')
 # Find a genuinely alpha-zero texel inside an inherited support, then alter only BC3 color endpoints.
 oldabc=(q.ROOT/f'work/{f}_expanded_candidate_005/assets/{an}').read_bytes();ors=q.v.parse_abc(oldabc)[1];im=q.v.decode_bc3(pix,512,2048);chosen=None
 for r in ors:
  box,_=q.v.sample_support(r)
  for yy in range(box[1],box[3]):
   for xx in range(box[0],box[2]):
    if im.getpixel((xx,yy))[3]==0:
     off=((yy//4)*128+xx//4)*16;b=bytearray(pix);b[off+8:off+12]=bytes.fromhex('ffff0000');ni=q.v.decode_block(bytes(b[off:off+16]));idx=((yy%4)*4+xx%4)*4
     if ni[idx:idx+3]!=bytes(im.getpixel((xx,yy))[:3]):chosen=(xx,yy,bytes(b));break
   if chosen:break
  if chosen:break
 q.req(chosen is not None,'Transparent sampled mutation fixture');xx,yy,b=chosen
 try:q.family(f,{'atlas.bc3':b,nn:nat[:116]+b+nat[-12:]})
 except ValueError as e:q.req('Inherited full RGBA drift' in str(e),'Transparent rejection reason');tests.append(dict(family=f,test='Transparent RGB mutation with alpha unchanged',pixel=[xx,yy],rejected=str(e)))
 else:raise ValueError('Transparent RGB accepted')
 old=(q.ROOT/f'work/{f}_expanded_candidate_005/assets/atlas.bc3').read_bytes();plan=copy.deepcopy(q.PLAN[f]['exact_asset_plans']['atlas.bc3']);plan['writes'].insert(1,copy.deepcopy(plan['writes'][0]))
 try:q.validate_plan(old,pix,plan)
 except ValueError as e:q.req('Plan overlap' in str(e),'Plan rejection');tests.append(dict(family=f,test='Overlapping writer',rejected=str(e)))
 else:raise ValueError('Overlap accepted')
cmd=[sys.executable,'-B',str(q.PROD/'build.py'),'--replay'];r=subprocess.run(cmd,capture_output=True,text=True);q.req(r.returncode==0,'Producer replay '+r.stderr)
cmd2=[sys.executable,'-B',str(q.HERE/'demand/verify_metrics.py'),'--check'];r2=subprocess.run(cmd2,capture_output=True,text=True);q.req(r2.returncode==0,'Demand replay '+r2.stderr)
modules=(PIL,Image,ImageDraw,ImageFont,PIL._imaging,PIL._imagingft,fontTools)
deps={str(Path(m.__file__)):q.sha(Path(m.__file__).read_bytes()) for m in modules};deps[sys.executable]=q.sha(Path(sys.executable).read_bytes())
after={str(p):q.sha(p.read_bytes()) for p in protected};q.req(before==after,'Supplemental protected mutation');q.emit('supplemental_protected_after.json',after)
q.emit('supplemental_acceptance.json',dict(status='PASS_SUPPLEMENTAL_STATIC_ONLY',original225_each_actual_positions_exact=True,mutation_rejections=tests,producer_replay=dict(command=cmd,stdout=r.stdout.strip(),returncode=r.returncode),demand_replay=dict(command=cmd2,stdout=r2.stdout.strip(),returncode=r2.returncode),external_dependencies=dict(python=sys.version,pillow=PIL.__version__,freetype=features.version('freetype2'),fonttools=fontTools.__version__,pins=deps),protected_files=len(protected),verifier_sha256=q.sha(Path(__file__).read_bytes())))
print('PASS supplemental')
