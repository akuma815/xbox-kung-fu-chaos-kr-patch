"""Independent frozen UI667 artifact audit. No product-builder imports or UI.
Sources of truth: immutable disc, catalog013/audit014 and accepted font bytes.
All reports are create-only. This does not establish runtime acceptance.
"""
import argparse, collections, hashlib, json, math, re, struct, sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
HERE=Path(__file__).resolve().parent
H=lambda b:hashlib.sha256(b).hexdigest()
U=lambda b,o:struct.unpack_from('<I',b,o)[0]
F=lambda x:struct.unpack('<f',struct.pack('<f',x))[0]
S=2048
N=3478323200
SH='3056e92c978abe7a3473b1f4d2833f00437c689690c853487583d74f1c8680f2'
OH='2175ddb821559f61757c310baa85ceea176c2252ae66c4aa3fd9daf43a3be417'
RH='30abef31d4f98907f80430b09a7cbda299ee3f64206aa758ddafb84d2d7e8bad'
SRC=ROOT/'original/Kung Fu Chaos (USA, Asia) (En,Fr,De).iso'
ISO=ROOT/'build/poc_ui_667_004/KungFuChaos_UI667_Dev_004.iso'
def ck(v,msg):
 if not v:raise ValueError(msg)
def read(p):return (ROOT/p).read_bytes()
def js(p):return json.loads(read(p))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def pin(p,h):
 b=read(p);ck(H(b)==h,'Stale fixed input '+p);return b
def save(p,x):
 b=(json.dumps(x,ensure_ascii=False,indent=2,allow_nan=False)+'\n').encode()
 with p.open('xb') as f:f.write(b)
 ck(p.read_bytes()==b,'Report readback')
def xiso(path):
 total=path.stat().st_size;entries={};spans=[];tables=set()
 with path.open('rb') as f:
  f.seek(65536);d=f.read(S)
  ck(d[:20]==d[-20:]==b'MICROSOFT*XBOX*MEDIA','XDVDFS signatures')
  sec,n=struct.unpack_from('<II',d,20);ck((sec,n)==(264,10308),'Source root applicability')
  todo=[('',sec,n)]
  while todo:
   parent,sec,n=todo.pop();start=sec*S
   ck(n>0 and start+n<=total and (sec,n)not in tables,'Directory extent/cycle');tables.add((sec,n));spans.append((start,start+n,parent or '/'))
   f.seek(start);b=f.read(n);todo_nodes=[0];seen=set();records=[]
   while todo_nodes:
    p=todo_nodes.pop();ck(p not in seen and p+14<=n,'Directory node bounds/cycle');seen.add(p)
    left,right,sec,size,attr,nl=struct.unpack_from('<HHIIBB',b,p)
    ck(nl>0 and p+14+nl<=n,'Directory name bounds');name=b[p+14:p+14+nl].decode('ascii')
    ck(name not in ('.','..') and '/'not in name and '\\'not in name,'Unsafe name')
    key=parent+'/'+name if parent else name;ck(key not in entries,'Duplicate XISO name');ck(sec*S+size<=total,'File extent out of bounds')
    entries[key]={'sector':sec,'size':size,'attributes':attr,'entry_offset':start+p,'directory':bool(attr&16),'raw_record':b[p:p+14+nl].hex()}
    records.append((p,p+14+nl));todo_nodes.extend(q*4 for q in (left,right)if q)
    if attr&16:todo.append((key,sec,size))
    elif size:spans.append((sec*S,sec*S+size,key))
   records.sort();ck(all(x[1]<=y[0]for x,y in zip(records,records[1:])),'Overlapping XISO records')
 spans.sort();ck(all(x[1]<=y[0]for x,y in zip(spans,spans[1:])),'Overlapping XISO extents')
 return entries
