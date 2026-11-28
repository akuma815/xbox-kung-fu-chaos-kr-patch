import sys,pathlib,json,hashlib,struct,copy,importlib.util
sys.dont_write_bytecode=True
import numpy as np
from PIL import Image,ImageDraw
R=pathlib.Path(__file__).resolve().parents[2];W=pathlib.Path(__file__).resolve().parent
s=importlib.util.spec_from_file_location('independent010',R/'work/integrated_image_independent_verify_010/verify.py');q=importlib.util.module_from_spec(s);s.loader.exec_module(q)
v=q.v;ck=q.ck;H=q.H;fh=q.fh;parse=q.parse;jam=q.jam;decode=q.decode;J=q.J
B=q.F;S=q.S;F=R/'build/poc_integrated_1010_011/KungFuChaos_Integrated1010_HUD62_FallbackPNG_Dev_011.iso'
OUT='build/poc_integrated_1010_011/';BASE=q.FINAL;FINAL='5f4bd2c681fd367d2873e75a21d3715efc520073cbf06e27cbeb9867f1b71d56'
def put(n,o): (W/n).write_text(json.dumps(o,ensure_ascii=False,indent=2),encoding='utf8')
FAMILIES=[('feedback_hud','001',4,'19dd43e876402f2a4e14b138e604ad9869ea8ecd6fd784828a976034a6fc10da','28543fec27b7f8277343eca5bc9081a81fb340e64b070f02ee42f775fa87a0a5','REPORT.md'),('lives_label','002',1,'7f183c8dcdaa1d4980286a32f94955488799c1b339a5282e6b003398b89f7f76','4b5da0e95de800ecddd5ee88055ef163cc6c2af59d1db0942841a5ba29094250','REPORT.md')]

