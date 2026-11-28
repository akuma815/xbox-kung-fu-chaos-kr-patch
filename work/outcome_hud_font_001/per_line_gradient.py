from pathlib import Path
import json,hashlib,runpy
from PIL import Image,ImageDraw
O=Path(__file__).resolve().parent;H=lambda b:hashlib.sha256(b).hexdigest()
# Load only function definitions before report generation; no old output rewrites.
s=(O/'render.py').read_text('utf-8');prefix=s[:s.index("report={'status'")];prefix=prefix.replace("def render(lines,style,size,env,kind):","def render(lines,style,size,env,kind):")
old="t=max(0,min(1,(y-b[1])/max(1,b[3]-b[1]-1)))*3"
new="bounds=upper if y<split else lower; t=max(0,min(1,(y-bounds[0])/max(1,bounds[1]-bounds[0]-1)))*3"
prefix=prefix.replace("for y in range(local.height):", "rows=[yy for yy in range(local.height) if local.crop((0,yy,local.width,yy+1)).getbbox()]; gaps=[(rows[ii+1]-rows[ii],rows[ii],rows[ii+1]) for ii in range(len(rows)-1)]; rowgap,lo,hi=max(gaps); assert rowgap>=5; split=(lo+hi)//2; upper=(min(rows),lo+1); lower=(hi,max(rows)+1)\n for y in range(local.height):")
assert old in prefix;prefix=prefix.replace(old,new);ns={'__file__':str(O/'render.py')};exec(compile(prefix,'per_line_gradient_recipe','exec'),ns)
v=json.loads((O/'verification.json').read_text('utf-8'));out=O/'per_line_gradient_alternative';out.mkdir(exist_ok=True);report={'status':'explicit unadopted alternative; same palette restarted per line','baseline_verification_sha256':H((O/'verification.json').read_bytes()),'items':[]}
for item in v['items']:
 if '\n' not in item['layout_text']:continue
 name=item['name'];sheet=Image.new('RGB',(1040,450),(16,16,20));d=ImageDraw.Draw(sheet);d.text((8,5),name+' Galmuri | baseline left / per-line alternative right | dark',fill='white');yy=25
 for style in ('Galmuri','Gamja'):
  im,mask,meta=ns['render'](item['layout_text'].split('\n'),style,tuple(item['source_size']),item['mask'],item['color']);im2,mask2,meta2=ns['render'](item['layout_text'].split('\n'),style,tuple(item['source_size']),item['mask'],item['color']);oldim=Image.open(O/style/(name+'_glyph.png')).convert('RGBA');oldmask=Image.open(O/style/(name+'_fill.png'));assert im.getchannel('A').tobytes()==oldim.getchannel('A').tobytes();assert mask.tobytes()==oldmask.tobytes();assert ns['png'](im)==ns['png'](im2);assert all(json.loads(json.dumps(meta[k]))==item['variants'][style][k] for k in meta), [(k,meta[k],item['variants'][style][k]) for k in meta if json.loads(json.dumps(meta[k]))!=item['variants'][style][k]]
  p=out/style;p.mkdir(exist_ok=True);ns['save'](im,p/(name+'_glyph.png'));clean=Image.open(O/(name+'_clean.png')).convert('RGBA');env=item['mask'];comp=clean.copy();comp.paste(im.crop(env),(env[0],env[1]));ns['save'](comp,p/(name+'_candidate.png'));report['items'].append({'name':name,'style':style,'glyph_sha256':H(ns['png'](im)),'alpha_identical':True,'fill_mask_identical':True,'geometry_identical':True,'repeat_identical':True})
  if style=='Galmuri':
   for label,scale in [('base',1),('opening_half',.5)]:
    dims=tuple(round(x*scale) for x in item['consumer_base']);d.text((8,yy),label+' '+str(dims),fill='white');yy+=18
    for idx,src in enumerate([Image.open(O/style/(name+'_candidate.png')).convert('RGBA'),comp]):
     src=src.resize(dims,Image.Resampling.BILINEAR);sheet.paste(src,(idx*520+(520-dims[0])//2,yy),src)
    yy+=dims[1]+22
 ns['save'](sheet,out/(name+'_dark_comparison.png'))
report['outputs']={str(p.relative_to(O)):H(p.read_bytes()) for p in sorted(out.rglob('*.png'))};(O/'per_line_gradient_alternative.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8');print('PASS six per-line alternatives, identical alpha/fill/geometry')