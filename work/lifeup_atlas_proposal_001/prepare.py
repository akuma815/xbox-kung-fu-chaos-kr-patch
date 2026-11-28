from pathlib import Path
import sys,io,json,hashlib,struct,math,shutil
import PIL
from PIL import Image,ImageDraw
sys.dont_write_bytecode=True
O=Path(__file__).resolve().parent;R=O.parents[1]
H=lambda b:hashlib.sha256(b).hexdigest()
pins=json.loads((O/'input_pins.json').read_text('utf8'))
for p,h in pins.items():assert H((R/p).read_bytes())==h,p
sys.path.insert(0,str(R/'work/locked_label_native_codec_001'))
from bc3_reference import decode_bc3
font=json.loads((R/'work/life_hud_font_001/verification.json').read_text('utf8'))
words=json.loads((R/'workspace/text/translation/lifeup_branch_wording_001.json').read_text('utf8'))
assert [e['draft_text'] for e in words['entries']]==['목숨 +1!','체력 회복!']
plan=json.loads((R/'work/life_hud_native_plan_001/plan.json').read_text('utf8'))
r=next(x for x in plan['rows'] if x['identity']['name']=='hud_lifeup');ident=r['identity']
src=(R/'extracted/jam/global_en/global_en.txd').read_bytes();cur=(R/'work/integrated_development_image_009/global_en.txd').read_bytes()
off=ident['struct_offset'];native=src[off:off+ident['struct_size']]
assert H(native)==ident['struct_sha256'];assert native==cur[off:off+len(native)]
assert struct.unpack_from('<I',native,4)[0]==0x1102
assert struct.unpack_from('<HH',native,80)==(128,32)
assert len(native)==4188
atlas=Image.new('RGBA',(128,64));glyphatlas=Image.new('RGBA',(128,64));tiles=[]
for i,name in enumerate(['life','energy']):
 e=next(x for x in font['items'] if x['id']=='EXPERIMENTAL_lifeup_'+name)
 assert e['text']==words['entries'][i]['draft_text']
 im=Image.open(R/f'work/life_hud_font_001/Galmuri/EXPERIMENTAL_lifeup_{name}_candidate.png').convert('RGBA')
 g=Image.open(R/f'work/life_hud_font_001/Galmuri/EXPERIMENTAL_lifeup_{name}_glyph.png').convert('RGBA')
 assert H(im.tobytes())==e['variants']['Galmuri']['candidate_RGBA_sha256']
 assert H(g.tobytes())==e['variants']['Galmuri']['glyph_RGBA_sha256']
 atlas.paste(im,(0,32*i));glyphatlas.paste(g,(0,32*i));tiles.append(im)
 im.save(O/f'{name}_selected_full.png');g.save(O/f'{name}_selected_glyph.png')
atlas.save(O/'atlas_selected_full.png');glyphatlas.save(O/'atlas_selected_glyph.png')
stream=io.BytesIO();atlas.save(stream,format='DDS',pixel_format='DXT5');dds=stream.getvalue()
assert dds[:4]==b'DDS ' and dds[84:88]==b'DXT5' and len(dds)==8320
payload=bytearray(dds[128:]);protected=[]
# Preserve source blocks outside x=[8,124) in each cell, including hidden RGB.
for by in range(16):
 for bx in range(32):
  if bx<2 or bx>=31:
   j=(by*32+bx)*16;k=((by%8)*32+bx)*16
   payload[j:j+16]=native[92+k:92+k+16];protected.append(by*32+bx)
payload=bytes(payload)
# Payload is diagnostic only: deliberately NOT saved as native/DDS/TXD/container.
dec=Image.frombytes('RGBA',(128,64),decode_bc3(payload,128,64));pil=Image.frombytes('RGBA',(128,64),payload,'bcn',(3,'DXT5'))
assert max(abs(a-b) for a,b in zip(dec.tobytes(),pil.tobytes()))<=1
pil.save(O/'atlas_bc3_pillow_decode.png');dec.save(O/'atlas_bc3_reference_decode.png')
source=Image.open(R/r['source_png']).convert('RGBA');outside=0
for y in range(64):
 for x in list(range(8))+list(range(124,128)):
  assert atlas.getpixel((x,y))==source.getpixel((x,y%32))
  assert pil.getpixel((x,y))==source.getpixel((x,y%32));outside+=1
metrics=[]
for i,name in enumerate(['life','energy']):
 d=pil.crop((0,i*32,128,i*32+32));d.save(O/f'{name}_bc3_decode.png');s=tiles[i]
 aa=list(s.getchannel('A').getdata());bb=list(d.getchannel('A').getdata())
 metrics.append({'id':name,'full_alpha_bbox':s.getchannel('A').getbbox(),'decoded_alpha_bbox':d.getchannel('A').getbbox(),'alpha_max_error':max(abs(a-b) for a,b in zip(aa,bb)),'alpha_support_changed':sum((a>0)!=(b>0) for a,b in zip(aa,bb)),'opaque_source_below_alpha128':sum(a==255 and b<128 for a,b in zip(aa,bb)),'transparent_rows':[y for y in range(32) if d.getchannel('A').crop((0,y,128,y+1)).getbbox() is None]})
