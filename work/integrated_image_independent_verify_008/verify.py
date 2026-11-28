import sys,pathlib,json,hashlib,struct,copy
sys.dont_write_bytecode=True
R=pathlib.Path(__file__).resolve().parents[2]; W=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(R/'work/integrated_image_independent_verify_007'))
import verify as v
sys.path.insert(0,str(R/'work/film_banner_independent_verify_002_lights_revision'))
from independent_core import decode_bc3
from PIL import Image
ck=v.ck; H=v.H; fh=v.filehash
J=lambda p:json.loads((R/p).read_text('utf8'))
B=R/'build/poc_integrated_1010_007/KungFuChaos_Integrated1010_Spacing2_Loading_Locked_Dev_007.iso'
F=R/'build/poc_integrated_1010_008/KungFuChaos_Integrated1010_Loading_Locked_HUD11_Dev_008.iso'; S=v.S
OUT='build/poc_integrated_1010_008/'
def put(n,o):
 with (W/n).open('x',encoding='utf8') as f:json.dump(o,f,ensure_ascii=False,indent=2)
def natives(b):
 roots=list(v.chunks(b,0,len(b)));ck(len(roots)==1 and roots[0][0]==22,'TXD root');cs=list(v.chunks(b,*roots[0][1:]));ck(cs[0][0]==1 and cs[0][2]-cs[0][1]==4,'TXD header');count=struct.unpack_from('<H',b,cs[0][1])[0];out={}
 for t,a,z in cs[1:]:
  if t!=21:continue
  ns=list(v.chunks(b,a,z));ck(ns[0][0]==1,'native structure');s,e=ns[0][1:];ck(e-s>=92,'native size');name=b[s+8:s+40].split(b'\0')[0].decode('ascii');ck(name not in out,'duplicate name');out[name]=(s,e)
 ck(len(out)==count,'native count');return out
def fmt(b,s,e):
 rw,a,u,w,h,d,m,t,x,n=struct.unpack_from('<IHHHHBBBBI',b,s+72);ck((rw,a,u,d,m,t,x,n,e-s)==(1280,1,0,32,1,4,15,w*h,92+w*h),'BC3 metadata');return w,h

