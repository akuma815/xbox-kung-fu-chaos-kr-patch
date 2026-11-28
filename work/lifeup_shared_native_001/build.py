from pathlib import Path
import sys,json,hashlib,struct,io,importlib.util,ast
from PIL import ImageFont,ImageFilter,ImageChops
from fontTools.ttLib import TTFont
sys.dont_write_bytecode=True
import numpy as np
from PIL import Image,ImageDraw
O=Path(__file__).resolve().parent;R=O.parents[1]
if '--output' in sys.argv:
 O=Path(sys.argv[sys.argv.index('--output')+1]).resolve();O.mkdir(parents=True,exist_ok=True)
H=lambda b:hashlib.sha256(b).hexdigest()
def ck(x,m):
 if not x:raise ValueError(m)
def load(n,p):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
sys.path.insert(0,str(R/'work/locked_label_native_codec_001'))
from alpha_bc3 import AP,PAIRS
from bc3_reference import decode_bc3
pins={}
def read(p,h=None):
 p=Path(p);b=p.read_bytes();v=H(b);ck(h is None or h==v,'pin '+str(p));pins[str(p)]=v;return b
frozen=Path(__file__).resolve().parent/'input_pins.json'
if frozen.exists():
 for fp,fh in json.loads(frozen.read_bytes()).items():ck(H(Path(fp).read_bytes())==fh,'frozen input drift '+fp)
VERIFY='--verify' in sys.argv
def emit(p,b):
 if VERIFY:ck(p.read_bytes()==b,'replay '+p.name)
 else:p.write_bytes(b)
def js(n,x):emit(O/n,(json.dumps(x,indent=2,ensure_ascii=False)+'\n').encode('utf8'))
def png(im,n):
 st=io.BytesIO();im.save(st,format='PNG');emit(O/n,st.getvalue())
freeze=json.loads(read(R/'work/integrated_development_image_011/PACKAGE_FREEZE.json'))
t=read(R/'work/integrated_development_image_011/global_en.txd',freeze['files']['work/integrated_development_image_011/global_en.txd'])
j=read(R/'work/integrated_development_image_011/global_en.group',freeze['files']['work/integrated_development_image_011/global_en.group'])

words=read(R/'workspace/text/translation/lifeup_shared_fallback_authored_001.json','923d711ced5a6dd01e6a4ed60398af516d0dcd852e9e037be4e59f89ae46513e')
raw=json.loads(words)['target_exact'];ck(raw=='생명 증가','exact selected wording')
renderer=read(R/'work/life_hud_font_001/render.py')
tree=ast.parse(renderer); funcs=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ['shift','render']]
font=R.parent.parent/'Font/Galmuri11-Bold.ttf';read(font,'5265b2f437fe81f0c8095b44c0173dd9a276b58a42552bf983f21c0e69e6e8af')
tt=TTFont(font);cm=tt.getBestCmap();ck(all(ord(c) in cm for c in raw),'font cmap')
licenses=sorted(set(n.toUnicode() for n in tt['name'].names if n.nameID in [13,14] and n.platformID==3));ck(any('Open Font License' in s for s in licenses),'license')
fonts={'Galmuri':{'path':str(font)}};palettes={'purple':[(255,255,255),(255,245,255),(201,141,216),(248,219,255)]}
exec(compile(ast.Module(body=funcs,type_ignores=[]),'pinned_render_functions','exec'))
plan=json.loads(read(R/'work/life_hud_native_plan_001/plan.json'));row=next(x for x in plan['rows'] if x['identity']['name']=='hud_lifeup')
mp=json.loads(read(R/'work/life_hud_native_plan_001/mask_clean_reference_addendum.json'));mr=next(x for x in mp['rows'] if x['name']=='hud_lifeup');prop=mr['proposals'][0];env=prop['rectangle_half_open']
read(R/row['source_png'],mr['source_png_sha256']);source=Image.open(R/row['source_png']).convert('RGBA');clean=source.copy();clean.paste((0,0,0,0),env);ck(H(clean.tobytes())==prop['clean_RGBA_sha256'],'clean reference')
a,fill,meta=render(raw,'Galmuri',(128,32),env,'purple');ck(meta['font_px']==24 and not meta['rejected_sizes'],'No implicit shrink permitted')
clean.paste(a.crop(env),(env[0],env[1]));a=clean
js('render.json',dict(text=raw,layout=meta,font_sha256=H(font.read_bytes()),cmap={c:cm[ord(c)] for c in raw},license=licenses,mask=prop,mask_adopted_for_this_development_candidate=True,human_art_approved=False))
png(fill,'fill.png');png(a,'selected.png');png(source,'original.png')
for p in ['alpha_bc3.py','bc3_reference.py','color_fit.py']:read(R/'work/locked_label_native_codec_001'/p)
read(R/'work/outcome_hud_native_001/pipeline.py')
mod=load('outcome',R/'work/outcome_hud_native_001/pipeline.py');ns=mod.natives(t);s,e=ns['hud_lifeup'];native=t[s:e]
ck(struct.unpack_from('<IHHHHBBBBI',native,72)==(1280,1,0,128,32,32,1,4,15,4096),'source format');ck(struct.unpack_from('<I',native)[0]==5,'Xbox platform')
ck(H(native)=='7cbb1eb2f5c5bed937a6e03a3eccb422d5c6737128f2bc931ed37005e2410365','native')
arr=np.array(a);st=io.BytesIO();a.save(st,format='DDS',pixel_format='DXT5');orig=bytearray(st.getvalue()[128:]);protected=[]
for by in range(8):
 for bx in range(32):
  k=(by*32+bx)*16
  if bx<2 or bx>=31:orig[k:k+16]=native[92+((by%8)*32+bx)*16:108+((by%8)*32+bx)*16];protected.append(by*32+bx)

