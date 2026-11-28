import sys,subprocess,json,hashlib
from pathlib import Path
from PIL import Image
O=Path(__file__).resolve().parent;R=O.parents[1]
H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def hashes():return {str(p.relative_to(O)):H(p) for p in O.rglob('*') if p.suffix=='.png' or p.name=='verification.json'}
a=hashes();subprocess.run([sys.executable,'-B',str(O/'render.py')],check=True,stdout=subprocess.DEVNULL);assert hashes()==a
v=json.loads((O/'verification.json').read_text('utf8'));assert len(v['records'])==8
for x in v['records']:
 n=x['name'];assert 'donkey' not in n;src=Image.open(O/'source'/ (n+'.png')).convert('RGBA');out=Image.open(O/x['font']/(n+'_composite.png')).convert('RGBA');layer=Image.open(O/x['font']/(n+'_new.png')).convert('RGBA');rect=x['mask'];assert out.size==src.size==(256,32)
 for y in range(32):
  for xx in range(256):
   if not(rect[0]<=xx<rect[2] and rect[1]<=y<rect[3]):assert out.getpixel((xx,y))==src.getpixel((xx,y)) and layer.getpixel((xx,y))[3]==0
 assert x['raw_phrase']==x['layout_text'] and x['raw_phrase'].count('!')=={'hud_good':1,'hud_amazing':3,'hud_so_boring':1,'hud_you_cool':2}[n]
print('PASS: 8 exact-text font candidates, repeat hashes, decoded protection, no spill, 1/3/1/2 punctuation; runtime NOT_RUN')
