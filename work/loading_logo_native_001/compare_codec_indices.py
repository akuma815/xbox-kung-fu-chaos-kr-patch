from pathlib import Path
import struct,json,hashlib
from PIL import Image
R=Path(__file__).resolve().parents[2];O=Path(__file__).resolve().parent
src=O/'candidate_002';out=O/'codec_comparison_001';out.mkdir(exist_ok=False)
comp=Image.open(src/'candidate_protected_composite_256.png').convert('RGBA')
native=(src/'load_back.bc3').read_bytes();new=bytearray(native)
plan=json.loads((R/'work/loading_logo_patch_001/source_and_roundtrip.json').read_text())
for n in plan['block_plan']['allowed_block_indices']:
 raw=native[n*16:(n+1)*16]
 # Decode each palette entry through the same fixed format; indices 0,1,2,3 repeat.
 palette_raw=raw[:12]+bytes([0xe4]*4)
 pal=list(Image.frombytes('RGBA',(4,4),palette_raw,'bcn',(3,'DXT5')).getdata())[:4]
 x=n%64*4;y=n//64*4;bits=0
 for j in range(16):
  c=comp.getpixel((x+j%4,y+j//4))
  k=min(range(4),key=lambda k:sum((c[i]-pal[k][i])**2 for i in range(3)))
  bits|=k<<(2*j)
 new[n*16+12:n*16+16]=struct.pack('<I',bits)
decoded=Image.frombytes('RGBA',(256,256),bytes(new),'bcn',(3,'DXT5'));decoded.save(out/'nearest_indices_native_256.png')
(out/'nearest_indices.bc3').write_bytes(new)
err=[abs(a-b) for a,b in zip(comp.convert('RGB').tobytes(),decoded.convert('RGB').tobytes())]
report={'method':'Keep Pillow color endpoints; choose minimum squared RGB decoded-palette error index per pixel. Alpha and protected blocks unchanged.','all_rgb_mae':sum(err)/len(err),'all_rgb_rmse':(sum(e*e for e in err)/len(err))**.5,'max_rgb_error':max(err),'changed_native_bytes':sum(a!=b for a,b in zip(native,new)),'payload_sha256':hashlib.sha256(new).hexdigest(),'selection':'Technical experiment only; visual review pending; original candidate002 untouched.'}
(out/'report.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))

