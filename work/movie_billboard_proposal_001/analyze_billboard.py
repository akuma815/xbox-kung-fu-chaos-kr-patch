from pathlib import Path
import json,hashlib,struct
from PIL import Image,ImageDraw,ImageFont
from fontTools.ttLib import TTFont
P=Path(__file__).resolve().parents[2]; O=Path(__file__).resolve().parent
H=lambda b:hashlib.sha256(b).hexdigest()
def save(n,v):(O/n).write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding='utf8')
def J(n):return json.loads((P/n).read_text(encoding='utf8'))
def fh(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(8*1024*1024),b''):h.update(b)
 return h.hexdigest()
pins=J('work/environment_graphics_review_001/fixed_input_pins.json')
# Verify only billboard-applicable pins; do not read excluded crate or separate poster images.
selected=[x for x in pins if not any(s in x for s in ['din_crate','sci_exit','isl_suncream','kunds_multi'])]
more=['work/graphics_text_population_006/REPORT.md','work/graphics_text_population_006/coverage.json','work/custom_material_refs_001/REPORT.md','work/custom_material_refs_001/derived_name_catalog.json','work/environment_graphics_review_001/review.json','work/brush_font_options_001/REPORT.md']
before={x:fh(P/x) for x in selected+more}
for x in selected:assert before[x]==pins[x],x
save('input_pins_before.json',before)
a=[x for x in J('workspace/text/translation/environment_graphics_authored_001.json')['entries'] if x['id'].startswith('graphics-env-001:billboard_')]
assert len(a)==5
save('wording_bindings.json',a)
t=next(x for x in J('work/graphics_text_population_003/level_texture_inventory.json') if x['name']=='sci_billboard3')
s=J('work/analysis/text_population_survey_001.json'); c=next(x for x in s['containers'] if x['container']=='scifi.level')
paths=[P/s['source']['path'],next((P/'build/poc_integrated_1014_014').glob('*.iso'))]
expected=[s['source']['sha256_before'],'0be0e23a3783a11c7baa636680d16bee37fe45bca0017ab57d5f5892b18be307']
identity=[]; raws=[]
for p,ex in zip(paths,expected):
 got=fh(p);assert got==ex
 with p.open('rb') as f:
  f.seek(c['iso_offset']); header=f.read(c['header_bytes_read']);assert H(header)==c['header_sha256']
  z=t['source_asset'];f.seek(z['iso_offset']);b=f.read(z['size']);assert p!=paths[0] or H(b)==z['sha256']
 o=t['struct_offset'];native=b[o:o+t['struct_size']];assert H(native)==t['struct_sha256'];raws.append(native)
 identity.append(dict(path=str(p),sha256=got,container_header_sha256=H(header),member_sha256=H(b),native_sha256=H(native)))
