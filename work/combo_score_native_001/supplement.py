import sys,json,struct,copy
sys.dont_write_bytecode=True
import pipeline as p
import numpy as np
from PIL import Image,ImageDraw
O=p.O;D=O/'candidate_001';sel=json.loads((O/'selection.json').read_text('utf8'));t,j,m,ms,aa=p.baseline();out=(D/'global_en.txd').read_bytes();rows=[];metrics={}
for n,a in aa.items():
 raw=out[a['s']+92:a['e']];p.save(D/(n+'.native'),out[a['s']:a['e']]);native=Image.frombytes('RGBA',(a['w'],a['h']),p.decode_bc3(raw,a['w'],a['h']));art=Image.open(p.R/sel['assets'][n]['path']).convert('RGBA');x=np.array(art);y=np.array(native);prepared,_,_,_=p.art_pixels(art,a);x=prepared
 assert np.array_equal(x[:,:,3]==0,y[:,:,3]==0)
 assert np.all(y[:,:,3][x[:,:,3]==255]==255)
 assert np.all(y[:,:,3][x[:,:,3]==0]==0)
 # independent Pillow DXT5 decoder, including c0<=c1 four-color case
 independent=Image.frombytes('RGBA',native.size,raw,'bcn',(3,'DXT5'));assert np.abs(np.array(independent).astype(int)-y).max()<=1
 metrics[n]={'opaque_exact':True,'support_exact':True,'zero_alpha_exact':True,'four_color_c0_le_c1_blocks':sum(struct.unpack_from('<H',raw,i+8)[0]<=struct.unpack_from('<H',raw,i+10)[0] for i in range(0,len(raw),16))}
 for label,size in sel['assets'][n]['recipe']['views'].items():
  for filt,method in [('BILINEAR',Image.Resampling.BILINEAR),('NEAREST',Image.Resampling.NEAREST)]:
   im=native.resize(tuple(size),method);p.png(D/(n+'_'+label+'_'+filt+'.png'),im)
  if label in ['native','actual','diagnostic75'] or label.startswith('pts') or label=='style3base':rows.append((n,label,size,art,native))
board=Image.new('RGB',(780,40+len(rows)*105),(40,40,40));d=ImageDraw.Draw(board);d.text((8,8),'Selected art / actual persisted BC3 | native, consumer and stress specimens | NOT gameplay',fill='white')
for i,(n,label,size,art,native) in enumerate(rows):
 yy=40+i*105;d.text((8,yy),n+' '+label+' '+str(size),fill='white')
 for k,im in enumerate([art,native]):
  im=im.resize(tuple(size),Image.Resampling.BILINEAR);board.paste(im,(300+k*235,yy+15),im)
p.png(O/'consumer_diagnostics.png',board)
# canonical BC3 witness: c0 <= c1, selector 3 must be 1/3 c0 + 2/3 c1, never black/transparent.
witness=bytes([255,0])+bytes(6)+struct.pack('<HHI',0,65535,0xffffffff)
r=np.frombuffer(p.decode_bc3(witness,4,4),np.uint8).reshape(16,4);assert np.all(r[:,:3]==170) and np.all(r[:,3]==255)
ko=p.natives(t)['hud_ko'];assert t[ko[0]:ko[1]]==out[ko[0]:ko[1]]
p.js(O/'supplemental_checks.json',{'metrics':metrics,'canonical_four_color_witness':True,'KO_native_exact':True,'selection_pins_after_exact':p.check_selection(sel),'all_six_native_files_persisted':True})
