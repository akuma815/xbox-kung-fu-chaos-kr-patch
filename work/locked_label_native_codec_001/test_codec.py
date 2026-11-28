"""Read-only assets, in-memory fixture validation; only report.json may be written."""
import sys,json,hashlib,struct,platform,importlib.metadata
from pathlib import Path
import numpy as np
from PIL import Image
import PIL,texture2ddecoder
import alpha_bc3 as c
from bc3_reference import decode_bc3
R=Path(__file__).resolve().parents[2];O=Path(__file__).resolve().parent
H=c.H
results={};negative=[]
def check(v,m):
 if not v:raise AssertionError(m)
def reject(name,f):
 try:f()
 except (ValueError,TypeError,struct.error):negative.append(name)
 else:raise AssertionError('Accepted '+name)
def oracle(b,w=4,h=4):
 ref=decode_bc3(b,w,h);pil=Image.frombytes('RGBA',(w,h),b,'bcn',(3,'DXT5')).tobytes()
 delta=max(abs(a-b) for a,b in zip(ref,pil));check(delta<=1,'Pillow disagreement');return ref,delta
# Raw vectors all indices, both alpha modes including equality, both RGB orders/equality.
raw=[]
for a,b in [(240,10),(10,240),(87,87),(0,0),(255,255)]:
 for x,y in [(0xffff,0),(0,0xffff),(0x7bef,0x7bef)]:
  ai=sum((j%8)<<(3*j) for j in range(16));ci=sum((j%4)<<(2*j) for j in range(16))
  block=bytes([a,b])+ai.to_bytes(6,'little')+struct.pack('<HHI',x,y,ci)
  d,delta=oracle(block);check(list(d[3::4])==[c.alpha_palette(a,b)[j%8] for j in range(16)],'alpha index order')
  raw.append(delta)
results['raw_decoder_vectors']={'cases':len(raw),'max_pillow_delta':max(raw)}
fixtures={
 'transparent':np.array([[i*17,255-i*17,80,0] for i in range(16)]),
 'opaque':np.array([[255,255,255,255]]*16),
 'ramp':np.array([[255,255,255,i*17] for i in range(16)]),
 'edge':np.array([[255,255,255,a] for a in [0,8,61,255]*4]),
 'mixed':np.array([[i*17,255-i*17,(i*53)%256,i*17] for i in range(16)]),
 'six_mode':np.array([[170,170,170,a] for a in [0,255,60,80,100,120,140,160]*2]),
 'eight_mode':np.array([[170,170,170,a] for a in c.alpha_palette(240,10)*2])}
metrics={}
for name,p in fixtures.items():
 b=c.encode_block(p);check(b==c.encode_block(p),'nondeterministic');d,delta=oracle(b);q=np.frombuffer(d,np.uint8).reshape(16,4).astype(int)
 check(np.all(q[p[:,3]==0,3]==0) and np.all(q[p[:,3]==255,3]==255),'alpha endpoint lost')
 check(struct.unpack_from('<HH',b,8)[0]>struct.unpack_from('<HH',b,8)[1],'noncanonical RGB')
 other=Image.frombytes('RGBA',(4,4),texture2ddecoder.decode_bc3(b,4,4),'raw','BGRA').tobytes();check(max(abs(a-b) for a,b in zip(d,other))<=1,'texture decoder generated disagreement')
 comps={}
 for bg in [0,255]:
  def composite(v):return (v[:,:3]*v[:,3,None]+bg*(255-v[:,3,None]))/255
  e=np.abs(composite(p)-composite(q));comps[str(bg)]={'max':float(e.max()),'mean':float(e.mean())}
 metrics[name]={'hex':b.hex(),'alpha_mode':'eight' if b[0]>b[1] else 'six','alpha_max_error':int(abs(p[:,3]-q[:,3]).max()),'composites':comps,'oracle_max_delta':delta}
