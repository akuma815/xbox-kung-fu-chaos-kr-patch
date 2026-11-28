import sys,pathlib,json,hashlib,struct,copy,importlib.util
sys.dont_write_bytecode=True
import numpy as np
from PIL import Image,ImageDraw
R=pathlib.Path(__file__).resolve().parents[2];W=pathlib.Path(__file__).resolve().parent
s=importlib.util.spec_from_file_location('independent009',R/'work/integrated_image_independent_verify_009/verify.py');q=importlib.util.module_from_spec(s);s.loader.exec_module(q)
v=q.v;ck=q.ck;H=q.H;fh=q.fh;parse=q.parse;jam=q.jam;decode=q.decode;J=q.J
B=q.F;S=q.S;F=R/'build/poc_integrated_1010_010/KungFuChaos_Integrated1010_Loading_Locked_HUD57_Dev_010.iso'
OUT='build/poc_integrated_1010_010/';BASE=q.FINAL;FINAL='3f0fe601244c2db9c489871e7330a2c41cfb7671ef7d5cae879cbcf8c7124a8f'
def put(n,o): (W/n).write_text(json.dumps(o,ensure_ascii=False,indent=2),encoding='utf8')
FAMILIES=[('action_hud','001',14,'999f21d10a5fde4cc90ff35516c21442ff12f256a3119a123ee42fd6062b4dcf','088b0d3422e14c39ee401318a89c3e0f1f1be27d0d64fa33a97f3088ad09df10','FINAL_REPORT.md'),('outcome_hud','003',11,'66d3929c9f3eb055393a759704643ccdac00997a5b2016020b8864ae579c0a59','2c397779e04b144a10fe9bf407277ed8a63023f9be998566d613d1fabc6dd048','REPORT.md'),('life_hud','001',10,'c2742184f2c56c98b1287612c6e0ff023da3a831433a2dc81427d6a7542dbae8','8a0aa945bfe4cb0de05f519c2a5e5d096d341fd2b015c68eec762609a46a0fe2','REPORT.md'),('combo_score','001',6,'e1af0b257281bf2c435e319949f6644c8ee232914c340e3f8aa9c1e0e79c6159','de612a31057a82028bc101cfb926b0eaa0b34c05f63206ed7e0f4e16e6c24c69','REPORT.md')]
def main():
 before={}
 for p,h in J(OUT+'frozen_pins.json').items():ck(fh(R/p)==h,'pinned input '+p);before[p]=h
 for folder in ['work/integrated_image_independent_verify_009','work/integrated_development_image_010']+[f'work/{f}_independent_verify_001' for f,*_ in FAMILIES]:
  for p in (R/folder).rglob('*'):
   if p.is_file() and 'stdout' not in p.name: before[str(p.relative_to(R))]=fh(p)
 put('frozen_before.json',before);print('INPUT_PINS_PASS',len(before),flush=True)
 fs,sa=v.filesystem(S);fb,ba=v.filesystem(B);ff,fa=v.filesystem(F)
 ck(ff==fb and fa==ba,'metadata/allocation baseline identity');ck(fs.keys()==ff.keys() and len(ff)==423,'source tree 423');ck(F.stat().st_size==B.stat().st_size==3482644480 and S.stat().st_size==3478323200,'lengths')
 old=v.asset(B,fb['global_en.group']);new=v.asset(F,ff['global_en.group']);original=v.asset(S,fs['global_en.group']);members=jam(old);ck(jam(new)==members and len(members)==58,'58 named JAM layout');a,z,_=members['global_en.txd'];tx=old[a:z];nt=new[a:z];ns=parse(tx);ck(parse(nt)==ns and len(ns)==73,'73 named native layout');oa,oz,_=jam(original)['global_en.txd'];ot=original[oa:oz];ons=parse(ot)
 writes=[];allowed={};details=[];selected={};images={};expected=bytearray(old);family_results=[]
 for family,candidate,count,th,jh,report in FAMILIES:
  C=R/f'work/{family}_native_001/candidate_{candidate}';ct=(C/'global_en.txd').read_bytes();cg=(C/'global_en.group').read_bytes();ck(H(ct)==th and H(cg)==jh and cg[a:z]==ct,'selected candidate identity');ck(parse(ct)==ns and jam(cg)==members,'candidate named layout');review=R/f'work/{family}_independent_verify_001';ck('PASS' in (review/report).read_text('utf8'),'independent bounded PASS')
  p=json.loads((C/'write_plan.json').read_bytes());sel=p['selection'];spec=J(f'work/{family}_native_plan_001/source_and_noop.json');ck(len(sel['assets'])==count,'selected count');start=len(writes);fi=[]
  for name,art in sel['assets'].items():
   ck(name not in selected,'duplicate selected native');selected[name]=family;s,e,_,_=ns[name];os,oe,_,_=ons[name];sp=next(x for x in spec['english'] if x['name']==name);ck(tx[s:e]==ot[os:oe] and H(tx[s:e])==sp['native_sha256'],'immutable original source native');ck(nt[s:e]==ct[s:e],'actual selected frozen candidate');ck(nt[s:s+92]==tx[s:s+92],'native header');ck(fh(R/art['path'])==art['sha256'],'art pin')
   width,height=struct.unpack_from('<HH',nt,s+80);ck(struct.unpack_from('<IHHHHBBBBI',nt,s+72)==(1280,1,0,width,height,32,1,4,15,width*height),'BC3 native metadata')
   rect=art['mask']['rectangle_half_open'] if family=='action_hud' else sp['proposed_edit']['rectangle_half_open'];l,t,r,b=rect;ck(all(k%4==0 for k in rect),'block aligned');edit={yy*(width//4)+xx for yy in range(t//4,b//4) for xx in range(l//4,r//4)};declared=art['mask']['editable_blocks'] if family=='action_hud' else sp['proposed_edit']['editable_native_block_indices'];ck(edit==set(declared),'mask block conversion')
   for k in range(width*height//16):
    pos=a+s+92+k*16
    if k in edit:ck(pos not in allowed,'overlapping allowlist');allowed[pos]=name
    if old[pos:pos+16]!=new[pos:pos+16]:
     ck(k in edit,'protected block');writes.append(dict(writer=name,offset=pos,before_hex=old[pos:pos+16].hex(),after_hex=new[pos:pos+16].hex()));expected[pos:pos+16]=new[pos:pos+16]
   base=decode(tx[s+92:e],width,height);actual=decode(nt[s+92:e],width,height);outside=np.ones((height,width),bool);outside[t:b,l:r]=False;ck(np.array_equal(base[outside],actual[outside]),'protected RGBA');rp=review/(name+'_decoded.png')
   if rp.exists():ck(Image.open(rp).convert('RGBA').tobytes()==actual.tobytes(),'independent review decoded pixel identity')
   im=Image.fromarray(actual);im.save(W/(name+'_final_decoded.png'));images[name]=im;fi.append(name)
   details.append(dict(name=name,family=family,literal=art['literal'],native_sha256=H(nt[s:e]),original_native_sha256=H(ot[os:oe]),rgba_sha256=H(actual.tobytes()),native_iso_offset=ff['global_en.group']['sector']*2048+a+s,protected_blocks=width*height//16-len(edit),protected_pixels_exact=True,mask=rect))
  family_results.append(dict(family=family,candidate=candidate,natives=count,changed_blocks=len(writes)-start,TXD_sha256=th,group_sha256=jh,review_sha256=fh(review/report)))
  # All actual final pixels on three backgrounds at native and 75% diagnostic sizes; no gameplay claim.
  for scale in [1,.75]:
   sheet=Image.new('RGB',(1600,len(fi)*110+35),(38,38,38));dr=ImageDraw.Draw(sheet);dr.text((10,8),'ACTUAL ISO010 / STATIC NATIVE '+str(scale)+' / NOT GAMEPLAY / '+family,fill='white')
   for row,name in enumerate(fi):
    im=images[name];im=im.resize(tuple(round(d*scale) for d in im.size),Image.Resampling.BILINEAR);y=35+row*110;dr.text((8,y),name,fill='white')
    for col,bg in enumerate([24,112,235]):
     c=Image.new('RGBA',im.size,(bg,bg,bg,255));c.alpha_composite(im);sheet.paste(c.convert('RGB'),(8+col*530,y+20))
   sheet.save(W/(family+('_native.png' if scale==1 else '_75.png')))
 ck(len(selected)==41 and bytes(expected)==new and len(writes)==35958 and sum(x!=y for x,y in zip(old,new))==499354,'full expected write complement')
 siblings=[]
 for name,(s,e,_,_) in ns.items():
  ck(tx[s:s+92]==nt[s:s+92],'all73 headers')
  if name not in selected:
   ck(tx[s:e]==nt[s:e],'all32 siblings');os,oe,_,_=ons[name];siblings.append(dict(name=name,sha256=H(nt[s:e]),original_exact=nt[s:e]==ot[os:oe]))
 ck(len(siblings)==32,'sibling count');put('native_results.json',dict(selected=details,siblings=siblings,families=family_results));writes.sort(key=lambda w:w['offset']);put('independent_expected_writes.json',dict(baseline=BASE,final=FINAL,writes=writes))
 negatives={}
 def reject(label,fn):
  try:fn()
  except (ValueError,KeyError,TypeError,struct.error) as ex:negatives[label]=str(ex);return
  raise ValueError('NEGATIVE ACCEPTED '+label)
 def validate(candidate,ws,base=old):
  ck(base==old,'stale source');ck(len(candidate)==len(old),'length');exp=bytearray(base);seen=set()
  for wr in ws:
   pos=wr['offset'];bb=bytes.fromhex(wr['before_hex']);nn=bytes.fromhex(wr['after_hex']);ck(pos in allowed and wr['writer']==allowed[pos],'unregistered/protected writer');ck(pos not in seen,'overlap');seen.add(pos);ck(len(bb)==len(nn)==16 and bb==old[pos:pos+16] and bb!=nn,'old bytes/length');ck(nn==new[pos:pos+16],'selected target');exp[pos:pos+16]=nn
  ck(bytes(exp)==candidate,'missing/unexplained bytes')
 def flip(b,k):b=bytearray(b);b[k]^=1;return bytes(b)
 validate(new,writes)
 reject('overlap',lambda:validate(new,writes+[writes[0]]));reject('missing writer',lambda:validate(new,writes[1:]));reject('stale source',lambda:validate(new,writes,flip(old,0)));reject('old artifact',lambda:validate(old,writes));reject('short',lambda:validate(new[:-1],writes));reject('long EOF',lambda:validate(new+b'x',writes))
 bad=copy.deepcopy(writes);bad[0]['before_hex']='ff'*16;reject('wrong old bytes',lambda:validate(new,bad));bad=copy.deepcopy(writes);bad[0]['writer']='fe_locked';reject('wrong writer',lambda:validate(new,bad))
 for name,(s,e,_,_) in ns.items():
  reject(name+' header',lambda s=s:validate(flip(new,a+s+80),writes))
  if name not in selected:reject(name+' sibling',lambda s=s:validate(flip(new,a+s+92),writes))
  else:
   pos=next((pos for pos in range(a+s+92,a+e,16) if pos not in allowed),None)
   if pos is not None:reject(name+' protected',lambda pos=pos:validate(flip(new,pos),writes))
 for label,pos in [('JAM metadata',556),('TXD metadata',a+20),('archive padding',len(new)-1)]:reject(label,lambda pos=pos:validate(flip(new,pos),writes))
 print('41_ACTUAL_NATIVES_MASKS_NEGATIVES_PASS',flush=True)
 off=ff['global_en.group']['sector']*2048;hashes={k:hashlib.sha256() for k in ['original','baseline','final','inverse']};pos=0;diff=0
 with S.open('rb') as sf,B.open('rb') as bf,F.open('rb') as f:
  while br:=bf.read(8388608):
   fr=f.read(len(br));exp=v.overlay(br,pos,old,new,off);ck(fr==exp,'whole-image unexplained writes/complement');inv=v.overlay(fr,pos,new,old,off);ck(inv==br,'whole-image inverse');
   for k,data in [('original',sf.read(len(br))),('baseline',br),('final',fr),('inverse',inv)]:hashes[k].update(data)
   if br!=fr:diff+=sum(x!=y for x,y in zip(br,fr))
   pos+=len(br)
  ck(not f.read(1) and not sf.read(1),'EOF')
 hh={k:h.hexdigest() for k,h in hashes.items()};ck(hh['original']=='3056e92c978abe7a3473b1f4d2833f00437c689690c853487583d74f1c8680f2' and hh['baseline']==hh['inverse']==BASE and hh['final']==FINAL and diff==499354,'whole identities')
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
 ck(len(files)==400 and [x['path'] for x in files if x['baseline']!=x['final']]==['global_en.group'],'all 400 files versus009');changed=[x['path'] for x in files if x['original']!=x['final']];ck(set(changed)=={'default.xbe','front_end_en.group','global_en.group','loader_en.group'},'original changed four');ck(next(x['final'] for x in files if x['path']=='default.xbe')=='1cea620c68836001d3d193f41085fc6ba8186cd2cd7852a9ccf585b11442f4ce','unchanged XBE')
 print('WHOLE_IMAGE_INVERSE_PREFIX_APPEND_AND_400_FILES_PASS',flush=True)
 # Verify producer declarations only after independent actual-byte checks.
 decl=J(OUT+'expected_writes.json');ck(decl['writes']==plan['writes'],'inherited prefix declarations');ck(decl['source_size']==3478323200 and decl['output_size']==3482644480,'declared sizes');ck(decl['hud41_delta_writes']==[dict(w,offset=w['offset']+off) for w in writes],'producer delta matches independent derivation');ck(decl['selected_literals']=={x['name']:x['literal'] for x in details},'selected literals')
 for key in ['hud11_delta_writes','locked_delta_writes','movie_grade_delta_writes']:ck(decl[key]==J('build/poc_integrated_1010_009/expected_writes.json')[key],'inherited delta '+key)
 manifest=J(OUT+'manifest.json');ck(manifest['sha256']==FINAL and manifest['bytes']==3482644480,'manifest identity')
 for key,name in [('verification_sha256','verification.json'),('expected_writes_sha256','expected_writes.json'),('frozen_pins_sha256','frozen_pins.json'),('fault_tests_sha256','fault_tests.json')]:ck(fh(R/OUT/name)==manifest[key],'manifest link')
 for label,pos in [('volume metadata',65536),('filesystem metadata',ff['global_en.group']['entry']),('prefix slack',40000),('archive padding',off+len(new)-32),('EOF padding',F.stat().st_size-32)]:
  with B.open('rb') as f:f.seek(pos);base=f.read(32)
  with F.open('rb') as f:f.seek(pos);actual=f.read(32)
  ck(actual==v.overlay(base,pos,old,new,off),'good segment');reject(label,lambda pos=pos,base=base,actual=actual:ck(flip(actual,0)==v.overlay(base,pos,old,new,off),'unexplained whole image byte'))
 reject('image shorter',lambda:ck(F.stat().st_size-1==B.stat().st_size,'wrong size'));reject('image longer',lambda:ck(F.stat().st_size+1==B.stat().st_size,'wrong size'))
 after={p:fh(R/p) for p in before};ck(after==before,'frozen inputs after');put('frozen_after.json',after)
 put('verification.json',dict(status='PASS_STATIC_CHECKS_PENDING_PACKAGE_FREEZE',runtime='NOT_RUN',hashes=hh,bytes=3482644480,files=400,directories=23,changed_files_vs009=['global_en.group'],changed_files_vs_original=changed,unchanged_files_vs_original=396,jam_members=58,natives=73,unchanged_natives_vs009=32,changed_blocks=35958,changed_bytes=499354,selected_textures=details,whole_image_complement_and_inverse_exact=True,filesystem_metadata_padding_slack_EOF_preserved=True,original_prefix_writes=len(prefix),original_prefix_verified=True,append_extents=apps,negative_controls=negatives,frozen_files_before_after=len(before),file_details=files,limitations=['Static only. ISO010 runtime NOT_RUN. Prior runtime observations not transferred.','Human art/prose approval PENDING; non-distributable development only.','Existing independent parser/BC3 decoder architecture reused; no producer main or validator executed.','Family typography and consumer/composite checks inherited only via exact selected native and pinned independent reports; not re-performing full family audits.']))
 print('PASS_STATIC_CHECKS_PENDING_PACKAGE_FREEZE',flush=True)
if __name__=='__main__':main()
