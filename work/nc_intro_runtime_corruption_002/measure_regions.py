import pathlib,sys,json
P=pathlib.Path(r'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos');O=P/'work/nc_intro_runtime_corruption_002';sys.path.insert(0,str(P/'work/local_asr_tooling_001/venv/Lib/site-packages'))
import numpy as np
from PIL import Image
r=np.array(Image.open(O/'runtime_normalized.png')).astype(float);c=np.array(Image.open(O/'offline_candidate_nearest.png')).astype(float);s=np.array(Image.open(O/'offline_source_nearest.png')).astype(float)
e=np.mean(abs(r-c),axis=2)
print('row errors, missing white pixels:')
for y in range(278,330):
 print(y,round(e[y].mean(),1),int(((c[y].min(axis=1)>180)&(r[y].max(axis=1)<150)).sum()))
print('8 pixel tiles >MAE30 y280:328')
for y in range(280,328,8):
 print(y,[(x,round(e[y:y+8,x:x+8].mean(),1)) for x in range(64,576,8) if e[y:y+8,x:x+8].mean()>30])
Image.fromarray(np.clip(e*4,0,255).astype('uint8')).save(O/'difference_magnitude.png')
# Enlargements retain data, no generated repair.
Image.open(O/'runtime_normalized.png').crop((64,272,576,336)).resize((1024,128),Image.Resampling.NEAREST).save(O/'runtime_caption_detail.png')
Image.open(O/'offline_candidate_nearest.png').crop((64,272,576,336)).resize((1024,128),Image.Resampling.NEAREST).save(O/'offline_caption_detail.png')
