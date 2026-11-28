"""Create-only bounded movie grade native development pipeline. No ISO modification."""
import sys,json,struct,hashlib,argparse,copy
from pathlib import Path
sys.dont_write_bytecode=True
import numpy as np
from PIL import Image
R=Path(__file__).resolve().parents[2];O=Path(__file__).resolve().parent
C=R/'work/locked_label_native_codec_001'
sys.path.insert(0,str(C))
from alpha_bc3 import encode_block,require
from bc3_reference import decode_bc3
from prepare_current_candidate import parse_jam
H=lambda b:hashlib.sha256(b).hexdigest()
P=R/'work/movie_grade_native_plan_001/source_and_noop.json'
SPEC=json.loads(P.read_text('utf8'));N=SPEC['scope'];BASE=SPEC['current_baseline']

F=R/'work/movie_grade_font_001'
SELECTION_SHA='caa6e5fc3afbdde90b296966373f6a8b2c82d3c2681352d3dfd99d3a16d8f858'
def check_selection(selection):
 require(H((O/'selection.json').read_bytes())==SELECTION_SHA,'Selection file drift')
 require(selection==json.loads((O/'selection.json').read_text('utf8')),'Selection identity/literals/art mismatch')
 for p,h in selection['pins'].items():require(H((R/p).read_bytes())==h,'Pinned input drift: '+p)
 v=json.loads((F/'verification.json').read_text('utf8'))
 for p,h in v['input_sha256'].items():require(H((R/p).read_bytes())==h,'Font source input drift')
 for p,h in v['output_sha256'].items():require(H((F/p).read_bytes())==h,'Font artifact drift')
 from fontTools.ttLib import TTFont
 from PIL import ImageFont
 fixed=['\ucd08\ub300\ubc15','\ub73b\ubc16\uc758 \ud765\ud589\uc791','\ubcf8\uc804','\ub9dd\uc791','\ube44\ub514\uc624 \uc9c1\ud589']
 require([selection['assets'][n]['literal'] for n in N]==fixed,'Exact literals mismatch')
 f=v['fonts']['Galmuri'];require(H(Path(f['path']).read_bytes())==f['sha256'],'Font file mismatch');cm=TTFont(f['path']).getBestCmap()
 for c in set(''.join(fixed)):
  require(cm.get(ord(c))==f['cmap'].get(c),'Font cmap mismatch')
  if not c.isspace():require(ImageFont.truetype(f['path'],48).getmask(c).getbbox(),'Missing glyph')
 for text in fixed:require(v['literal_utf8_sha256'][text]==H(text.encode()),'Literal digest')
 require(H((F/'render.py').read_bytes())==v['recipe_sha256'],'Render recipe mismatch')
 for n,rec in selection['assets'].items():require(H((R/rec['path']).read_bytes())==rec['sha256'],'Art file mismatch')
 return True

def save(p,b):
 with p.open('xb') as f:f.write(b)
def js(p,obj):save(p,(json.dumps(obj,ensure_ascii=False,indent=2)+'\n').encode('utf8'))
def png(p,im):
 with p.open('xb') as f:im.save(f,format='PNG')
def chunks(b,a,z):
 out=[]
 while a<z:
  require(a+12<=z,'Truncated chunk');t,n,v=struct.unpack_from('<III',b,a);require(a+12+n<=z,'Chunk overflow');out.append((t,a+12,a+12+n));a+=12+n
 require(a==z,'Chunk tail');return out

def natives(b):
 roots=chunks(b,0,len(b));require(len(roots)==1 and roots[0][0]==22,'Root');cs=chunks(b,*roots[0][1:]);require(cs[0][0]==1 and cs[0][2]-cs[0][1]==4,'Dict header');count=struct.unpack_from('<H',b,cs[0][1])[0];out={}
 for t,a,z in cs[1:]:
  if t!=21:continue
  ns=chunks(b,a,z);require(ns[0][0]==1,'Native struct');s,e=ns[0][1:];require(e-s>=92,'Native header');name=b[s+8:s+40].split(b'\0')[0].decode('ascii');require(name not in out,'Duplicate native');out[name]=(s,e)
 require(len(out)==count==BASE['texture_count'],'Native count');return out

