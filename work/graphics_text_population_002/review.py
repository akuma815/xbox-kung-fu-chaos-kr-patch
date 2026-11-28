import json,hashlib,re
from pathlib import Path
from collections import defaultdict,Counter
R=Path(r'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos');O=R/'work/graphics_text_population_002'
a=json.loads((O/'assets.json').read_text());ts=json.loads((O/'textures.json').read_text());s=json.loads((R/'work/analysis/text_population_survey_001.json').read_text());inv=json.loads((R/'work/analysis/disc_inventory.json').read_text())
global_words={0:'2ND',2:'GOOD KILL!',3:'SPIN ATTACK',4:'FAIL-GET MORE STARS',5:'LIGHTS',6:'WRONG BUTTON',9:'DEFEAT BOSS TO PASS!!',10:'DOUBLE',11:'THROW',12:'TRIP',13:'YOU COOL!',14:'SUDDEN DEATH',15:'FAILED - YOU MUST KILL THE BOSS!!!',16:"THAT’S A WRAP",17:'ATTACK',18:'RUNNING!!!',19:'1 EXTRA LIFE!',20:'ACTION',21:'COLOSSAL HIT',22:'LIFE UP!',23:'BREAK-EVEN',24:'TURKEY',25:'BONUS!!!',26:'LAST COMBO',27:'THE END',28:'2 EXTRA LIVES!',29:'3 EXTRA LIVES!',30:'4 EXTRA LIVES!',31:'5 EXTRA LIVES!',32:'DONKEY!',33:'LAST LIFE!!!',34:'3 SEC PENALTY',35:'FAILED - YOU MUST SMASH THE DOOR!!!',36:'KILL',37:'SUPER KILL!!!',38:'LOSE 2 LIVES!',39:'CAMERA',40:'NO EXTRA LIVES!',41:'COUNTER',42:'6 SEC PENALTY',43:'LOCKED',44:'HEAVY',45:'LIVES',46:'PASS',48:'1ST',49:'4TH',50:'COMBO',51:'TOO SLOW',52:'LOSE 1 LIFE!',53:'JUMP KICK',54:'KICK',55:'SO BORING!',56:'TRIPLE',57:'BOSS DEFEATED!!!',58:'CUT',59:'FAIL-OUT OF LIVES',60:'STRAIGHT-TO-VIDEO',62:'AMAZING KILL!!!',63:'FAST',64:'TAUNT',65:'FAIL',66:'FAIL-BOSS WINS',67:'SLEEPER HIT',69:'3RD',70:'KO',71:'PTS.'}
names=['CAPTAIN WON TON','CANDI ROLL','NINJA FU HIYA','MASTER SHO-YU','CHOP & STYX','MONKEY','XUI TAN SOUR','SHAO TING','LUCY CANNON']
signs=['Ninja Fu Hiya','Candi Roll','Master Sho Yu','Xui Tan Sour','Chop [stylized drawing; remainder not confidently legible]','Lucy Cannon','MONKEY','Captain Won Ton','Shao ting [stylized lowercase]']
review=[]
for t in ts:
 ai=t['asset_index'];n=t['texture_ordinal']
 if ai not in [34,50,53,58,80,83] or 'png' not in t:continue
 r=dict(asset_index=ai,texture_ordinal=n,name=t['name'],png=t['png'],source_struct_sha256=t['struct_sha256'],review_method='Actual decoded pixels viewed in labeled contact sheet; thumbnails are screening, not full-resolution pixel clearance',consumer_status='unresolved_static_hints_only',population_status='unresolved',visual_class='no_obvious_text_at_contact_sheet_scale',transcription=None)
 if ai==58:
  if n in global_words:r.update(visual_class='pixel_text',transcription=global_words[n])
  elif n in [7,47,61,68]:r['visual_class']='font_asset_separate_population'
  elif n==8:r.update(visual_class='controller_glyph_asset',transcription='A B X Y; L R; A+X A+B B+Y L+R')
 elif ai==34:r.update(visual_class='pixel_text_character_name',transcription=names[n])
 elif ai==80:
  if n==1:r.update(visual_class='pixel_text_error',transcription='There is a problem with the disc you are using.\nIt may be dirty or damaged.')
  if n==2:r.update(visual_class='pixel_text_logo',transcription='Kung Fu CHAOS [TM]')
 elif ai==83:r.update(visual_class='pixel_text_autograph',transcription=signs[n])
 elif ai==50:
  if n in [50,74]:r.update(visual_class='pixel_text_reachability_unresolved',transcription='LOCKED FOR E3!')
  if n in [16,49,156]:r.update(visual_class='embedded_scene_text_candidate',transcription={16:'Book page markings unreadable at sheet scale',49:'危 [visible ideograph; verify full resolution]',156:'$100,000 [candidate reward amount; verify full resolution]'}[n])
  if n in [103,121,136]:r.update(visual_class='symbol_asset',transcription='?')
 elif ai==53:
  if n in [26,52,62,104,182,183,184]:r.update(visual_class='controller_glyph_asset',transcription='Xbox / controller face button legends; full-size review needed')
  if 136<=n<=145:r.update(visual_class='numeric_glyph_asset',transcription=str(n-136))
  if n in [47,48,110,126,157]:r.update(visual_class='symbol_asset',transcription={47:'!',48:'@',110:'-',126:':',157:'+'}[n])
 review.append(r)
