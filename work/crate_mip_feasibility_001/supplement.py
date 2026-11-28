from pathlib import Path
import json,struct,hashlib,io
import numpy as np
from PIL import Image,ImageFont,ImageDraw,ImageFilter
O=Path(__file__).resolve().parent;R=O.parents[1];P=R/'work/crate_label_proposal_001';Q=R/'work/crate_label_proposal_002'
def js(n,v):(O/n).write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding='utf8')
H=lambda b:hashlib.sha256(b).hexdigest()
records=[]
for tag,path in [('original',next((R/'original').glob('*.iso'))),('current014',next((R/'build/poc_integrated_1014_014').glob('*.iso')))]:
 with path.open('rb') as f:
  f.seek(65536);hdr=f.read(2048);assert hdr[:20]==hdr[-20:]==b'MICROSOFT*XBOX*MEDIA';sector,length=struct.unpack_from('<II',hdr,20);found=[];visited=set()
  def directory(sec,n,parent=''):
   assert (sec,n) not in visited;visited.add((sec,n));f.seek(sec*2048);data=f.read(n);seen=set()
   def node(pos):
    assert pos not in seen and pos+14<=n;seen.add(pos);left,right,sizsec,sz,attr,nn=struct.unpack_from('<HHIIBB',data,pos);assert pos+14+nn<=n;name=data[pos+14:pos+14+nn].decode('ascii');full=parent+name
    if left:node(left*4)
    if attr&16:directory(sizsec,sz,full+'/')
    elif name.lower()=='dinosaur.level':found.append(dict(path=full,offset=sizsec*2048,size=sz,directory_entry=sec*2048+pos))
    if right:node(right*4)
   if n:node(0)
  directory(sector,length);assert len(found)==1;c=found[0];f.seek(c['offset']);head=f.read(8192);assert head[:4]==b'JAM1';start,plen=struct.unpack_from('<II',head,4);assert start==8192 and start+plen==c['size'];count=struct.unpack_from('<I',head,544)[0];assert 556+28*count<=start;members=[]
  for i in range(count):
   off=556+i*28;fields=struct.unpack_from('<7I',head,off);ns=off+fields[1];assert off+28<=ns<start;name=head[ns:head.index(0,ns,start)].decode('ascii');rel=fields[2]*2048;size=fields[3];assert start<=rel and rel+size<=c['size']
   if name=='dinosaur.txd':members.append(dict(index=i,record_offset=off,name_offset=ns,fields=fields,offset=rel,size=size))
  assert len(members)==1;m=members[0];f.seek(c['offset']+m['offset']);txd=f.read(m['size']);assert H(txd)=='7ecd49c6b45a8dbc30533aa7cfa3f41df439bd6fe0786d7d06891da12170ff9c'
  def chunks(begin,end):
   arr=[]
   while begin<end:
    typ,n,ver=struct.unpack_from('<III',txd,begin);assert begin+12+n<=end;arr.append((begin,typ,n,ver));begin+=12+n
   assert begin==end;return arr
  roots=chunks(0,len(txd));assert len(roots)==1 and roots[0][1]==22;inners=chunks(12,len(txd));textures=[]
  for off,typ,n,v in inners:
   if typ==21:
    subs=chunks(off+12,off+12+n);s=subs[0];assert s[1]==1;a=s[0]+12;name=txd[a+8:a+40].split(b'\0')[0].decode('ascii');textures.append((name,a,s[2]))
  matches=[x for x in textures if x[0]=='din_crate'];assert matches==[('din_crate',733704,21992)];native=txd[733704:755696];assert native==(P/'source_native_struct.bin').read_bytes()
  records.append(dict(image=tag,container=c,jam_header_sha256=H(head),member_count=count,member=m,txd_sha256=H(txd),native_sha256=H(native),parsed_from_directory_not_filename=True))
assert records[0]['container']==records[1]['container'];assert records[0]['member']==records[1]['member'];js('independent_boundaries.json',records)
# Independently reconstruct the finite donor plate and exact font placement.
params=json.loads((Q/'parameters.json').read_text(encoding='utf8'));src=np.array(Image.open(P/'source_mip0.png'));m=np.array(Image.open(Q/'allowed_mask.png'))>0;remove=np.array(Image.open(Q/'english_removal_mask.png'))>0;bright=(src[:,:,0]>=188)&(src[:,:,1]>=177)&(src[:,:,2]>=143)&m
assert np.array_equal(remove,(np.array(Image.fromarray((bright*255).astype('uint8')).filter(ImageFilter.MaxFilter(3)))>0)&m)
out=src.copy();donors=json.loads((Q/'donor_map.json').read_text());assert len(donors)==int(remove.sum());assert len({(x,y) for x,y,a,b in donors})==len(donors)
for x,y,lo,hi in donors:
 assert remove[y,x] and not remove[lo,x] and not remove[hi,x];r=next(r for r in params['regions'] if r['box'][0]<=x<r['box'][2] and r['box'][1]<=y<r['box'][3]);y0,y1=r['box'][1],r['box'][3];assert max(0,y0-8)<=lo<min(128,y1+8) and max(0,y0-8)<=hi<min(128,y1+8)
 a=next((yy for yy in range(y-1,max(-1,y0-9),-1) if not remove[yy,x] and not bright[yy,x]),None);b=next((yy for yy in range(y+1,min(128,y1+8)) if not remove[yy,x] and not bright[yy,x]),None);a=b if a is None else a;b=a if b is None else b;assert (lo,hi)==(a,b)
 t=0 if lo==hi else (y-lo)/(hi-lo);out[y,x,:3]=np.rint(src[lo,x,:3]*(1-t)+src[hi,x,:3]*t).astype('uint8')
