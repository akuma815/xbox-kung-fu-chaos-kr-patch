import sys,json
sys.dont_write_bytecode=True
import pipeline as p
import numpy as np
from PIL import Image
s=json.loads((p.O/'selection.json').read_text('utf8'))
for n,r in s['assets'].items():
 a=np.array(Image.open(p.R/r['path']));b=np.array(Image.open(p.O/'candidate_003'/(n+'_native.png')));lost=(a[:,:,3]>0)&(b[:,:,3]==0);spill=(a[:,:,3]==0)&(b[:,:,3]>0);print(n,'lost',int(lost.sum()),'max lost',int(a[:,:,3][lost].max()) if lost.any() else 0,'spill',int(spill.sum()),'bboxes',Image.fromarray(a[:,:,3]).getbbox(),Image.fromarray(b[:,:,3]).getbbox())