# ONE bounded endpoint refit: established candidate003 constrained BC3 alpha,
# all 65536 pairs, exact zero and255, forbid positive->zero, preserve RGB blocks.
payload=bytearray(orig);cache={}
for by in range(8):
 for bx in range(32):
  k=by*32+bx
  if k in protected:continue
  values=arr[by*4:by*4+4,bx*4:bx*4+4,3].reshape(16).astype(np.int64);key=values.tobytes()
  if key not in cache:
   unique,counts=np.unique(values,return_counts=True);cost=np.zeros(65536,dtype=np.int64)
   for value,count in zip(unique,counts):
    errors=(AP.astype(np.int64)-int(value))**2
    if value>0:errors=np.where(AP>0,errors,10**12)
    err=errors.min(axis=1)
    if value in (0,255):cost+=np.where(err==0,0,10**12)
    cost+=err*int(count)
   ix=int(cost.argmin());v0,v1=map(int,PAIRS[ix]);err=(values[:,None]-AP[ix])**2;err=np.where((values[:,None]>0)&(AP[ix]==0),10**12,err);sel=err.argmin(axis=1)
   cache[key]=bytes([v0,v1])+sum(int(x)<<(3*q) for q,x in enumerate(sel)).to_bytes(6,'little')
  payload[k*16:k*16+8]=cache[key]
payload=bytes(payload);old=Image.frombytes('RGBA',(128,32),bytes(orig),'bcn',(3,'DXT5'));new=Image.frombytes('RGBA',(128,32),payload,'bcn',(3,'DXT5'));ref=Image.frombytes('RGBA',(128,32),decode_bc3(payload,128,32))
ck(max(abs(x-y) for x,y in zip(new.tobytes(),ref.tobytes()))<=1,'decoder disagreement')

na=np.array(new);aa=np.array(a);sa=np.array(source);mask=np.zeros((32,128),bool);mask[:,:8]=True;mask[:,124:]=True
ck(np.array_equal(na[mask],sa[mask]),'protected RGBA including hidden RGB')
ck(np.array_equal(aa[:,:,3]>0,na[:,:,3]>0),'exact alpha support');ck(np.all(na[:,:,3][aa[:,:,3]==255]==255),'opaque exact')
for k in protected:ck(payload[k*16:k*16+16]==native[92+k*16:108+k*16],'protected block')
for k in range(256):ck(payload[k*16+8:k*16+16]==orig[k*16+8:k*16+16],'RGB preserved through alpha fit')
js('quality.json',dict(alpha_support_exact=True,opaque_exact=True,protected_blocks=len(protected),protected_RGBA_pixels=int(mask.sum()),max_alpha_error=int(np.abs(aa[:,:,3].astype(int)-na[:,:,3]).max()),alpha_squared_error=int(((aa[:,:,3].astype(int)-na[:,:,3])**2).sum()),decoder_max_channel_error=max(abs(x-y) for x,y in zip(new.tobytes(),ref.tobytes())),human_art_approval=False))
png(old,'unrefitted_decode.png');png(new,'candidate_decode.png');png(ref,'reference_decode.png')
board=Image.new('RGB',(900,320),(45,45,50));d=ImageDraw.Draw(board)
for i,(im,label) in enumerate([(source,'Original'),(a,'Exact wording / 24px'),(new,'Actual BC3 decode')]):
 x=12+300*i;d.text((x,10),label,fill='white');board.paste(im,(x,38),im);z=im.resize((256,64),Image.Resampling.NEAREST);board.paste(z,(x,90),z)
 for y,bg in [(180,(120,120,120)),(240,(240,240,236))]:
  board.paste(bg,(x,y,x+280,y+60));board.paste(im,(x+70,y+15),im)