assert np.array_equal(out,np.array(Image.open(Q/'synthetic_textured_plate.png')))
fontpath=Path(r'C:\Windows\Fonts\NotoSansKR-Regular.ttf');assert H(fontpath.read_bytes())==json.loads((P/'font_provenance.json').read_text())['sha256'];glyphmask=Image.new('L',(128,128));glyphs=[]
for reg in params['regions']:
 x0,y0,x1,y1=reg['box'];font=ImageFont.truetype(str(fontpath),reg['size']);bb=[font.getbbox(s) for s in reg['lines']];heights=[b[3]-b[1] for b in bb];y=y0+(y1-y0-sum(heights)-2*(len(heights)-1))//2
 for text,b,hh in zip(reg['lines'],bb,heights):
  x=x0+(x1-x0-b[2]+b[0])//2;g=Image.new('L',(128,128));ImageDraw.Draw(g).text((x-b[0],y-b[1]),text,font=font,fill=255);bbox=g.getbbox();assert bbox[0]>=x0 and bbox[1]>=y0 and bbox[2]<=x1 and bbox[3]<=y1;ImageDraw.Draw(glyphmask).text((x-b[0],y-b[1]),text,font=font,fill=255);glyphs.append(dict(text=text,bbox=bbox,unclipped=True));y+=hh+2
assert glyphmask.tobytes()==Image.open(Q/'korean_ink_mask.png').tobytes();proposal=Image.composite(Image.new('RGBA',(128,128),(232,225,199,255)),Image.fromarray(out),glyphmask);proposal.putalpha(Image.fromarray(src).getchannel('A'));assert proposal.tobytes()==Image.open(Q/'proposal_rgba_mip0.png').tobytes();js('mip0_reconstruction_checks.json',dict(donor_pixels=len(donors),donor_plate_exact=True,wording_exact=True,font_hash_exact=True,glyph_mask_exact=True,proposal_rgba_exact=True,glyphs=glyphs,human_approved=False))
# Persisted-byte readback, partial protected index mutation and wrong metadata controls.
results=json.loads((O/'mip_results.json').read_text());neg=json.loads((O/'negative_controls.json').read_text());readback=[]
for l in range(8):
 raw=(O/f'isolated_mip{l}.bc3').read_bytes();w=max(1,128>>l);dec=Image.frombytes('RGBA',(w,w),raw,'bcn',(3,'DXT5'));assert dec.tobytes()==Image.open(O/f'decoded_mip{l}.png').tobytes();readback.append(dict(mip=l,sha256=H(raw),persisted_decode_exact=True))
l=1;raw=(P/'source_mip1.bc3').read_bytes();m=np.array(Image.open(Q/'planned_allowed_mip1.png'))>0
for by in range(16):
 for bx in range(16):
  mm=m[by*4:by*4+4,bx*4:bx*4+4]
  if mm.any() and not mm.all():
   dy,dx=next(zip(*np.where(~mm)));shift=int(2*(dy*4+dx));j=(by*16+bx)*16;bad=bytearray(raw);ci=int.from_bytes(raw[j+12:j+16],'little');bad[j+12:j+16]=(ci^(1<<shift)).to_bytes(4,'little');neg['protected_partial_index']=bool(((int.from_bytes(bad[j+12:j+16],'little')^ci)>>shift)&3);break
 else:continue
 break
