import sys,json
sys.dont_write_bytecode=True
import pipeline as p
from PIL import Image,ImageDraw
D=p.O/'candidate_001'
# All target images copied at actual native dimensions, only alpha-composited.
sheet=Image.new('RGB',(1040,1100),(48,48,48));draw=ImageDraw.Draw(sheet)
for row,name in enumerate(p.N):
 for col,bg in enumerate(['dark','light']):
  im=Image.open(D/(name+'_source_art_native_'+bg+'.png'));sheet.paste(im,(col*520,row*220+24));draw.text((col*520+4,row*220+4),name+' / '+bg+' / source, art, BC3',fill=(255,255,255))
p.png(D/'all_native_comparisons.png',sheet)
preview=Image.new('RGB',(256,220),(24,24,24));draw=ImageDraw.Draw(preview);draw.text((5,6),'Native texture preview / not gameplay',fill=(220,220,220))
for i,name in enumerate(['hud_lights','hud_camera','hud_action']):
 im=Image.open(D/(name+'_native.png'));p.require(im.size==(256,64) and im.mode=='RGBA','Native preview input');preview.paste(Image.alpha_composite(Image.new('RGBA',im.size,(24,24,24,255)),im).convert('RGB'),(0,28+i*64))
p.png(D/'lights_camera_action_native_preview.png',preview)
p.js(D/'preview_provenance.json',{'preview':'lights_camera_action_native_preview.png','sha256':p.H((D/'lights_camera_action_native_preview.png').read_bytes()),'composition':'Three actual BC3-decoded 256x64 PNGs alpha-composited on RGB24 at y28,92,156. No resizing, glyph rendering or artwork edits. Header says Native texture preview / not gameplay.','inputs':{name:p.H((D/(name+'_native.png')).read_bytes()) for name in ['hud_lights','hud_camera','hud_action']},'not_gameplay':True})
print('Previews ready')
