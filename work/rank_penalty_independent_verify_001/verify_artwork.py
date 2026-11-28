import verify_candidate as v
from verify_candidate import *
supp=js('work/rank_penalty_native_plan_001/supplement.json');slices=js('work/hud_graphics_consumer_context_addendum_001/evidence.json')['evidence']+list(js('work/hud_graphics_consumer_context_001/context.json')['evidence'].values());uniq={ (x['file_offset'],x['raw_hex']) for x in slices}
for off,hx in uniq:
 raw=bytes.fromhex(hx);ck(xbe[off:off+len(raw)]==orig[off:off+len(raw)]==raw,'supplement actual slices')
glyphrows={}
for name,choice in zip(N,sel['selected_artworks']):
 im=Image.open(R/choice['project_path']);w,h=im.size;canvas=Image.new('RGBA',(w,h));texts=[]
 for line in choice['layout']:
  text=line['literal'];texts.append(text);bb=line['ink_bbox'];fontobj=ImageFont.truetype(str(fp),24 if w==64 else 22);bounds=fontobj.getbbox(text);scratch=Image.new('L',(bounds[2]-bounds[0]+20,bounds[3]-bounds[1]+20));ImageDraw.Draw(scratch).text((10-bounds[0],10-bounds[1]),text,font=fontobj,fill=255);maskink=scratch.crop(scratch.getbbox());ck(maskink.size==(bb[2]-bb[0],bb[3]-bb[1]),'independent glyph bbox');mask=Image.new('L',(w,h));mask.paste(maskink,(bb[0],bb[1]));outline=mask.filter(ImageFilter.MaxFilter(3));shadow=Image.new('L',(w,h));shadow.paste(outline,(1,1));kind=line['color']
  styled=Image.new('RGBA',(w,h))
  for color,alpha in [((15,12,9),shadow),((38,25,7) if kind=='gold' else (25,18,20),outline)]:
   lay=Image.new('RGBA',(w,h),(*color,0));lay.putalpha(alpha);styled=Image.alpha_composite(styled,lay)
  colors={'gold':((255,242,151),(220,164,20)),'red':((255,131,133),(226,43,50)),'white':((255,255,255),(221,231,239))};c0,c1=colors[kind];lay=Image.new('RGBA',(w,h));dr=ImageDraw.Draw(lay)
  for y in range(bb[1],bb[3]):
   f=(y-bb[1])/max(1,bb[3]-bb[1]-1);color=tuple(round(c0[i]*(1-f)+c1[i]*f) for i in range(3));dr.line((0,y,w-1,y),fill=(*color,255))
  lay.putalpha(mask);styled=Image.alpha_composite(styled,lay);canvas=Image.alpha_composite(canvas,styled)
 ck(' '.join(texts)==choice['literal'],'line order literal');ck(canvas.tobytes()==im.tobytes(),'independent primitive font raster reconstruction');glyphrows[name]={'literal':choice['literal'],'exact_reconstructed_rgba':True,'font_size':24 if w==64 else 22,'straight_alpha_verified_by_reconstruction':True,'header_sampler_hex':hex(struct.unpack_from('<I',nt,ns[name][0]+4)[0])}
# Bind exact stored filter bytes only. Source-derived enum interpretation is separately attributed.
add=R/'work/rank_penalty_native_plan_001/filter_addendum_001.json';result['consumer_unique_slices']=len(uniq);result['consumer_record_count']=len(slices);result['glyph_reconstruction']=glyphrows;result['filter_addendum_sha256']=H(add.read_bytes());result['reused_independent_core_sha256']=H((O/'independent_core.py').read_bytes());(O/'verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),'utf8');print('PASS reconstructed glyphs',len(glyphrows),'unique source+supplement ISO007 slices',len(uniq))