assert raws[0]==raws[1]
q=88;mips=[]; ims=[]
for level in range(t['mip_levels']):
 w=max(1,t['width']>>level);h=max(1,t['height']>>level);n=struct.unpack_from('<I',raws[0],q)[0];q+=4
 assert n==((w+3)//4)*((h+3)//4)*16
 b=raws[0][q:q+n]; im=Image.frombytes('RGBA',(w,h),b,'bcn',(3,'DXT5'));im.save(O/f'source_mip{level}.png');ims.append(im)
 mips.append(dict(level=level,width=w,height=h,native_data_offset=q,member_data_offset=t['struct_offset']+q,iso_data_offset=t['source_asset']['iso_offset']+t['struct_offset']+q,length=n,bc3_sha256=H(b),rgba_sha256=H(im.tobytes()),alpha_extrema=im.getchannel('A').getextrema()))
 q+=n
assert q==len(raws[0]);assert ims[0].tobytes()==Image.open(P/a[0]['source_png']).convert('RGBA').tobytes()
save('source_identity.json',dict(texture=t,images=identity,mips=mips,all_native_bytes_equal=True,source_mip0_equal_prior_review=True))
# Analytical enlargement and mip contact sheet. No pixels are cleaned or replaced.
sheet=Image.new('RGB',(1040,640),(40,40,40));d=ImageDraw.Draw(sheet)
for i,im in enumerate(ims):
 x=(i%2)*520;y=(i//2)*160;d.text((x,y),f'MIP {i} native {im.width}x{im.height}; nearest zoom below',fill='white');sheet.paste(im.resize((256,128),Image.Resampling.NEAREST),(x,y+24))
sheet.save(O/'source_mips_inspection.png')
ims[0].resize((1024,512),Image.Resampling.NEAREST).save(O/'source_mip0_nearest4x.png')
font=P.parents[1]/'Font/Hangeuljaemin4-Regular.ttf';assert font.exists();assert fh(font)=='fed2b6070bf62daa9303dba313d9a257d367bd1b27311db15323b2d46b294fe6'
cmap=TTFont(font).getBestCmap()
# Geometry study on a blank canvas only, not a cleaned poster or replacement PNG.
plan=[('billboard_director',[84,0,175,10],['샤오 팅 감독 작품']),('billboard_lucy',[9,12,85,25],['루시 캐논']),('billboard_chop',[179,12,249,25],['촙 & 스틱스']),('billboard_title',[91,27,167,103],['제목도','줄거리도','없는 영화']),('billboard_tagline',[13,111,244,126],['각본도 없다. 예산도 없다. 문제없다!'])]
canvas=Image.new('RGBA',(256,128),(0,0,0,255));rows=[]
for suffix,rect,lines in plan:
 entry=next(x for x in a if x['id'].endswith(':'+suffix));assert ' '.join(lines)==entry['draft_text']
 assert all(ord(ch) in cmap for ch in entry['draft_text'])
 W=rect[2]-rect[0]; HH=rect[3]-rect[1]
 for pt in range(40,1,-1):
  f=ImageFont.truetype(str(font),pt,layout_engine=ImageFont.Layout.BASIC);boxes=[f.getbbox(line) for line in lines];heights=[b[3]-b[1] for b in boxes]
  if max(b[2]-b[0] for b in boxes)<=W-2 and sum(heights)+2*(len(lines)-1)<=HH-2:break
 layer=Image.new('L',(256,128));d=ImageDraw.Draw(layer);y=rect[1]+(HH-sum(heights)-2*(len(lines)-1))//2
 for line,bb,hh in zip(lines,boxes,heights):
  x=rect[0]+(W-(bb[2]-bb[0]))//2-bb[0];d.text((x,y-bb[1]),line,font=f,fill=255);y+=hh+2
 bbox=layer.getbbox();assert bbox and rect[0]<=bbox[0] and rect[1]<=bbox[1] and bbox[2]<=rect[2] and bbox[3]<=rect[3]
 color=Image.new('RGBA',canvas.size,'white' if suffix=='billboard_director' else '#e8cc43');canvas.alpha_composite(Image.composite(color,Image.new('RGBA',canvas.size),layer))
 rows.append(dict(id=entry['id'],wording=entry['draft_text'],lines=lines,envelope=rect,font_size_px=pt,ink_bbox=bbox,line_bboxes=boxes,missing_glyphs=[],style='natural proportions; no shear, stretch, outline or synthetic letterforms',status='blank_canvas_geometry_only_not_adopted'))
canvas.save(O/'glyph_layout_study.png')
save('layout_metrics.json',dict(font_path=str(font),font_sha256=fh(font),rights_basis='Inherited bounded static raster rights evidence from work/brush_font_options_001/REPORT.md; no font embedding or redistribution',rows=rows))
save('input_pins_after.json',{x:fh(P/x) for x in before});assert all(fh(P/x)==v for x,v in before.items())
print(json.dumps(dict(mips=mips,layout=rows),ensure_ascii=True,indent=2))

