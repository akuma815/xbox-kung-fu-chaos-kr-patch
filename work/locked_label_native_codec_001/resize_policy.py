"""Explicit deterministic canvas conversion policies, no creative editing."""
import numpy as np
from PIL import Image
from alpha_bc3 import require,resize_native
STRICT='strict_4_to_1_v1'
CONTAIN='contain_3_to_1_center_96x32_v1'

def convert_canvas(image,*,policy=STRICT,alpha_mode='straight'):
 require(alpha_mode=='straight' and image.mode=='RGBA','Straight RGBA required')
 if policy==STRICT:return resize_native(image,alpha_mode=alpha_mode)
 require(policy==CONTAIN,'Unknown layout policy')
 require(image.width>0 and image.height>0 and image.width==3*image.height,'Contain policy accepts exact 3:1 full canvas only')
 # Uniform full-canvas resizing. No crop, alpha bounding box, threshold or art repair.
 if image.size==(96,32):resized=image.copy()
 else:
  a=np.array(image,dtype=np.float64);alpha=a[:,:,3]/255.;premul=a[:,:,:3]*alpha[:,:,None]
  planes=[premul[:,:,i] for i in range(3)]+[a[:,:,3]]
  r=np.stack([np.asarray(Image.fromarray(p.astype(np.float32)).resize((96,32),Image.Resampling.LANCZOS)) for p in planes],axis=2).astype(np.float64)
  al=np.clip(r[:,:,3],0,255);rgb=np.zeros_like(r[:,:,:3]);np.divide(r[:,:,:3]*255,al[:,:,None],out=rgb,where=al[:,:,None]>1e-8)
  resized=Image.fromarray(np.floor(np.clip(np.dstack([rgb,al]),0,255)+.5).astype(np.uint8),'RGBA')
 out=Image.new('RGBA',(128,32),(0,0,0,0));out.paste(resized,(16,0));return out

def prepare_artwork_canvas(image,source_payload,*,policy=STRICT,alpha_mode='straight'):
 """Check ALL transformed pixels for alpha spill BEFORE restoring protected source."""
 from alpha_bc3 import source_pixels, H
 converted=convert_canvas(image,policy=policy,alpha_mode=alpha_mode)
 a=np.array(converted);outside=np.ones((32,128),dtype=bool);outside[4:28,12:116]=False
 require(not np.any(a[:,:,3][outside]),'Artwork alpha spills outside adopted envelope; cropping/restoration forbidden')
 # Only after rejecting all visible spill, retain exact protected original RGBA.
 src=np.array(source_pixels(source_payload));a[outside]=src[outside]
 native=Image.fromarray(a,'RGBA')
 return native,{'layout_policy':policy,'alpha_mode':alpha_mode,'source_dimensions':list(image.size),'converted_dimensions':[128,32],'full_converted_rgba_sha256':H(converted.tobytes()),'native_composed_rgba_sha256':H(native.tobytes()),'pre_restoration_alpha_spill_count':0,'editable_envelope':[12,4,116,28]}
