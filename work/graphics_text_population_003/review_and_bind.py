import json,struct,hashlib
from pathlib import Path
from collections import defaultdict,Counter
R=Path(r'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos');O=R/'work/graphics_text_population_003';P=R/'work/graphics_text_population_002';H=lambda b:hashlib.sha256(b).hexdigest()
ts=json.loads((O/'level_texture_inventory.json').read_text(encoding='utf8'));sur=json.loads((R/'work/analysis/text_population_survey_001.json').read_text(encoding='utf8'))
# All decoded sheets for these nine dictionaries were actually viewed, including the four existing Titanic sheets (no page04 exists).
reviewed={0,23,27,29,36,66,69,85,89,100,109}
notes={
(0,0):('text','命 [red on-state]'),(0,18):('text','命 [red off-state]'),(0,2):('text','大刀 [blue off-state]'),(0,9):('text','大刀 [blue on-state]'),(0,8):('text','KFC / ACT #6 / TAKE / 18:10:02 / #14'),(0,22):('text','CREW; badge microtext unresolved'),(0,31):('candidate','Camera body calligraphic marks unresolved'),(0,35):('text','危 / 危; small top marking unresolved'),
(66,40):('text','SUN CREAM / FACTOR 15'),(66,59):('candidate','Champagne bottle label microtext unresolved'),
(23,8):('text','CREW; small badge text unresolved'),(23,10):('text','FRAGILE / HANDLE WITH CARE'),(23,42):('candidate','Toilet door has a painted character/symbol; unresolved'),(23,47):('candidate','Camera body has small calligraphic/text-like marks; unresolved'),
(27,8):('text','CREW; small badge text unresolved'),(27,22):('candidate','Camera body small calligraphic/text-like marks; unresolved'),
(36,10):('text','$1000000 [six zeros; formatted reading $1,000,000]'),(36,22):('text','CREW; small badge text unresolved'),(36,28):('text','KFC / ACT #6 / TAKE / 18:10:02 / #14 [small digits should be checked in material display]'),(36,44):('candidate','Camera body small calligraphic/text-like marks; unresolved'),
(69,22):('text','MP'),(69,27):('candidate','Newspaper lining at bottom of birdcage, microtext unresolved'),(69,32):('text','CREW; small badge text unresolved'),(69,36):('text_partial','Repeated Chinese glyph banners: 狗, 猪, 蛇, 羊, 虎, 猴, 龍, 火, 鼠, 家, 林, 壽; dense/blurred columns incomplete, do not treat this as full transcription'),(69,40):('candidate','Camera body small calligraphic/text-like marks; unresolved'),(69,42):('text','FRAGILE / HANDLE WITH CARE; camera markings and small pendant partly unresolved; playing-card suit/rank symbols'),(69,43):('text','KFC / ACT #6 / TAKE / 18:10:02 / #14; other decorative glyphs unresolved'),
(85,8):('text_partial','山寨 [second character visually probable; preserve pixels for language review]'),
(89,12):('text','A Shao Ting Film / Lucy Cannon / Chop & Styx / A FILM WITH NO NAME AND NO PLOT / No Script.No Budget.No Problem / III rating emblem'),(89,25):('text_partial','Reduced/distorted instance of the movie advertisement; full text not independently legible'),(89,42):('text','EXIT'),(89,47):('candidate','Camera body small calligraphic/text-like marks; unresolved'),(89,48):('text_partial','H / 97 [helipad markings, digits provisional]'),(89,74):('text','CREW; small badge text unresolved'),(89,81):('candidate','Small elevator plaque looks like lettering; native-size read needed'),
(100,9):('candidate','Camera body small calligraphic/text-like marks; unresolved'),(100,24):('text','CREW; small badge text unresolved'),(100,76):('text','GIGANTIC'),
(109,13):('text','CREW; small badge text unresolved'),(109,20):('candidate','Camera body small calligraphic/text-like marks; unresolved'),(109,38):('text','KFC / ACT #6 / TAKE / 18:10:02 / #14')}
reviews=[]
for t in ts:
 if t['asset_index'] not in reviewed or 'png' not in t:continue
 k=(t['asset_index'],t['texture_ordinal']);cls,words=notes.get(k,('no_obvious_text_at_sheet_scale',None));r=dict(asset_index=k[0],texture_ordinal=k[1],name=t['name'],png=t['png'],sheet=t['sheet'],pixel_sha256=t['pixel_sha256'],visual_class=cls,transcription=words,review='Actual original-derived mip0 contact sheet viewed; lower mips not visually reviewed',population_status='unresolved_consumer_or_scope');reviews.append(r)
# Chunk-structural material-to-texture references, not just binary substrings.
refs=[];checks=[];targets={t['name'] for t in ts if (t['asset_index'],t['texture_ordinal']) in notes}
containers={0x10,0x1a,0xf,0x8,0x7,0x6,0x14,0xe}
def walk(b,start,end,path,out):
 p=start
 while p<end:
  if p+12>end:raise ValueError('short chunk header')
  typ,size,version=struct.unpack_from('<III',b,p);z=p+12+size
  if z>end:raise ValueError('chunk extent')
  here=path+[(typ,p)]
  if typ==2 and path and path[-1][0]==6:
   raw=b[p+12:z];name=raw.split(b'\0')[0].decode('ascii');out.append(dict(name=name,chunk_offset=p,data_offset=p+12,size=size,chunk_path=[{'type':hex(t),'offset':o} for t,o in here]))
  if typ in containers:walk(b,p+12,z,here,out)
  p=z
 if p!=end:raise ValueError('end mismatch')
with next((R/'original').glob('*.iso')).open('rb') as f:
 for c in sur['containers']:
  for m in c['members']:
   if not m['name'].endswith('.dff'):continue
   f.seek(m['iso_offset']);b=f.read(m['size']);out=[]
   try:
    walk(b,0,len(b),[],out);checks.append(dict(container=c['container'],member=m['name'],status='chunk_tree_enumerated',texture_string_count=len(out)))
    for x in out:
     if x['name'] in targets:refs.append(dict(container=c['container'],member=m['name'],member_index=m['index'],member_sha256=H(b),member_iso_offset=m['iso_offset'],**x))
   except Exception as e:checks.append(dict(container=c['container'],member=m['name'],status='unresolved',reason=str(e)))
# Exact decoded mip0 identity links. This is physical reuse, not runtime shared dictionary evidence.
g=defaultdict(list)
for t in ts:
 if 'rgba_sha256' in t:g[(t['width'],t['height'],t['rgba_sha256'])].append([t['asset_index'],t['texture_ordinal'],t['name']])
dup=[dict(width=k[0],height=k[1],rgba_sha256=k[2],instances=v) for k,v in g.items() if len(v)>1 and any((x[0],x[1]) in notes for x in v)]
for name,data in [('visual_reviews.json',reviews),('dff_texture_refs.json',refs),('dff_scan_status.json',checks),('text_pixel_reuse.json',dup)]: (O/name).write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8')
print('reviewed',len(reviews),Counter(x['visual_class'] for x in reviews));print('dff',Counter(x['status'] for x in checks),'refs',len(refs));print('refs example',refs[:2]);print('reuse',len(dup))