def jam(b,sequential=True):
 ck(len(b)>=4096 and b[:4]==b'JAM1' and U(b,540)==0,'JAM applicability')
 base=U(b,4);cnt=U(b,544);table=532+U(b,548)
 ck(base==4096 and cnt==58 and table==556 and base+U(b,8)==len(b) and len(b)%S==0,'JAM header extent')
 out={};cursor=base;spans=[]
 for i in range(cnt):
  p=table+i*28;nameptr=p+U(b,p+4);ck(table+cnt*28<=nameptr<base,'JAM name bounds')
  end=b.find(b'\0',nameptr,base);ck(end>=nameptr,'JAM unterminated name');name=b[nameptr:end].decode('ascii')
  ck(name and name not in out and Path(name).name==name,'JAM duplicate/unsafe name')
  off=U(b,p+8)*S;size=U(b,p+12);ck(0<size<2**31 and base<=off and off+size<=len(b),'JAM payload bounds')
  rounded=(size+S-1)//S*S
  if sequential:
   ck(off==cursor,'Sequential loader disagrees with directory');ck(b[cursor+size:cursor+rounded]==bytes(rounded-size),'JAM nonzero padding')
  out[name]={'record':p,'offset':off,'size':size,'data':b[off:off+size],'sequential_offset':cursor};spans.append((off,off+size));cursor+=rounded
 spans.sort();ck(all(a[1]<=b[0]for a,b in zip(spans,spans[1:])),'Overlapping JAM members')
 if sequential:ck(cursor==len(b),'Sequential JAM EOF')
 return out
def chunks(b,start,end):
 out=[]
 while start<end:
  ck(start+12<=end,'RW truncated header');typ,n,ver=struct.unpack_from('<III',b,start);stop=start+12+n
  ck(stop<=end,'RW truncated chunk');out.append((typ,ver,b[start:stop]));start=stop
 ck(start==end,'RW exhaustion');return out
def txd(b):
 outer=chunks(b,0,len(b));ck(len(outer)==1 and outer[0][0]==22,'TXD root')
 children=chunks(b,12,len(b));out={}
 for typ,ver,data in children:
  if typ==21:
   sub=chunks(data,12,len(data));ck(sub[0][0]==1,'Native struct');name=data[32:64].split(b'\0')[0].decode('ascii');ck(name not in out,'Duplicate TXD texture');out[name]=data
 ck(len(out)==73==struct.unpack_from('<H',b,24)[0],'73 texture denominator')
 return children,out
def inf(b):
 ck(b[:2]==b'\xff\xfe' and len(b)%2==0,'INF BOM/alignment');parts=b[2:].decode('utf-16le').splitlines(keepends=True);out={};order=[]
 for i,line in enumerate(parts):
  m=re.fullmatch(r'([A-Za-z0-9_]+)([ \t]*=[ \t]*")(.*)("[ \t]*\r\n)',line)
  if m:
   key='global_en:'+m[1];ck(key not in out,'INF duplicate');out[key]=(m[3],line,m[1]+m[2],m[4],i);order.append(key)
 ck(len(out)==1115,'INF denominator');return parts,out,order
def controls(s):
 ck(not any(ord(c)<32 or 0xD800<=ord(c)<=0xDFFF for c in s),'Raw control/surrogate')
 prefix=re.match(r'^<0\.[789]>',s);body=s[prefix.end():]if prefix else s
 tokens=([prefix[0]]if prefix else [])+re.findall(r'\\.',body)
 ck(all(x[1]in'nhfarsjtgbx'for x in tokens if x.startswith('\\')),'Unknown escape')
 rest=re.sub(r'\\.','',body);ck(not any(x in rest for x in '\\<>%{}'),'Malformed control')
 return tokens,[x==''for x in body.split(r'\n')],re.findall(r'\d+',s),[len(x)-len(x.rstrip(' '))for x in s.split(r'\n')],s.count('"'),s.count('START'),s.count('BACK')
def abc(b):
 ck(len(b)>=28,'ABC header');head=struct.unpack_from('<7I',b);ck(len(b)==28+24*head[6],'ABC length')
 rows=[struct.unpack_from('<4f3hH',b,28+24*i)for i in range(head[6])];codes=[r[-1]for r in rows[1:]]
 ck(codes==sorted(set(codes)),'ABC lookup ordering')
 for r in rows:ck(all(math.isfinite(v)for v in r[:4])and 0<=r[0]<=r[2]<=1 and 0<=r[1]<=r[3]<=1 and r[4]+r[6]>=0 and r[5]>=0,'ABC UV/metrics')
 lookup={r[-1]:r[4]+r[6]for r in rows[1:]}
 for cp in range(65536):
  lo=1;hi=len(rows)-1;got=None
  while lo<=hi:
   mid=(lo+hi)//2;q=rows[mid][-1]
   if cp==q:got=q;break
   if cp<q:hi=mid-1
   else:lo=mid+1
  ck((got is not None)==(cp in lookup),'ABC binary-search membership')
 return head,lookup
