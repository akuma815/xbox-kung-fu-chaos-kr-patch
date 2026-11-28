import sys,json,struct,hashlib,io
from pathlib import Path
from collections import Counter,defaultdict
from PIL import Image,ImageDraw
R=Path(r'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos'); O=R/'work/graphics_text_population_002'
sys.path.insert(0,str(R/'workspace/scripts'))
from analyze_jam import txd
from survey_text_populations import parse_metadata
H=lambda b:hashlib.sha256(b).hexdigest()
s=json.loads((R/'work/analysis/text_population_survey_001.json').read_text()); inv=json.loads((R/'work/analysis/disc_inventory.json').read_text()); iso=next((R/'original').glob('*.iso'))
assets=[]; textures=[]
with iso.open('rb') as f:
 for c in s['containers']:
  f.seek(c['iso_offset']); head=f.read(c['header_bytes_read']); assert H(head)==c['header_sha256']; _,_,members=parse_metadata(head,c['size']); assert len(members)==c['member_count']
  for m in members:
   ext=Path(m['name']).suffix.lower()
   if ext not in ('.txd','.dds'):continue
   f.seek(c['iso_offset']+m['offset']); b=f.read(m['size']); assert len(b)==m['size']
   a=dict(container=c['container'],member=m['name'],member_index=m['index'],member_offset=m['offset'],iso_offset=c['iso_offset']+m['offset'],size=len(b),sha256=H(b),extension=ext); assets.append(a)
   if ext=='.dds':
    a['header_hex']=b[:128].hex();a['status']='unresolved_DDS_not_decoded';continue
   for n,t in enumerate(txd(b)['textures']):
    off=t['struct_offset']; fmt,alpha,unk,w,h,depth,levels,typ,compression,size=struct.unpack_from('<IHHHHBBBBI',b,off+72)
    rec=dict(asset_index=len(assets)-1,texture_ordinal=n,name=t['name'],struct_offset=off,struct_size=t['struct_size'],platform=t['platform'],rw_format=fmt,has_alpha=alpha,unknown=unk,width=w,height=h,depth=depth,mip_levels=levels,type=typ,xbox_format=compression,pixel_size=size,struct_sha256=H(b[off:off+t['struct_size']]),status='unresolved_not_decoded'); textures.append(rec)
    priority=c['container'].startswith(('front_end_','global_','loader_','multipayoff_','dojo_deleted_scene_'))
    if priority and t['platform']==5 and compression==15 and levels==1 and unk==0 and size==((w+3)//4)*((h+3)//4)*16 and t['struct_size']==92+size:
     raw=b[off+92:off+92+size];im=Image.frombytes('RGBA',(w,h),raw,'bcn',(3,'DXT5')); fn=f"{len(assets)-1:03d}_{n:03d}_{t['name']}.png"; (O/'decoded').mkdir(exist_ok=True);im.save(O/'decoded'/fn); rec.update(status='decoded_not_visually_inspected',png='decoded/'+fn,pixel_sha256=H(raw),rgba_sha256=H(im.tobytes()))
summary=dict(source_sha256_inherited=s['source']['sha256_before'],source_identity='Previously full-hashed immutable ISO; all 176 JAM headers re-read and hash matched; no new full ISO hash',assets=len(assets),asset_extensions=dict(Counter(x['extension'] for x in assets)),unique_asset_hashes=len(set(x['sha256'] for x in assets)),textures=len(textures),formats=dict(Counter(str(x['xbox_format']) for x in textures)),statuses=dict(Counter(x['status'] for x in textures)))
for name,data in [('assets.json',assets),('textures.json',textures),('summary.json',summary)]: (O/name).write_text(json.dumps(data,indent=2),encoding='utf8')
print(json.dumps(summary,indent=2)); print('priority formats',Counter((x['xbox_format'],x['mip_levels']) for x in textures if assets[x['asset_index']]['container'].startswith(('front_end_','global_','loader_','multipayoff_','dojo_deleted_scene_'))))
for ai,a in enumerate(assets):
 ts=[t for t in textures if t['asset_index']==ai and 'png' in t]
 if not ts:continue
 for page,start in enumerate(range(0,len(ts),24)):
  group=ts[start:start+24]; sheet=Image.new('RGB',(1000,((len(group)+3)//4)*210),(55,55,55));d=ImageDraw.Draw(sheet)
  for i,t in enumerate(group):
   x=(i%4)*250;y=(i//4)*210;im=Image.open(O/t['png']);im.thumbnail((244,175)); sheet.paste(im,(x+(244-im.width)//2,y),im);d.text((x+3,y+176),f"{t['texture_ordinal']}: {t['name']}\n{t['width']}x{t['height']} source decode",fill='white')
  sheet.save(O/f"sheet_{ai:03d}_{page:02d}.jpg")
print('sheets done')
