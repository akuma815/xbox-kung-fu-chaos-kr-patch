import sys,json,io,importlib.util
from pathlib import Path
sys.dont_write_bytecode=True
import verify as v
from PIL import Image
from fontTools.ttLib import TTFont
P=v.R/'work/locked_label_font_001';j=json.loads((P/'verification.json').read_text('utf8'));b=(P/'fe_locked_ko.png').read_bytes()
v.req(v.H(b)=='e74700bef574487a2cf17355de7396fb0245eac6c07ed99ae8339cf08b3a2b21','art pin')
for name,entry in j['outputs'].items():
 raw=(P/name).read_bytes();v.req(v.H(raw)==entry['sha256'] and len(raw)==entry['bytes'],'output drift '+name)
v.req(v.H((P/'build_locked_label.py').read_bytes())==j['script_sha256'],'script drift')
font=Path(j['font']['path']).read_bytes();v.req(v.H(font)==j['font']['sha256'],'font drift')
im=Image.open(io.BytesIO(b));v.req(im.mode=='RGBA' and im.size==(128,32),'format');v.req(im.getchannel('A').getbbox()==(41,4,87,28),'bounds')
v.req(all(pixel[:3]==(255,255,255) for pixel in im.getdata()),'white RGB');v.req(sorted(set(im.getchannel('A').getdata()))==[0,180,181,255],'alpha values')
v.req(j['text']=='\uc7a0\uae40','wording')
with TTFont(io.BytesIO(font)) as f:
 cmap=f.getBestCmap();v.req(all(cmap[ord(ch)]==j['codepoints'][f'U+{ord(ch):04X}'] for ch in j['text']),'cmap')
spec=importlib.util.spec_from_file_location('locked_font_render',P/'build_locked_label.py');module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
rebuilt,metrics=module.render(24,1);v.req(rebuilt.tobytes()==im.tobytes() and module.png(rebuilt)==b,'rebuild mismatch');v.req(metrics==j['selected'],'metrics mismatch')
print(json.dumps({'status':'PASS','file_sha256':v.H(b),'rgba_sha256':v.H(im.tobytes()),'native_dimensions':[128,32],'alpha_bounds':[41,4,87,28],'reproduced_png_exact':True,'all_output_hashes_exact':True,'font_hash_exact':True,'codepoint_mapping_exact':True,'selected_metrics_exact':True,'status_scope':'development artwork only; native candidate pending'},indent=2))