png(board,'quality_review.png')
nn=native[:92]+payload;ck(len(nn)==4188 and nn[:92]==native[:92],'native unchanged size/header');emit(O/'hud_lifeup.native',nn);emit(O/'hud_lifeup.bc3',payload)
newt=t[:s]+nn+t[e:];ck(len(newt)==len(t),'TXD no growth');ck(newt[:s]+native+newt[e:]==t,'TXD inverse');ck(t[:s]+native+t[e:]==t,'TXD noop')
newns=mod.natives(newt);rows=[]
for name,(ss,ee) in ns.items():
 ck(newns[name]==(ss,ee),'native coordinate preserved');v=newt[ss:ee];ck(v==(nn if name=='hud_lifeup' else t[ss:ee]),'native sibling');rows.append(dict(name=name,offset=ss,size=ee-ss,before_sha256=H(t[ss:ee]),after_sha256=H(v)))
js('native_inventory.json',rows)
# JAM pack from original immutable source with all cumulative member replacements.
jammod=load('jam005',R/'work/integrated_development_image_005/jam005.py');read(R/'work/integrated_development_image_005/jam005.py')
sourcej=read(R/'extracted/disc/global_en.group');sj=jammod.parse(sourcej,(4096,58));curj=jammod.parse(j,(4096,58))
ck(curj['global_en.txd']['data']==t,'current member extraction')
replacement={n:m['data'] for n,m in curj.items() if m['data']!=sj[n]['data']};replacement['global_en.txd']=newt
newj,writes,body=jammod.pack(sourcej,replacement,(4096,58));parsed=jammod.parse(newj,(4096,58))
ck(len(newj)==len(j),'JAM no growth');ck(parsed['global_en.txd']['data']==newt,'new extraction')
for n,m in curj.items():ck(parsed[n]['data']==(newt if n=='global_en.txd' else m['data']),'JAM sibling '+n)
back,_,_=jammod.pack(newj,{n:m['data'] for n,m in curj.items()},(4096,58));ck(back==j,'current JAM exact inverse')
backsrc,_,_=jammod.pack(newj,{n:m['data'] for n,m in sj.items()},(4096,58));ck(backsrc==sourcej,'source JAM exact inverse')
noop,_,_=jammod.pack(j,{},(4096,58));ck(noop==j,'JAM noop')
# Additional closure checks before any final gate; all writes remain isolated here.
source_t=read(R/'extracted/jam/global_en/global_en.txd','07b06f2876aa6841adcbc7c6dca2e8a4d0fd49870b3385ba1590d8cf414fb194')
def cumulative_txd(src,target):
 srcs=mod.natives(src);dsts=mod.natives(target);ck(list(srcs)==list(dsts),'source native order')
 # Reconstruct every native enclosing chunk by stable name; preserve dictionary and tail.
 parts=[];pos=0;plans=[]
 for name,(ss,ee) in srcs.items():
  ds,de=dsts[name];cs=ss-24;ce=cs+12+struct.unpack_from('<I',src,cs+4)[0];dcs=ds-24;dce=dcs+12+struct.unpack_from('<I',target,dcs+4)[0]
  ck(cs>=pos and struct.unpack_from('<I',src,cs)[0]==21,'native chunk')
  parts.extend([src[pos:cs],target[dcs:dce]]);pos=ce
  plans.append(dict(name=name,source_offset=cs,source_bytes=ce-cs,source_sha256=H(src[cs:ce]),new_bytes=dce-dcs,new_sha256=H(target[dcs:dce])))
 parts.append(src[pos:]);b=bytearray(b''.join(parts));struct.pack_into('<I',b,4,len(b)-12)
 ck(bytes(b)==target,'source-first cumulative TXD exact')
 return plans
