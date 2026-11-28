import sys,json,hashlib,struct,importlib.util,ast,math,copy
from pathlib import Path
sys.dont_write_bytecode=True
import numpy as np
from PIL import Image,ImageFont,ImageDraw,ImageFilter
from fontTools.ttLib import TTFont
O=Path(__file__).resolve().parent;R=O.parents[1]
H=lambda b:hashlib.sha256(b).hexdigest()
def js(p,v):
 with p.open('x',encoding='utf8') as f:json.dump(v,f,ensure_ascii=False,indent=2);f.write('\n')
def load(n,p):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
p=load('priorpipeline',R/'work/feedback_hud_native_001/pipeline.py')
selpath=R/'workspace/text/translation/donkey_development_selection_001.json';sel=json.loads(selpath.read_bytes());assert H(selpath.read_bytes())=='11243aaac342dadf4b6eb90034a423d72fc7ece516f23e6a229caedfb1732ca4'
assert sel['draft_exact']=='\ubc14\ubcf4!' and sel['source_exact']=='DONKEY!'
t=(R/'work/integrated_development_image_011/global_en.txd').read_bytes();j=(R/'work/integrated_development_image_011/global_en.group').read_bytes();m,ms=p.parse_jam(j);ns=p.natives(t);s,e=ns['hud_donkey'];native=t[s:e];assert H(native)=='3bd530b306b9c2f32bb5cd4e78e5244f50baabbe36c09417c904c9d55f052e6c'
src=Image.frombytes('RGBA',(256,32),p.decode_bc3(native[92:],256,32));assert src.tobytes()==Image.open(R/'work/donkey_runtime_observation_001/source_hud_donkey.png').convert('RGBA').tobytes()
b=src.getchannel('A').getbbox();rect=[b[0]//4*4,b[1]//4*4,(b[2]+3)//4*4,(b[3]+3)//4*4];l,u,r,d=rect
edit=[y*64+x for y in range(u//4,d//4) for x in range(l//4,r//4)];clean=src.copy();clean.paste((0,0,0,0),rect)
spec={'schema':1,'scope':['hud_donkey'],'current_baseline':{'txd':'work/integrated_development_image_011/global_en.txd','jam':'work/integrated_development_image_011/global_en.group','txd_sha256':H(t),'jam_sha256':H(j),'texture_count':73,'member':m,'member_count':len(ms)},'english':[{'name':'hud_donkey','native_sha256':H(native),'payload_sha256':H(native[92:]),'format':{'width':256,'height':32},'proposed_edit':{'rectangle_half_open':rect,'editable_native_block_indices':edit,'protected_native_block_indices':sorted(set(range(512))-set(edit)),'clean_reference_rgba_sha256':H(clean.tobytes())}}]}
js(O/'adopted_spec.json',spec)
# Reuse the established raster function literally, without running its file-writing module.
font=R.parent.parent/'Font/Galmuri11-Bold.ttf';fh=H(font.read_bytes());assert fh=='5265b2f437fe81f0c8095b44c0173dd9a276b58a42552bf983f21c0e69e6e8af'
cm=TTFont(font).getBestCmap();assert all(ord(c) in cm for c in sel['draft_exact'])
text=(R/'work/feedback_hud_font_001/render.py').read_text('utf8');tree=ast.parse(text);fn=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='raster');env=dict(Image=Image,ImageFont=ImageFont,ImageDraw=ImageDraw,ImageFilter=ImageFilter,math=math,fonts={'Galmuri':{'path':str(font)}});exec(compile(ast.Module(body=[fn],type_ignores=[]),'pinned_raster','exec'),env)
glyph,recipe=env['raster'](sel['draft_exact'],'Galmuri',24,1,'red');assert glyph.width<=r-l-2 and glyph.height<=d-u-2
xy=((l+r-glyph.width)//2,(u+d-glyph.height)//2);layer=Image.new('RGBA',src.size);layer.paste(glyph,xy);layer.save(O/'hud_donkey_art.png');src.save(O/'source_hud_donkey.png');clean.save(O/'clean_reference.png');composite=clean.copy();composite.paste(layer.crop(rect),rect[:2]);composite.save(O/'composite.png')
pins={str(q.relative_to(R)):H(q.read_bytes()) for q in [selpath,R/sel['wording_authority']['path'],R/sel['review_preserved']['path'],R/'work/donkey_runtime_observation_001/REPORT.md',R/'work/donkey_runtime_observation_001/source_hud_donkey.png',R/'work/feedback_hud_font_001/render.py',R/'work/feedback_hud_native_001/pipeline.py',Path(__file__)]}
selection={'development_only':True,'human_art_approval':False,'alpha_mode':'straight','clean_reference':'transparent_inside_source_exact_outside','pins':pins,'font':{'path':str(font),'sha256':fh,'glyphs':{c:{'glyph_name':cm[ord(c)]} for c in sel['draft_exact']}},'recipe':recipe,'assets':{'hud_donkey':{'literal':sel['draft_exact'],'path':str((O/'hud_donkey_art.png').relative_to(R)),'sha256':H((O/'hud_donkey_art.png').read_bytes()),'composite_rgba_sha256':H(composite.tobytes())}}}
js(O/'selection.json',selection)
code=(R/'work/feedback_hud_native_001/pipeline.py').read_text('utf8');code=code.replace("SELECTION_SHA='074b464b2c736ba71a3d482a7888119c69ca371dd90287c6e4be77ec1081d33c'",'SELECTION_SHA='+repr(H((O/'selection.json').read_bytes())))
a=code.index('def verify_iso_extent():');z=code.index('\ndef baseline():',a)
code=code[:a]+'''def verify_iso_extent():
 import importlib.util
 q=R/'work/integrated_image_independent_verify_007/verify.py';sp=importlib.util.spec_from_file_location('iso_reader',q);mod=importlib.util.module_from_spec(sp);sp.loader.exec_module(mod)
 b=R/'build/poc_integrated_1010_011';manifest=json.loads((b/'manifest.json').read_bytes());iso=b/manifest['artifact'];require(manifest['sha256']=='5f4bd2c681fd367d2873e75a21d3715efc520073cbf06e27cbeb9867f1b71d56','ISO manifest')
 fs,_=mod.filesystem(iso);e=fs['global_en.group'];require((e['sector']*2048,e['size'])==(3478323200,3934208),'Fresh extent')
 with iso.open('rb') as f:f.seek(e['sector']*2048);data=f.read(e['size'])
 require(data==(R/BASE['jam']).read_bytes(),'Actual011 group drift');return True
''' +code[z:]
(O/'pipeline.py').write_text(code,'utf8')
print(json.dumps({'rectangle':rect,'source_alpha_bbox':b,'art_bbox':layer.getchannel('A').getbbox(),'recipe':recipe,'native_offset':s,'protected_blocks':512-len(edit)}))
