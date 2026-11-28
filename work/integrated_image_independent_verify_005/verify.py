import pathlib,struct,hashlib,json,re,io,copy
R=pathlib.Path(__file__).resolve().parents[2]; W=pathlib.Path(__file__).resolve().parent
S=R/'original/Kung Fu Chaos (USA, Asia) (En,Fr,De).iso'; T=R/'build/poc_integrated_1010_005/KungFuChaos_Integrated1010_Spacing2_Dev_005.iso'
H=lambda b:hashlib.sha256(b).hexdigest()
def ck(v,m):
 if not v:raise ValueError(m)
def rd(p):return (R/p).read_bytes()
def js(p):return json.loads(rd(p))
def u(b,p):return struct.unpack_from('<I',b,p)[0]
def put(n,o):
 with (W/n).open('x',encoding='utf8')as f:json.dump(o,f,ensure_ascii=False,indent=2);f.write('\n')
def disjoint(r):
 r=sorted(r);ck(all(a[1]<=b[0] for a,b in zip(r,r[1:])),'sector or interval ownership collision')
def filesystem(path):
 entries={};allocated=[(32,33,'volume')];visited=set()
 with path.open('rb')as f:
  f.seek(65536);v=f.read(2048);ck(v[:20]==v[-20:]==b'MICROSOFT*XBOX*MEDIA','volume signature')
  def directory(prefix,sector,size):
   ck((sector,size)not in visited,'directory reuse');visited.add((sector,size));ck(size and sector*2048+size<=path.stat().st_size,'directory bounds')
   allocated.append((sector,sector+(size+2047)//2048,prefix+'/'));f.seek(sector*2048);data=f.read(size);nodes=set();intervals=[]
   def node(p):
    ck(p not in nodes and p+14<=size,'directory node');nodes.add(p)
    left,right,start,n,attr,nlen=struct.unpack_from('<HHIIBB',data,p);ck(nlen and p+14+nlen<=size,'name bounds')
    name=data[p+14:p+14+nlen].decode('ascii');ck(not any(c in name for c in '/\\\0:')and name not in ('.','..'),'name')
    key=prefix+'/'+name if prefix else name;ck(key.casefold()not in entries,'duplicate');ck(start*2048+n<=path.stat().st_size,'file bounds')
    entries[key.casefold()]={'path':key,'sector':start,'size':n,'attr':attr,'entry':sector*2048+p,'left':left,'right':right}
    intervals.append((p,p+14+nlen,key))
    if attr&16:
     if n:directory(key,start,n)
    elif n:allocated.append((start,start+(n+2047)//2048,key))
    if left:node(left*4)
    if right:node(right*4)
   node(0);disjoint(intervals)
  directory('',u(v,20),u(v,24))
 disjoint(allocated);return entries,allocated

def archive(blob,head,count):
 ck(blob[:4]==b'JAM1'and u(blob,4)==head and u(blob,8)==len(blob)-head and u(blob,540)==0 and u(blob,544)==count and u(blob,548)==24,'JAM header')
 ck(len(blob)%2048==0,'JAM alignment');out={};cursor=head
 for idx in range(count):
  p=556+idx*28;namepos=p+u(blob,p+4);ck(556+28*count<=namepos<head,'JAM name')
  name=blob[namepos:blob.index(0,namepos,head)].decode('ascii');ck(name not in out,'JAM duplicate')
  start=u(blob,p+8)*2048;n=u(blob,p+12);end=((start+n+2047)//2048)*2048
  ck(start==cursor and n>0 and end<=len(blob),'JAM ownership/order');ck(blob[start+n:end]==bytes(end-start-n),'JAM padding')
  out[name]=(p,blob[start:start+n]);cursor=end
 ck(cursor==len(blob),'JAM tail');return out

def reassemble(original,head,members,replacements):
 header=bytearray(original[:head]);pieces=[];position=head
 for name,(p,data)in members.items():
  data=replacements.get(name,data);struct.pack_into('<II',header,p+8,position//2048,len(data));pad=bytes((-len(data))%2048);pieces.extend([data,pad]);position+=len(data)+len(pad)
 struct.pack_into('<I',header,8,position-head);return bytes(header)+b''.join(pieces)

def inf(blob):
 ck(blob[:2]==b'\xff\xfe'and len(blob)%2==0,'INF encoding');text=blob[2:].decode('utf-16le');ck(text.startswith('[strings]\r\n'),'INF section');result={}
 for line in text[11:].splitlines(keepends=True):
  m=re.fullmatch(r'([A-Za-z0-9_]+)( += ")(.*)("\r\n)',line);ck(m is not None and '\0'not in line,'INF grammar');ck(m[1]not in result,'INF duplicate');result[m[1]]=(m[1]+m[2],m[3],m[4],line)
 ck(len(result)==1115,'INF population');return result

def prefix_expected(source,pos,writes):
 result=bytearray(source)
 for w in writes:
  start=w['offset'];a=bytes.fromhex(w['before_hex']);b=bytes.fromhex(w['after_hex']);lo=max(start,pos);hi=min(start+len(a),pos+len(source))
  if lo<hi:
   ck(source[lo-pos:hi-pos]==a[lo-start:hi-start],'write source condition');result[lo-pos:hi-pos]=b[lo-start:hi-start]
 return bytes(result)

def main():
 fs,owners=filesystem(S);ft,finalowners=filesystem(T);ck(len(fs)==423 and sum(not e['attr']&16 for e in fs.values())==400,'tree denominator');ck(fs.keys()==ft.keys(),'tree names')
 plan=js('build/poc_integrated_1010_005/expected_writes.json');manifest=js('build/poc_integrated_1010_005/manifest.json')
 ck(H(rd('build/poc_integrated_1010_005/expected_writes.json'))==manifest['expected_writes_sha256'],'plan manifest binding')
 assets={};olds={};file_report=[]
 with S.open('rb')as a,T.open('rb')as b:
  for name,e in sorted(fs.items()):
   final=ft[name];expected=dict(e)
   if name in ('global_en.group','front_end_en.group'):
    ap=next(v for v in plan['appends']if v['writer']==name);expected.update(sector=ap['offset']//2048,size=ap['size'])
   ck(final==expected,'tree metadata '+name)
   if e['attr']&16:continue
   a.seek(e['sector']*2048);b.seek(final['sector']*2048);ha=hashlib.sha256();hb=hashlib.sha256()
   if name in manifest['inputs']:
    old=a.read(e['size']);data=b.read(final['size']);assets[name]=data;olds[name]=old;ha.update(old);hb.update(data)
    p,h=manifest['inputs'][name];ck(H(data)==h and data==rd(p),'actual final member '+name);ck(old==rd('extracted/disc/'+name),'source extract binding')
   else:
    remaining=e['size']
    while remaining:
     x=a.read(min(4194304,remaining));y=b.read(len(x));ck(x and x==y,'raw preservation '+name);ha.update(x);hb.update(y);remaining-=len(x)
   file_report.append({'path':name,'source_sha256':ha.hexdigest(),'final_sha256':hb.hexdigest(),'changed':ha.digest()!=hb.digest()})
 ck(sum(v['changed']for v in file_report)==3,'397 unchanged')
 print('TREE_AND_400_FILES_PASS',flush=True)
 # Reconstruct both actual final archives directly from immutable source members and declared individual source assets.
 src=archive(olds['global_en.group'],4096,58);dst=archive(assets['global_en.group'],4096,58)
 sr=inf(src['strings.inf'][1]);fr=inf(dst['strings.inf'][1]);ck(list(sr)==list(fr),'INF identities/order')
 catalog=js('workspace/text/reports/draft_worklist_017.json');audit=js('work/analysis/ui_font_requirements_018.json');cat={x['id']:x for x in catalog['records']};routes={x['id']:x for x in audit['entries']};ck(len(cat)==len(routes)==1032 and cat.keys()==routes.keys(),'catalog/route population')
 selected=unknown=sourceonly=0;draftcache={};lines=['[strings]\r\n']
 for key,(pre,value,post,line)in sr.items():
  ident='global_en:'+key
  if ident not in cat:sourceonly+=1;expected=line
  else:
   c=cat[ident];r=routes[ident];ck(c['source_key']==key and c['source_text']==value and c['source_line_sha256']==H(line.encode('utf-16le')),'source wording')
   ck(c['draft_text']==r['draft_text']and c['wording_id']==r['wording_id']and c['distribution_eligible']is False and c['human_approval']=='not_received','selection policy')
   p=c['draft_path'];raw=rd(p);ck(H(raw)==c['draft_sha256'],'draft identity')
   if p not in draftcache:draftcache[p]={x['id']:x for x in json.loads(raw)['entries']}
   ck(draftcache[p][ident]['draft_text']==c['draft_text'],'draft content')
   if r['required_font_families']:
    ck(not r['unknown_route'],'selected route');selected+=1;expected=pre+c['draft_text']+post
   else:unknown+=1;expected=line
  ck(fr[key][3]==expected,'actual final INF '+key);lines.append(expected)
 ck((selected,unknown,sourceonly)==(1010,22,83),'1010/105 counts')
 replacement={'strings.inf':b'\xff\xfe'+''.join(lines).encode('utf-16le')}
 for n in ['global_en.txd','fe_font_simple.abc','fe_font_ornate.abc','fe_font_system.abc']:replacement[n]=rd('work/expanded_font_dictionary_007_three_font/assets/'+n)
 archive_report={}
 for name,head,count,repl in [('global_en.group',4096,58,replacement),('front_end_en.group',6144,109,None)]:
  original=olds[name];final=assets[name];sm=archive(original,head,count);fm=archive(final,head,count);ck(list(sm)==list(fm),'archive identities')
  if repl is None:
   accepted=js('work/frontend_longtext_independent_verify_001/acceptance.json');repl={}
   for path,h in accepted['output_hashes'].items():
    if path.startswith('assets/')or path=='variants/spacing2/specialcredits.fes':
     raw=rd('work/frontend_longtext_candidate_001/'+path);ck(H(raw)==h,'frontend source pin');repl[pathlib.Path(path).name]=raw
  ck(reassemble(original,head,sm,repl)==final,'complete archive reconstruction '+name)
  changed=[n for n in sm if sm[n][1]!=fm[n][1]];ck(set(changed)==set(repl)and len(changed)==(5 if count==58 else 11),'archive changed population')
  ck(reassemble(final,head,fm,{n:x[1]for n,x in sm.items()})==original,'archive inverse')
  archive_report[name]={'count':count,'changed':changed,'raw_preserved':count-len(changed),'members':{n:H(v[1])for n,v in fm.items()},'full_reconstruction':True}
 # Bound final executable change, not merely hash identity.
 x=olds['default.xbe'];y=assets['default.xbe'];ck(len(x)==len(y)==3653632 and y[:4]==b'XBEH','XBE identity')
 ck(x[0x126722:0x126747]==bytes.fromhex('33c93bc1894b047e1ceb038d490066833c4e0d750b66837c4e020a7503ff4304413bc87ce9'),'source code')
 ck(y[0x126722:0x126747]==bytes.fromhex('31c9894b0489f039e8731a9090906683380d750a668378020a7503ff430483c00239e872e9'),'final code')
 diffs=[i for i,(a,b)in enumerate(zip(x,y))if a!=b];ck(len(diffs)==53 and all(0x126722<=i<0x126747 or 0x390<=i<0x3a4 for i in diffs),'XBE bounded diff');ck(x[4:260]==y[4:260],'signature bytes')
 sections=[]
 for blob in [x,y]:
  ck(u(blob,0x11c)==15,'section population');base=u(blob,0x104);table=u(blob,0x120)-base
  for i in range(15):
   p=table+56*i;off=u(blob,p+12);size=u(blob,p+16);ck(off+size<=len(blob),'section bounds');ck(hashlib.sha1(struct.pack('<I',size)+blob[off:off+size]).digest()==blob[p+36:p+56],'section digest')
   if blob is y:sections.append({'offset':off,'size':size,'sha1':blob[p+36:p+56].hex()})
 # Independently derive every prefix writer and appendix, then compare persisted plan.
 expected=[];appends=[];cursor=S.stat().st_size
 for name in ['global_en.group','front_end_en.group']:
  e=fs[name];raw=assets[name];expected.append({'writer':name+' directory','offset':e['entry']+4,'before_hex':struct.pack('<II',e['sector'],e['size']).hex(),'after_hex':struct.pack('<II',cursor//2048,len(raw)).hex()});appends.append({'writer':name,'offset':cursor,'size':len(raw),'sha256':H(raw)});ck(cursor%2048==len(raw)%2048==0,'append alignment');cursor+=len(raw)
 runs=[]
 for i in diffs:
  if runs and i==runs[-1][-1]+1:runs[-1].append(i)
  else:runs.append([i])
 for run in runs:
  start=run[0];end=run[-1]+1;expected.append({'writer':'count-loop XBE','offset':fs['default.xbe']['sector']*2048+start,'before_hex':x[start:end].hex(),'after_hex':y[start:end].hex()})
 expected.sort(key=lambda w:w['offset']);ck(expected==plan['writes']and appends==plan['appends'],'independently derived full write plan')
 disjoint([(w['offset'],w['offset']+len(bytes.fromhex(w['before_hex'])),w['writer'])for w in expected]);protected=[];end=0
 for w in expected:protected.append([end,w['offset']]);end=w['offset']+len(bytes.fromhex(w['before_hex']))
 protected.append([end,S.stat().st_size]);ck(protected==plan['protected_ranges'],'protected complement');ck(cursor==T.stat().st_size==plan['output_size']==3482644480,'final geometry')
 print('FINAL_ARCHIVES_INF_XBE_AND_DERIVED_PLAN_PASS',flush=True)
 # One whole-source hash, streamed with complete final prefix comparison. No fixture hashes the source ISO.
 hs=hashlib.sha256();ht=hashlib.sha256();pos=changed=0
 with S.open('rb')as a,T.open('rb')as b:
  while raw:=a.read(8388608):
   actual=b.read(len(raw));want=prefix_expected(raw,pos,expected);ck(actual==want,'unexplained/missing prefix bytes');hs.update(raw);ht.update(actual)
   if raw!=actual:changed+=sum(a!=b for a,b in zip(raw,actual))
   pos+=len(raw)
  for ap in appends:
   ck(b.tell()==ap['offset'],'append order');raw=b.read(ap['size']);ck(raw==assets[ap['writer']],'actual append complete bytes');ht.update(raw)
  ck(not b.read(1),'unexplained tail')
 ck(hs.hexdigest()=='3056e92c978abe7a3473b1f4d2833f00437c689690c853487583d74f1c8680f2','whole source hash');ck(ht.hexdigest()=='671a899a746aeb7471eec8987fd948b640193ee0d66e64049c2568989786779f','whole final hash')
 # Small meaningful adversarial controls on actual parser/check boundaries, never mutate files.
 controls=[]
 def reject(label,fn):
  try:fn()
  except (ValueError,UnicodeError,struct.error):controls.append(label);return
  raise ValueError('negative control accepted: '+label)
 damaged=bytearray(assets['global_en.group']);struct.pack_into('<I',damaged,556+8,1);reject('JAM overlapping/header member',lambda:archive(damaged,4096,58))
 padded=bytearray(assets['global_en.group']);pm=archive(padded,4096,58)
 for n,(p,data)in pm.items():
  start=u(padded,p+8)*2048;stop=start+len(data)
  if stop%2048:padded[stop]=1;break
 reject('JAM nonzero padding',lambda:archive(padded,4096,58))
 reject('sector collision',lambda:disjoint([(10,12,'a'),(11,13,'b')]))
 malformed=replacement['strings.inf'].replace(b'\r\x00\n\x00',b'\n\x00\n\x00',1);reject('INF grammar corruption',lambda:inf(malformed))
 sample=b'0123456789';wr=[{'offset':3,'before_hex':b'34'.hex(),'after_hex':b'AB'.hex()}];ck(prefix_expected(sample,0,wr)==b'012AB56789','valid write fixture')
 reject('source write mismatch',lambda:prefix_expected(b'012X456789',0,wr))
 reject('unregistered prefix mutation',lambda:ck(b'X12AB56789'==prefix_expected(sample,0,wr),'prefix equality'))
 reject('missing planned write',lambda:ck(sample==prefix_expected(sample,0,wr),'prefix equality'))
 report={'status':'PASS_INDEPENDENT_FINAL_ARTIFACT_STATIC_ONLY','source_sha256':hs.hexdigest(),'final_sha256':ht.hexdigest(),'final_bytes':cursor,'files':400,'directories':23,'unchanged_files':397,'prefix_changed_bytes':changed,'append_bytes':cursor-pos,'all_final_bytes_independently_reconstructed_or_source_preserved':True,'producer_or_checker_imports':False,'full_source_hash_passes':1,'primary_INF':{'records':1115,'draft_selected':selected,'raw_retained':105,'unknown_route':unknown,'source_only':sourceonly},'XBE':{'changed_bytes':53,'sections':sections,'signature_bytes_preserved_not_validated':True},'archives':archive_report,'files_detail':file_report,'source_sector_owners':owners,'final_sector_owners':finalowners,'derived_writes':expected,'derived_appends':appends,'negative_controls_rejected':controls,'limits':['Static only. Not runtime or release approval.','No loader acceptance, full parser/allocation/lifetime, GPU 2048 support, residency, visual quality, save compatibility or gameplay proof.','Spacing +2 is an explicit development alternative, not human quality selection.','Original ancillary ISO9660 PVD volume length retained; appended XDVDFS guest acceptance unproved.','Original Korean title graphics not inserted; no game execution or GUI operations.']}
 put('verification.json',report);print(json.dumps({k:report[k]for k in ['status','final_sha256','files','directories','unchanged_files','prefix_changed_bytes','negative_controls_rejected']},indent=2),flush=True)
if __name__=='__main__':main()
