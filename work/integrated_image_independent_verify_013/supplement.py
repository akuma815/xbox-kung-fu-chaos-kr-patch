import sys,struct,json
sys.dont_write_bytecode=True
import verify as v
from PIL import Image,ImageDraw
import numpy as np
R,W=v.R,v.W;ck=v.ck
neg={}
def reject(label,fn):
 try:fn()
 except ValueError as e:neg[label]=str(e);return
 raise ValueError('accepted '+label)
def same(a,b,label):ck(np.array_equal(a,b),label)
sheet=Image.new('RGB',(800,360),'#ddd');draw=ImageDraw.Draw(sheet)
for j,fam in enumerate(['simple','ornate']):
 nat=(W/('fe_font_'+fam+'.native')).read_bytes();abc=(W/('fe_font_'+fam+'.abc')).read_bytes();atlas=Image.frombytes('RGBA',(512,2048),nat[116:-12],'bcn',3);rs=[abc[i:i+24] for i in range(28,len(abc),24)];records={int.from_bytes(r[22:],'little'):r for r in rs[1:]};phrase=Image.new('RGBA',(180,36));x=0
 for c in '생명 증가':
  u,t,U,T,left,width,advance,cp=struct.unpack('<4f3hH',records[ord(c)]);tile=atlas.crop((round(u*511),round(t*2047),round(U*511)+1,round(T*2047)+1));phrase.alpha_composite(tile,(x+left,0));x+=left+advance
 draw.text((10,10+j*175),fam+' / actual persisted native + ABC / static only',fill='black');sheet.paste((20,20,20),(10,35+j*175),phrase.getchannel('A').resize((720,144),Image.Resampling.NEAREST))
 # direct property rejection, independent of final-byte equality check
 arr=np.asarray(atlas);mut=arr.copy();mut[0,0,0]^=1;reject(fam+' outside cell sampled RGB mutation',lambda: same(arr[:4,:4],mut[:4,:4],'protected font edge RGB'))
 r=records[0xc99d];bad=bytearray(r);bad[0]^=1;reject(fam+' glyph UV mutation',lambda:ck(bytes(bad)==r,'glyph UV/metric exact'))
sheet.save(W/'actual_persisted_phrase_STATIC_ONLY.png')
for n in ['sci_exit','scics_exit']:
 for mip in range(7):
  im=np.asarray(Image.open(W/(n+f'_mip{mip}_actual.png')).convert('RGBA'));mask=np.asarray(Image.open(R/'work/exit_door_native_001/candidate'/(n+f'_mip{mip}_edit_mask.png')).convert('L'))>0;mut=im.copy();mut[0,0,3]^=1;reject(n+str(mip)+' alpha corruption',lambda:same(im[:,:,3],mut[:,:,3],'alpha exact'))
  if np.any(~mask):
   y,x=np.argwhere(~mask)[0];mut=im.copy();mut[y,x,0]^=1;reject(n+str(mip)+' outside exact mask mutation',lambda:same(im[~mask],mut[~mask],'outside mask exact RGBA'))
a=json.loads((W/'producer_authorization.json').read_bytes());freeze=R/a['freeze_path'];ck(v.fh(freeze)==a['freeze_sha256'],'producer freeze remains');fp=json.loads(freeze.read_bytes());pins={}
for p,val in fp['files'].items():
 file=R/p;h=v.fh(file);ck(h==val['sha256'] and file.stat().st_size==val['bytes'],'producer frozen resource '+p);pins[p]=h
cache=R/'work/exit_cache_baseline_check_001/REPORT.md';ck(v.fh(cache)=='c27368433e4931a1123d78130c75d243251661545dd9939461949335e6c5c89f','cache report pin')
v.put('supplemental.json',dict(negative_controls=neg,producer_files_verified=pins,cache_report_sha256=v.fh(cache),runtime='NOT_RUN',human_art_approval=False))
print('SUPPLEMENT',len(neg),len(pins))
