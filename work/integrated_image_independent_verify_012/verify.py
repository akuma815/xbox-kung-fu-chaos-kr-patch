import pathlib,sys,json,hashlib,struct,importlib.util,copy
import numpy as np
from PIL import Image,ImageDraw
sys.dont_write_bytecode=True
W=pathlib.Path(__file__).resolve().parent;R=W.parents[1]
s=importlib.util.spec_from_file_location('independent011',R/'work/integrated_image_independent_verify_011/verify.py');q=importlib.util.module_from_spec(s);s.loader.exec_module(q)
ck,H,fh,jam,parse,decode=q.ck,q.H,q.fh,q.jam,q.parse,q.decode
# Generalize independently reviewed functions only by removing title-specific populations.
import ast
source=(R/'work/movie_grade_independent_verify_001/independent_verify_v2.py').read_text('utf8').replace("count==len(natives)==73","count==len(natives)").replace("check(count==58,'members');return rows","check(count==len(rows),'members');return rows")
module=ast.parse(source);scope=dict(struct=struct,np=np,check=ck)
exec(compile(ast.Module(body=[n for n in module.body if isinstance(n,ast.FunctionDef) and n.name in ['chunks','parse','jam']],type_ignores=[]),'independent_generalized_parser','exec'),scope)
parse,jam=scope['parse'],scope['jam']
S=q.S;B=q.F;BASE=q.FINAL
F=R/'build/poc_integrated_1010_012/KungFuChaos_Integrated1010_HUD64_BioNames9_Dev_012.iso'
def J(p):return json.loads((R/p).read_bytes())
def put(n,v):(W/n).write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
GATES={'work/remaining_hud_components_independent_002/COMPONENT_VERIFICATION_FREEZE.json':'ec704222e4fbb2ba5235acaaad91fa38d48e2630a749ecd333cee1bd978918d2','work/character_name_independent_verify_001/frozen_manifest.json':'affcfa98cf1b5186623d0e2559c0fac282cda7cf0bcd9aa0fe5ac0e7a28cbdda','work/lifeup_shared_native_001/PACKAGE_FREEZE.json':'89996a3c31951fb9d99ac2c944f7156346036fa534f7b712579033435a50116e','work/donkey_feedback_native_001/final_hashes.json':'4f07efa54e4fb23ef6a6932a45d23389c278c7cf351ec86b6e0c73f4337e9b7c','work/character_name_native_001/frozen_manifest.json':'682aed7ef19f98cdf4d880f510644070b2ec4ffb0b5ffb2df92975802ea3e547'}
def pins():
 out={}
 for p,h in J('build/poc_integrated_1010_011/frozen_pins.json').items():
  ck(fh(R/p)==h,'inherited pin '+p);out[p]=h
 for p,h in GATES.items():
  ck(fh(R/p)==h,'gate '+p);out[p]=h;x=J(p);x=x.get('files',x)
  for name,val in x.items():
   z=R/pathlib.Path(p).parent/name;h1=val['sha256'] if isinstance(val,dict) else val
   ck(fh(z)==h1,'frozen component '+str(z));out[str(z)]=h1
 for folder in ['integrated_image_independent_verify_011','integrated_development_image_011','integrated_image_independent_verify_009','integrated_image_independent_verify_010']:
  for p in (R/'work'/folder).rglob('*'):
   if p.is_file() and '__pycache__' not in str(p):out[str(p)]=fh(p)
 return out

def apply(raw,start,ws,inverse=False):
 out=bytearray(raw)
 for w in ws:
  o=w['offset'];a=bytes.fromhex(w['after_hex' if inverse else 'before_hex']);b=bytes.fromhex(w['before_hex' if inverse else 'after_hex']);z=o+len(a)
  if z<=start or o>=start+len(raw):continue
  l=max(o,start);r=min(z,start+len(raw));ck(raw[l-start:r-start]==a[l-o:r-o],'source preimage '+str(o));out[l-start:r-start]=b[l-o:r-o]
 return bytes(out)
def disjoint(ws):
 end=-1
 for w in sorted(ws,key=lambda x:x['offset']):
  a=bytes.fromhex(w['before_hex']);b=bytes.fromhex(w['after_hex']);ck(len(a)==len(b) and w['offset']>=end,'write ownership');end=w['offset']+len(a)

