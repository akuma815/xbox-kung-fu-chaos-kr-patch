import json,hashlib,re,sys
from pathlib import Path
from PIL import Image
R=Path(__file__).resolve().parents[2]; O=Path(__file__).resolve().parent
H=lambda b:hashlib.sha256(b).hexdigest()
sys.path.insert(0,str(R/'workspace/scripts'))
from survey_text_populations import parse_metadata
S=json.loads((R/'work/analysis/text_population_survey_001.json').read_text('utf8'))
A=json.loads((R/'work/graphics_text_population_002/assets.json').read_text('utf8'))
T=json.loads((R/'work/graphics_text_population_002/textures.json').read_text('utf8'))
files=[]; tex=[]
with next((R/'original').glob('*.iso')).open('rb') as iso:
 for c in S['containers']:
  if not c['container'].startswith(('front_end_','global_','loader_')):continue
  iso.seek(c['iso_offset']);header=iso.read(c['header_bytes_read']);assert H(header)==c['header_sha256']
  _,_,members=parse_metadata(header,c['size'])
  for m in members:
   if m['name'] not in ['mainmenu.fes','mainmenu_demo.fes','attracttitlemovie.fes','attracttitledemo.fes','strings.inf','fontstyle.txt','fe_font_ornate.abc']:continue
   iso.seek(c['iso_offset']+m['offset']);b=iso.read(m['size'])
   path=R/'extracted/jam'/Path(c['container']).stem/m['name']
   if path.exists():assert path.read_bytes()==b
   s='' if m['name'].endswith('.abc') else b.decode('utf-16' if b.startswith(b'\xff\xfe') else 'latin1')
   needles=['IDS_MAIN_MENU_TITLE','IDS_ATTRACT_BUTTON','STYLE_TITLE','FONT_ORNATE']
   snippets=[]
   for n in needles:
    idx=s.find(n)
    if idx>=0:
     bb=n.encode('utf-16-le' if b.startswith(b'\xff\xfe') else 'ascii')
     snippets.append(dict(needle=n,byte_offset=b.find(bb),context=s[max(0,idx-30):idx+160]))
   rec=dict(container=c['container'],member=m['name'],iso_offset=c['iso_offset']+m['offset'],size=len(b),sha256=H(b),extracted_path=str(path.relative_to(R)),snippets=snippets)
   if m['name'].endswith('.fes'):
    rec.update(screen=re.search(r'<SCREEN[^>]+>',s).group(),video_tags=re.findall(r'<VIDEO[^>]+>',s),textures=sorted(set(re.findall(r'texture="([^"]+)"',s))))
   files.append(rec)
 for t in T:
  if t['name'] not in ['load_back','fe_font_ornate','fe_rice_paper1','fe_rice_paper2','fe_rice_paper3','fe_rice_paper4','fe_bg_swirl_1','fe_bg_swirl_2']:continue
  a=A[t['asset_index']];iso.seek(a['iso_offset']);b=iso.read(a['size']);assert H(b)==a['sha256']
  o=t['struct_offset'];assert H(b[o:o+t['struct_size']])==t['struct_sha256']
  png=R/'work/graphics_text_population_002'/t['png'];im=Image.open(png).convert('RGBA');assert H(im.tobytes())==t['rgba_sha256']
  tex.append(dict(asset=a,texture=t,png=str(png.relative_to(R)),png_sha256=H(png.read_bytes()),absolute_struct_iso_offset=a['iso_offset']+o))
out=dict(source_iso_sha256_inherited=S['source']['sha256_before'],verification='Original relevant JAM headers, selected members, texture dictionary and struct bytes reread; extracted files and decoded RGBA matched. Full ISO hash inherited, not recalculated.',files=files,textures=tex,runtime='Unobserved; no emulator or GUI used; no original or product edits.')
(O/'evidence.json').write_text(json.dumps(out,indent=2,ensure_ascii=False),encoding='utf8')
print('PASS',len(files),'members',len(tex),'texture instances')