# Exhaustive byte-identity groups preserve each physical variant.
g=defaultdict(list)
for i,x in enumerate(a):g[x['sha256']].append(i)
dup=[{'sha256':h,'asset_indices':v} for h,v in g.items() if len(v)>1]
g=defaultdict(list)
for t in ts:
 if 'pixel_sha256' in t:g[t['pixel_sha256']].append([t['asset_index'],t['texture_ordinal']])
pdup=[{'pixel_sha256':h,'textures':v} for h,v in g.items() if len(v)>1]
# Search all established JAM member FES/TXT/DFF and original XBE for exact NUL/name mentions. This is reference-candidate evidence only.
targets={r['name'].encode():r for r in review if r['visual_class'].startswith('pixel_text')}
hints=[];iso=next((R/'original').glob('*.iso'))
with iso.open('rb') as f:
 for c in s['containers']:
  for m in c['members']:
   if Path(m['name']).suffix.lower() not in ['.fes','.txt','.dff']:continue
   f.seek(m['iso_offset']);b=f.read(m['size'])
   for name in targets:
    at=b.find(name)
    if at>=0:hints.append(dict(texture_name=name.decode(),container=c['container'],member=m['name'],member_index=m['index'],byte_offset=at,iso_offset=m['iso_offset']+at,context_hex=b[max(0,at-24):at+len(name)+48].hex(),evidence='exact name-byte occurrence; FES attribute or DFF material must be interpreted before confirming consumer'))
b=(R/'extracted/disc/default.xbe').read_bytes()
for name in targets:
 at=0
 while True:
  at=b.find(name,at)
  if at<0:break
  hints.append(dict(texture_name=name.decode(),file='default.xbe',byte_offset=at,evidence='exact name-byte occurrence, not call-path proof'));at+=len(name)
files=[e for e in inv['entries'] if e['kind']=='file'];outside=[e for e in files if Path(e['path']).suffix.lower() in ['.txd','.dds','.png','.wmv','.xmv','.dff']]
for name,data in [('visual_reviews.json',review),('duplicate_assets.json',dup),('duplicate_decoded_pixels.json',pdup),('consumer_hints.json',hints),('disc_direct_visual_files.json',outside)]: (O/name).write_text(json.dumps(data,indent=2,ensure_ascii=False),encoding='utf8')
print('reviewed',len(review),Counter(r['visual_class'] for r in review));print('duplicate groups',dup);print('hints',len(hints));print('direct files',Counter(Path(e['path']).suffix.lower() for e in outside))