def main():
 pins=J(OUT+'frozen_pins.json');checked={}
 for name,h in pins.items():ck(fh(R/name)==h,'frozen pin '+name);checked[name]=h
 print('FROZEN_PINS_BEFORE_PASS',len(pins),flush=True)
 fs,sa=v.filesystem(S);fb,ba=v.filesystem(B);ff,fa=v.filesystem(F);ck(ff==fb and fa==ba,'007 metadata');ck(fs.keys()==ff.keys() and len(fs)==423,'original tree');ck(F.stat().st_size==B.stat().st_size==3482644480,'final length')
 old=v.asset(B,fb['global_en.group']);new=v.asset(F,ff['global_en.group']);a,z=v.member(old);ck(v.member(new)==(a,z),'JAM layout');tx=old[a:z];nt=new[a:z];ns=natives(tx);ck(natives(nt)==ns and len(ns)==73,'native geometry');ck(H(old)=='785fc82e09aa330107a692b35b8a5e2e66be9e67319d54f95683cd7b59f6afd8' and H(tx)=='d854a6f6fc4a1ab5ec442953b0fd30111208756aa98421d3dac4ff203f827ec9','007 group/TXD')
 literals={'hud_lights':'라이트!','hud_camera':'카메라!','hud_action':'액션!','hud_cut':'컷!','hud_that_a_wrap':'촬영 끝!','hud_1st':'1위','hud_2nd':'2위','hud_3rd':'3위','hud_4th':'4위','hud_time_penalty':'벌칙 +3초','hud_double_penalty':'벌칙 +6초'}
 wording='workspace/text/reports/graphics_wording_worklist_008.json';ck(fh(R/wording)=='934294a5cd1ba98411e31dfbb4b020a137513d282ead389e4c511da6e6d37790','wording index')
 specs=[('film_banner','film_banner_font_002_lights_revision','film_banner_native_002_lights_revision','077885e5e2b54eefa7af271f9ffa71423e6a199290b2c85dc0cc32ee263ea524','38a67b1fa9da219b8632d5cf577602cc8a9821e812bf30c5146f71eab09b85fb','744f3cfc4c72f45661e955f9624d9ecc605b010c6a9030d8dfe9205281b220e1'),('rank_penalty','rank_penalty_font_001','rank_penalty_native_001','ac2c015acfb4b143f1c0a42b06ebdaf041c5c6a742ad714838d43a9d727a9f75','52b2a684501ce06333e11a382b6c47677e4d2ec23ce3db046fd4e90114f6b280','6ae63f77af88a847654c221bac3f324c017630e79d2f7713984800f392873001')]
 allowed={};target={};details=[];expected=bytearray(old);sheet=Image.new('RGB',(1536,11*64),(24,24,24));rownum=0
 original_group=v.asset(S,fs['global_en.group']);oa,oz=v.member(original_group);ot=original_group[oa:oz];ons=natives(ot)
 for stem,artdir,candir,th,gh,sh in specs:
  selpath='work/'+artdir+'/development_selection_001.json';ck(fh(R/selpath)==sh,'selection');selection=J(selpath);C=R/'work'/candir/'candidate_001';ct=(C/'global_en.txd').read_bytes();cg=(C/'global_en.group').read_bytes();ck(H(ct)==th and H(cg)==gh and cg[a:z]==ct,'candidate pins/member');cn=natives(ct);ck(cn==ns,'candidate named offsets');plan=J('work/'+stem+'_native_plan_001/source_and_noop.json')
  for art in selection['selected_artworks']:
   name=art['name'];ck(art.get('text',art.get('literal'))==literals[name],'selected literal');entry=[x for x in J(wording)['entries'] if x['id'].endswith(':'+name)];ck(len(entry)==1 and entry[0]['draft_text']==literals[name],'current literal mapping');entry=entry[0]
   for pk,hk in [('source_png','source_png_sha256'),('proposal_path','proposal_sha256'),('review_path','review_sha256')]:ck(fh(R/entry[pk])==entry[hk],'wording provenance '+name)
   ck(fh(R/art['project_path'])==art['png_sha256'],'artwork input')
   s,e=ns[name];os,oe=ons[name];ck(tx[s:e]==ot[os:oe],'007 original native binding');sp=next(x for x in plan['english'] if x['name']==name);ck(H(tx[s:e])==sp['native_sha256'],'source native pin');w,h=fmt(nt,s,e);payload=nt[s+92:e];ck(nt[s:e]==ct[s:e],'selected complete native identity');rgba=decode_bc3(payload,w,h);base=decode_bc3(tx[s+92:e],w,h)
   with Image.open(C/(name+'_native.png')) as im:ck(im.size==(w,h) and im.convert('RGBA').tobytes()==rgba,'final preview pixel binding')
   with Image.open(R/entry['source_png']) as im:ck(im.convert('RGBA').tobytes()==base,'original source PNG mapping')
   edits=set(sp['proposed_edit']['editable_native_block_indices']);p=a+s+92
   for k in range(w*h//16):
    if k in edits:allowed[p+k*16]=name
    else:ck(old[p+k*16:p+(k+1)*16]==new[p+k*16:p+(k+1)*16],'protected native block')
   for y in range(h):
    for x in range(w):
     if y//4*(w//4)+x//4 not in edits:
      q=(y*w+x)*4;ck(rgba[q:q+4]==base[q:q+4],'protected decoded pixel')
   expected[p:a+e]=ct[s+92:e];target[name]=(p,a+e)
   for col,bg in enumerate([0,24,255]):sheet.paste(Image.alpha_composite(Image.new('RGBA',(w,h),(bg,bg,bg,255)),Image.frombytes('RGBA',(w,h),rgba)).convert('RGB'),(col*512,rownum*64))
   details.append(dict(name=name,literal=literals[name],native_sha256=H(nt[s:e]),payload_sha256=H(payload),rgba_sha256=H(rgba),preview_sha256=fh(C/(name+'_native.png')),source_literal=entry['source_text_transcription'],protected_pixels_exact=True));rownum+=1
 ck(bytes(expected)==new,'all unrelated JAM/TXD/header/member/padding exact');ck(set(target)==set(literals),'11 targets');sheet.save(W/'final_iso008_native_composites.png')
 plan=J(OUT+'expected_writes.json');composition=J('work/integrated_development_image_008/composition_plan.json');ck(plan['selected_literals']==composition['selected_literals']==literals,'declared literals')
 def check_delta(candidate,writes):
  ck(len(candidate)==len(old),'group length');exp=bytearray(old);seen=set()
  for wr in writes:
   k=wr['offset'];b=bytes.fromhex(wr['before_hex']);n=bytes.fromhex(wr['after_hex']);ck(k in allowed and wr['writer']==allowed[k],'protected/unregistered/wrong native');ck(k not in seen,'overlapping write');seen.add(k);ck(len(b)==len(n)==16 and b==old[k:k+16] and b!=n,'stale source/length');ck(n==new[k:k+16],'wrong selected candidate');exp[k:k+16]=n
  ck(bytes(exp)==candidate,'unregistered or missing bytes');return seen
 ws=composition['writes'];seen=check_delta(new,ws);ck(len(seen)==4757 and sum(x!=y for x,y in zip(old,new))==65976,'exact delta population');off=ff['global_en.group']['sector']*2048;ck(plan['hud11_delta_writes']==[dict(w,offset=w['offset']+off) for w in ws],'absolute plan conversion')
 negatives={}
 def reject(label,fn):
  try:fn()
  except (ValueError,KeyError,TypeError,struct.error) as ex:negatives[label]=str(ex)
  else:raise ValueError('NEGATIVE ACCEPTED '+label)
 reject('overlap',lambda:check_delta(new,ws+[ws[0]]));bad=copy.deepcopy(ws);bad[0]['before_hex']='ff'*16;reject('stale',lambda:check_delta(new,bad));reject('missing write',lambda:check_delta(new,ws[1:]));bad=copy.deepcopy(ws);bad[0]['writer']='fe_locked';reject('wrong native',lambda:check_delta(new,bad))
 for name,(p,e) in target.items():
  for label,k in [('native header',p-1),('protected payload',next(k for k in range(p,e,16) if k not in allowed))]:
   b=bytearray(new);b[k]^=1;reject(name+' '+label,lambda b=b:check_delta(bytes(b),ws))
 for label,k in [('JAM header',20),('TXD header',a+20),('other native',a+ns['fe_locked'][0]+92),('archive padding',len(new)-1)]:
  b=bytearray(new);b[k]^=1;reject(label,lambda b=b:check_delta(bytes(b),ws))
 reject('short group',lambda:check_delta(new[:-1],ws));reject('long group',lambda:check_delta(new+b'x',ws))
 oldlights=(R/'work/film_banner_native_001/candidate_001/global_en.txd').read_bytes();s,e=ns['hud_lights'];b=bytearray(new);b[a+s:a+e]=oldlights[s:e];reject('old 조명! substitution',lambda:check_delta(bytes(b),ws))
 print('PARSED_11_PREVIEWS_AND_NEGATIVES_PASS',flush=True)
 files=[]
 for key,e in sorted(fs.items()):
  if e['attr']&16:continue
  hs=[]
  for path,ent in [(S,e),(F,ff[key])]:
   h=hashlib.sha256();remain=ent['size']
   with path.open('rb') as f:
    f.seek(ent['sector']*2048)
    while remain:
     b=f.read(min(remain,8388608));ck(b,'file EOF');remain-=len(b);h.update(b)
   hs.append(h.hexdigest())
  files.append(dict(path=key,original=hs[0],final=hs[1]))
 changed=[x['path'] for x in files if x['original']!=x['final']];ck(len(files)==400 and set(changed)=={'default.xbe','front_end_en.group','global_en.group','loader_en.group'},'original 400 files')
 hashes={k:hashlib.sha256() for k in ['original','baseline','final','inverse']};pos=0;diff=0
 with S.open('rb') as s,B.open('rb') as b,F.open('rb') as f:
  while br:=b.read(8388608):
   fr=f.read(len(br));ck(fr==v.overlay(br,pos,old,new,off),'unregistered ISO change');inv=v.overlay(fr,pos,new,old,off);ck(inv==br,'whole inverse');
   for key,raw in [('original',s.read(len(br))),('baseline',br),('final',fr),('inverse',inv)]:hashes[key].update(raw)
   if br!=fr:diff+=sum(x!=y for x,y in zip(br,fr))
   pos+=len(br)
  ck(not s.read(1) and not f.read(1),'unexpected EOF')
 hh={k:h.hexdigest() for k,h in hashes.items()};ck(hh['original']==plan['source_sha256']=='3056e92c978abe7a3473b1f4d2833f00437c689690c853487583d74f1c8680f2','original hash');ck(hh['baseline']==hh['inverse']=='3b2942477e26db1e823bb66c27ae03c5323de7ab7bce6eaf38c1ec3b341d547f','007 inverse hash');ck(hh['final']=='91c008b970035fc2cedeb505d505b02d273c0603aac2d3b4a5c46d52c8c70b56' and diff==65976,'008 exact hash/diff')
 print('WHOLE_ISO_INVERSE_AND_400_FILES_PASS',flush=True)
 prefix=sorted(plan['writes'],key=lambda x:x['offset']);v.disjoint([(x['offset'],x['offset']+len(bytes.fromhex(x['before_hex'])),x['writer']) for x in prefix]);idx=0;pos=0
 with S.open('rb') as s,F.open('rb') as f:
  while sr:=s.read(8388608):
   exp=bytearray(sr)
   while idx<len(prefix) and prefix[idx]['offset']<pos+len(sr):
    wr=prefix[idx];k=wr['offset']-pos;b=bytes.fromhex(wr['before_hex']);n=bytes.fromhex(wr['after_hex']);ck(k>=0 and k+len(b)<=len(sr) and len(b)==len(n) and sr[k:k+len(b)]==b,'immutable prefix source');exp[k:k+len(n)]=n;idx+=1
   ck(f.read(len(sr))==bytes(exp),'prefix full write coverage');pos+=len(sr)
  ck(idx==len(prefix) and pos==plan['source_size'],'prefix size/count')
  for app in plan['appends']:
   ck(app['offset']==pos,'append continuity');raw=f.read(app['size']);ck(len(raw)==app['size'] and H(raw)==app['sha256'],'append extent');ent=ff[app['writer']];ck(ent['sector']*2048==pos and ent['size']==app['size'],'named appended extent');pos+=len(raw)
  ck(pos==plan['output_size']==3482644480 and not f.read(1),'final EOF')
 manifest=J(OUT+'manifest.json')
 for key,name in [('verification_sha256','verification.json'),('expected_writes_sha256','expected_writes.json'),('frozen_pins_sha256','frozen_pins.json'),('fault_tests_sha256','fault_tests.json')]:ck(fh(R/OUT/name)==manifest[key],'manifest link '+name)
 ck(manifest['sha256']==hh['final'] and manifest['bytes']==pos,'manifest final identity')
 for name,h in checked.items():ck(fh(R/name)==h,'postcheck frozen pin '+name)
 report=dict(status='PASS_INDEPENDENT_FINAL_STATIC',runtime='NOT_RUN',hashes=hh,final_bytes=pos,changed_bytes_vs007=diff,changed_BC3_blocks=4757,named_textures=73,changed_textures=11,unrelated_textures_exact007=62,files=400,directories=23,changed_files_vs_original=changed,unchanged_files_vs_original=396,filesystem_metadata_equal007=True,full_image_delta_and_inverse_byte_exact=True,original_prefix_writers=len(prefix),original_prefix_complete_coverage=True,append_extents=plan['appends'],exact_EOF=True,negative_controls=negatives,selected_textures=details,frozen_pins_before_after=len(checked),file_details=files,limits=['Static artifact verification only. Runtime NOT_RUN; LINEAR/WRAP does not establish final GPU behavior.','Only lights wording is user-approved. Overall artwork/runtime/release approval absent; non-distributable development image.','No repeated translation or visual style review. Exact selected candidate natives and decoded previews established.','Frozen scope is the producer-declared pin list, independently whole-hashed twice.'])
 put('verification.json',report);put('frozen_hashes_verified.json',checked);print('PASS_INDEPENDENT_FINAL_STATIC',flush=True)
if __name__=='__main__':main()
