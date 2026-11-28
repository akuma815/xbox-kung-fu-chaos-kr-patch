from pathlib import Path
import sys, json, hashlib, struct, importlib.util, platform
import numpy as np
from PIL import Image, ImageDraw, ImageFont, __version__ as PIL_VERSION
from fontTools.ttLib import TTFont
R=Path(__file__).resolve().parents[2]; O=Path(__file__).resolve().parent
B=R/'work/sunscreen_label_boundary_002'
H=lambda b:hashlib.sha256(b).hexdigest()
def load(p): return json.loads(p.read_text(encoding='utf8'))
def save(name,obj): (O/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding='utf8')
def png(name,a): Image.fromarray(a).save(O/name)
def maskpng(name,a): png(name,(a*255).astype('uint8'))
e=load(R/'work/sunscreen_label_proposal_001/evidence.json'); be=load(B/'experiment_evidence.json')
pins=load(B/'evidence.json')['input_pins'].copy()
for p in B.iterdir():
 if p.is_file(): pins[str(p.relative_to(R))]=H(p.read_bytes())
assert all(H((R/p).read_bytes())==h for p,h in pins.items())
draft=R/'workspace/graphics/translated/sunscreen_compact_wording_001.json'
assert H(draft.read_bytes())=='4f40a551cb79d10698e53cc43145c5c24cac6bf964c3d09167c229a4be042e6d'
codecpath=R/'work/loading_logo_native_001/opaque_bc3_v1.py'
spec=importlib.util.spec_from_file_location('codec',codecpath); codec=importlib.util.module_from_spec(spec);spec.loader.exec_module(codec)
def oracle(data,w,h):
 # Pillow bcn decoder requires physical block dimensions, then logical crop.
 pw=max(4,w); ph=max(4,h)
 return np.array(Image.frombytes('RGBA',(pw,ph),data,'bcn',3).crop((0,0,w,h)))
