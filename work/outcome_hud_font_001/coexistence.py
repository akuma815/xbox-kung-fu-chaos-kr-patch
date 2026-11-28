from pathlib import Path
import json,hashlib,io,struct
from PIL import Image,ImageDraw,ImageChops
O=Path(__file__).resolve().parent;R=O.parent.parent;H=lambda b:hashlib.sha256(b).hexdigest()
V=json.loads((O/'verification.json').read_text('utf-8'));items={x['name']:x for x in V['items']}
grade_dir=R/'work/movie_grade_native_001/candidate_001';gp=R/'work/movie_grade_native_plan_001/current008_and_consumer.json';grades=json.loads(gp.read_text('utf-8'))['terms'];evidence_path=R/'work/hud_outcome_context_001/evidence.json';e=json.loads(evidence_path.read_text('utf-8'))['evidence']['dispatch_bounded_region'];raw=bytes.fromhex(e['raw_hex']);base=int(e['va'],16)
for addr in [0x16b99c,0x16bb2d,0x16bb3c,0x16bb50,0x16bb69]:assert raw[addr-base:addr-base+5]==bytes.fromhex('68000070c2')
assert struct.unpack('<f',bytes.fromhex('000070c2'))[0]==-60
pins={str(p.relative_to(R)):H(p.read_bytes()) for p in [gp,evidence_path,R/'work/movie_grade_native_001/selection.json',grade_dir/'verification.json']}
for g in grades:
 p=grade_dir/(g['name']+'_native.png');pins[str(p.relative_to(R))]=H(p.read_bytes())
scenarios=[('pass_breakeven',[('fe_pass',180)],'hud_breakeven'),('pass_sleeper',[('fe_pass',180)],'hud_sleeper_hit'),('boss_notice_pass',[('hud_boss_defeated',122),('fe_pass',180)],'hud_colossal_hit'),('door_lives_overlap',[('hud_fail_must_smash_door',155),('hud_fail_lives',180)],'hud_turkey'),('door_boss_overlap',[('hud_fail_must_smash_door',155),('hud_fail_must_kill_the_boss',155)],'hud_straight_to_video')]
report={'inputs':pins,'grade_y':300,'grade_offset':-60,'grade_push_evidence_addresses':['0x16b99c','0x16bb2d','0x16bb3c','0x16bb50','0x16bb69'],'status':'geometry diagnostics only; coexistence ages and final GPU queue order unproven','scenarios':[]}
for sn,outs,gn in scenarios:
 for style in ('Galmuri','Gamja'):
  sheet=Image.new('RGB',(1920,480));records=[]
  for bi,bg in enumerate([(16,16,20),(118,118,118),(240,240,236)]):
   canvas=Image.new('RGBA',(640,480),(*bg,255));layers=[]
   for name,cy in outs:
    im=Image.open(O/style/(name+'_candidate.png')).convert('RGBA');dims=tuple(map(round,items[name]['consumer_base']));im=im.resize(dims,Image.Resampling.BILINEAR);layer=Image.new('RGBA',canvas.size);layer.paste(im,(320-dims[0]//2,cy-dims[1]//2));layers.append((name,layer));canvas.alpha_composite(layer)
   g=next(g for g in grades if g['name']==gn);im=Image.open(grade_dir/(gn+'_native.png')).convert('RGBA');dims=tuple(map(round,g['consumer_base_dimensions']));im=im.resize(dims,Image.Resampling.BILINEAR);layer=Image.new('RGBA',canvas.size);layer.paste(im,(320-dims[0]//2,300-dims[1]//2));layers.append((gn,layer));canvas.alpha_composite(layer)
   if bi==0:
    for ii,(an,al) in enumerate(layers):
     for bn,bl in layers[ii+1:]:
      overlap=ImageChops.multiply(al.getchannel('A'),bl.getchannel('A'));records.append({'a':an,'b':bn,'nonzero_alpha_overlap_pixels':sum(v>0 for v in overlap.getdata()),'bbox':overlap.getbbox()})
   d=ImageDraw.Draw(canvas);d.text((8,8),sn+' '+style+' | geometry only, no runtime proof',fill='white' if bi<2 else 'black');sheet.paste(canvas.convert('RGB'),(640*bi,0))
  p=O/(sn+'_'+style+'_coexistence.png');sheet.save(p,compress_level=9);report['scenarios'].append({'name':sn,'style':style,'outcome_centers':outs,'grade':gn,'overlap':records,'png':p.name,'sha256':H(p.read_bytes())})
(O/'coexistence.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print('coexistence',len(report['scenarios']))