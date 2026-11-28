import sys,json,hashlib,struct,io
from pathlib import Path
from PIL import Image
R=Path(__file__).resolve().parents[2]; O=Path(__file__).resolve().parent
sys.path.insert(0,str(R/'workspace/scripts'))
from analyze_jam import txd
from survey_text_populations import parse_metadata
H=lambda b:hashlib.sha256(b).hexdigest()
S=json.loads((R/'work/analysis/text_population_survey_001.json').read_text('utf8'))
A=json.loads((R/'work/graphics_text_population_002/assets.json').read_text('utf8'))
T=json.loads((R/'work/graphics_text_population_002/textures.json').read_text('utf8'))
png=O/'original_loading_logo.png'; pb=png.read_bytes()
assert H(pb)=='ab7eaccaa8e642951afd942d29082746b2ebd68b0875f5d969b976b30712f35e'
im=Image.open(png).convert('RGBA'); rgba=im.tobytes()
assert im.size==(256,256) and H(rgba)=='601cb2568fcc9f3a39b45233e42b66add836cb5a5272163d98923dd0419cd58e'
p=im.load()
# Exact raw non-black connected components, not a semantic artwork segmentation.
points={(x,y) for y in range(256) for x in range(256) if p[x,y][:3]!=(0,0,0)}
remaining=set(points);cc=[]
while remaining:
 seed=remaining.pop(); stack=[seed];comp=[seed]
 while stack:
  x,y=stack.pop()
  for q in [(x-1,y),(x+1,y),(x,y-1),(x,y+1)]:
   if q in remaining: remaining.remove(q);stack.append(q);comp.append(q)
 cc.append({'count':len(comp),'bbox_half_open':[min(x for x,y in comp),min(y for x,y in comp),1+max(x for x,y in comp),1+max(y for x,y in comp)]})
cc.sort(key=lambda c:-c['count'])
out={'source_iso_sha256_inherited':S['source']['sha256_before'],'full_iso_hash_recomputed':False,'png':{'relative_path':str(png.relative_to(R)),'size':len(pb),'sha256':H(pb),'rgba_sha256':H(rgba),'size_pixels':[256,256],'alpha_values':sorted(set(im.getchannel('A').getdata()))},'variants':[],'nonblack_components':cc,'runtime_observed':False}
with next((R/'original').glob('*.iso')).open('rb') as f:
 for t in T:
  if t['name']!='load_back':continue
  a=A[t['asset_index']]
  c=next(c for c in S['containers'] if c['container']==a['container'])
  f.seek(c['iso_offset']); archive=f.read(c['size']);assert len(archive)==c['size']
  assert H(archive[:c['header_bytes_read']])==c['header_sha256']
  _,_,members=parse_metadata(archive[:c['header_bytes_read']],len(archive))
  m=next(m for m in members if m['name']==a['member'])
  native=archive[m['offset']:m['offset']+m['size']]
  assert H(native)==a['sha256']
  nt=txd(native)['textures'][t['texture_ordinal']]
  assert nt['name']=='load_back' and nt['struct_offset']==t['struct_offset']
  o=t['struct_offset']; z=o+t['struct_size']
  assert H(native[o:z])==t['struct_sha256']
  assert t['width']==t['height']==256 and t['mip_levels']==1 and t['xbox_format']==15
  raw=native[o+92:z]; assert len(raw)==65536
  dec=Image.frombytes('RGBA',(256,256),raw,'bcn',(3,'DXT5'))
  assert dec.tobytes()==rgba
  # Proposed writer retains raw BC3 payloads as its no-op path, never PNG decode/re-encode.
  blocks=[raw[k:k+16] for k in range(0,len(raw),16)]
  rebuilt_native=native[:o+92]+b''.join(blocks)+native[z:]
  rebuilt_archive=archive[:m['offset']]+rebuilt_native+archive[m['offset']+m['size']:]
  assert rebuilt_native==native and rebuilt_archive==archive
  assert txd(rebuilt_native)==txd(native)
  cursor=struct.unpack_from('<I',archive,4)[0]
  for member in members:
   assert member['offset']==cursor
   cursor+=(member['size']+2047)&~2047
  assert cursor==len(archive)
  out['variants'].append({'asset':a,'texture':t,'archive':{'iso_offset':c['iso_offset'],'size':len(archive),'sha256':H(archive),'header_sha256':c['header_sha256'],'member_count':len(members),'members':members,'sequential_extent_verified':True},'native_texture':nt,'pixel_payload':{'txd_start':o+92,'txd_end_exclusive':z,'archive_start':m['offset']+o+92,'iso_start':c['iso_offset']+m['offset']+o+92,'length':len(raw),'sha256':H(raw),'blocks':4096,'block_bytes':16,'block_dimensions':[4,4]},'no_op_roundtrip':{'native_byte_identity':True,'archive_byte_identity':True,'decoded_pixel_identity':True,'archive_sha256':H(rebuilt_archive),'denominator':'All 4096 load_back BC3 blocks; entire containing TXD and JAM archive; all other bytes retained verbatim. No encoder claim.'}})
# Conservative protection rectangles are pixel-exact but not an edit authorization mask.
out['mask_status']='No semantic lettering-only mask adopted. All pixels protected until selected mask and clean-background baseline are adopted. Rectangle is only a guard for candidate composition, not permission to change every enclosed pixel.'
out['candidate_guard']={'canvas':[256,256],'alpha':255,'candidate_region_half_open':[0,0,256,148],'excluded_tm_guard_half_open':[224,80,244,96],'protected_lower_half_open':[0,148,256,256],'native_block_guard':'4x4 aligned; keep source BC3 blocks outside candidate region or intersecting TM guard. Additional pixel mask required inside every changed block.'}
out['no_op_status']='PASS: all three locale archives; this does not validate a lossy encoder or modified payload.'
(O/'source_and_roundtrip.json').write_text(json.dumps(out,indent=2),encoding='utf8')
print(json.dumps({'variants':[(v['asset']['container'],v['archive']['size'],v['asset']['size'],v['texture']['struct_offset'],v['texture']['struct_size']) for v in out['variants']],'components':cc[:18],'reference_sha256':H(pb),'noop':'PASS'},indent=2))

