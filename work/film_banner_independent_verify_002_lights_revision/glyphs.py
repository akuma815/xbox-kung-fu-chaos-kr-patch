import sys,json
from verify import *
from PIL import ImageDraw,ImageFont,ImageChops
from fontTools.ttLib import TTFont
import numpy as np
fp=Path(sys.argv[1]);selection=R/'work/film_banner_font_002_lights_revision/development_selection_001.json';ck(H(selection.read_bytes())=='744f3cfc4c72f45661e955f9624d9ecc605b010c6a9030d8dfe9205281b220e1','selection pin');sel=json.loads(selection.read_text('utf8'));manifest=R/sel['artwork_manifest_path'];ck(H(manifest.read_bytes())==sel['artwork_manifest_sha256']=='b602d7592b741a9d2325b935b0fbddd1bab6699eb2aa0504fe8c1048598d7a26','manifest pin');man=json.loads(manifest.read_text('utf8'));ck(H(fp.read_bytes())==man['font']['sha256'],'font pin');font=TTFont(fp);cmap=font.getBestCmap();wording=js('workspace/text/reports/graphics_wording_worklist_008.json');fixed=dict(zip(N,['\uB77C\uC774\uD2B8!','\uCE74\uBA54\uB77C!','\uC561\uC158!','\uCEF7!','\uCD2C\uC601 \uB05D!']));results=[]
def shift(m,x,y):
 out=Image.new('L',m.size);out.paste(m,(x,y));return out
for row in sel['selected_artworks'][:1]:
 name=row['name'];text=fixed[name];ck(text==row['text'],'wording');entry=next(e for e in wording['entries'] if Path(e['source_png']).stem.endswith('_'+name));ck(entry['draft_text']==text,'reviewed wording');ck(row['stroke_px']==1,'stroke selection');ck(all(ord(c) in cmap and cmap[ord(c)]!='.notdef' for c in text),'cmap');size=tuple(row['size']);w,h=size;f=ImageFont.truetype(str(fp),row['font_size_px']*4,layout_engine=ImageFont.Layout.BASIC)
 def make():
  mask=Image.new('L',(w*4,h*4));ImageDraw.Draw(mask).text(tuple(row['font_position_supersampled']),text,font=f,fill=255,stroke_width=4,stroke_fill=255);mask=mask.resize(size,Image.Resampling.LANCZOS);bb=mask.point(lambda x:255 if x>=128 else 0).getbbox();shadow=Image.new('RGBA',size,(52,19,7,0));shadow.putalpha(shift(mask,1,2).point(lambda x:x*145//255));fill=Image.new('RGBA',size);stops=[(0,(255,254,225)),(.16,(255,239,181)),(.37,(255,158,59)),(.60,(245,116,24)),(.80,(255,191,22)),(1,(255,242,57))]
  for y in range(h):
   t=max(0,min(1,(y-bb[1])/max(1,bb[3]-bb[1]-1)))
   for (a,c),(z,e) in zip(stops,stops[1:]):
    if a<=t<=z:
     u=(t-a)/(z-a);color=tuple(round(c[k]*(1-u)+e[k]*u) for k in range(3));break
   for x in range(w):fill.putpixel((x,y),(*color,mask.getpixel((x,y))))
  top=ImageChops.subtract(mask,shift(mask,0,1)).point(lambda x:x*190//255);bottom=ImageChops.subtract(mask,shift(mask,0,-1)).point(lambda x:x*100//255);highlight=Image.new('RGBA',size,(255,253,223,0));highlight.putalpha(top);rim=Image.new('RGBA',size,(103,39,8,0));rim.putalpha(bottom);im=Image.alpha_composite(Image.alpha_composite(Image.alpha_composite(shadow,fill),rim),highlight);im.putdata([v if v[3] else (0,0,0,0) for v in im.getdata()]);return im,mask
 im,mask=make();again,_=make();p=R/row['project_path'];actual=Image.open(p);ck(H(p.read_bytes())==row['png_sha256'] and actual.mode=='RGBA' and actual.tobytes()==im.tobytes()==again.tobytes(),'literal glyph regeneration');ck(Image.open(p.with_name(name+'_mask.png')).tobytes()==mask.tobytes(),'mask regeneration');arr=np.array(im);l,u,r,d=row['allowed_envelope'];outside=np.ones((h,w),bool);outside[u:d,l:r]=False;ck(not arr[:,:,3][outside].any(),'pre-restoration spill');ck(not arr[:,:,:3][arr[:,:,3]==0].any(),'new-layer hidden RGB');semi=(arr[:,:,3]>0)&(arr[:,:,3]<255);ck(np.any(arr[:,:,:3][semi]>arr[:,:,3][semi,None]),'nonpremultiplied pigment witness');results.append({'name':name,'text':text,'actual_cmap':{c:cmap[ord(c)] for c in text},'literal_render_exact_twice':True,'spill_pixels':0,'straight_alpha_composition':True})
with (O/'glyphs.json').open('x',encoding='utf8') as f:json.dump({'selection_sha256':H(selection.read_bytes()),'font_sha256':H(fp.read_bytes()),'results':results},f,ensure_ascii=False,indent=2)
print('PASS selected glyphs: literal strings, actual cmap, independent mask/effect reconstruction twice, straight-alpha and spill')