# Straight RGBA bilinear wrap model; alpha-aware composites shown on backgrounds.
def sample(im,u,v,phase=(0.,0.)):
 x=u*im.width-.5+phase[0];y=v*im.height-.5+phase[1];ix=math.floor(x);iy=math.floor(y);fx=x-ix;fy=y-iy
 ps=[im.getpixel(((ix+a)%im.width,(iy+b)%im.height)) for b in [0,1] for a in [0,1]]
 ws=[(1-fx)*(1-fy),fx*(1-fy),(1-fx)*fy,fx*fy]
 return tuple(sum(p[c]*w for p,w in zip(ps,ws)) for c in range(4))
def view(im,cell,size,phase=(0.,0.),fade=1.):
 w,h=size;out=Image.new('RGBA',size);pix=[]
 for y in range(h):
  for x in range(w):
   p=sample(im,(x+.5)/w,(cell+(y+.5)/h)/2,phase);pix.append(tuple(round(v) for v in p[:3])+(round(p[3]*fade),))
 out.putdata(pix);return out
seams=[]
for imname,im in [('selected',atlas),('reference_decode',dec),('pillow_decode',pil)]:
 for phase in [-.5,0.,.5]:
  for v in [0.,.5,1.]:
   samples=[sample(im,k/512,v,(phase,phase))[3] for k in range(513)]
   seams.append({'image':imname,'phase_texels_xy':[phase,phase],'v':v,'max_alpha':max(samples)})
  for u in [0.,1.]:
   samples=[sample(im,u,k/256,(phase,phase))[3] for k in range(257)]
   seams.append({'image':imname,'phase_texels_xy':[phase,phase],'u':u,'max_alpha':max(samples)})
assert all(x['max_alpha']==0 for x in seams)
# Full half-domain sampling tests no other-cell contribution versus isolated 128x32 wrap.
no_cross=[]
for i in range(2):
 cell=pil.crop((0,i*32,128,i*32+32))
 for phase in [-.5,0.,.5]:
  dif=0.
  for yi in range(129):
   for xi in range(129):
    a=sample(pil,xi/128,(i+yi/128)/2,(phase,phase));b=sample(cell,xi/128,yi/128,(phase,phase))
    # Transparent RGB may differ but alpha and premultiplied color must not bleed.
    dif=max(dif,abs(a[3]-b[3]),*[abs(a[k]*a[3]-b[k]*b[3])/255 for k in range(3)])
  assert dif<1e-8
  no_cross.append({'cell':i,'phase_texels_xy':[phase,phase],'sample_count':129**2,'max_alpha_or_premultiplied_color_difference':dif})
board=Image.new('RGB',(920,520),(36,36,40));dr=ImageDraw.Draw(board)
dr.text((12,8),'PROPOSAL ONLY: exact Galmuri pixels / BC3 decode / normalized half UVs',fill='white')
for i,name in enumerate(['life','energy']):
 y=40+i*165;dr.text((12,y),name+' | original source / selected / BC3 decode; 2x nearest inspection',fill='white')
 for j,im in enumerate([source,tiles[i],pil.crop((0,i*32,128,i*32+32))]):
  z=im.resize((256,64),Image.Resampling.NEAREST);board.paste(z,(12+j*300,y+24),z)
 dr.text((12,y+100),'UV (0,'+str(i*.5)+',1,'+str((i+1)*.5)+') | 128x32 full cell; no crop, no geometry edit',fill='white')
dr.text((12,386),'Transparent seam rows 28..34; boundary 32. Outer row63/0 and column127/0 wrap are transparent.',fill='white')
z=pil.resize((512,256),Image.Resampling.NEAREST);crop=z.crop((0,104,512,148));board.paste(crop,(12,414),crop)
board.save(O/'full_glyph_decode_review.png')
board=Image.new('RGB',(900,420),(40,40,44));dr=ImageDraw.Draw(board)
dr.text((10,8),'STRESS DIAGNOSTICS ONLY: scale, anisotropic geometry and fade. NOT GPU emulation or actual minimum.',fill='white')
for i in range(2):
 for j,(size,fade,label) in enumerate([((128,32),1.,'128x32 descriptor, full alpha'),((64,16),1.,'64x16 stress'),((192,16),1.,'192x16 anisotropic GEOMETRY stress'),((128,32),.25,'25% alpha fade stress')]):
  y=40+i*180+j*40;dr.text((10,y),str(i)+' '+label,fill='white');im=view(pil,i,size,fade=fade);board.paste(im,(420,y),im)