def prepare():
 before=pins();put('frozen_before.json',before)
 fs,sa=q.v.filesystem(S);fb,ba=q.v.filesystem(B);ck(fs.keys()==fb.keys(),'source tree membership')
 plan=J('build/poc_integrated_1010_011/expected_writes.json');archives={};recon=[]
 # Independently reconstruct every appended archive from original header and original unchanged members.
 # Changed adopted members are pinned frozen resources, not reconstructed by running producer code.
 for name,ap in plan['archives'].items():
  src=q.v.asset(S,fs[name]);sm=jam(src);path,h=plan['selected_inputs'][name];adopted=(R/path).read_bytes();ck(H(adopted)==h,'adopted archive');am=jam(adopted)
  head=struct.unpack_from('<I',src,4)[0];out=bytearray(src[:head]);used=[]
  for wr in ap['writes']:
   o=wr['offset'];a=bytes.fromhex(wr['before']);b=bytes.fromhex(wr['after']);ck(out[o:o+len(a)]==a and len(a)==len(b),'archive source header');used.append((o,o+len(a),wr['reason']));out[o:o+len(b)]=b
  q.v.disjoint(used);changed=[]
  for row in ap['body']:
   ck(row['offset']==len(out),'archive body continuity')
   if row['kind']=='zero_padding':raw=bytes(row['size'])
   else:
    n=row['name'];a,z,_=sm[n];orig=src[a:z];ck(H(orig)==row['source_sha256'] and a==row['source_offset'] and len(orig)==row['source_size'],'original member authority')
    if n in ap['changed_names']:
     a,z,_=am[n];raw=adopted[a:z];changed.append(n)
    else:raw=orig
   ck(len(raw)==row['size'] and H(raw)==row['sha256'],'source body pin '+str(row.get('name')));out.extend(raw)
  ck(bytes(out)==adopted and H(out)==h,'full source archive reconstruction');archives[name]=bytes(out);recon.append(dict(name=name,source_sha256=H(src),sha256=H(out),changed_members=changed,protected_members=len(sm)-len(changed)))
 results=[];delta=[];newarchives={};selected={}
 for name,nativefile in [('hud_lifeup','lifeup_shared_native_001/hud_lifeup.native'),('hud_donkey','donkey_feedback_native_001/hud_donkey.native')]:selected[name]=R/'work'/nativefile
 C=R/'work/character_name_native_001/candidate_002'
 selected.update({p.stem:p for p in C.glob('bio_name_*.native')});ck(len(selected)==11,'selected count')
 for group,names in [('global_en.group',[n for n in selected if n.startswith('hud_')]),('dojo_deleted_scene_en.group',[n for n in selected if n.startswith('bio_')])]:
  old=archives.get(group,q.v.asset(S,fs[group]));ck(old==q.v.asset(B,fb[group]),'source graph equals baseline group')
  original=q.v.asset(S,fs[group]);m=jam(old);om=jam(original);txname=group.replace('.group','.txd');a,z,_=m[txname];oa,oz,_=om[txname];tx=old[a:z];ot=original[oa:oz];ns=parse(tx);ons=parse(ot);exp=bytearray(old);allowed={};writes=[]
  for n in names:
   s,e,*_=ns[n];os,oe,*_=ons[n];raw=selected[n].read_bytes();ck(tx[s:e]==ot[os:oe],'selected original native preimage');ck(len(raw)==e-s and raw[:92]==tx[s:s+92],'native header/length')
   width,height=struct.unpack_from('<HH',raw,80);ck(len(raw)==92+width*height,'native geometry')
   if n=='hud_lifeup':rect=[8,0,124,32];review=R/'work/remaining_hud_components_independent_002/lifeup_independent_decode.png'
   elif n=='hud_donkey':rect=J('work/donkey_feedback_native_001/adopted_spec.json')['english'][0]['proposed_edit']['rectangle_half_open'];review=R/'work/remaining_hud_components_independent_002/donkey_independent_decode.png'
   else:
    mask=np.asarray(Image.open(C/(n+'_mask.png')).convert('L'));yy,xx=np.where(mask>0);rect=[int(xx.min()),int(yy.min()),int(xx.max()+1),int(yy.max()+1)];review=R/'work/character_name_independent_verify_001'/(n+'_decoded.png')
   l,t,r,b=rect;ck(all(k%4==0 for k in rect),'aligned mask');edit={y*(width//4)+x for y in range(t//4,b//4) for x in range(l//4,r//4)}
   for k in range(width*height//16):
    o=a+s+92+16*k;pre=old[o:o+16];post=raw[92+16*k:108+16*k]
    if k in edit:allowed[o]=n
    if pre!=post:
     ck(k in edit,'protected BC3');writes.append(dict(writer=n,offset=o,before_hex=pre.hex(),after_hex=post.hex()));exp[o:o+16]=post
   rgba=decode(raw[92:],width,height);orig=decode(tx[s+92:e],width,height);outside=np.ones((height,width),bool);outside[t:b,l:r]=False;ck(np.array_equal(rgba[outside],orig[outside]),'protected RGBA');ck(rgba.tobytes()==Image.open(review).convert('RGBA').tobytes(),'decoded authority')
   Image.fromarray(rgba).save(W/(n+'_expected_decoded.png'));results.append(dict(name=n,group=group,native_sha256=H(raw),rgba_sha256=H(rgba.tobytes()),rectangle=rect,dimensions=[width,height],protected_blocks=width*height//16-len(edit)))
  exp=bytes(exp);ck(jam(exp)==m and parse(exp[a:z])==ns,'layout all headers');siblings=[]
  for n,(s,e,*_) in ns.items():
   ck(exp[a+s:a+s+92]==old[a+s:a+s+92],'every native header')
   if n not in names:ck(exp[a+s:a+e]==old[a+s:a+e],'sibling native');siblings.append(n)
  ck(apply(old,0,writes)==exp and apply(exp,0,writes,True)==old,'group full complement inverse');disjoint(writes)
  (W/(group+'.expected')).write_bytes(exp);newarchives[group]=exp
  delta += [dict(w,offset=w['offset']+fb[group]['sector']*2048) for w in writes]
  recon.append(dict(name=group,baseline_natives=len(ns),selected=names,unchanged_natives=siblings,changed_blocks=len(writes),allowed_blocks=len(allowed)))
 disjoint(delta);put('independent_delta.json',dict(writes=sorted(delta,key=lambda x:x['offset']),selected=results));put('preparation.json',dict(status='PREPARED_WAITING_PRODUCER_FREEZE',ISO012_opened=False,reconstruction=recon,selected=results,pins=len(before)))
 print('PREPARED',len(before),len(delta),flush=True)

if __name__=='__main__':prepare()