def main():
 before={}
 for p,h in J(OUT+'frozen_pins.json').items():ck(fh(R/p)==h,'pinned input '+p);before[p]=h
 for folder in ['work/integrated_image_independent_verify_010','work/feedback_hud_independent_verify_001','work/remaining_image_components_independent_001']:
  for p in (R/folder).rglob('*'):
   if p.is_file() and 'stdout' not in p.name: before[str(p.relative_to(R))]=fh(p)
 put('frozen_before.json',before);print('INPUT_PINS_PASS',len(before),flush=True)
 fs,sa=v.filesystem(S);fb,ba=v.filesystem(B);ff,fa=v.filesystem(F)
 pn=next(k for k in ff if k.endswith('load_error_en.png')); ef=copy.deepcopy(fb);ef[pn]['size']=1249;ck(ff==ef,'metadata sole PNG size difference');ck(fs.keys()==ff.keys() and len(ff)==423,'source tree 423');ck(F.stat().st_size==B.stat().st_size==3482644480 and S.stat().st_size==3478323200,'lengths')
 old=v.asset(B,fb['global_en.group']);new=v.asset(F,ff['global_en.group']);original=v.asset(S,fs['global_en.group']);members=jam(old);ck(jam(new)==members and len(members)==58,'58 named JAM layout');a,z,_=members['global_en.txd'];tx=old[a:z];nt=new[a:z];ns=parse(tx);ck(parse(nt)==ns and len(ns)==73,'73 named native layout');oa,oz,_=jam(original)['global_en.txd'];ot=original[oa:oz];ons=parse(ot)
 writes=[];allowed={};details=[];selected={};images={};expected=bytearray(old);family_results=[]
 for family,candidate,count,th,jh,report in FAMILIES:
  C=R/f'work/{family}_native_001/candidate_{candidate}';ct=(C/'global_en.txd').read_bytes();cg=(C/'global_en.group').read_bytes();ck(H(ct)==th and H(cg)==jh and cg[a:z]==ct,'selected candidate identity');ck(parse(ct)==ns and jam(cg)==members,'candidate named layout');review=R/('work/remaining_image_components_independent_001' if family=='lives_label' else f'work/{family}_independent_verify_001');ck('PASS' in (review/report).read_text('utf8'),'independent bounded PASS')
  p=json.loads((C/'write_plan.json').read_bytes());sel=p['selection'];spec=J('work/'+('life_hud' if family=='lives_label' else family)+'_native_plan_001/source_and_noop.json');ck(len(sel['assets'])==count,'selected count');start=len(writes);fi=[]
  for name,art in sel['assets'].items():
   ck(name not in selected,'duplicate selected native');selected[name]=family;s,e,_,_=ns[name];os,oe,_,_=ons[name];sp=next(x for x in spec['english'] if x['name']==name);ck(tx[s:e]==ot[os:oe] and H(tx[s:e])==sp['native_sha256'],'immutable original source native');ck(nt[s:e]==ct[s:e],'actual selected frozen candidate');ck(nt[s:s+92]==tx[s:s+92],'native header');ck(fh(R/art['path'])==art['sha256'],'art pin')
   width,height=struct.unpack_from('<HH',nt,s+80);ck(struct.unpack_from('<IHHHHBBBBI',nt,s+72)==(1280,1,0,width,height,32,1,4,15,width*height),'BC3 native metadata')
   rect=art['mask']['rectangle_half_open'] if family=='action_hud' else sp['proposed_edit']['rectangle_half_open'];l,t,r,b=rect;ck(all(k%4==0 for k in rect),'block aligned');edit={yy*(width//4)+xx for yy in range(t//4,b//4) for xx in range(l//4,r//4)};declared=art['mask']['editable_blocks'] if family=='action_hud' else sp['proposed_edit']['editable_native_block_indices'];ck(edit==set(declared),'mask block conversion')
   for k in range(width*height//16):
    pos=a+s+92+k*16
    if k in edit:ck(pos not in allowed,'overlapping allowlist');allowed[pos]=name
    if old[pos:pos+16]!=new[pos:pos+16]:
     ck(k in edit,'protected block');writes.append(dict(writer=name,offset=pos,before_hex=old[pos:pos+16].hex(),after_hex=new[pos:pos+16].hex()));expected[pos:pos+16]=new[pos:pos+16]
   base=decode(tx[s+92:e],width,height);actual=decode(nt[s+92:e],width,height);outside=np.ones((height,width),bool);outside[t:b,l:r]=False;ck(np.array_equal(base[outside],actual[outside]),'protected RGBA');rp=review/('lives_independent_native.png' if family=='lives_label' else name+'_decoded.png')
   if rp.exists():ck(Image.open(rp).convert('RGBA').tobytes()==actual.tobytes(),'independent review decoded pixel identity')
   im=Image.fromarray(actual);im.save(W/(name+'_final_decoded.png'));images[name]=im;fi.append(name)
   details.append(dict(name=name,family=family,literal=art['literal'],native_sha256=H(nt[s:e]),original_native_sha256=H(ot[os:oe]),rgba_sha256=H(actual.tobytes()),native_iso_offset=ff['global_en.group']['sector']*2048+a+s,protected_blocks=width*height//16-len(edit),protected_pixels_exact=True,mask=rect))
  family_results.append(dict(family=family,candidate=candidate,natives=count,changed_blocks=len(writes)-start,TXD_sha256=th,group_sha256=jh,review_sha256=fh(review/report)))
  # All actual final pixels on three backgrounds at native and 75% diagnostic sizes; no gameplay claim.
  for scale in [1,.75]:
   sheet=Image.new('RGB',(1600,len(fi)*180+35),(38,38,38));dr=ImageDraw.Draw(sheet);dr.text((10,8),'ACTUAL ISO011 / STATIC NATIVE '+str(scale)+' / NOT GAMEPLAY / '+family,fill='white')
   for row,name in enumerate(fi):
    im=images[name];im=im.resize(tuple(round(d*scale) for d in im.size),Image.Resampling.BILINEAR);y=35+row*180;dr.text((8,y),name,fill='white')
    for col,bg in enumerate([24,112,235]):
     c=Image.new('RGBA',im.size,(bg,bg,bg,255));c.alpha_composite(im);sheet.paste(c.convert('RGB'),(8+col*530,y+20))
   sheet.save(W/(family+('_native.png' if scale==1 else '_75.png')))
 ck(len(selected)==5 and bytes(expected)==new and len(writes)==1746 and sum(x!=y for x,y in zip(old,new))==23291,'full expected write complement')
 siblings=[]
 for name,(s,e,_,_) in ns.items():
  ck(tx[s:s+92]==nt[s:s+92],'all73 headers')
  if name not in selected:
   ck(tx[s:e]==nt[s:e],'all32 siblings');os,oe,_,_=ons[name];siblings.append(dict(name=name,sha256=H(nt[s:e]),original_exact=nt[s:e]==ot[os:oe]))
 ck(len(siblings)==68,'sibling count');put('native_results.json',dict(selected=details,siblings=siblings,families=family_results));writes.sort(key=lambda w:w['offset']);put('independent_expected_writes.json',dict(baseline=BASE,final=FINAL,writes=writes))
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
 print('5_ACTUAL_NATIVES_MASKS_NEGATIVES_PASS',flush=True)
 off=ff['global_en.group']['sector']*2048
 png=(R/'work/disc_error_png_candidate_001/load_error_en.png').read_bytes();ck(len(png)==1249 and H(png)=='225801bbe6932d4f002469435f32d73bfe5eb939fc9cd3c2e33b251a8ee05ed2','PNG fixed selection')
 ck(ff[pn]['sector']*2048==1569959936 and fb[pn]['size']==6121 and ff[pn]['entry']+8==1569957896,'PNG named location')
 pw=[]
 with S.open('rb') as src,B.open('rb') as oldf:
  for o,after in [(1569957896,bytes.fromhex('e1040000')),(1569959936,png)]:
   src.seek(o);prebytes=src.read(len(after));oldf.seek(o);ck(oldf.read(len(prebytes))==prebytes,'PNG immutable preimage');pw.append(dict(writer=pn,offset=o,before_hex=prebytes.hex(),after_hex=after.hex()))
 ck(pw[0]['before_hex']=='e9170000','PNG old size')
 delta=sorted([dict(w,offset=w['offset']+off) for w in writes]+pw,key=lambda w:w['offset'])
 def apply(raw,start,ws,inverse=False):
  out=bytearray(raw);end=start+len(raw)
  for w in ws:
   bb=bytes.fromhex(w['after_hex' if inverse else 'before_hex']);nn=bytes.fromhex(w['before_hex' if inverse else 'after_hex']);p=w['offset'];z=p+len(bb)
   if z<=start or p>=end:continue
   l=max(p,start);r=min(z,end);ck(raw[l-start:r-start]==bb[l-p:r-p],'source-first write preimage');out[l-start:r-start]=nn[l-p:r-p]
  return bytes(out)
 hashes={k:hashlib.sha256() for k in ['original','baseline','final','inverse']};pos=0;diff=0
 with S.open('rb') as sf,B.open('rb') as bf,F.open('rb') as f:
  while br:=bf.read(8388608):
   fr=f.read(len(br));ck(fr==apply(br,pos,delta),'whole-image exact expected writes');inv=apply(fr,pos,delta,True);ck(inv==br,'whole-image full inverse')
   for k,data in [('original',sf.read(len(br))),('baseline',br),('final',fr),('inverse',inv)]:hashes[k].update(data)
   if br!=fr:diff+=int(np.count_nonzero(np.frombuffer(br,dtype=np.uint8)!=np.frombuffer(fr,dtype=np.uint8)))
   pos+=len(br)
  ck(not f.read(1) and not sf.read(1),'EOF')
 hh={k:h.hexdigest() for k,h in hashes.items()};ck(hh['original']=='3056e92c978abe7a3473b1f4d2833f00437c689690c853487583d74f1c8680f2' and hh['baseline']==hh['inverse']==BASE and hh['final']==FINAL and diff==24412,'whole identities')
 put('independent_expected_writes.json',dict(baseline=BASE,final=FINAL,writes=delta))
 with B.open('rb') as bf,F.open('rb') as f:
  for label,o,n in [('PNG tail and sector slack',1569959936+1249,6144-1249),('PNG sector pointer',1569957892,4)]:
   bf.seek(o);f.seek(o);raw=bf.read(n);actual=f.read(n);ck(actual==raw,label);reject(label,lambda raw=raw:ck(flip(raw,0)==raw,'protected residual'))
 for label,o,n in [('PNG signature',1569959936,8),('PNG IEND',1569959936+1237,12),('PNG length field',1569957896,4)]:
  with B.open('rb') as bf,F.open('rb') as f:
   bf.seek(o);f.seek(o);br=bf.read(n);fr=f.read(n);ck(fr==apply(br,o,delta),'valid PNG segment');reject(label,lambda br=br,fr=fr,o=o:ck(flip(fr,0)==apply(br,o,delta),'bad PNG segment'))
 reject('whole009 candidate overwrite010',lambda:validate((R/'work/lives_label_native_001/candidate_002/global_en.group').read_bytes(),writes))
 # Cumulative prefix inherited from independently verified 008; actual source bytes and whole prefix checked again.
 plan=J('build/poc_integrated_1010_008/expected_writes.json');prefix=sorted(plan['writes']+pw,key=lambda x:x['offset']);v.disjoint([(x['offset'],x['offset']+len(bytes.fromhex(x['before_hex'])),x['writer']) for x in prefix]);idx=0;pos=0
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
 ck(len(files)==400 and [x['path'] for x in files if x['baseline']!=x['final']]==sorted(['global_en.group',pn]),'all 400 files versus010');changed=[x['path'] for x in files if x['original']!=x['final']];ck(set(changed)=={'default.xbe','front_end_en.group','global_en.group','loader_en.group',pn},'original changed four');ck(next(x['final'] for x in files if x['path']=='default.xbe')=='1cea620c68836001d3d193f41085fc6ba8186cd2cd7852a9ccf585b11442f4ce','unchanged XBE')
 print('WHOLE_IMAGE_INVERSE_PREFIX_APPEND_AND_400_FILES_PASS',flush=True)
 # Verify producer declarations only after independent actual-byte checks.
 decl=J(OUT+'expected_writes.json');ck(decl['writes']==prefix,'inherited prefix declarations');ck(decl['source_size']==3478323200 and decl['output_size']==3482644480,'declared sizes');ck(decl['hud5_delta_writes']==[dict(w,offset=w['offset']+off) for w in writes],'producer delta matches independent derivation');ck(decl['selected_literals']=={x['name']:x['literal'] for x in details},'selected literals')
 for key in ['hud41_delta_writes','hud11_delta_writes','locked_delta_writes','movie_grade_delta_writes']:ck(decl[key]==J('build/poc_integrated_1010_010/expected_writes.json')[key],'inherited delta '+key)
 manifest=J(OUT+'manifest.json');ck(manifest['sha256']==FINAL and manifest['bytes']==3482644480,'manifest identity')
 for key,name in [('verification_sha256','verification.json'),('expected_writes_sha256','expected_writes.json'),('frozen_pins_sha256','frozen_pins.json'),('fault_tests_sha256','fault_tests.json')]:ck(fh(R/OUT/name)==manifest[key],'manifest link')
 for label,pos in [('volume metadata',65536),('filesystem metadata',ff['global_en.group']['entry']),('prefix slack',40000),('archive padding',off+len(new)-32),('EOF padding',F.stat().st_size-32)]:
  with B.open('rb') as f:f.seek(pos);base=f.read(32)
  with F.open('rb') as f:f.seek(pos);actual=f.read(32)
  ck(actual==v.overlay(base,pos,old,new,off),'good segment');reject(label,lambda pos=pos,base=base,actual=actual:ck(flip(actual,0)==v.overlay(base,pos,old,new,off),'unexplained whole image byte'))
 reject('image shorter',lambda:ck(F.stat().st_size-1==B.stat().st_size,'wrong size'));reject('image longer',lambda:ck(F.stat().st_size+1==B.stat().st_size,'wrong size'))
 after={p:fh(R/p) for p in before};ck(after==before,'frozen inputs after');put('frozen_after.json',after)
 put('verification.json',dict(status='PASS_STATIC_CHECKS_PENDING_PACKAGE_FREEZE',runtime='NOT_RUN',hashes=hh,bytes=3482644480,files=400,directories=23,changed_files_vs010=['global_en.group',pn],changed_files_vs_original=changed,unchanged_files_vs_original=395,jam_members=58,natives=73,unchanged_natives_vs010=68,changed_blocks=1746,changed_bytes=23291,total_changed_bytes=diff,selected_textures=details,whole_image_complement_and_inverse_exact=True,filesystem_metadata_padding_slack_EOF_preserved=True,original_prefix_writes=len(prefix),original_prefix_verified=True,append_extents=apps,negative_controls=negatives,frozen_files_before_after=len(before),file_details=files,limitations=['Static only. ISO011 runtime NOT_RUN. Prior runtime observations not transferred.','Human art/prose approval PENDING; non-distributable development only.','Existing independent parser/BC3 decoder architecture reused; no producer main or validator executed.','Family typography and consumer/composite checks inherited only via exact selected native and pinned independent reports; not re-performing full family audits.']))
 print('PASS_STATIC_CHECKS_PENDING_PACKAGE_FREEZE',flush=True)
if __name__=='__main__':main()