js('source_first_txd_plan.json',cumulative_txd(source_t,newt))

for n,m in curj.items():ck(parsed[n]['offset']==m['offset'] and parsed[n]['size']==m['size'],'no JAM member relocation')
emit(O/'global_en.txd',newt);emit(O/'global_en.group',newj)
js('source_first_plan.json',dict(writes=writes,body=body,replacement_names=list(replacement),source_sha256=H(sourcej),current_sha256=H(j),output_sha256=H(newj)))
def validate(tt,jj):
 ck(tt==newt,'complete TXD');jammod.verify(sourcej,jj,replacement,(4096,58),writes,body)
validate(newt,newj);negative=[]
def reject(label,tt,jj):
 try:validate(tt,jj)
 except (ValueError,struct.error):negative.append(dict(test=label,rejected=True));return
 raise ValueError('negative accepted '+label)
for label,off in [('protected_header',16),('directory_sector',564),('directory_size',568),('unrelated_member',parsed['pausecontrolleroptions.fes']['offset']),('padding',next(x['offset'] for x in body if x['kind']=='zero_padding'))]:
 bad=bytearray(newj);bad[off]^=1;reject(label,newt,bytes(bad))
reject('JAM_truncated',newt,newj[:-1]);reject('JAM_tail',newt,newj+b'\0'*2048)
for label,off in [('native_height',s+82),('payload_length',s+88),('protected_BC3',s+92),('TXD_root',4),('unapproved_payload',s+92+32)]:
 bad=bytearray(newt);bad[off]^=1;reject(label,bytes(bad),newj)
js('negative_tests.json',negative)
js('verification.json',dict(status='PASS_STATIC_DEVELOPMENT_ONLY',runtime='NOT_RUN',human_artwork_approval=False,wording_authorized=True,source_first=True,native_size=len(nn),TXD_size=len(newt),JAM_size=len(newj),unchanged_current_natives=72,native_count=len(rows),unchanged_JAM_siblings=57,all_current_member_offsets_sizes_unchanged=True,no_XBE_change=True,no_ISO_written=True,no_descriptor_UV_changes=True,TXD_sha256=H(newt),JAM_sha256=H(newj),native_sha256=H(nn),source_and_current_inverse=True,noop=True))

# Exact coordinates from frozen source-first 011 write manifest, not prose.
manifest_path=R/'build/poc_integrated_1010_011/expected_writes.json';manifest=json.loads(read(manifest_path,freeze['files'][str(manifest_path.relative_to(R)).replace('\\','/')]))
w=next(x for x in manifest['writes'] if x['writer']=='global_en.group directory');src_sector,src_size=struct.unpack('<II',bytes.fromhex(w['before_hex']));cur_sector,cur_size=struct.unpack('<II',bytes.fromhex(w['after_hex']))
iso=R/'build/poc_integrated_1010_011/KungFuChaos_Integrated1010_HUD62_FallbackPNG_Dev_011.iso';ck(iso.stat().st_size==manifest['output_size'],'current ISO size')
with iso.open('rb') as f:
 f.seek(cur_sector*2048);ck(f.read(cur_size)==j,'current ISO archive binding')
sourceiso=R/'original/Kung Fu Chaos (USA, Asia) (En,Fr,De).iso';ck(sourceiso.stat().st_size==manifest['source_size'],'source ISO size')
with sourceiso.open('rb') as f:
 f.seek(src_sector*2048);ck(f.read(src_size)==sourcej,'immutable ISO source archive binding')
js('integration_extents.json',dict(manifest_sha256=H(manifest_path.read_bytes()),source_offset=src_sector*2048,source_size=src_size,current_offset=cur_sector*2048,current_size=cur_size,proposed_size=len(newj),ISO_written=False,current_ISO_whole_hash_inherited_from_frozen011=True))

for p,h in pins.items():ck(H(Path(p).read_bytes())==h,'input drift '+p)
js('input_pins.json',pins)
print('PASS',H(nn),H(newt),H(newj),flush=True)
