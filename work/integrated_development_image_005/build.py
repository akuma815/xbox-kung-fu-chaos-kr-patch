import sys, pathlib, json, hashlib, struct, os, shutil
sys.dont_write_bytecode=True
W=pathlib.Path(__file__).resolve().parent; R=W.parents[1]; B=R/'build/poc_integrated_1010_005'
import iso003, jam005
H=lambda b:hashlib.sha256(b).hexdigest()
def ck(v,m):
 if not v:raise ValueError(m)
def enc(o):return (json.dumps(o,indent=2,ensure_ascii=False)+'\n').encode()
def put(p,b):
 with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 ck(p.read_bytes()==b,'write readback '+str(p))
def read(p):return (R/p).read_bytes()
def fh(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
SOURCE=R/'original/Kung Fu Chaos (USA, Asia) (En,Fr,De).iso'
SH='3056e92c978abe7a3473b1f4d2833f00437c689690c853487583d74f1c8680f2'
INPUTS={'global_en.group':('work/expanded_text_resources_006/global_en.group','b943db648f3e8a22a138d6b8b2c427b1320eb0db63addd0a3f9516270cbda430'),'front_end_en.group':('work/expanded_text_resources_005/spacing2/front_end_en.group','9557e551705ca50b95bf32be4adc5614a6ec22cd550926cc5012da970941a356'),'default.xbe':('work/inf_count_xbe_candidate_001/default.development.xbe','1cea620c68836001d3d193f41085fc6ba8186cd2cd7852a9ccf585b11442f4ce')}
LIMITS=['DEVELOPMENT ONLY / NON-DISTRIBUTABLE / NOT RUNTIME VERIFIED. Not a release candidate.','Spacing +2 explicitly selected as a NEW experimental variant to reduce static sampled credit overlap, not human product/quality approval or whole-screen no-overlap proof.','No actual Hangul runtime proof. Original XBE signature bytes preserved but original signed-header relationship invalidated; loader acceptance unverified.','Full parser entry/allocation/lifetime contracts, GPU 2048 texture support, residency, full-screen layout and save compatibility remain open.','No 195-byte alias hook, new save aliases, 22 unknown-route translations, title or image insertion. Original title preserved.','Ancillary ISO9660 PVD remains source bytes/volume length; appended raw image XDVDFS acceptance needs target verification.','Same-author final checking plus prior independent constituent review is not independent final-product review.']

def freeze():
 ck(not (W/'frozen_pins.json').exists() and not B.exists(),'freeze collision')
 pins={}
 for p in sorted(W.glob('*.py')):pins[str(p.relative_to(R)).replace('\\','/')]=fh(p)
 for path in ['work/expanded_text_resources_006/pins.json','work/expanded_text_resources_005/pins.json']:
  pins[path]=H(read(path))
  for p,h in json.loads(read(path)).items():
   ck(H(read(p))==h,'input drift '+p);ck(p not in pins or pins[p]==h,'pin disagreement');pins[p]=h
 for p,h in INPUTS.values():ck(H(read(p))==h,'selected drift');pins[p]=h
 put(W/'frozen_pins.json',enc(pins));print('FROZEN',len(pins),flush=True)

def prepare():
 pins=json.loads((W/'frozen_pins.json').read_bytes())
 for p,h in pins.items():ck(H(read(p))==h,'frozen drift '+p)
 # Fresh source-first constituent gate, read-only, cut before original ISO hash/report writes.
 code=(W/'constituent_review.py').read_text();prefix=code.split("iso=R/'original/")[0]
 g={'__file__':str(W/'constituent_review.py'),'__name__':'constituent_gate'};exec(compile(prefix,str(W/'constituent_review.py'),'exec'),g)
 assets={n:read(p)for n,(p,h) in INPUTS.items()}
 fs=iso003.parse_independent(SOURCE);size=SOURCE.stat().st_size
 ck(size==3478323200 and size%2048==0,'source geometry')
 ck(sum(e['kind']=='file'for e in fs.values())==400 and sum(e['kind']=='directory'for e in fs.values())==23,'source denominator')
 originals={};archives={};writes=[];appends=[];cursor=size
 with SOURCE.open('rb')as f:
  for name,data in assets.items():
   e=fs[name];f.seek(e['offset']);old=f.read(e['size']);originals[name]=old
   ck(old==read('extracted/disc/'+name),'source extracted inverse binding '+name)
   if name.endswith('.group'):
    profile=(4096,58)if name=='global_en.group'else(6144,109)
    om=jam005.parse(old,profile);nm=jam005.parse(data,profile);ck(list(om)==list(nm),'member identities')
    repl={n:nm[n]['data']for n in om if om[n]['data']!=nm[n]['data']}
    if name=='front_end_en.group':
     accepted=json.loads(read('work/frontend_longtext_independent_verify_001/acceptance.json'))
     expected={pathlib.Path(p).name:read('work/frontend_longtext_candidate_001/'+p)for p in accepted['output_hashes']if p.startswith('assets/')}
     expected['specialcredits.fes']=read('work/frontend_longtext_candidate_001/variants/spacing2/specialcredits.fes')
     ck(repl==expected,'frontend exact selected sources')
    packed,pw,pb=jam005.pack(old,repl,profile);ck(packed==data,'source-to-final archive complete bytes')
    inv,_,_=jam005.pack(data,{n:m['data']for n,m in om.items()},profile);ck(inv==old,'archive inverse')
    archives[name]={'members':len(om),'changed':len(repl),'preserved':len(om)-len(repl),'changed_names':list(repl),'source_inverse':True,'writes':pw,'body':pb}
    ck(len(repl)==(5 if name=='global_en.group'else 11),'changed member count')
    a=struct.pack('<II',e['sector'],e['size']);b=struct.pack('<II',cursor//2048,len(data))
    writes.append({'writer':name+' directory','offset':e['directory_entry_offset']+4,'before_hex':a.hex(),'after_hex':b.hex()})
    appends.append({'writer':name,'offset':cursor,'size':len(data),'sha256':H(data)});cursor+=len(data)
   else:
    ck(len(old)==len(data),'XBE size');i=0
    while i<len(old):
     if old[i]==data[i]:i+=1;continue
     start=i
     while i<len(old)and old[i]!=data[i]:i+=1
     writes.append({'writer':'count-loop XBE','offset':e['offset']+start,'before_hex':old[start:i].hex(),'after_hex':data[start:i].hex()})
  f.seek(32768);pvd=f.read(2048);ck(pvd[:7]==b'\x01CD001\x01'and pvd[156:190]==bytes(34),'PVD applicability')
  ck(struct.unpack_from('<I',pvd,80)[0]==struct.unpack_from('>I',pvd,84)[0]==size//2048,'PVD volume')
 writes.sort(key=lambda v:v['offset']);end=0;protected=[]
 for w in writes:
  a=bytes.fromhex(w['before_hex']);b=bytes.fromhex(w['after_hex']);o=w['offset'];ck(end<=o and o+len(a)<=size and len(a)==len(b),'overlap/bounds')
  protected.append([end,o]);end=o+len(a)
 protected.append([end,size])
 plan={'source_sha256':SH,'source_size':size,'output_size':cursor,'writes':writes,'appends':appends,'protected_ranges':protected,'ancillary_PVD_preserved':True,'selected_inputs':INPUTS,'limits':LIMITS,'archives':archives}
 return pins,assets,fs,plan

def transform(block,pos,writes):
 for w in writes:block=iso003.patch_chunk(block,pos,w['offset'],bytes.fromhex(w['before_hex']),bytes.fromhex(w['after_hex']))
 return block

def verify(target,assets,fs,plan):
 hs=hashlib.sha256();ho=hashlib.sha256();pos=changed=0
 with SOURCE.open('rb')as a,target.open('rb')as b:
  while x:=a.read(8*1024*1024):
   y=b.read(len(x));expected=transform(x,pos,plan['writes']);ck(y==expected,'unexpected final prefix/protected write')
   if x!=y:changed+=sum(i!=j for i,j in zip(x,y))
   hs.update(x);ho.update(y);pos+=len(x)
  for ap in plan['appends']:
   data=assets[ap['writer']];ck(b.tell()==ap['offset']and b.read(len(data))==data,'append bytes');ho.update(data)
  ck(not b.read(1),'unexplained tail')
 ck(hs.hexdigest()==SH and pos==plan['source_size'],'immutable source hash');ck(target.stat().st_size==plan['output_size'],'final length')
 ff=iso003.parse_independent(target);ck(ff.keys()==fs.keys(),'full filesystem population');rows=[]
 with SOURCE.open('rb')as a,target.open('rb')as b:
  for name,e in sorted(fs.items()):
   expected=dict(e)
   if name in ['global_en.group','front_end_en.group']:
    ap=next(p for p in plan['appends']if p['writer']==name);expected.update(offset=ap['offset'],sector=ap['offset']//2048,size=ap['size'])
   ck(ff[name]==expected,'filesystem metadata '+name)
   if e['kind']=='directory':continue
   a.seek(e['offset']);b.seek(ff[name]['offset']);ha=hashlib.sha256();hb=hashlib.sha256()
   if name in assets:
    x=a.read(e['size']);y=b.read(ff[name]['size']);ck(y==assets[name],'final extracted replacement');ha.update(x);hb.update(y)
   else:
    left=e['size']
    while left:
     x=a.read(min(left,8*1024*1024));y=b.read(len(x));ck(x and x==y,'unchanged file '+name);ha.update(x);hb.update(y);left-=len(x)
   rows.append({'path':name,'source_sha256':ha.hexdigest(),'output_sha256':hb.hexdigest(),'changed':ha.digest()!=hb.digest()})
 ck(len(rows)==400 and {r['path']for r in rows if r['changed']}==set(assets),'exact changed files')
 return {'status':'PASS_STATIC_DEVELOPMENT_ONLY','source_sha256':hs.hexdigest(),'output_sha256':ho.hexdigest(),'output_size':plan['output_size'],'actual_changed_prefix_bytes':changed,'files':400,'directories':23,'unchanged_files':397,'members':rows,'archives':plan['archives'],'primary_INF_records':1115,'selected_primary':1010,'source_retained':105,'unknown_route_retained':22,'XBE_exact_input_and_15_digests':True,'all_final_bytes_verified_against_immutable_source':True,'author_independent':False,'independent_final_product_review':'pending','limits':LIMITS}

def main():
 if '--freeze'in sys.argv:freeze();return
 pins,assets,fs,plan=prepare();target=B/'KungFuChaos_Integrated1010_Spacing2_Dev_005.iso'
 if '--verify'in sys.argv:
  ck(json.loads((B/'expected_writes.json').read_bytes())==plan,'persisted write plan drift');report=verify(target,assets,fs,plan)
  ck(json.loads((B/'verification.json').read_bytes())==report,'report reproducibility');print('READ_ONLY_VERIFICATION_PASS '+report['output_sha256']);return
 ck(not B.exists(),'build output collision');ck(shutil.disk_usage(B.parent).free>plan['output_size']+100*1024*1024,'disk space')
 B.mkdir();put(B/'expected_writes.json',enc(plan));put(B/'NON_DISTRIBUTABLE.txt',('\n'.join(LIMITS)+'\n').encode())
 partial=target.with_suffix('.iso.partial');pos=0;hs=hashlib.sha256();print('COPY_IMMUTABLE_SOURCE',flush=True)
 with SOURCE.open('rb')as a,partial.open('xb')as b:
  while x:=a.read(8*1024*1024):hs.update(x);b.write(transform(x,pos,plan['writes']));pos+=len(x)
  ck(pos==plan['source_size']and hs.hexdigest()==SH,'source full hash during copy')
  for ap in plan['appends']:ck(b.tell()==ap['offset'],'append placement');b.write(assets[ap['writer']])
  b.flush();os.fsync(b.fileno())
 print('VERIFY_COMPLETE_FINAL_PRODUCT',flush=True);report=verify(partial,assets,fs,plan)
 for p,h in pins.items():ck(H(read(p))==h,'postbuild source/tool drift '+p)
 put(B/'verification.json',enc(report));ck(not target.exists(),'final collision');partial.rename(target)
 put(B/'manifest.json',enc({'artifact':target.name,'sha256':report['output_sha256'],'bytes':report['output_size'],'inputs':INPUTS,'frozen_pins_sha256':fh(W/'frozen_pins.json'),'expected_writes_sha256':fh(B/'expected_writes.json'),'verification_sha256':fh(B/'verification.json'),'limits':LIMITS}))
 print(json.dumps({k:report[k]for k in ['status','output_sha256','output_size','actual_changed_prefix_bytes']},indent=2),flush=True)
if __name__=='__main__':main()
