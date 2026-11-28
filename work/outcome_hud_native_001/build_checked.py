"""Create-only verified development build; never emits an ISO."""
import sys,json
sys.dont_write_bytecode=True
import pipeline as p
import numpy as np
from PIL import Image
sel=json.loads((p.O/'selection.json').read_text('utf8'))
plan,products=p.prepare(sel)
for name,(payload,prepared,clean,outside,old) in products.items():
 a=np.frombuffer(p.decode_bc3(payload,prepared.shape[1],prepared.shape[0]),np.uint8).reshape(prepared.shape)
 p.require(np.array_equal(a[:,:,3]>0,prepared[:,:,3]>0),'Nonzero alpha support drift')
 p.require(np.all(a[:,:,3][prepared[:,:,3]==255]==255),'Opaque alpha drift')
 p.require(float(abs(a[:,:,3].astype(float)-prepared[:,:,3]).max())<=24,'Alpha quantization budget')
 p.require(np.array_equal(a[outside],old[outside]),'Protected RGBA')
p.build(p.O/sys.argv[1],sel)