def baseline():
 t=(R/BASE['txd']).read_bytes();j=(R/BASE['jam']).read_bytes();require(H(t)==BASE['txd_sha256'] and H(j)==BASE['jam_sha256'],'Baseline hash drift');m,ms=parse_jam(j);require(j[m['offset']:m['offset']+m['size']]==t,'JAM TXD mismatch');ns=natives(t);assets={}
 for spec in SPEC['english']:
  name=spec['name'];s,e=ns[name];native=t[s:e];w=spec['format']['width'];h=spec['format']['height'];require(H(native)==spec['native_sha256'] and H(native[92:])==spec['payload_sha256'],'Native source drift');require(struct.unpack_from('<I',native)[0]==5 and struct.unpack_from('<IHHHHBBBBI',native,72)==(1280,1,0,w,h,32,1,4,15,w*h) and len(native)==92+w*h,'Native geometry/format');rect=spec['proposed_edit']['rectangle_half_open'];l,u,r,d=rect;require(all(v%4==0 for v in rect) and 0<=l<r<=w and 0<=u<d<=h,'Envelope');edit=[y*(w//4)+x for y in range(u//4,d//4) for x in range(l//4,r//4)];require(edit==spec['proposed_edit']['editable_native_block_indices'],'Block list');require(sorted(set(edit)|set(spec['proposed_edit']['protected_native_block_indices']))==list(range(w*h//16)),'Protection denominator');assets[name]={'s':s,'e':e,'w':w,'h':h,'rect':rect,'edit':edit,'payload':native[92:]}
 return t,j,m,ms,assets

def art_pixels(im,a):
 require(im.mode=='RGBA' and im.size==(a['w'],a['h']),'Exact straight RGBA native dimensions required');arr=np.array(im);l,u,r,d=a['rect'];outside=np.ones(arr.shape[:2],bool);outside[u:d,l:r]=False
 require(not np.any(arr[:,:,3][outside]),'Art alpha spill before protected restoration')
 require(not np.any(arr[:,:,:3][arr[:,:,3]==0]),'Noncanonical transparent input RGB')
 old=np.frombuffer(decode_bc3(a['payload'],a['w'],a['h']),np.uint8).reshape(a['h'],a['w'],4)
 clean=old.copy();clean[u:d,l:r]=0;prepared=clean.copy();prepared[u:d,l:r]=arr[u:d,l:r]
 return prepared,clean,outside,old

def prepare(selection=None):
 t,j,m,ms,assets=baseline();writes=[];products={};identities={}
 if selection is not None:check_selection(selection)
 if selection is not None:require(set(selection['assets'])==set(N) and selection['alpha_mode']=='straight' and selection['clean_reference']=='transparent_inside_source_exact_outside','Selection schema or scope')
 for name,a in assets.items():
  raw=a['payload'];payload=bytearray(raw)
  if selection is not None:
   rec=selection['assets'][name];path=R/rec['path'];require(H(path.read_bytes())==rec['sha256'],'Selected art hash');im=Image.open(path);im.load();prepared,clean,outside,old=art_pixels(im,a);require(H(clean.tobytes())==next(s for s in SPEC['english'] if s['name']==name)['proposed_edit']['clean_reference_rgba_sha256'],'Clean reference mismatch');require(H(prepared.tobytes())==rec['composite_rgba_sha256'],'Selected composite mismatch');identities[name]=rec|{'rgba_sha256':H(im.tobytes()),'pre_restoration_alpha_spill_count':0,'clean_reference_rgba_sha256':H(clean.tobytes())}
   for n in a['edit']:
    x=n%(a['w']//4)*4;y=n//(a['w']//4)*4;block=prepared[y:y+4,x:x+4]
    if np.array_equal(block,old[y:y+4,x:x+4]):continue
    new=encode_block(block.reshape(16,4));prior=raw[n*16:n*16+16]
    if new!=prior:
     off=a['s']+92+n*16;writes.append({'writer':name,'purpose':'replace development-selected movie grade full-text glyph block','block':n,'txd_offset':off,'jam_offset':m['offset']+off,'size':16,'before_hex':prior.hex(),'after_hex':new.hex(),'before_sha256':H(prior),'after_sha256':H(new)})
     payload[n*16:n*16+16]=new
   products[name]=(bytes(payload),prepared,clean,outside,old)
  else:products[name]=(raw,None,None,None,None)
 plan={'schema':1,'development_only':True,'baseline_txd_sha256':H(t),'baseline_jam_sha256':H(j),'spec_sha256':H(P.read_bytes()),'selection':selection,'identities':identities,'code_sha256':{str(p.relative_to(R)):H(p.read_bytes()) for p in [Path(__file__),C/'alpha_bc3.py',C/'color_fit.py',C/'bc3_reference.py',C/'prepare_current_candidate.py']},'writes':writes}
 return plan,products

def apply(plan):
 if plan['selection'] is not None:check_selection(plan['selection'])
 t,j,m,ms,assets=baseline();require(plan['baseline_txd_sha256']==H(t) and plan['baseline_jam_sha256']==H(j) and plan['spec_sha256']==H(P.read_bytes()),'Plan source');seen=set();buf=bytearray(t)
 for path,digest in plan['code_sha256'].items():require(H((R/path).read_bytes())==digest,'Producer drift')
 # Validate ALL writes against immutable source before applying any.
 for wr in plan['writes']:
  name=wr['writer'];require(name in assets,'Unknown writer');a=assets[name];n=wr['block'];o=wr['txd_offset'];before=bytes.fromhex(wr['before_hex']);after=bytes.fromhex(wr['after_hex']);require(n in a['edit'] and o==a['s']+92+n*16 and wr['jam_offset']==m['offset']+o and wr['size']==16,'Protected or invalid write');require(len(before)==len(after)==16 and before==t[o:o+16] and before!=after and H(before)==wr['before_sha256'] and H(after)==wr['after_sha256'],'Stale or malformed write');region=set(range(o,o+16));require(not seen&region,'Overlapping writers');seen|=region
 for wr in plan['writes']:o=wr['txd_offset'];buf[o:o+16]=bytes.fromhex(wr['after_hex'])
 out=bytes(buf);jam=j[:m['offset']]+out+j[m['offset']+len(t):];verify(plan,out,jam);return out,jam

def verify(plan,out,jam):
 if plan['selection'] is not None:check_selection(plan['selection'])
 t,j,m,ms,assets=baseline();require(len(out)==len(t) and len(jam)==len(j),'Length changed');expected={}
 for wr in plan['writes']:
  for k,(a,b) in enumerate(zip(bytes.fromhex(wr['before_hex']),bytes.fromhex(wr['after_hex']))):
   if a!=b:expected[wr['txd_offset']+k]=b
 actual={i:int(out[i]) for i in np.flatnonzero(np.frombuffer(t,np.uint8)!=np.frombuffer(out,np.uint8))};require(actual==expected,'Unexplained TXD changes');require(jam[:m['offset']]==j[:m['offset']] and jam[m['offset']+len(t):]==j[m['offset']+len(t):] and jam[m['offset']:m['offset']+len(t)]==out,'Other JAM bytes changed');require(parse_jam(jam)==(m,ms) and natives(out)==natives(t),'Container metadata changed')
 for name,a in assets.items():
  raw=a['payload'];new=out[a['s']+92:a['e']];require(out[a['s']:a['s']+92]==t[a['s']:a['s']+92],'Native header');protected=set(range(len(raw)//16))-set(a['edit']);require(all(raw[n*16:n*16+16]==new[n*16:n*16+16] for n in protected),'Protected block changed');before=decode_bc3(raw,a['w'],a['h']);after=decode_bc3(new,a['w'],a['h']);l,u,r,d=a['rect'];mask=np.ones((a['h'],a['w']),bool);mask[u:d,l:r]=False;require(np.array_equal(np.frombuffer(before,np.uint8).reshape(a['h'],a['w'],4)[mask],np.frombuffer(after,np.uint8).reshape(a['h'],a['w'],4)[mask]),'Protected RGBA changed')
 return {'txd_sha256':H(out),'jam_sha256':H(jam),'changed_bytes':len(actual),'changed_blocks':len(plan['writes']),'all_other_bytes_exact':True,'protected_rgba_exact':True,'native_headers_dimensions_mips_exact':True,'member_count':len(ms)}

def build(dest,selection=None):
 require(dest.parent==O and not dest.exists(),'Create-only new child output required');plan,products=prepare(selection);p2,products2=prepare(selection);require(plan==p2 and all(products[k][0]==products2[k][0] for k in N),'Repeat encoding drift');dest.mkdir();js(dest/'write_plan.json',plan);out,jam=apply(plan);save(dest/'global_en.txd',out);save(dest/'global_en.group',jam);evidence=verify(json.loads((dest/'write_plan.json').read_text('utf8')),(dest/'global_en.txd').read_bytes(),(dest/'global_en.group').read_bytes());metrics={};_,_,_,_,assets=baseline()
 if selection:
  for name,(payload,prepared,clean,outside,old) in products.items():
   a=assets[name];size=(a['w'],a['h']);native=Image.frombytes('RGBA',size,decode_bc3(payload,*size));ni=np.array(native).astype(float);pp=prepared.astype(float);pil=np.array(Image.frombytes('RGBA',size,payload,'bcn',(3,'DXT5'))).astype(float);delta=abs(ni-pil);require(delta.max()<=1,'Pillow disagreement');metric={'pillow_max_delta':int(delta.max()),'alpha_max_error':float(abs(ni[:,:,3]-pp[:,:,3]).max()),'alpha_mean_error':float(abs(ni[:,:,3]-pp[:,:,3]).mean()),'native_alpha_bbox':native.getchannel('A').getbbox(),'composites':{}}
   metric['premultiplied_rgb_mean_error']=float(abs(ni[:,:,:3]*ni[:,:,3,None]/255-pp[:,:,:3]*pp[:,:,3,None]/255).mean())
   png(dest/(name+'_native.png'),native);png(dest/(name+'_clean_reference.png'),Image.fromarray(clean));save(dest/(name+'.bc3'),payload)
   for bg,label in [(24,'dark'),(112,'gray'),(235,'light')]:
    comp=lambda x:(x[:,:,:3]*x[:,:,3,None]+bg*(255-x[:,:,3,None]))/255
    err=abs(comp(ni)-comp(pp));metric['composites'][label]={'max_error':float(err.max()),'mean_error':float(err.mean())};sheet=Image.new('RGB',(a['w'],a['h']*3),(bg,bg,bg))
    for i,pix in enumerate([old,prepared,ni.astype(np.uint8)]):sheet.paste(Image.alpha_composite(Image.new('RGBA',size,(bg,bg,bg,255)),Image.fromarray(pix)).convert('RGB'),(0,i*a['h']))
    png(dest/(name+'_source_art_native_'+label+'.png'),sheet)
   metrics[name]=metric
 js(dest/'verification.json',evidence|{'repeat_encode_exact':True,'metrics':metrics,'runtime':'NOT_RUN','visual_approval':'PENDING','files':{p.name:H(p.read_bytes()) for p in dest.iterdir() if p.is_file()}});print(json.dumps(evidence))

if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('--selection');ap.add_argument('--output',required=True);args=ap.parse_args();selection=json.loads(Path(args.selection).read_text('utf8')) if args.selection else None;build(O/args.output,selection)
