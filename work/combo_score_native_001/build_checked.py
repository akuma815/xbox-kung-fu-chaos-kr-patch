"""Build entry point: input and support/opaque constraints checked before output creation."""
import sys,json,argparse
sys.dont_write_bytecode=True
import numpy as np
import pipeline as p
from PIL import Image
ap=argparse.ArgumentParser();ap.add_argument('--output',required=True);args=ap.parse_args()
selection=json.loads((p.O/'selection.json').read_text('utf8'));plan,products=p.prepare(selection);_,_,_,_,assets=p.baseline()
for n,(raw,prepared,clean,outside,old) in products.items():
 a=assets[n];decoded=np.frombuffer(p.decode_bc3(raw,a['w'],a['h']),np.uint8).reshape(a['h'],a['w'],4)
 p.require(np.array_equal(decoded[:,:,3]>0,prepared[:,:,3]>0),'Alpha support loss or spill')
 p.require(np.all(decoded[:,:,3][prepared[:,:,3]==255]==255),'Opaque input lost')
 p.require(np.array_equal(decoded[outside],old[outside]),'Protected hidden RGBA changed')
p.build(p.O/args.output,selection)