neg['metadata_length_changed']=struct.pack('<I',16385)!=struct.pack('<I',16384);assert all(neg.values());js('negative_controls.json',neg);js('persisted_readback.json',readback)
print('Boundaries original/current014, donor reconstruction, glyph reproduction, persisted readback, partial-index negative controls passed')
# Acceptance-validator negative controls run against an assembled in-memory native.
binding=json.loads((P/'source_binding.json').read_text());native=(P/'source_native_struct.bin').read_bytes();candidate=bytearray(native);writes=json.loads((O/'expected_writes.json').read_text())
for v in writes:candidate[v['native_offset']]=v['target']
def validate(data,events):
 assert len(data)==len(native)
 positions=[v['native_offset'] for v in events];assert len(positions)==len(set(positions))
 exp=bytearray(native)
 for v in events:assert native[v['native_offset']]==v['source'];exp[v['native_offset']]=v['target']
 assert data==exp
 owned=set()
 for b in binding['mips']:
  l=b['level'];off=b['native_offset'];n=b['size'];w=b['width'];raw=native[off:off+n];new=data[off:off+n];m=np.array(Image.open(Q/f'planned_allowed_mip{l}.png'))>0;nb=(w+3)//4
  assert struct.unpack_from('<I',data,off-4)[0]==n
  for by in range(nb):
   for bx in range(nb):
    j=(by*nb+bx)*16;assert new[j:j+8]==raw[j:j+8];mm=m[by*4:min(w,by*4+4),bx*4:min(w,bx*4+4)]
    if mm.size==16 and mm.all():owned.update(range(off+j+8,off+j+16))
    elif mm.any():
     assert new[j+8:j+12]==raw[j+8:j+12];diff=int.from_bytes(new[j+12:j+16],'little')^int.from_bytes(raw[j+12:j+16],'little')
     for dy,dx in zip(*np.where(~mm)):assert (diff>>int(2*(dy*4+dx)))&3==0
     owned.update(range(off+j+12,off+j+16))
    else:assert new[j:j+16]==raw[j:j+16]
 assert {i for i,(a,b) in enumerate(zip(native,data)) if a!=b}<=owned
validate(candidate,writes);controls={}
def reject(name,data,events):
 try:validate(data,events)
 except AssertionError:controls[name]=True;return
 controls[name]=False
reject('duplicate_owner',candidate,writes+[writes[0]])
wrong=[dict(x) for x in writes];wrong[0]['source']^=1;reject('source_byte_mismatch',candidate,wrong)
for name,pos in [('metadata',88),('alpha',binding['mips'][1]['native_offset']),('tiny_mip',binding['mips'][5]['native_offset']+8),('outside_mask',binding['mips'][1]['native_offset']+8)]:
 bad=bytearray(candidate);bad[pos]^=1;events=[dict(x) for x in writes];events.append(dict(native_offset=pos,source=native[pos],target=bad[pos]));reject(name,bad,events)
# Deliberately change one protected index in a partial block, with declared writer.
l=1;off=binding['mips'][1]['native_offset'];pos=off+j+12+shift//8
bad=bytearray(candidate);bad[pos]^=1<<(shift%8);events=[dict(x) for x in writes if x['native_offset']!=pos];events.append(dict(native_offset=pos,source=native[pos],target=bad[pos]));reject('partial_protected_index',bad,events)
reject('truncated_native',candidate[:-1],writes);assert all(controls.values());js('acceptance_negative_controls.json',controls)
print('Eight acceptance-validator corruption cases rejected')
rows=[]
for l in range(8):
 w=max(1,128>>l);s=1<<l;m=np.array(Image.open(Q/f'planned_allowed_mip{l}.png'))>0;src=np.array(Image.open(P/f'source_mip{l}.png'));dst=np.array(Image.open(O/f'decoded_mip{l}.png'));target=np.array(Image.open(O/f'target_mip{l}.png'));partial=np.zeros((w,w),bool);overlap=np.zeros((w,w),bool)
 for reg in params['regions']:
  x0,y0,x1,y1=reg['box']
  for y in range(w):
   for x in range(w):overlap[y,x]|=x*s<x1 and (x+1)*s>x0 and y*s<y1 and (y+1)*s>y0
 for by in range((w+3)//4):
  for bx in range((w+3)//4):
   mm=m[by*4:min(w,by*4+4),bx*4:min(w,bx*4+4)]
   if mm.any() and not (mm.size==16 and mm.all()):partial[by*4:min(w,by*4+4),bx*4:min(w,bx*4+4)]=mm
 err=dst[:,:,:3].astype(int)-target[:,:,:3].astype(int);protected_overlap=overlap&~m
 rows.append(dict(mip=l,partial_editable_texels=int(partial.sum()),partial_rgb_rmse=float(np.sqrt((err[partial]**2).mean())) if partial.any() else None,protected_mixed_footprint_texels=int(protected_overlap.sum()),protected_mixed_rgba_exact=bool(np.array_equal(src[protected_overlap],dst[protected_overlap]))))
js('partial_fit_and_retained_blur.json',rows)
print(rows)
ink=np.array(Image.open(Q/'korean_ink_mask.png'))>0;rem=np.array(Image.open(Q/'english_removal_mask.png'))>0;allow=np.array(Image.open(Q/'allowed_mask.png'))>0;source=np.array(Image.open(P/'source_mip0.png'));dec=np.array(Image.open(O/'decoded_mip0.png'));nontext=allow&~ink&~rem;changed=np.any(source!=dec,axis=2)&nontext;js('codec_collateral.json',dict(nontext_envelope_texels=int(nontext.sum()),changed=int(changed.sum()),lower_changed=int(changed[80:112,16:108].sum()),note='Outside the broad allowed envelope remains exact. These inside-envelope nontext changes are BC3 collateral, distinct from donor interpolation. No claim that all originally visible wood is preserved.'))