check(metrics['six_mode']['alpha_mode']=='six' and metrics['eight_mode']['alpha_mode']=='eight','both alpha modes not exercised')
check(metrics['edge']['composites']['0']['max']<=8,'white edge dark fringe')
p=fixtures['edge'].copy();q=p.copy();q[p[:,3]==0,:3]=[17,222,93];check(c.encode_block(p)==c.encode_block(q),'hidden RGB contaminated visible fit')
results['fixtures']=metrics
# Row-major image and within-block arrangement, both axes.
canvas=np.zeros((8,8,4),np.uint8)
for n,col in enumerate([(255,0,0,255),(0,255,0,255),(0,0,255,255),(255,255,255,255)]):canvas[(n//2)*4:(n//2+1)*4,(n%2)*4:(n%2+1)*4]=col
b=c.encode_image(Image.fromarray(canvas));d,_=oracle(b,8,8);check(d==canvas.tobytes(),'block row order')
results['row_order']=True
# Native source PNG equality and exact no-op.
txd=(R/'extracted/jam/global_en/global_en.txd').read_bytes();a,z=c.locate_native(txd);src=txd[a:z];im=c.source_pixels(src)
reference=Image.open(R/'work/graphics_text_population_002/decoded/058_043_fe_locked.png').convert('RGBA');check(reference.tobytes()==im.tobytes(),'source PNG')
payload,writes=c.prepare_payload(reference,src);check(payload==src and writes==[] and c.splice_txd(txd,payload,writes)==txd,'native noop')
# Controlled fixture only, not artwork: one editable block made opaque IN MEMORY.
edit=im.copy();edit.paste((255,255,255,255),(12,4,16,8));payload,writes=c.prepare_payload(edit,src);check(len(writes)==1 and writes[0]['block']==35,'edit confinement');check(c.splice_txd(txd,payload,writes)[a:z]==payload,'splice')
# Synthetic container growth proves name lookup, not reuse of original absolute offset.
grown=bytearray(txd);root_size=struct.unpack_from('<I',grown,4)[0]
# Insert a legitimate unused extension chunk just after dictionary struct.
insert=28;extra=struct.pack('<III',3,16,0)+bytes(16);grown[insert:insert]=extra;struct.pack_into('<I',grown,4,root_size+len(extra))
ga,gz=c.locate_native(bytes(grown));check(ga==a+len(extra) and bytes(grown[ga:gz])==src,'relocated lookup');check(c.splice_txd(bytes(grown),src,[])==bytes(grown),'relocated noop')
results['source']={'payload_sha256':H(src),'source_rgba_sha256':H(im.tobytes()),'txd_sha256':H(txd),'original_payload_offset':a,'synthetic_shifted_payload_offset':ga,'native_noop_exact':True,'protected_blocks':100,'editable_blocks':156,'in_memory_fixture_writes':len(writes)}
# Read actual font-expanded dictionary, locate by structure and preserve it exactly.
expanded_path=R/'work/expanded_font_dictionary_007_three_font/assets/global_en.txd'
expanded=expanded_path.read_bytes();ea,ez=c.locate_native(expanded)
check(expanded[ea:ez]==src,'actual expanded native identity')
check(c.splice_txd(expanded,src,[])==expanded,'expanded dictionary noop')
results['expanded_dictionary']={'path':str(expanded_path.relative_to(R)),'sha256':H(expanded),'payload_offset':ea,'payload_exact_source':True,'noop_exact':True}
# Recompress every source block in memory as a codec control, NOT native no-op.
reencoded=c.encode_image(im);rd,delta=oracle(reencoded,128,32)
check(reencoded==c.encode_image(im),'full-image repeatability')
source_array=np.array(im).reshape(-1,4).astype(int);decoded_array=np.frombuffer(rd,np.uint8).reshape(-1,4).astype(int)
check(np.all(decoded_array[source_array[:,3]==0,3]==0) and np.all(decoded_array[source_array[:,3]==255,3]==255),'source alpha endpoints')
results['lossy_source_reencode_control']={'blocks':256,'in_memory_only':True,'sha256':H(reencoded),'oracle_max_delta':delta,'byte_identity_expected':False,'alpha_max_error':int(abs(source_array[:,3]-decoded_array[:,3]).max())}
# Fail closed on all relevant boundaries.
reject('source_hash',lambda:c.prepare_payload(im,bytes(4096)))
reject('source_size',lambda:c.prepare_payload(im,src[:-1]))
reject('native_size',lambda:c.prepare_payload(im.resize((256,64)),src))
reject('input_RGB',lambda:c.prepare_payload(im.convert('RGB'),src))
reject('premultiplied',lambda:c.prepare_payload(im,src,alpha_mode='premultiplied'))
reject('wrong_format',lambda:c.prepare_payload(im,src,format='BC1'))
reject('unaligned',lambda:c.encode_image(Image.new('RGBA',(3,4))))
reject('float_channels',lambda:c.encode_block(np.ones((16,4))))
reject('channel_range',lambda:c.encode_block(np.full((16,4),256)))
protected=im.copy();protected.putpixel((0,0),(255,0,0,255));reject('protected_pixel',lambda:c.prepare_payload(protected,src))
reject('protected_native',lambda:c.verify_payload(src,bytes([src[0]^1])+src[1:],[]))
reject('unregistered_write',lambda:c.verify_payload(src,payload,[]))
reject('duplicate_writer',lambda:c.verify_payload(src,payload,writes+writes))
reject('wrong_output_size',lambda:c.verify_payload(src,payload+b'0',writes))
bad=bytearray(txd);bad[a-6]=1;reject('native_format',lambda:c.locate_native(bytes(bad)))
reject('truncated_txd',lambda:c.locate_native(txd[:-1]))
reject('wrong_resize_aspect',lambda:c.resize_native(Image.new('RGBA',(64,64))))
# Premultiplied intermediate resize proof: hidden RGB must not affect visible output.
high=Image.new('RGBA',(256,64),(255,0,0,0));high.paste((255,255,255,255),(64,16,192,48));high2=high.copy();ar=np.array(high2);ar[ar[:,:,3]==0,:3]=[0,255,0];high2=Image.fromarray(ar)
r=c.resize_native(high);r2=c.resize_native(high2);check(r.tobytes()==r2.tobytes(),'resize hidden RGB leak');ar=np.array(r);visible=ar[:,:,3]>0;check(np.all(ar[:,:,:3][visible]==255),'resize white fringe');check(c.resize_native(im).tobytes()==im.tobytes(),'native resize noop')
results['premultiplied_intermediate_resize']={'hidden_rgb_invariant':True,'white_edge_stays_white':True,'native_size_exact_noop':True,'alpha_min_max':list(map(int,ar[:,:,3].minmax())) if hasattr(ar[:,:,3],'minmax') else [int(ar[:,:,3].min()),int(ar[:,:,3].max())]}
results['negative_cases']=negative
files=['alpha_bc3.py','color_fit.py','bc3_reference.py','test_codec.py']
results['toolchain']={'python':platform.python_version(),'numpy':np.__version__,'pillow':PIL.__version__,'texture2ddecoder':importlib.metadata.version('texture2ddecoder')}
results['code_sha256']={p:H((O/p).read_bytes()) for p in files}
results['provenance_sha256']={p:H((R/p).read_bytes()) for p in ['work/loading_logo_native_001/opaque_bc3_v1.py','work/loading_logo_independent_verify_001/bc3_reference.py','work/locked_label_native_plan_001/source_and_noop.json']}
results['status']='PASS';results['limits']='No artwork/native files/ISO created. Straight input contract only; actual game blend state and producer alpha convention remain unresolved. Synthetic tests do not approve artwork or runtime.'
text=json.dumps(results,indent=2)
if '--write-report' in sys.argv:(O/'report.json').write_text(text+'\n',encoding='utf8')
print(text)


