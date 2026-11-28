import verify as v
import struct,sys,importlib.util
import numpy as np
from PIL import Image
R=v.R;O=v.O
ip=v.js(R/'work/combo_score_native_plan_001/plan.json')['actual_ISOs']['009'];original=next((R/'original').glob('*.iso'));current=R/ip['path'];stats={str(p):(p.stat().st_size,p.stat().st_mtime_ns) for p in [original,current]}
fs,src=v.iso_named(original);fc,cur=v.iso_named(current);v.ck(cur['global_en.group']==v.bj,'named current009 extent');variants=[]
sourceplan=v.js(R/'work/feedback_hud_native_plan_001/source_and_noop.json')
for locale in ['en','de','fr']:
 group='global_'+locale+'.group';archive=src[group];v.ck(archive==(R/'extracted/disc'/group).read_bytes(),'original extracted group');members=v.jam(archive);a,z=members['global_'+locale+'.txd'];td=archive[a:z];ns=v.txd(td)
 if locale!='en':v.ck(cur[group]==archive,'current locale unchanged')
 for n in sorted(v.scope):
  s,e=ns[n];native=td[s:e];q=next(t for t in sourceplan['same_name_inventory_variants'] if t['name']==n and t['container']==group);v.ck(v.H(native)==q['native_sha256'],'source variant native');w,h=struct.unpack_from('<HH',native,80);raw=native[92:];d=v.decode(raw,w,h);pil=np.asarray(Image.frombytes('RGBA',(w,h),raw,'bcn',(3,'DXT5')));v.ck(np.abs(d.astype(int)-pil.astype(int)).max()<=1,'source independent Pillow');rebuilt=native[:92]+b''.join(raw[k:k+16] for k in range(0,len(raw),16));nt=td[:s]+rebuilt+td[e:];v.ck(nt==td and archive[:a]+nt+archive[z:]==archive,'retained-block full source inverse')
  if locale=='en':cs,ce=v.bn[n];v.ck(v.bt[cs:ce]==native,'source equals current target')
  variants.append(dict(locale=locale,name=n,sha256=v.H(native),retained_noop_exact=True))
consumer=v.js(R/'work/feedback_hud_native_plan_001/consumer.json');v.ck(v.H(src['default.xbe'])==consumer['source_xbe_sha256'] and v.H(cur['default.xbe'])==consumer['current009_xbe_sha256'],'XBE identities');slices=[]
for x in consumer['code']+consumer['constants']+[x['evidence'] for x in consumer['table']]:
 off=x['file_offset'];raw=bytes.fromhex(x['raw_hex']);v.ck(src['default.xbe'][off:off+len(raw)]==cur['default.xbe'][off:off+len(raw)]==raw,'consumer slice');slices.append(dict(offset=off,size=len(raw)))
# Test independent image invariants with concrete corruption inputs.
neg=[]
def reject(label,fn):
 try:fn()
 except (ValueError,AssertionError):neg.append(label)
 else:raise AssertionError('Accepted '+label)
def artcheck(im,rect):
 v.ck(im.mode=='RGBA' and im.size==(256,32),'canvas');arr=np.asarray(im);l,u,r,d=rect;outside=np.ones(arr.shape[:2],bool);outside[u:d,l:r]=False;v.ck(not np.any(arr[:,:,3][outside]),'spill');v.ck(not np.any(arr[:,:,:3][arr[:,:,3]==0]),'hidden input RGB')
for n in sorted(v.scope):
 rec=v.sel['assets'][n];im=Image.open(R/rec['path']);rect=v.allowed[n][4];artcheck(im,rect);v.ck(rec['literal'].count('!')=={'hud_good':1,'hud_amazing':3,'hud_so_boring':1,'hud_you_cool':2}[n],'punctuation');bad=im.copy();bad.putpixel((0,0),(1,2,3,0));reject('hidden art RGB '+n,lambda:artcheck(bad,rect));reject('canvas '+n,lambda:artcheck(im.resize((128,16)),rect))
 if n!='hud_amazing':
  bad=im.copy();bad.putpixel((0,0),(1,2,3,255));reject('spill '+n,lambda:artcheck(bad,rect))
 s,e,w,h,_,_=v.allowed[n];decoded=v.decode(v.ft[s+92:e],w,h);bad=decoded.copy();y,x=np.argwhere(bad[:,:,3]>0)[0];bad[y,x,3]=0;reject('alpha loss '+n,lambda:v.ck(np.array_equal(bad[:,:,3],decoded[:,:,3]),'alpha'));bad=decoded.copy();y,x=np.argwhere(bad[:,:,3]==0)[0];bad[y,x,3]=1;reject('alpha spill '+n,lambda:v.ck(np.array_equal(bad[:,:,3]>0,decoded[:,:,3]>0),'support'))
# Encoder probe is a supplemental production-function test, decoded independently.
# No producer prepare/apply/build is invoked. Pins already verified by main verifier.
sys.path.insert(0,str(v.P));import pipeline as p
vectors=[[0,1,255,1,219,244,161,40,30,9,89,221,61,211,19,14],[0,255]+[1]*14,[0,255,1,2,3,4,5,6,7,8,9,10,11,12,13,14],[0]*16,[255]*16,[0,1,2,255]*4]
probes=[]
for values in vectors:
 pix=np.zeros((16,4),np.uint8);pix[:,:3]=[31,137,245];pix[:,3]=values;unconstrained=p.raw_encode_block(pix);prior_alpha=v.decode(unconstrained,4,4).reshape(16,4)[:,3];raw=p.encode_block(pix);decoded=v.decode(raw,4,4).reshape(16,4)[:,3];vv=np.array(values);v.ck(np.array_equal(decoded>0,vv>0) and np.all(decoded[vv==255]==255),'constrained alpha probe');probes.append(dict(input=values,decoded=decoded.tolist(),raw_hex=raw.hex(),unconstrained_support_loss=bool(__import__('numpy').any((vv>0)&(prior_alpha==0))),correction_used=raw[:8]!=unconstrained[:8]))
v.ck(any(x['unconstrained_support_loss'] and x['correction_used'] for x in probes),'regression probe exercises correction')
for path,st in stats.items():q=v.Path(path);v.ck(st==(q.stat().st_size,q.stat().st_mtime_ns),'ISO unchanged stat')
for path,h in v.inputs.items():v.ck(v.H(path.read_bytes())==h,'frozen final inputs')
v.put('supplement.json',dict(status='PASS',original_current_named_extents={'original':fs['global_en.group'],'current009':fc['global_en.group']},source_variants=variants,consumer_slices=slices,additional_negative_controls=neg,encoder_probes=probes,source_current_ISO_unchanged_stat=True,whole_ISO_hash='not recomputed; independently named bounded extents verified',runtime='NOT_RUN',human_art_approval='PENDING'))
print('PASS: 12 source natives; named source/current009 extents; consumer slices;',len(neg),'extra negatives; six encoder probes')