def main(outdir):
 ck(not outdir.exists(),'Create-only report output');outdir.mkdir()
 pins={
 'workspace/text/reports/draft_worklist_013.json':'8d28e99449d50e94b9c83289c97ca9174f222f688e007704cdfdc90797a71fb9',
 'work/analysis/ui_font_requirements_014.json':'eb70028065f54ef1f5fd80d886528c573e4bec6bf2104021ffe09585fe5ba445',
 'workspace/text/source/global_en_strings.json':'96b91e6ff7ed23badcce6ec275e83284fa0bd3517dae1e3662432cbdcc5ea149',
 'work/expanded_font_dictionary_004_parent_verify/verification.json':'9054f503121085d51b8e351ad80737d4aec4e453b76551856830f14f998acc93',
 'work/font_candidates_004_independent_verify/run003/artifact_verification.json':'0bacbc42dabe57f9a8bbe16e3a357f1dd29e17004befe20152df5f6a11a67634'}
 for p,h in pins.items():pin(p,h)
 audit=js('work/analysis/ui_font_requirements_014.json');catalog=js('workspace/text/reports/draft_worklist_013.json');base=js('workspace/text/source/global_en_strings.json')
 ck(audit['catalog_bindings']==catalog['records'],'Catalog audit identity');ck(len(catalog['records'])==668,'Frozen catalog denominator')
 before_inputs={p:sha(ROOT/p)for p in set(audit['source_hashes'])|set(pins)}
 for p,h in audit['source_hashes'].items():ck(before_inputs[p]==h,'Audit source drift '+p)
 original=xiso(SRC);current=xiso(ISO);ck(original.keys()==current.keys(),'XISO population')
 target='global_en.group';orig=original[target];new=current[target]
 ck(sum(not e['directory']for e in current.values())==400 and sum(e['directory']for e in current.values())==23,'XISO counts')
 field=orig['entry_offset']+4;ck(field==547200 and new['entry_offset']==orig['entry_offset'],'XISO field location')
 ck(new['sector']*S==N and new['size']==3942400 and ISO.stat().st_size==N+new['size'],'Appended extent and final size')
 ck(N%S==0 and ISO.stat().st_size%S==0,'ISO alignment')
 for name,e in original.items():
  if name!=target:ck(e==current[name],'Protected XISO metadata '+name)
  else:
   a=bytes.fromhex(e['raw_record']);b=bytes.fromhex(current[name]['raw_record']);ck(a[:4]+a[12:]==b[:4]+b[12:],'Target protected directory metadata')
 with SRC.open('rb')as f,ISO.open('rb')as g:
  f.seek(orig['sector']*S);source=f.read(orig['size']);g.seek(new['sector']*S);product=g.read(new['size'])
 ck(H(source)=='eb012dd456b59bb37d6e07f39bd2ca8dbba59cbbf62dc65ab42909adc850d9f8','Original group hash');ck(H(product)==RH and product==read('work/ui667_resource_candidate_004/global_en.group'),'Final ISO resource exact')
 sm=jam(source);pm=jam(product);ck(list(sm)==list(pm),'58 JAM identities/order');ck(len(sm)==58,'JAM denominator')
 for k,v in sm.items():ck(v['data']==read('extracted/jam/global_en/'+k),'Original extraction binding '+k)
 oldparts,oldrows,order=inf(sm['strings.inf']['data']);newparts,newrows,neworder=inf(pm['strings.inf']['data']);ck(order==neworder,'INF identity/order')
 rb={r['id']:r for r in base['records']};cb={r['id']:r for r in catalog['records']};ab={r['id']:r for r in audit['entries']};ck(len(rb)==1115 and len(cb)==len(ab)==668,'Unique primary identities')
 selected={k:e['draft_text']for k,e in ab.items()if e['required_font_families']};ck(len(selected)==667 and set(cb)-set(selected)=={'global_en:IDS_BUTTON_PLAY'},'Exact667 selection')
 expectedparts=oldparts[:];bindings=[];draftfiles={}
 for key in order:
  r=rb[key];old=oldrows[key];newrow=newrows[key]
  raw=old[1].encode('utf-16le');ck(raw==bytes.fromhex(r['raw_line_hex']) and old[0]==r['raw_value'],'Source lexical baseline')
  ck(sm['strings.inf']['data'][r['line_offset']:r['line_offset']+r['line_size']]==raw,'Source baseline offsets')
  if key in selected:
   c=cb[key];e=ab[key];text=selected[key]
   ck(c['draft_text']==text and c['wording_id']==e['wording_id'] and c['source_line_sha256']==H(raw)==e['source_line_sha256'],'Wording/source joins')
   ck(c['source_text']==old[0] and c['source_key']==r['key'],'Protected source identity')
   ck(c['distribution_eligible']is False and c['human_approval']=='not_received','Development policy')
   dp=c['draft_path'];draftfiles[dp]=c['draft_sha256'];d=json.loads(pin(dp,c['draft_sha256']));matched=[x for x in d['entries']if x['id']==key]
   ck(len(matched)==1 and matched[0]['draft_text']==text,'External draft exact')
   ck(controls(old[0])==controls(text),'Protected tokens/numbers/escaping '+key)
   expectedparts[old[4]]=old[2]+text+old[3];bindings.append({'id':key,'wording_id':c['wording_id'],'draft_path':dp,'draft_sha256':c['draft_sha256'],'source_line_sha256':H(raw),'output_line_sha256':H(newrow[1].encode('utf-16le'))})
  else:ck(newrow==old,'Retained source record '+key)
 expectedinf=b'\xff\xfe'+''.join(expectedparts).encode('utf-16le');ck(expectedinf==pm['strings.inf']['data'],'Complete INF byte reconstruction/nonrecords')
 aliases=js('work/analysis/level_save_alias_compatibility_001.json')['source_alias_fallback_population'];ck(len(aliases)==14,'Save alias denominator')
 for a in aliases:ck(a['id']not in selected and newrows[a['id']][1].encode('utf-16le')==bytes.fromhex(a['original_line_hex']),'Protected save alias')
 ck(newrows['global_en:IDS_BUTTON_PLAY'][0]=='Play','Unresolved PLAY source')
 oldchildren,oldtextures=txd(sm['global_en.txd']['data']);newchildren,newtextures=txd(pm['global_en.txd']['data']);ck(list(oldtextures)==list(newtextures),'TXD texture order')
 accepted=js('work/font_candidates_004_independent_verify/run003/artifact_verification.json');system=js('work/font_candidates_004_independent_verify/system002/report.json')
 families={};replacements={'strings.inf':expectedinf};natives={}
 for family in ['simple','ornate','system']:
  desc=accepted['families'][family]if family!='system'else {'asset_directory':system['candidate'],'payloads':system['candidate_payloads']}
  name='fe_font_'+family
  for suffix in ['.abc','.native_texture.bin']:
   filename=name+suffix;want=pin(desc['asset_directory']+'/'+filename,desc['payloads'][filename]['sha256'])
   actual=pm[filename]['data']if suffix=='.abc'else newtextures[name];ck(want==actual,'Accepted exact font bytes '+filename)
   if suffix=='.abc':replacements[filename]=want
   else:natives[name]=want
  head,glyph=abc(replacements[name+'.abc']);native=natives[name];width,height=struct.unpack_from('<HH',native,104)
  ck((width,height)==(head[2],head[3]),'ABC native dimensions');ck(U(native,24)==5 and native[108:112]==bytes([32,1,4,15]),'Xbox BC3 type');ck(U(native,112)==width*height and len(native)==128+width*height,'Native BC3 sizes')
  families['FONT_'+family.upper()]={'header':head,'glyphs':glyph,'dimensions':[width,height],'abc_sha256':H(replacements[name+'.abc']),'native_sha256':H(native),'lookup_uint16_tested':65536}
 body=b''.join(natives.get(data[32:64].split(b'\0')[0].decode('ascii'),data)if typ==21 else data for typ,ver,data in oldchildren)
 expectedtxd=struct.pack('<III',22,len(body),U(sm['global_en.txd']['data'],8))+body
 ck(expectedtxd==pm['global_en.txd']['data'],'Complete independent TXD reconstruction')
 ck(H(expectedtxd)=='8a58062e82e017c3dff60da7a7456da9851829408f272157b7a8f4c42405f3cb','Frozen accepted dictionary')
 changedtex=[k for k in oldtextures if oldtextures[k]!=newtextures[k]];ck(set(changedtex)==set(natives),'Exactly three textures changed')
 ck(sum(oldtextures[k]==newtextures[k]for k in oldtextures)==70 and oldtextures['fe_font_numbers']==newtextures['fe_font_numbers'],'70 total unchanged textures including NUMBER')
 replacements['global_en.txd']=expectedtxd
 expectedheader=bytearray(source[:4096]);expectedbody=bytearray();memberreport=[]
 for name,v in sm.items():
  want=replacements.get(name,v['data']);ck(pm[name]['data']==want,'Exact final member '+name);offset=4096+len(expectedbody);struct.pack_into('<II',expectedheader,v['record']+8,offset//S,len(want));pad=(-len(want))%S;expectedbody+=want+bytes(pad)
  memberreport.append({'name':name,'offset':offset,'size':len(want),'padding':pad,'source_sha256':H(v['data']),'output_sha256':H(want),'changed':want!=v['data']})
 struct.pack_into('<I',expectedheader,8,len(expectedbody));expectedresource=bytes(expectedheader)+expectedbody
 ck(expectedresource==product,'Independent complete JAM reconstruction/header/protected unknowns');ck(sum(m['changed']for m in memberreport)==5,'Five replacements')
 print('PASS independent INF667/448, JAM58, TXD73 and exact accepted ABC/native bindings',flush=True)
 # Recompute current selected demand and metrics; audit supplies established consumers, never product results.
 configs={}
 for action in js('work/analysis/instruction_text_consumer_001.json')['action_icon_evidence']['actions']:
  for alt in action['alternatives']:configs.setdefault((alt['table'],alt['configuration_selector']),{})[action['token']]=alt['measured_advance_at_SIMPLE_height23']
 modeled={m['id']:m for m in audit['actual_metric_models']};actualmetrics={m['id']:m for m in js('work/ui667_resource_candidate_004/actual_metrics.json')['records']}
 counts=collections.Counter();demands=collections.defaultdict(set);metrics=[]
 for key,text in selected.items():
  e=ab[key];prefix=re.match(r'^<0\.[789]>',text);body=text[prefix.end():]if prefix else text;rendered=re.sub(r'\\.','',body)
  need={ord(c)for c in rendered};ck(need=={int(x[2:],16)for x in e['rendered_glyph_repertoire']['codepoints']},'Independent rendered repertoire '+key)
  for fam in e['required_font_families']:ck(need<=families[fam]['glyphs'].keys(),'Missing glyph '+key);counts[fam]+=1;demands[fam]|=need
  m=modeled[key];ck(m['wording_id']==e['wording_id'],'Metric wording identity');profiles=[]
  for p in m['profiles']:
   st=audit['style_evidence'][str(p['style_index'])];raw=bytes.fromhex(st['raw_hex']);stylebytes=sm['fontstyle.txt']['data'];ck(stylebytes[st['byte_offset']:st['byte_offset']+len(raw)]==raw,'Style source exact')
   fam=p['family'];ck(fam==st['font'] and fam in e['required_font_families'],'Metric family');scale=F(F(st['scale'])*F(float(prefix[0][1:-1])if prefix else 1));spacing=F(st['line_spacing']);head=families[fam]['header'];g=families[fam]['glyphs'];widths=[]
   for line in body.split(r'\n'):
    escapes=re.findall(r'\\.',line);ordinary=re.sub(r'\\.','',line);advance=sum(g[ord(c)]for c in ordinary)
    if escapes:ck(fam=='FONT_SIMPLE','Icon consumer family');vals=[F((advance+sum(v[t]for t in escapes))*scale)for v in configs.values()]
    else:vals=[F(advance*scale)]
    widths.append([min(vals),max(vals)])
   height=float(head[1])
   for _ in widths[1:]:height=F(height+head[1]*spacing)
   height=F(height*scale);w=max(x[1]for x in widths);cap=200 if st['index']in(3,4)else 480;ck(w<=640 and height<=cap,'Current individual nominal/known capacity')
   profiles.append({'style_index':st['index'],'family':fam,'row_widths':widths,'max_width':w,'height':height})
  prior=actualmetrics[key]['profiles'];ck(len(prior)==len(profiles),'Product metric profile count')
  for p,q in zip(profiles,prior):ck(p['style_index']==q['style_index'] and p['family']==q['family'] and p['max_width']==q['max_width'] and p['height']==q['height'] and p['row_widths']==[v['width_range']for v in q['rows']],'Independent metric result disagreement')
  metrics.append({'id':key,'profiles':profiles})
 ck(dict(counts)=={'FONT_SIMPLE':409,'FONT_ORNATE':252,'FONT_SYSTEM':6}and len(metrics)==667 and sum(len(m['profiles'])for m in metrics)==874,'Metric denominators')
 # Independently derive complete ISO write set, compare every byte and reproduce stream hash.
 before=struct.pack('<II',orig['sector'],orig['size']);after=struct.pack('<II',N//S,len(expectedresource));hs=hashlib.sha256();hp=hashlib.sha256();hr=hashlib.sha256();diff=[]
 with SRC.open('rb')as a,ISO.open('rb')as b:
  pos=0
  while pos<N:
   x=a.read(min(8*1024*1024,N-pos));y=b.read(len(x));ck(x and len(x)==len(y),'Truncated final ISO');want=bytearray(x)
   if pos<field+8 and field<pos+len(x):
    lo=max(pos,field);hi=min(pos+len(x),field+8);ck(x[lo-pos:hi-pos]==before[lo-field:hi-field],'Immutable expected bytes');want[lo-pos:hi-pos]=after[lo-field:hi-field]
   ck(y==want,'Unexplained/protected final ISO difference at chunk '+str(pos));hs.update(x);hp.update(y);hr.update(want)
   if x!=y:diff.extend({'offset':pos+i,'before':u,'after':v}for i,(u,v)in enumerate(zip(x,y))if u!=v)
   pos+=len(x)
  tail=b.read();ck(tail==expectedresource,'Exact appended tail and EOF');hp.update(tail);hr.update(expectedresource)
 ck(hs.hexdigest()==SH and hp.hexdigest()==OH and hr.hexdigest()==OH,'Independent full hashes/reproducible stream');ck(len(diff)==5,'Actual changed prefix bytes')
 plan=js('build/poc_ui_667_004/expected_writes.json');ck(plan['source_sha256']==SH and plan['source_size']==N and plan['output_size']==N+len(expectedresource),'Writeplan source/final size')
 ck(len(plan['writes'])==len(plan['appends'])==1,'Writeplan single writers');w=plan['writes'][0];a=plan['appends'][0];ck((w['offset'],w['size'],w['before_hex'],w['after_hex'])==(field,8,before.hex(),after.hex()),'Writeplan patch')
 ck((a['offset'],a['size'],a['sha256'])==(N,len(expectedresource),H(expectedresource))and plan['protected_ranges']==[[0,field],[field+8,N]],'Writeplan append/protection')
 files=[]
 with SRC.open('rb')as f,ISO.open('rb')as g:
  for name,e in original.items():
   if e['directory']or name==target:continue
   f.seek(e['sector']*S);g.seek(current[name]['sector']*S);remain=e['size'];h=hashlib.sha256()
   while remain:
    x=f.read(min(remain,8*1024*1024));y=g.read(len(x));ck(x==y,'Protected file '+name);h.update(x);remain-=len(x)
   files.append({'path':name,'bytes':e['size'],'sha256':h.hexdigest()})
 ck(len(files)==399,'Unchanged file denominator');ck(next(x['sha256']for x in files if x['path']=='default.xbe')=='ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635','Protected original XBE')
 print('PASS complete ISO byte diff, reproducible stream, 400 files/23 directories and399 unchanged files',flush=True)
 oldhashes={}
 for p in sorted((ROOT/'build').rglob('*.iso')):
  if p==ISO:continue
  h=sha(p);oldhashes[str(p.relative_to(ROOT))]={'bytes':p.stat().st_size,'sha256':h}
  if 'poc_menu_003'in str(p):ck(h=='e25feef6fb937cdfb460866197cf0ae94079c4f313190060edd7f38889fe9bcf'and p.stat().st_size==3480836096,'Old003 preserved')
  elif 'poc_hangul_001'in str(p):ck(h=='193f7f926634850d9e846fde109d1dffbda670af15caf44bef114b5f4dc290cd','Old oneglyph preserved')
  else:
   report=json.loads((p.parent/'verification.json').read_bytes());known=report.get('output_sha256')or report.get('candidate_sha256');ck(known==h,'Old trial hash '+str(p))
 for p,h in (before_inputs|draftfiles).items():ck(sha(ROOT/p)==h,'Input changed during verification '+p)
 # Negative controls: old append-only layouts must remain rejected by the independent sequential parser.
 rejects=[]
 for p in ['work/menu_resource_candidate_001/global_en.group','work/menu_resource_candidate_002/global_en.group']:
  try:jam(read(p))
  except ValueError as ex:rejects.append({'path':p,'reason':str(ex)})
  else:raise ValueError('Known incompatible JAM accepted')
 report={'status':'PASS_STATIC_ONLY_NON_DISTRIBUTABLE','independent_builder_imports':False,'source_iso_sha256':SH,'output_iso_sha256':OH,'output_iso_bytes':ISO.stat().st_size,'resource_sha256':H(product),'resource_bytes':len(product),'selected':667,'source_retained_including_PLAY':448,'source_total':1115,'save_aliases':14,'members':58,'changed_members':5,'unchanged_members':53,'textures':73,'changed_textures':changedtex,'unchanged_textures_including_NUMBER':70,'unchanged_nonfont_textures':69,'metric_records':667,'metric_profiles':874,'per_font_records':dict(counts),'primary_demand_codepoints':{k:len(v)for k,v in demands.items()},'max_width':max(p['max_width']for m in metrics for p in m['profiles']),'max_height':max(p['height']for m in metrics for p in m['profiles']),'whole_source_prefix_compared_bytes':N,'actual_changed_prefix_bytes':diff,'independently_reproduced_resource':True,'independently_reproduced_ISO_stream_sha256':hr.hexdigest(),'all_other_files_directly_compared':399,'xiso_directories':23,'old_iso_hashes':oldhashes,'known_incompatible_controls':rejects,'verifier_sha256':sha(Path(__file__)),'frozen_input_hashes':before_inputs|draftfiles,'font_bindings':{k:{x:y for x,y in v.items()if x!='glyphs'}for k,v in families.items()},'limits':['No UI, emulator, process/input/settings/save actions or runtime execution.','Consumer joins come from fixed audit014 and remain static or conditional; no broader caller/state proof.','No GPU2048 acceptance, allocation/residency, complete-screen fit, readability, title-video, playthrough or human approval claim.','Width640 and applicable heights are individual known/nominal diagnostics only; narrower unresolved consumers/composed screens remain unverified.','Development-only exact667 wording; later753 catalog, epilogue64, trainingmenu21 and biographies not integrated.','Ancillary ISO9660 PVD unchanged; actual guest appended-sector access unverified.','70 unchanged total textures include NUMBER;69 are nonfont.']}
 save(outdir/'verification.json',report);save(outdir/'members.json',memberreport);save(outdir/'wording_bindings.json',bindings);save(outdir/'metrics.json',metrics);save(outdir/'protected_files.json',files)
 print(json.dumps({k:report[k]for k in ['status','output_iso_sha256','resource_sha256','selected','source_retained_including_PLAY','metric_profiles','max_width','max_height']},indent=2),flush=True)
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('--output',default='run001');args=ap.parse_args();main(HERE/args.output)