def independent(data,w,h):
 out=np.zeros((max(4,h),max(4,w),4),dtype='uint8'); bw=max(1,(w+3)//4)
 for n in range(len(data)//16):
  b=data[n*16:n*16+16]; a0,a1=b[:2]; ab=int.from_bytes(b[2:8],'little'); c0,c1,cb=struct.unpack_from('<HHI',b,8)
  def rgb(q):
   r=q>>11;g=(q>>5)&63;v=q&31
   return np.array([(r<<3)|(r>>2),(g<<2)|(g>>4),(v<<3)|(v>>2)])
  p,q=rgb(c0),rgb(c1);pal=[p,q,(2*p+q)//3,(p+2*q)//3]
  aa=[a0,a1]+([((7-i)*a0+i*a1)//7 for i in range(1,7)] if a0>a1 else [((5-i)*a0+i*a1)//5 for i in range(1,5)]+[0,255])
  x=(n%bw)*4;y=(n//bw)*4
  for k in range(16):out[y+k//4,x+k%4]=[*pal[(cb>>(2*k))&3],aa[(ab>>(3*k))&7]]
 return out[:h,:w]
unit=e['authored_entries'][0]; base=unit['source_asset']['iso_offset']+unit['native_struct_offset']
source_records=[]; native=None; sources=[]
for key in ['source_iso','current014_iso']:
 p=Path(e[key]); st=p.stat()
 with p.open('rb') as f:
  f.seek(unit['source_asset']['iso_offset']);member=f.read(unit['source_asset']['size'])
  f.seek(base); n=f.read(unit['native_struct_size'])
  assert H(n)==unit['native_struct_sha256']
  assert H(member)==e['source_current014_member_sha256']
  cur=[]
  for m in e['mips']:
   f.seek(m['iso_payload_offset']); data=f.read(m['bytes']); assert H(data)==m['bc3_sha256'];cur.append(data)
 if native is None: native=n;sources=cur
 else: assert n==native and cur==sources
 assert (p.stat().st_size,p.stat().st_mtime_ns)==(st.st_size,st.st_mtime_ns)
 source_records.append(dict(key=key,path=str(p),native_sha256=H(n),member_sha256=H(member),size=st.st_size,mtime_ns=st.st_mtime_ns,whole_iso_hash_recomputed=False))
# Independently read length fields and verify all byte extents exhaust native.
header=bytes.fromhex(e['native_header_hex']);assert native[:len(header)]==header
cursor=len(header); ranges=[]
for m in e['mips']:
 length=struct.unpack_from('<I',native,cursor)[0]; assert length==m['bytes']
 assert cursor+4==m['iso_payload_offset']-base
 ranges.append([cursor+4,cursor+4+length]);cursor+=4+length
assert cursor==len(native)
src=oracle(sources[0],64,128)
assert H(src.tobytes())==e['mips'][0]['rgba_sha256']
assert np.array_equal(src,np.array(Image.open(R/'work/sunscreen_label_candidate_001/source_native.png').convert('RGBA')))
mask=np.zeros((128,64),bool);mask[75:85,13:48]=True;mask[86:98,18:48]=True;mask[85,18:46]=True
assert mask.sum()==738 and np.array_equal(mask,np.array(Image.open(B/'experiment_domain_738.png'))>0)
donors=np.zeros_like(mask)
for y,x in zip(*np.where(mask)):
 for yy,xx in [(y-1,x),(y+1,x),(y,x-1),(y,x+1)]:
  if not mask[yy,xx]:donors[yy,xx]=True
assert donors.sum()==116 and np.array_equal(donors,np.array(Image.open(B/'experiment_donors_116.png'))>0)
assert [{'x':int(x),'y':int(y),'rgba':src[y,x].tolist()} for y,x in zip(*np.where(donors))]==be['donor_samples']
# Recreate the harmonic reference independently without executing earlier writers.
pts=list(zip(*np.where(mask)));ids={p:i for i,p in enumerate(pts)};A=np.eye(len(pts))*4;rhs=np.zeros((len(pts),3))
for i,(y,x) in enumerate(pts):
 for q in [(y-1,x),(y+1,x),(y,x-1),(y,x+1)]:
  if q in ids:A[i,ids[q]]-=1
  else:rhs[i]+=src[q][:3]
v=np.linalg.solve(A,rhs);clean=src.copy();clean[mask,:3]=np.floor(v+.5).astype('uint8')
assert np.array_equal(clean,np.array(Image.open(B/'UNAPPROVED_SYNTHETIC_REFERENCE.png').convert('RGBA')))
fp=R.parents[1]/'Font/Galmuri7.ttf';assert H(fp.read_bytes())==be['font_sha256']
tt=TTFont(fp);cmap=tt.getBestCmap(); font=ImageFont.truetype(str(fp),8)
ink=np.zeros_like(mask);glyphs=[]
for phrase,x,y in [('선크림',21,76),('지수',31,88)]:
 for c in phrase:
  assert ord(c) in cmap and cmap[ord(c)]!='.notdef'
  im=Image.new('1',(64,128));ImageDraw.Draw(im).text((x,y),c,font=font,fill=1)
  gm=np.array(im,dtype=bool);assert gm.any() and not (gm&~mask).any()
  glyphs.append(dict(character=c,codepoint=ord(c),glyph=cmap[ord(c)],origin=[x,y],bbox=im.getbbox(),pixels=int(gm.sum())))
  ink|=gm;x+=int(font.getlength(c))
assert np.array_equal(ink,np.array(Image.open(B/'complete_korean_ink_mask.png'))>0)
proposal=clean.copy();proposal[ink,:3]=[255,251,239]
assert np.array_equal(proposal,np.array(Image.open(B/'UNAPPROVED_KOREAN_PNG_PROPOSAL.png').convert('RGBA')))
assert int(np.any(proposal!=src,axis=2).sum())==734
assert np.array_equal(proposal[~mask],src[~mask]) and np.array_equal(proposal[:,:,3],src[:,:,3])
names={str(i):tt['name'].getDebugName(i) for i in [0,1,2,3,5,8,9,11,13,14]}
save('independent_png_review.json',dict(source_checks=source_records,input_pins=pins,domain=738,donors=116,changed_pixels=734,exterior_changes=0,alpha_changes=0,source_digit_exact=True,sun_exact=True,harmonic_residual=float(np.max(np.abs(A@v-rhs))),reference_rgba_sha256=H(clean.tobytes()),proposal_rgba_sha256=H(proposal.tobytes()),font_path=str(fp),font_sha256=H(fp.read_bytes()),font_metadata=names,glyphs=glyphs,mixed_layout=[26,10],draft_sha256=H(draft.read_bytes())))
def encode_constrained(data,target,editable):
 h,w=editable.shape; out=bytearray(data); records=[]
 for y in range(0,h,4):
  for x in range(0,w,4):
   region=editable[y:y+4,x:x+4];count=int(region.sum())
   if not count:continue
   assert region.shape==(4,4)
   n=(y//4)*max(1,(w+3)//4)+x//4;start=n*16;old=data[start:start+16]; p=target[y:y+4,x:x+4,:3].reshape(16,3).astype(int)
   if count==16:
    block=old[:8]+codec.encode_block(p,old)[8:];policy='all RGB pixels editable; original alpha bytes'
   else:
    a,b,ix=struct.unpack_from('<HHI',old,8);pal=codec.palette(a,b)
    for k in np.flatnonzero(region.ravel()):
     best=int(((pal-p[k])**2).sum(axis=1).argmin());ix=(ix&~(3<<(2*int(k))))|(best<<(2*int(k)))
    block=old[:12]+struct.pack('<I',ix);policy='original alpha/endpoints/protected RGB selectors exact'
   out[start:start+16]=block
   records.append(dict(block=n,x=x,y=y,editable_pixels=count,policy=policy,old_hex=old.hex(),new_hex=block.hex()))
 return bytes(out),records
def downsample(a,w,h):return np.array(Image.fromarray(a).resize((w,h),Image.Resampling.BOX))
digit=np.zeros_like(mask);digit[88:98,49:57]=True
sun=np.zeros_like(mask);sun[:75]=True
matrix=[];controls=[];all_records=[]
for level,m in enumerate(e['mips']):
 w,h=m['size']; data=sources[level]; source=oracle(data,w,h);refdec=independent(data,w,h)
 assert H(source.tobytes())==m['rgba_sha256']
 # Complete-footprint rule: no projected source protected sample may be edited.
 scale=2**level; footprints=mask.reshape(h,scale,w,scale)
 safe=footprints.all(axis=(1,3));dp=digit.reshape(h,scale,w,scale).any(axis=(1,3));sp=sun.reshape(h,scale,w,scale).any(axis=(1,3))
 assert not (safe&(dp|sp)).any()
 down=downsample(proposal,w,h);target=source.copy();target[safe,:3]=down[safe,:3]
 # The source alpha is the per-mip authority, not a newly filtered alpha.
 target[:,:,3]=source[:,:,3]
 maskpng(f'mip{level}_editable_mask.png',safe);maskpng(f'mip{level}_digit_protection.png',dp);maskpng(f'mip{level}_sun_protection.png',sp)
 png(f'mip{level}_source.png',source);png(f'mip{level}_reference.png',target)
 (O/f'mip{level}_source.bc3').write_bytes(data)
 # Lossless source-first/no-op means retain valid source blocks, not lossy re-encoding.
 noop=bytes(bytearray(data));assert noop==data and np.array_equal(oracle(noop,w,h),source)
 candidate,records=encode_constrained(data,target,safe)
 path=O/f'mip{level}_DIAGNOSTIC_ONLY.bc3';path.write_bytes(candidate);persisted=path.read_bytes();assert persisted==candidate
 decoded=oracle(persisted,w,h); own=independent(persisted,w,h)
 assert np.array_equal(decoded[~safe],source[~safe]) and np.array_equal(decoded[:,:,3],source[:,:,3])
 assert np.array_equal(decoded[dp],source[dp]) and np.array_equal(decoded[sp],source[sp])
 assert np.array_equal(own[~safe],refdec[~safe]) and np.array_equal(own[:,:,3],refdec[:,:,3])
 restored=bytearray(persisted);owned=set()
 for rec in records:
  start=rec['block']*16
  for j,(a,b) in enumerate(zip(bytes.fromhex(rec['old_hex']),bytes.fromhex(rec['new_hex']))):
   if a!=b:
    assert start+j not in owned;owned.add(start+j)
  restored[start:start+16]=bytes.fromhex(rec['old_hex'])
 assert bytes(restored)==data
 assert {i for i,(a,b) in enumerate(zip(data,persisted)) if a!=b}==owned
 png(f'mip{level}_decoded.png',decoded)
 err=np.abs(decoded.astype(int)-target.astype(int));chg=np.any(decoded!=source,axis=2)
 # Bright-source residual is a conservative numeric diagnostic, not OCR.
 oldlight=(source[:,:,0]>=230)&(source[:,:,1]>=215)&(source[:,:,2]>=165)
 desiredlight=(target[:,:,0]>=230)&(target[:,:,1]>=215)&(target[:,:,2]>=165)
 outlight=(decoded[:,:,0]>=230)&(decoded[:,:,1]>=215)&(decoded[:,:,2]>=165)
 oldbright=oldlight&safe&~desiredlight
 brightres=oldbright&outlight
 pg=(downsample((ink*255).astype('uint8'),w,h)>0)&safe
 lost=pg&((target[:,:,:3].astype(int)-decoded[:,:,:3].astype(int)).mean(axis=2)>20)
 info=dict(level=level,size=[w,h],bytes=len(data),editable_pixels=int(safe.sum()),source_bc3_sha256=H(data),candidate_bc3_sha256=H(persisted),source_rgba_sha256=H(source.tobytes()),reference_rgba_sha256=H(target.tobytes()),decoded_rgba_sha256=H(decoded.tobytes()),changed_rgba_pixels=int(chg.sum()),outside_mask_changes=int(chg[~safe].sum()),alpha_changes=int((decoded[:,:,3]!=source[:,:,3]).sum()),digit_changes=int(chg[dp].sum()),motif_changes=int(chg[sp].sum()),downsample_unconstrained_digit_differences=int(np.any(down!=source,axis=2)[dp].sum()),reference_digit_changes=int(np.any(target!=source,axis=2)[dp].sum()),editable_rgb_mae=float(err[safe,:3].mean()) if safe.any() else 0,editable_rgb_max_error=int(err[safe,:3].max()) if safe.any() else 0,source_oracle_max_difference=int(np.abs(source.astype(int)-refdec.astype(int)).max()),candidate_oracle_max_difference=int(np.abs(decoded.astype(int)-own.astype(int)).max()),full_blocks=sum(q['editable_pixels']==16 for q in records),partial_blocks=sum(q['editable_pixels']<16 for q in records),source_bright_cleanup_pixels=int(oldbright.sum()),retained_bright_cleanup_pixels=int(brightres.sum()),projected_ink_samples=int(pg.sum()),ink_samples_mean_brightness_loss_gt20=int(lost.sum()),noop_byte_exact=True,inverse_byte_exact=True,write_ownership_exact=True,lower_status='not a complete translation reference; source text contributions outside safe footprint retained' if level else 'native-size bounded candidate',candidate_status='DIAGNOSTIC_ONLY_NOT_NATIVE_NOT_SELECTED')
 matrix.append(info);all_records.append(dict(level=level,writers=records))
 # Negative controls: corrupt protected color and protected alpha independently.
 for name in ['protected_color_endpoints','protected_alpha_endpoints']:
  bad=bytearray(candidate)
  if name=='protected_color_endpoints': bad[8:16]=bytes(8)
  else: bad[:8]=bytes(8)
  baddec=oracle(bytes(bad),w,h)
  detected=not np.array_equal(baddec[~safe],source[~safe])
  assert detected
  controls.append(dict(level=level,control=name,detected=detected))
save('mip_result_matrix.json',matrix);save('write_ownership_inverse.json',all_records);save('negative_controls.json',controls)
# Verify source native reassembly and full byte ownership in memory. Do not emit changed native.
noop_native=bytearray(header)
for data in sources:noop_native.extend(struct.pack('<I',len(data))+data)
assert bytes(noop_native)==native
assert all(H((R/p).read_bytes())==h for p,h in pins.items())
save('experiment_evidence.json',dict(status='BOUNDED_BC3_DIAGNOSTICS_ONLY_REVIEW_REQUIRED',source_checks=source_records,native_sha256=H(native),native_header_hex=header.hex(),native_length=len(native),native_ranges=ranges,native_noop_reassembly_exact=True,source_first=True,product_selected=False,complete_modified_native_emitted=False,container_or_iso_written=False,runtime=False,human_final_approval=False,domain=738,donors=116,png_changed_pixels=734,codec_sha256=H(codecpath.read_bytes()),versions=dict(python=platform.python_version(),numpy=np.__version__,Pillow=PIL_VERSION),mip_reference_policy='At each mip: immutable source decoded RGBA outside complete all-editable mip0 box footprints; BOX-filtered PNG RGB inside; alpha always source. Original digit and motif protected by any-overlap footprint. Masks never widened.',matrix=matrix,all_prior_pins_unchanged=True))
sheet=Image.new('RGB',(64*8*4,128*8+25),'#202020');dr=ImageDraw.Draw(sheet)
for i,(name,a) in enumerate([('SOURCE',src),('PNG TARGET',proposal),('BC3 DECODED',np.array(Image.open(O/'mip0_decoded.png'))),('ERROR x4',np.minimum(np.abs(np.array(Image.open(O/'mip0_decoded.png')).astype(int)-proposal.astype(int))*4,255).astype('uint8'))]):
 sheet.paste(Image.fromarray(a).convert('RGB').resize((512,1024),Image.Resampling.NEAREST),(i*512,25));dr.text((i*512+5,5),name,fill='white')
sheet.save(O/'mip0_comparison_8x.png')
sheet=Image.new('RGB',(800,7*285),'#202020');dr=ImageDraw.Draw(sheet)
for l in range(7):
 for i,role in enumerate(['source','reference','decoded']):
  original=Image.open(O/f'mip{l}_{role}.png').convert('RGB');fac=256//original.height;im=original.resize((original.width*fac,original.height*fac),Image.Resampling.NEAREST)
  x=i*265;y=l*285+25;sheet.paste(im,(x,y));sheet.paste(original,(x+140,y));dr.text((x,y-20),f'MIP {l} {role}: zoom / native',fill='white')
sheet.save(O/'mip_comparisons.png')
dec0=np.array(Image.open(O/'mip0_decoded.png')); cream=np.array([255,251,239])
foreground=((dec0[:,:,:3].astype(int)-cream)**2).sum(axis=2)<((dec0[:,:,:3].astype(int)-clean[:,:,:3])**2).sum(axis=2)
save('glyph_contrast_check.json',dict(method='nearest RGB squared distance to cream text vs the per-pixel harmonic background; a diagnostic, not perceptual/OCR proof',expected_ink=99,lost_ink=int((ink&~foreground).sum()),extra_ink_inside_domain=int((foreground&mask&~ink).sum()),max_ink_rgb_error=int(np.abs(dec0[ink,:3].astype(int)-cream).max()),mean_ink_rgb_error=float(np.abs(dec0[ink,:3].astype(int)-cream).mean())))
oldbright=(src[:,:,0]>=230)&(src[:,:,1]>=215)&(src[:,:,2]>=165)&mask
support=[]
for l in range(7):
 w,h=e['mips'][l]['size'];s=2**l;safe=np.array(Image.open(O/f'mip{l}_editable_mask.png'))>0
 op=oldbright.reshape(h,s,w,s).any(axis=(1,3));ip=ink.reshape(h,s,w,s).any(axis=(1,3))
 support.append(dict(level=l,old_bright_support_outside_safe=int((op&~safe).sum()),glyph_support_outside_safe=int((ip&~safe).sum())))
save('projected_support_limits.json',support)
save('artifact_manifest.json',{p.name:H(p.read_bytes()) for p in O.iterdir() if p.is_file() and p.name not in ['artifact_manifest.json','run_stdout.json']})
print(json.dumps(matrix,indent=2))
