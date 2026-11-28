import sys,json,struct,hashlib,math
from pathlib import Path
from collections import Counter
from PIL import Image
sys.dont_write_bytecode=True
R=Path(__file__).resolve().parents[2];O=Path(__file__).resolve().parent
sys.path[:0]=[str(R/'workspace/scripts'),str(R/'work/locked_label_native_codec_001')]
from analyze_jam import txd
from prepare_current_candidate import parse_jam
from bc3_reference import decode_bc3
H=lambda b:hashlib.sha256(b).hexdigest()
N=['hud_lights','hud_camera','hud_action','hud_cut','hud_that_a_wrap']
read=lambda p:json.loads((R/p).read_text('utf8'))
textures=read('work/graphics_text_population_002/textures.json');assets=read('work/graphics_text_population_002/assets.json');survey=read('work/analysis/text_population_survey_001.json')
cp=R/'work/locked_label_native_codec_001/font_candidate_001';cur=(cp/'global_en.txd').read_bytes();jam=(cp/'global_en.group').read_bytes()
assert H(cur)=='d854a6f6fc4a1ab5ec442953b0fd30111208756aa98421d3dac4ff203f827ec9';assert H(jam)=='785fc82e09aa330107a692b35b8a5e2e66be9e67319d54f95683cd7b59f6afd8'
cm,members=parse_jam(jam);assert jam[cm['offset']:cm['offset']+cm['size']]==cur
parsed=txd(cur);variants=[];english=[];iso=next((R/'original').glob('*.iso'))
for t in textures:
 if t['name'] not in N:continue
 a=assets[t['asset_index']];c=next(c for c in survey['containers'] if c['container']==a['container'])
 with iso.open('rb') as f:f.seek(c['iso_offset']);archive=f.read(c['size'])
 assert archive==(R/'extracted/disc'/a['container']).read_bytes()
 # Parse source member table by name, independently from historical member offsets.
 start,length=struct.unpack_from('<II',archive,4);count=struct.unpack_from('<I',archive,544)[0];assert archive[:4]==b'JAM1' and start+length==len(archive)
 ms=[]
 for i in range(count):
  o=556+i*28;v=struct.unpack_from('<7I',archive,o);ns=o+v[1];ne=archive.index(0,ns,start);ms.append({'name':archive[ns:ne].decode('ascii'),'offset':v[2]*2048,'size':v[3]})
 m=next(m for m in ms if m['name']==a['member']);b=archive[m['offset']:m['offset']+m['size']];assert H(b)==a['sha256']
 rec=next(x for x in txd(b)['textures'] if x['name']==t['name']);s=rec['struct_offset'];native=b[s:s+rec['struct_size']];assert H(native)==t['struct_sha256']
 fields=struct.unpack_from('<IHHHHBBBBI',native,72);fmt,alpha,unk,w,h,depth,mips,typ,xf,size=fields
 assert (fmt,alpha,unk,depth,mips,typ,xf,size)==(1280,1,0,32,1,4,15,w*h);assert len(native)==92+size
 raw=native[92:];rgba=decode_bc3(raw,w,h);im=Image.frombytes('RGBA',(w,h),rgba)
 pil=Image.frombytes('RGBA',(w,h),raw,'bcn',(3,'DXT5'));delta=max(abs(x-y) for x,y in zip(rgba,pil.tobytes()));assert delta<=1
 ref=Image.open(R/'work/graphics_text_population_002'/t['png']).convert('RGBA');assert pil.tobytes()==ref.tobytes()
 ah=Counter(im.getchannel('A').tobytes());bbox=im.getchannel('A').getbbox();env=[bbox[0]//4*4,bbox[1]//4*4,math.ceil(bbox[2]/4)*4,math.ceil(bbox[3]/4)*4]
 edit=[i for i in range(size//16) if env[0]<=i%(w//4)*4<env[2] and env[1]<=i//(w//4)*4<env[3]]
 rebuilt=native[:92]+b''.join(raw[i:i+16] for i in range(0,len(raw),16));bt=b[:s]+rebuilt+b[s+len(native):];ba=archive[:m['offset']]+bt+archive[m['offset']+len(bt):];assert rebuilt==native and bt==b and ba==archive
 item={'name':t['name'],'container':a['container'],'ordinal':t['texture_ordinal'],'native_sha256':H(native),'payload_sha256':H(raw),'original_member':m,'source_offsets':{'native_txd':s,'payload_txd':s+92,'payload_jam':m['offset']+s+92,'payload_iso':c['iso_offset']+m['offset']+s+92},'format':{'rw':fmt,'has_alpha':alpha,'width':w,'height':h,'depth':depth,'mips':mips,'type':typ,'xbox':xf,'payload_bytes':size,'header_bytes':92,'blocks':[w//4,h//4],'block_bytes':16},'rgba_sha256_reference_decoder':H(rgba),'pillow_max_delta':delta,'alpha_histogram':dict(sorted(ah.items())),'nonzero_alpha_bbox_half_open':bbox,'source_noop':{'native':True,'txd':True,'jam':True,'changed_bytes':0,'mode':'retained native blocks; not lossy re-encoding'}}
 variants.append(item)
 if a['container']=='global_en.group':
  cr=next(x for x in parsed['textures'] if x['name']==t['name']);cs=cr['struct_offset'];cn=cur[cs:cs+cr['struct_size']];assert cn==native
  new=cur[:cs]+rebuilt+cur[cs+len(rebuilt):];nj=jam[:cm['offset']]+new+jam[cm['offset']+len(new):];assert new==cur and nj==jam and txd(new)==parsed
  pix=list(im.getdata());visible=[p[:3] for p in pix if p[3]]
  item['current']={'native_txd_offset':cs,'payload_txd_offset':cs+92,'payload_jam_offset':cm['offset']+cs+92,'same_native_as_original':True,'native_txd_jam_noop':True}
  item['proposed_edit']={'status':'technical bounded proposal; not artwork approval','rectangle_half_open':env,'editable_native_block_indices':edit,'protected_native_block_indices':[i for i in range(size//16) if i not in edit],'block_offset_formula':'payload + 16 * ((y // 4) * (width // 4) + x // 4)','clean_reference':'RGBA zero inside envelope, exact source outside; proposed only, no PNG generated','nontext_ornament_assessment':'Source text is the only visible content per supplied original visual review; protected outside envelope must remain native-identical including hidden RGB.'}
  item['color']={'nonzero_alpha_rgb_min':[min(p[i] for p in visible) for i in range(3)],'nonzero_alpha_rgb_max':[max(p[i] for p in visible) for i in range(3)],'most_common_visible_rgba':Counter(p for p in pix if p[3]).most_common(12),'transparent_pixel_nonzero_rgb_count':sum(p[3]==0 and any(p[:3]) for p in pix),'palette':'BC3 per-block RGB565 endpoints plus interpolation, not shared indexed palette'}
  english.append(item)
xbe=(R/'extracted/disc/default.xbe').read_bytes();context=read('work/hud_graphics_consumer_context_001/context.json');assert H(xbe)==context['xbe_sha256']
evidence={k:context['evidence'][k] for k in ['texture_lookup','sprite_binding','banner_dispatch','banner_load','banner_three_sprites','banner_create','banner_animation']}
for ev in evidence.values():
 data=xbe[ev['file_offset']:ev['file_offset']+ev['size']];assert data.hex()==ev['raw_hex'] and H(data)==ev['sha256']
for row in context['banner27'][:5]:
 ev=row['evidence'];data=xbe[ev['file_offset']:ev['file_offset']+16];assert data.hex()==ev['raw_hex'];nameptr,w,h,anim=struct.unpack('<IffI',data);row['width_height']=[w,h];row['animation_pointer']=hex(anim)
result={'schema':1,'scope':N,'current_baseline':{'txd':str((cp/'global_en.txd').relative_to(R)),'txd_sha256':H(cur),'txd_size':len(cur),'jam':str((cp/'global_en.group').relative_to(R)),'jam_sha256':H(jam),'jam_size':len(jam),'member':cm,'member_count':len(members),'texture_count':parsed['texture_count'],'ISO007':'parent independently verifying; no ISO extraction/hash claimed here'},'english':sorted(english,key=lambda v:N.index(v['name'])),'same_name_inventory_variants':variants,'consumer':{'source_xbe_sha256':H(xbe),'banner_table':context['banner27'][:5],'verified_source_slices':evidence,'scope_limit':'Static source XBE slices revalidated. Patched ISO007 executable equality for these slices, actual locale load, runtime residency, blend and final display not proven.'},'no_files_modified':'Only this new plan directory; no artwork, modified native, TXD, JAM or ISO written.'}
with (O/'source_and_noop.json').open('x',encoding='utf8') as f:json.dump(result,f,ensure_ascii=False,indent=2)
print(json.dumps({'variants':len(variants),'current_member':cm,'english':[{k:v[k] for k in ['name','format','nonzero_alpha_bbox_half_open','current']}|{'editable':v['proposed_edit']['rectangle_half_open'],'protected_blocks':len(v['proposed_edit']['protected_native_block_indices']),'alpha_zero':v['alpha_histogram'].get(0),'alpha_255':v['alpha_histogram'].get(255)} for v in english]},indent=2))