board.save(O/'sampling_scale_fade_DIAGNOSTICS.png')
# Chunk containment chain for exact original/current native; arithmetic only, no mutation.
def chunks(data,a,z):
 while a<z:
  t,n,v=struct.unpack_from('<III',data,a);assert a+12+n<=z
  yield t,a,a+12,a+12+n,n,v;a+=12+n
 assert a==z
chains=[]
for label,data in [('source',src),('current009',cur)]:
 chain=[];a=0;z=len(data)
 while True:
  found=next((c for c in chunks(data,a,z) if c[2]<=off<c[3]),None)
  assert found
  t,h,s,e,n,v=found;chain.append({'type':t,'header_offset':h,'body_offset':s,'body_length':n,'planned_body_length':n+4096,'version':v})
  if s==off:break
  a=s;z=e
 chains.append({'baseline':label,'file_bytes':len(data),'planned_file_bytes':len(data)+4096,'chain':chain})
jam=(R/'work/integrated_development_image_009/global_en.group').read_bytes();count=struct.unpack_from('<I',jam,544)[0];members=[]
for i in range(count):
 o=556+28*i;v=struct.unpack_from('<7I',jam,o);ns=o+v[1];ne=jam.index(0,ns);members.append({'name':jam[ns:ne].decode(),'sector':v[2],'offset':v[2]*2048,'size':v[3],'table_offset':o})
meta={'status':'development_proposal_only','fixed_unit_count':2,'human_wording_approval':False,'human_artwork_approval':False,'human_layout_approval':False,'selected_for_product_build':False,'distribution_eligible':False,'runtime':'NOT_RUN','wording_review':{'life':'Preserves proven one-stock positive increment and user term 목숨. No global LifeUp rename.','energy':'Positive energy restoration, no promise of full refill. Matches CHIKI_3 PoisonLair 체력. Source code governs actual amount/clamp.','independent_review':'No semantic issue found in fixed two-unit scope; human approval remains false.'},'font':font['fonts']['Galmuri'],'consumer_descriptor':[128,32],'atlas_dimensions':[128,64],'UVs':[[0,0,1,.5],[0,.5,1,1]],'both_u_unchanged':True,'filterAddressing':'0x1102: format convention LINEAR U-WRAP V-WRAP; final GPU overrides unproved','original_native_sha256':H(native),'original_payload_sha256':H(native[92:]),'diagnostic_bc3_payload_sha256':H(payload),'diagnostic_bc3_payload_bytes':len(payload),'encoded_payload_persisted':False,'retained_source_block_count':len(protected),'protected_pixels_exact_pillow':outside,'decoder_max_channel_difference':max(abs(a-b) for a,b in zip(dec.tobytes(),pil.tobytes())),'metrics':metrics,'boundary_sampling':seams,'cross_cell_sampling':no_cross,'sampling_limit':'Bilinear base-level wrap with +/-0.5 texel phase tests; no proof of GPU sample centers, overrides, trilinear/aniso filter, blend, transformed screen scale or final tint. Geometry anisotropy/fade views are stress tests only.','chunk_growth':chains,'native_header_plan':{'height_at_82':'uint16 32 ->64','pixel_size_at_88':'uint32 4096 ->8192','struct_size':'4188 ->8284','unchanged':'platform/filter/name/mask/rasterformat/has_alpha/unknown/width/depth/mip_count/type/xbox_format','no_native_written':True},'current_group':{'bytes':len(jam),'start_and_payload_size':struct.unpack_from('<II',jam,4),'members':members,'growth_plan':'TXD member +4096 (two sectors). Recompute JAM member size, later member sector offsets if any, payload length, final group extent; rebuild filesystem allocations/directory file size and reject collisions. No container or ISO built.'},'software':{'python':sys.version,'pillow':PIL.__version__},'remaining_gates':['Independent in-place byte-budget review002 is separate and not presumed approved.','Native conversion/height acceptance and composed container/ISO growth not implemented or verified.','Final GPU sampler, alpha/tint/blend and on-screen geometry/readability unverified.','Human wording/art/layout approval false; no code or native patch; not a working game feature.']}
(O/'proposal.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
outputs={f.name:H(f.read_bytes()) for f in sorted(O.iterdir()) if f.is_file() and f.name not in ['output_pins.json','repeat_test.json']}
(O/'output_pins.json').write_text(json.dumps(outputs,indent=2),encoding='utf8')
print(json.dumps({'metrics':metrics,'retained_blocks':len(protected),'protected_pixels':outside,'all_boundary_alpha_zero':True,'cross_tests':len(no_cross),'chunk_chains':chains,'members':members},ensure_ascii=False,indent=2))
