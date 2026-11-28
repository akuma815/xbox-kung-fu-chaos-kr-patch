import sys,json,itertools
sys.dont_write_bytecode=True
import pipeline as p
import numpy as np
from PIL import Image,ImageDraw
O=p.O;R=p.R;D=O/'candidate_003';t,j,m,ms,assets=p.baseline();out=(D/'global_en.txd').read_bytes();sel=json.loads((O/'selection.json').read_text('utf8'));ns=p.natives(t)
scenarios=[('pass_breakeven',[('fe_pass',180)],'hud_breakeven'),('pass_sleeper',[('fe_pass',180)],'hud_sleeper_hit'),('boss_notice_pass',[('hud_boss_defeated',122),('fe_pass',180)],'hud_colossal_hit'),('door_lives_overlap',[('hud_fail_must_smash_door',155),('hud_fail_lives',180)],'hud_turkey'),('door_boss_overlap',[('hud_fail_must_smash_door',155),('hud_fail_must_kill_the_boss',155)],'hud_straight_to_video')]
grades=json.loads((R/'work/movie_grade_native_plan_001/current008_and_consumer.json').read_text('utf8'))['terms'];report=[]
def tex(name,b):
 import struct
 a,z=ns[name];w,h=struct.unpack_from('<HH',b,a+80);return Image.frombytes('RGBA',(w,h),p.decode_bc3(b[a+92:z],w,h))
for sn,outs,gn in scenarios:
 sheet=Image.new('RGB',(1920,960));rec={'scenario':sn,'grade':gn,'assumption':'simultaneous full display; source offsets unchanged; queue order and ages unproven','comparison':{}}
 for row,(label,b) in enumerate([('source',t),('candidate',out)]):
  overlaps=[]
  for bi,bg in enumerate([(16,16,20),(118,118,118),(240,240,236)]):
   canvas=Image.new('RGBA',(640,480),(*bg,255));layers=[]
   for n,cy in outs+[(gn,300)]:
    base=sel['assets'][n]['events'][0]['consumer_base'] if n in sel['assets'] else next(g['consumer_base_dimensions'] for g in grades if g['name']==gn)
    dims=tuple(map(round,base));im=tex(n,b).resize(dims,Image.Resampling.BILINEAR);layer=Image.new('RGBA',canvas.size);layer.paste(im,(320-dims[0]//2,cy-dims[1]//2));layers.append((n,np.array(layer.getchannel('A'))>0));canvas.alpha_composite(layer)
   if bi==0:
    for (an,al),(bn,bl) in itertools.combinations(layers,2):overlaps.append({'a':an,'b':bn,'overlap_pixels':int(np.count_nonzero(al&bl))})
   ImageDraw.Draw(canvas).text((8,8),sn+' '+label+' | geometry only; NOT GAMEPLAY',fill='white' if bi<2 else 'black');sheet.paste(canvas.convert('RGB'),(bi*640,row*480))
  rec['comparison'][label]=overlaps
 p.png(O/(sn+'_source_vs_candidate_v3.png'),sheet);report.append(rec)
# Both event identities deliberately display the exact same resource.
im=tex('fe_pass',out);sheet=Image.new('RGB',(600,120),(35,35,35));d=ImageDraw.Draw(sheet)
for i,event in enumerate([12,13]):
 d.text((i*300+8,8),'PASS event '+str(event)+' | same native',fill='white');sheet.paste(im,(i*300+22,40),im)
p.png(O/'shared_PASS12_PASS13_v3.png',sheet)
p.js(O/'compositions_v3.json',{'scenarios':report,'PASS12_PASS13_same_native_sha256':p.H(out[ns['fe_pass'][0]:ns['fe_pass'][1]]),'runtime':'NOT_RUN','overlap_status':'Unresolved conditional on simultaneous full display; no silent movement or gameplay defect claim.'})
print(json.dumps(report))

