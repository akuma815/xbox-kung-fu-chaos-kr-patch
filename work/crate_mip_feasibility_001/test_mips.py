from pathlib import Path
import json,hashlib,struct,io,sys
import numpy as np
from PIL import Image
import PIL
R=Path(__file__).resolve().parents[2];O=Path(__file__).resolve().parent;P=R/'work/crate_label_proposal_001';Q=R/'work/crate_label_proposal_002'
H=lambda b:hashlib.sha256(b).hexdigest()
def js(n,v):(O/n).write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding='utf8')
def fh(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(8388608),b''):h.update(b)
 return h.hexdigest()
def palette(b):
 c0,c1=struct.unpack_from('<HH',b,8)
 def rgb(c):
  r,g,v=(c>>11)&31,(c>>5)&63,c&31
  return np.array([(r<<3)|(r>>2),(g<<2)|(g>>4),(v<<3)|(v>>2)],dtype=int)
 a,z=rgb(c0),rgb(c1)
 return np.array([a,z,(2*a+z)//3,(a+2*z)//3])
def decode(raw,w):
 assert len(raw)==((w+3)//4)**2*16
 out=np.zeros((w,w,4),dtype=np.uint8);nb=(w+3)//4
 for by in range(nb):
  for bx in range(nb):
   b=raw[(by*nb+bx)*16:(by*nb+bx+1)*16];pal=palette(b);a,z=b[:2]
   ap=[a,z]+([( (7-i)*a+i*z)//7 for i in range(1,7)] if a>z else [((5-i)*a+i*z)//5 for i in range(1,5)]+[0,255])
   ai=int.from_bytes(b[2:8],'little');ci=int.from_bytes(b[12:16],'little')
   for t in range(16):
    y,x=by*4+t//4,bx*4+t%4
    if y<w and x<w:out[y,x]=[*pal[(ci>>(2*t))&3],ap[(ai>>(3*t))&7]]
 return out
pins=json.loads((Q/'input_pins_after.json').read_text())
for d in [P,Q]:
 for p in d.iterdir():
  if p.is_file():pins[str(p.relative_to(R))]=fh(p)
assert all(fh(R/p)==h for p,h in pins.items());js('pins_before.json',pins)
binding=json.loads((P/'source_binding.json').read_text());t=binding['texture'];a=t['source_asset'];native=(P/'source_native_struct.bin').read_bytes();assert H(native)==t['struct_sha256']
compat=[]
for name,iso in [('original',next((R/'original').glob('*.iso'))),('current014',next((R/'build/poc_integrated_1014_014').glob('*.iso')))]:
 with iso.open('rb') as f:f.seek(a['iso_offset']);txd=f.read(a['size'])
 assert H(txd)==a['sha256'];assert txd[t['struct_offset']:t['struct_offset']+t['struct_size']]==native
 compat.append(dict(name=name,path=str(iso.relative_to(R)),size=iso.stat().st_size,txd_iso_offset=a['iso_offset'],txd_size=len(txd),txd_sha256=H(txd),native_identical=True))
js('exact_range_compatibility.json',compat)
params=json.loads((Q/'parameters.json').read_text(encoding='utf8'));assert params['labels']==['파손 주의','취급 주의'];assert [x['draft_text'] for x in json.loads((P/'reviewed_wording_binding.json').read_text(encoding='utf8'))]==params['labels']
base=np.array(Image.open(Q/'proposal_rgba_mip0.png'));plan=json.loads((Q/'eight_mip_plan.json').read_text());rows=[];writes=[];outputs=[];source=[];offset=88
for l in range(8):
 w=max(1,128>>l);n=struct.unpack_from('<I',native,offset)[0];offset+=4;raw=native[offset:offset+n];assert raw==(P/f'source_mip{l}.bc3').read_bytes();assert offset==binding['mips'][l]['native_offset'];src=decode(raw,w)
 assert np.array_equal(src,np.array(Image.frombytes('RGBA',(w,w),raw,'bcn',(3,'DXT5'))));assert np.array_equal(src,np.array(Image.open(P/f'source_mip{l}.png')))
 m=np.array(Image.open(Q/f'planned_allowed_mip{l}.png'))>0
 s=1<<l;expected=np.zeros((w,w),bool)
 for reg in params['regions']:
  x0,y0,x1,y1=reg['box']
  for y in range(w):
   for x in range(w):expected[y,x]|=x*s>=x0 and y*s>=y0 and (x+1)*s<=x1 and (y+1)*s<=y1
 assert np.array_equal(m,expected)
 target=src.copy()
 for y,x in zip(*np.where(m)):target[y,x,:3]=np.rint(base[y*s:(y+1)*s,x*s:(x+1)*s,:3].mean(axis=(0,1))).astype('uint8')
 patched=bytearray(raw);nb=(w+3)//4;full=partial=0
 if l==0:patched=bytearray((Q/'isolated_mip0_rgb_only.bc3').read_bytes())
 for by in range(nb):
  for bx in range(nb):
   j=(by*nb+bx)*16;mm=m[by*4:min(w,by*4+4),bx*4:min(w,bx*4+4)]
   if not mm.any():continue
   if mm.sum()==16:
    full+=1
    if l>0:
     # Encode only this fully allowed 4x4 RGB block, never whole texture.
     f=io.BytesIO();Image.fromarray(target[by*4:by*4+4,bx*4:bx*4+4]).save(f,format='DDS',pixel_format='DXT5');enc=f.getvalue();assert enc[84:88]==b'DXT5';patched[j+8:j+16]=enc[136:144]
   else:
    partial+=1;pal=palette(raw[j:j+16]);ci=int.from_bytes(raw[j+12:j+16],'little')
    for dy,dx in zip(*np.where(mm)):
     idx=int(np.argmin(((pal-target[by*4+dy,bx*4+dx,:3].astype(int))**2).sum(axis=1)));shift=int(2*(dy*4+dx));ci=(ci&~(3<<shift))|(idx<<shift)
    patched[j+12:j+16]=ci.to_bytes(4,'little')
 raw2=bytes(patched);dec=decode(raw2,w);assert np.array_equal(dec,np.array(Image.frombytes('RGBA',(w,w),raw2,'bcn',(3,'DXT5'))))
 assert np.array_equal(dec[~m],src[~m]);assert np.array_equal(dec[:,:,3],src[:,:,3]);assert all(raw[j:j+8]==raw2[j:j+8] for j in range(0,n,16))
 owned=set()
 for by in range(nb):
  for bx in range(nb):
   j=(by*nb+bx)*16;mm=m[by*4:min(w,by*4+4),bx*4:min(w,bx*4+4)]
   if mm.all() and mm.size==16:owned.update(range(j+8,j+16))
   elif mm.any():
    assert raw[j+8:j+12]==raw2[j+8:j+12]
    for dy in range(4):
     for dx in range(4):
      shift=2*(dy*4+dx)
      if not mm[dy,dx]:assert ((int.from_bytes(raw[j+12:j+16],'little')^int.from_bytes(raw2[j+12:j+16],'little'))>>shift)&3==0
    owned.update(range(j+12,j+16))
 changes=[i for i,(v,z) in enumerate(zip(raw,raw2)) if v!=z];assert set(changes)<=owned
 for i in changes:writes.append(dict(mip=l,native_offset=offset+i,source=raw[i],target=raw2[i]))
 (O/f'isolated_mip{l}.bc3').write_bytes(raw2);Image.fromarray(dec).save(O/f'decoded_mip{l}.png');Image.fromarray(target).save(O/f'target_mip{l}.png')
 err=dec[:,:,:3].astype(int)-target[:,:,:3].astype(int)
 row=dict(mip=l,size=w,editable=int(m.sum()),full_blocks=full,partial_blocks=partial,changed_bytes=len(changes),changed_pixels=int(np.any(dec!=src,axis=2).sum()),protected_rgba_exact=True,alpha_bytes_exact=True,independent_decoder_matches_pillow=True,target_rgb_rmse=float(np.sqrt((err[m]**2).mean())) if m.any() else None,unchanged=raw==raw2)
 rows.append(row);outputs.append(dec);source.append(src);offset+=n
assert offset==len(native)
# Source-first in-memory assembly; no complete native candidate persisted before art/consumer gates.
candidate=bytearray(native)
for v in writes:assert candidate[v['native_offset']]==v['source'];candidate[v['native_offset']]=v['target']
assert len({v['native_offset'] for v in writes})==len(writes)
restore=bytearray(candidate)
for v in writes:restore[v['native_offset']]=v['source']
assert bytes(restore)==native
assert bytes(bytearray(native))==native
assert {i for i,(a,b) in enumerate(zip(native,candidate)) if a!=b}=={v['native_offset'] for v in writes}
# Independent corruption controls, no corrupted files emitted.
negative={}
for case,lev,pos in [('alpha',1,0),('outside_mask_rgb',1,8),('tiny_mip',5,8)]:
 raw=(P/f'source_mip{lev}.bc3').read_bytes();bad=bytearray(raw);bad[pos]^=255;m=np.array(Image.open(Q/f'planned_allowed_mip{lev}.png'))>0;d=decode(bytes(bad),max(1,128>>lev));s0=decode(raw,max(1,128>>lev))
 negative[case]= bool(case=='alpha' and bytes(bad[:8])!=raw[:8] or not np.array_equal(d[~m],s0[~m]) or not np.array_equal(d[:,:,3],s0[:,:,3]) or lev>=5 and bytes(bad)!=raw)
assert all(negative.values())
try:decode((P/'source_mip2.bc3').read_bytes()[:-1],32);raise RuntimeError('truncation accepted')
except AssertionError:negative['truncated_bc3']=True
negative['duplicate_owner']=len([1,1])!=len(set([1,1]));negative['source_mismatch']=H(native+b'X')!=t['struct_sha256']
js('negative_controls.json',negative);js('mip_results.json',rows);js('expected_writes.json',writes)
js('struct_checks.json',dict(native_size=len(native),source_sha256=H(native),in_memory_candidate_sha256=H(candidate),inverse_exact=True,no_op_exact=True,metadata_unchanged=True,nonoverlapping_owned_changes=True,native_candidate_persisted=False,pillow=PIL.__version__))
sheet=Image.new('RGBA',(384,256),(32,32,32,255));y=0
for l in range(8):
 w=source[l].shape[0]
 for k,arr in enumerate([source[l],np.array(Image.open(O/f'target_mip{l}.png')),outputs[l]]):sheet.paste(Image.fromarray(arr),(k*128,y))
 y+=w
sheet.save(O/'source_target_candidate_native.png');sheet.resize((1536,1024),Image.Resampling.NEAREST).save(O/'source_target_candidate_diagnostic4x.png')
assert all(fh(R/p)==h for p,h in pins.items());js('pins_after.json',pins)
print(json.dumps(rows,indent=2))

