import sys,pathlib,json,hashlib,struct,ast,copy
sys.dont_write_bytecode=True
import numpy as np
from PIL import Image,ImageDraw
R=pathlib.Path(__file__).resolve().parents[2];W=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(R/'work/integrated_image_independent_verify_007'))
import importlib.util
spec7=importlib.util.spec_from_file_location('independent_v7',R/'work/integrated_image_independent_verify_007/verify.py');v=importlib.util.module_from_spec(spec7);spec7.loader.exec_module(v)
ck=v.ck;H=v.H;fh=v.filehash
J=lambda p:json.loads((R/p).read_text('utf8'))
def put(n,o):
 with (W/n).open('w',encoding='utf8') as f:json.dump(o,f,ensure_ascii=False,indent=2)
# Extract only reviewed independent parser/decoder definitions, never producer mutation mains.
module=ast.parse((R/'work/movie_grade_independent_verify_001/independent_verify_v2.py').read_text('utf8'))
scope=dict(struct=struct,np=np,check=ck)
exec(compile(ast.Module(body=[n for n in module.body if isinstance(n,ast.FunctionDef) and n.name in ['chunks','parse','jam','decode']],type_ignores=[]),'independent_parser_decoder','exec'),scope)
parse,jam,decode=[scope[n] for n in ['parse','jam','decode']]
B=R/'build/poc_integrated_1010_008/KungFuChaos_Integrated1010_Loading_Locked_HUD11_Dev_008.iso'
F=R/'build/poc_integrated_1010_009/KungFuChaos_Integrated1010_Loading_Locked_HUD11_MovieGrades5_Dev_009.iso';S=v.S
OUT='build/poc_integrated_1010_009/'
BASE='91c008b970035fc2cedeb505d505b02d273c0603aac2d3b4a5c46d52c8c70b56';FINAL='d7d2cc44d9f6d719e1ddcdd00f7297d286ed9d9c6cc3030da30f75bbcbc122cd'
def main():
 pins=J(OUT+'frozen_pins.json');before={}
 for p,h in pins.items():ck(fh(R/p)==h,'frozen input '+p);before[p]=h
 # Independently chosen review/source scope supplements producer scope.
 for folder in ['work/movie_grade_native_plan_001','work/movie_grade_font_001','work/movie_grade_native_001','work/movie_grade_independent_verify_001','work/integrated_image_independent_verify_008']:
  for p in (R/folder).rglob('*'):
   if p.is_file():before[str(p.relative_to(R))]=fh(p)
 ck(fh(R/'work/movie_grade_independent_verify_001/FINAL_REPORT.md')=='37e1178566e9fcc6bbc086b6a2aa80e35ec89b4d39d10bef9cb369b5b36ba952','review identity')
 put('frozen_before.json',before);print('INPUTS_FROZEN',len(before),flush=True)
 fs,sa=v.filesystem(S);fb,ba=v.filesystem(B);ff,fa=v.filesystem(F)
 ck(ff==fb and fa==ba,'metadata/allocation baseline identity');ck(fs.keys()==ff.keys() and len(ff)==423,'source tree 423');ck(F.stat().st_size==B.stat().st_size==3482644480 and S.stat().st_size==3478323200,'lengths')
 old=v.asset(B,fb['global_en.group']);new=v.asset(F,ff['global_en.group']);members=jam(old);ck(jam(new)==members,'58 named JAM layout');a,z,_=members['global_en.txd'];tx=old[a:z];nt=new[a:z];ns=parse(tx);ck(parse(nt)==ns,'73 named native layout')
 C=R/'work/movie_grade_native_001/candidate_001';cg=(C/'global_en.group').read_bytes();ct=(C/'global_en.txd').read_bytes()
 ck(H(old)=='cbbbd6054a2cac3da9d3d396bdb0c78570c6059f4ef472d63eadfca9c85f80b8' and H(tx)=='5a3a007d669833c0d3f7ae1dddb4fc6e546b48a24fe003703ec3a69a0c8723d6','008 extracted identities')
 ck(H(cg)=='73935c15ae94e11907b9f53beead2eb9a9d61b86da6f5ec5a689db7e09bff084' and H(ct)=='529de22cfe03209067dcba5a9fb0568f838a66850d2f35e160b7ec64e3bca806','selected candidate identities');ck(cg[a:z]==ct and new==cg,'actual final candidate identity')
 spec=J('work/movie_grade_native_plan_001/source_and_noop.json');sel=J('work/movie_grade_native_001/selection.json')
 literals=dict(zip(['hud_colossal_hit','hud_sleeper_hit','hud_breakeven','hud_turkey','hud_straight_to_video'],['초대박','뜻밖의 흥행작','본전','망작','비디오 직행']))
 writes=[];allowed={};details=[];images={};expected=bytearray(old)
 for name,lit in literals.items():
  s,e,_,_=ns[name];sp=next(x for x in spec['english'] if x['name']==name);art=sel['assets'][name];ck(art['literal']==lit,'exact literal');ck(fh(R/art['path'])==art['sha256'],'art pin');ck(H(tx[s:e])==sp['native_sha256'],'source native pin')
  w,h=struct.unpack_from('<HH',nt,s+80);ck(struct.unpack_from('<IHHHHBBBBI',nt,s+72)==(1280,1,0,w,h,32,1,4,15,w*h) and e-s==92+w*h and nt[s:s+92]==tx[s:s+92],'native metadata/format');ck(nt[s:e]==ct[s:e],'selected native')
  l,t,r,b=sp['proposed_edit']['rectangle_half_open'];ck(all(k%4==0 for k in [l,t,r,b]),'block aligned mask');edit=set(yy*(w//4)+xx for yy in range(t//4,b//4) for xx in range(l//4,r//4));ck(edit==set(sp['proposed_edit']['editable_native_block_indices']),'independently reconstructed mask')
  protected=set(range(w*h//16))-edit;ck(protected==set(sp['proposed_edit']['protected_native_block_indices']),'mask complement')
  for k in range(w*h//16):
   p=a+s+92+k*16
   if k in edit:allowed[p]=name
   if old[p:p+16]!=new[p:p+16]:
    ck(k in edit,'protected block');writes.append(dict(writer=name,offset=p,before_hex=old[p:p+16].hex(),after_hex=new[p:p+16].hex()));expected[p:p+16]=new[p:p+16]
  base=decode(tx[s+92:e],w,h);actual=decode(nt[s+92:e],w,h);source=Image.open(R/sp['source_png']).convert('RGBA');ck(fh(R/sp['source_png'])==sp['source_png_sha256'] and source.tobytes()==base.tobytes(),'source PNG/decoded mapping')
  with Image.open(R/'work/movie_grade_independent_verify_001'/(name+'_decoded.png')) as im:ck(im.convert('RGBA').tobytes()==actual.tobytes(),'reviewed decoded pixel identity')
  outside=np.ones((h,w),bool);outside[t:b,l:r]=False;ck(np.array_equal(actual[outside],base[outside]),'protected decoded pixels');clean=base.copy();clean[t:b,l:r]=0;ck(H(clean.tobytes())==sp['proposed_edit']['clean_reference_rgba_sha256'],'clean reference');prepared=clean.copy();artpixels=np.array(Image.open(R/art['path']).convert('RGBA'));prepared[t:b,l:r]=artpixels[t:b,l:r];ck(H(prepared.tobytes())==art['composite_rgba_sha256'] and not np.any(artpixels[:,:,3][outside]),'source artwork composition');ck(np.array_equal(prepared[:,:,3],actual[:,:,3]),'exact alpha')
  im=Image.fromarray(actual);im.save(W/(name+'_final_decoded.png'));images[name]=im
  details.append(dict(name=name,literal=lit,native_sha256=H(nt[s:e]),rgba_sha256=H(actual.tobytes()),payload_sha256=H(nt[s+92:e]),protected_blocks=len(protected),protected_pixels_exact=True,alpha_exact=True,source_png=sp['source_png'],original_source_native_sha256=sp['native_sha256'],final_native_iso_offset=ff['global_en.group']['sector']*2048+a+s))
 ck(bytes(expected)==new and len(writes)==3070 and sum(x!=y for x,y in zip(old,new))==42553,'own plan complete group complement/population');ck(all(tx[s:e]==nt[s:e] for n,(s,e,_,_) in ns.items() if n not in literals),'all other 68 natives exact008')
 put('independent_expected_writes.json',dict(baseline=BASE,final=FINAL,writes=writes,allowed_block_offsets=allowed))
 for mode,scale in [('consumer',1),('consumer75',.75)]:
  sheet=Image.new('RGB',(920,900),(40,40,40));dr=ImageDraw.Draw(sheet);dr.text((10,8),'ACTUAL FINAL ISO009 / STATIC DECODE / NOT GAMEPLAY / '+mode,fill='white')
  for row,(name,im) in enumerate(images.items()):
   size=tuple(round(x*(.5 if row<2 else 1)*scale) for x in im.size);im=im.resize(size,Image.Resampling.BILINEAR);y=40+row*170;dr.text((10,y),name,fill='white')
   for col,bg in enumerate([24,112,235]):
    c=Image.new('RGBA',size,(bg,bg,bg,255));c.alpha_composite(im);sheet.paste(c.convert('RGB'),(col*300+10,y+25))
  sheet.save(W/('final_'+mode+'.png'))
 negatives={}
 def reject(label,fn):
  try:fn()
  except (ValueError,KeyError,TypeError,struct.error) as ex:negatives[label]=str(ex);return
  raise ValueError('NEGATIVE ACCEPTED '+label)
 def validate(candidate,ws,base=old):
  ck(base==old,'stale source');ck(len(candidate)==len(old),'length');exp=bytearray(base);seen=set()
  for wr in ws:
   p=wr['offset'];bb=bytes.fromhex(wr['before_hex']);nn=bytes.fromhex(wr['after_hex']);ck(p in allowed and wr['writer']==allowed[p],'unregistered/protected writer');ck(p not in seen,'overlap');seen.add(p);ck(len(bb)==len(nn)==16 and bb==old[p:p+16] and bb!=nn,'old bytes/length');ck(nn==new[p:p+16],'selected target');exp[p:p+16]=nn
  ck(bytes(exp)==candidate,'missing or unexplained bytes')
 def flip(b,k):b=bytearray(b);b[k]^=1;return bytes(b)
 validate(new,writes)
 reject('overlap',lambda:validate(new,writes+[writes[0]]));reject('missing writer',lambda:validate(new,writes[1:]));reject('stale source',lambda:validate(new,writes,flip(old,0)));reject('old artifact',lambda:validate(old,writes));reject('short',lambda:validate(new[:-1],writes));reject('long EOF',lambda:validate(new+b'x',writes))
 bad=copy.deepcopy(writes);bad[0]['before_hex']='ff'*16;reject('wrong old bytes',lambda:validate(new,bad));bad=copy.deepcopy(writes);bad[0]['writer']='fe_locked';reject('unexplained writer',lambda:validate(new,bad))
 for n in literals:
  s,e,_,_=ns[n];reject(n+' header',lambda s=s:validate(flip(new,a+s+80),writes));p=next((p for p in range(a+s+92,a+e,16) if p not in allowed),None)
  if p is not None:reject(n+' protected',lambda p=p:validate(flip(new,p),writes))
 for label,p in [('sibling',a+ns['fe_locked'][0]+92),('JAM metadata',556),('TXD metadata',a+20),('archive padding',len(new)-1)]:reject(label,lambda p=p:validate(flip(new,p),writes))
 reject('wrong literal selection',lambda:ck(sel['assets']['hud_turkey']['literal']==literals['hud_colossal_hit'],'wrong literal'));s,e,_,_=ns['hud_turkey'];bad=bytearray(new);bad[a+s:a+e]=old[a+s:a+e];reject('wrong literal original payload candidate',lambda:validate(bytes(bad),writes))
 print('FIVE_NATIVE_PIXELS_MASKS_PLAN_NEGATIVES_PASS',flush=True)
 off=ff['global_en.group']['sector']*2048;hashes={k:hashlib.sha256() for k in ['original','baseline','final','inverse']};pos=0;diff=0
 with S.open('rb') as sf,B.open('rb') as bf,F.open('rb') as f:
  while br:=bf.read(8388608):
   fr=f.read(len(br));exp=v.overlay(br,pos,old,new,off);ck(fr==exp,'whole-image unexplained writes/complement');inv=v.overlay(fr,pos,new,old,off);ck(inv==br,'whole-image inverse');
   for k,data in [('original',sf.read(len(br))),('baseline',br),('final',fr),('inverse',inv)]:hashes[k].update(data)
   if br!=fr:diff+=sum(x!=y for x,y in zip(br,fr))
   pos+=len(br)
  ck(not f.read(1) and not sf.read(1),'EOF')
 hh={k:h.hexdigest() for k,h in hashes.items()};ck(hh['original']=='3056e92c978abe7a3473b1f4d2833f00437c689690c853487583d74f1c8680f2' and hh['baseline']==hh['inverse']==BASE and hh['final']==FINAL and diff==42553,'whole identities')
 # Cumulative prefix inherited from independently verified 008; actual source bytes and whole prefix checked again.
 plan=J('build/poc_integrated_1010_008/expected_writes.json');prefix=sorted(plan['writes'],key=lambda x:x['offset']);v.disjoint([(x['offset'],x['offset']+len(bytes.fromhex(x['before_hex'])),x['writer']) for x in prefix]);idx=0;pos=0
 with S.open('rb') as sf,F.open('rb') as f:
  while sr:=sf.read(8388608):
   exp=bytearray(sr)
   while idx<len(prefix) and prefix[idx]['offset']<pos+len(sr):
    wr=prefix[idx];p=wr['offset']-pos;bb=bytes.fromhex(wr['before_hex']);nn=bytes.fromhex(wr['after_hex']);ck(p>=0 and p+len(bb)<=len(sr) and len(bb)==len(nn) and sr[p:p+len(bb)]==bb,'original-prefix source');exp[p:p+len(nn)]=nn;idx+=1
   ck(f.read(len(sr))==bytes(exp),'complete original prefix');pos+=len(sr)
  ck(idx==len(prefix) and pos==3478323200,'original prefix count');apps=[]
  for app in plan['appends']:
   ck(app['offset']==pos,'append continuity');raw=f.read(app['size']);ent=ff[app['writer']];ck(ent['sector']*2048==pos and ent['size']==app['size'],'append named location');expected_hash=H(new) if app['writer']=='global_en.group' else app['sha256'];ck(len(raw)==app['size'] and H(raw)==expected_hash,'append full content');apps.append(dict(app,sha256=expected_hash));pos+=len(raw)
  ck(pos==3482644480 and not f.read(1),'cumulative final EOF')
 files=[]
 for key,e in sorted(fs.items()):
  if e['attr']&16:continue
  hs=[]
  for path,ent in [(S,e),(B,fb[key]),(F,ff[key])]:
   h=hashlib.sha256();remain=ent['size']
   with path.open('rb') as f:
    f.seek(ent['sector']*2048)
    while remain:
     raw=f.read(min(remain,8388608));ck(raw,'file EOF');remain-=len(raw);h.update(raw)
   hs.append(h.hexdigest())
  files.append(dict(path=key,original=hs[0],baseline=hs[1],final=hs[2]))
 ck(len(files)==400 and [x['path'] for x in files if x['baseline']!=x['final']]==['global_en.group'],'all 400 files versus008');changed=[x['path'] for x in files if x['original']!=x['final']];ck(set(changed)=={'default.xbe','front_end_en.group','global_en.group','loader_en.group'},'original changed four');ck(next(x['final'] for x in files if x['path']=='default.xbe')=='1cea620c68836001d3d193f41085fc6ba8186cd2cd7852a9ccf585b11442f4ce','unchanged XBE')
 print('WHOLE_IMAGE_INVERSE_PREFIX_APPEND_AND_400_FILES_PASS',flush=True)
 # Producer declarations are checked only after independent actual-byte proof.
 decl=J(OUT+'expected_writes.json');ck(decl['writes']==plan['writes'],'inherited prefix declarations');ck(decl['source_size']==3478323200 and decl['output_size']==3482644480,'declared sizes')
 manifest=J(OUT+'manifest.json');ck(manifest['sha256']==FINAL and manifest['bytes']==3482644480,'manifest identity')
 after={p:fh(R/p) for p in before};ck(after==before,'frozen inputs after');put('frozen_after.json',after)
 put('verification.json',dict(status='PASS_INDEPENDENT_FINAL_STATIC',runtime='NOT_RUN',hashes=hh,bytes=3482644480,files=400,directories=23,changed_files_vs008=['global_en.group'],changed_files_vs_original=changed,unchanged_files_vs_original=396,jam_members=58,natives=73,unchanged_natives_vs008=68,changed_blocks=3070,changed_bytes=42553,selected_textures=details,whole_image_complement_and_inverse_exact=True,filesystem_metadata_padding_slack_EOF_preserved=True,original_prefix_writes=len(prefix),original_prefix_verified=True,append_extents=apps,negative_controls=negatives,frozen_files_before_after=len(before),file_details=files,limitations=['Static only. ISO009 has NOT RUN. ISO008 runtime observations are not transferred.','No final human art/prose approval; non-distributable development only.','Existing independent parsers and standards-correct four-color BC3 decoder reused read-only; no producer main/validator executed.']))
 print('PASS_INDEPENDENT_FINAL_STATIC',flush=True)
if __name__=='__main__':main()

