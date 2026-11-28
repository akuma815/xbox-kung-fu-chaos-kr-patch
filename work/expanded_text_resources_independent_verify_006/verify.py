"""Independent source-first archive verification. No producer imports or execution.
Writes only new reports beside this script; --verify compares existing reports.
"""
import pathlib,hashlib,json,struct,re,sys
R=pathlib.Path(__file__).resolve().parents[2]; O=pathlib.Path(__file__).resolve().parent
P='work/expanded_text_resources_006/'; pins={}; tests=[]
def h(b):return hashlib.sha256(b).hexdigest()
def ck(x,m):
 if not x:raise ValueError(m)
def read(p):
 q=R/p; b=q.read_bytes(); pins[p]=h(b); return b
def js(p):return json.loads(read(p))
def u(b,o):return int.from_bytes(b[o:o+4],'little')
def packu(v):return v.to_bytes(4,'little')
def enc(x):return (json.dumps(x,ensure_ascii=False,indent=2)+'\n').encode()
def reject(label,fn):
 try:fn()
 except (ValueError,UnicodeError,IndexError,KeyError,struct.error):tests.append(label);return
 raise ValueError('defect accepted: '+label)
# Fixed source and frozen final identities are acceptance bounds, not producer-derived values.
fixed={'workspace/text/reports/draft_worklist_017.json':'85298eac111c6227e3f2066fbfb5e56ac615aacf2efd721006f47755bee70ec8','work/analysis/ui_font_requirements_018.json':'a611d7885dbe05aad607f2c9c3c1d152ee4cc8a672c5ddacfb8d068fab593f55','extracted/disc/global_en.group':'eb012dd456b59bb37d6e07f39bd2ca8dbba59cbbf62dc65ab42909adc850d9f8',P+'global_en.group':'b943db648f3e8a22a138d6b8b2c427b1320eb0db63addd0a3f9516270cbda430'}
for p,v in fixed.items():ck(h(read(p))==v,'fixed identity '+p)
# Check all stated dependencies but never import producer/checker logic.
for p,v in js(P+'pins.json').items():ck(h(read(p))==v,'producer frozen dependency '+p)
def archive(b,count,head):
 ck(len(b)>=head and len(b)%2048==0,'archive alignment')
 ck(b[:4]==b'JAM1' and u(b,4)==head and u(b,8)+head==len(b),'archive signature/size')
 ck(u(b,540)==0 and u(b,544)==count and u(b,548)==24,'directory constants')
 entries=[]; names=set(); nextpos=head
 for i in range(count):
  d=556+i*28;npos=d+u(b,d+4)
  ck(556+count*28<=npos<head,'name pointer bounds')
  stop=b.find(b'\0',npos,head);ck(stop>=npos,'name terminator');name=b[npos:stop].decode('ascii')
  ck(name and name not in names and not any(c in name for c in '/\\:'),'unique basename');names.add(name)
  off=u(b,d+8)*2048;size=u(b,d+12); padded=(size+2047)//2048*2048
  ck(0<size<2**31 and off==nextpos and off+padded<=len(b),'contiguous member extent')
  ck(not any(b[off+size:off+padded]),'zero member padding')
  entries.append(dict(name=name,record=d,offset=off,size=size,data=b[off:off+size]));nextpos+=padded
 ck(nextpos==len(b),'complete archive extent');return entries
sources={};members={}
iso=R/'original/Kung Fu Chaos (USA, Asia) (En,Fr,De).iso'
ck(iso.stat().st_size==3478323200,'ISO size')
with iso.open('rb') as f:
 digest=hashlib.file_digest(f,'sha256').hexdigest();ck(digest=='3056e92c978abe7a3473b1f4d2833f00437c689690c853487583d74f1c8680f2','ISO full hash')
 for name,off,count,head in [('global_en',230103040,58,4096)]:
  raw=read('extracted/disc/'+name+'.group');f.seek(off);ck(f.read(len(raw))==raw,'ISO source slice '+name)
  sources[name]=raw;members[name]=archive(raw,count,head)
  for m in members[name]:ck(read('extracted/jam/'+name+'/'+m['name'])==m['data'],'extracted member equals ISO '+name+'/'+m['name'])
# Parse raw source text directly rather than treating extraction metadata as parser output.
def primary(raw):
 ck(raw[:2]==b'\xff\xfe','primary BOM');text=raw[2:].decode('utf-16le');lines=text.splitlines(keepends=True)
 ck(lines[0]=='[strings]\r\n','primary section');out=[];pos=2+len(lines[0].encode('utf-16le'));seen=set()
 for line in lines[1:]:
  ck(line.endswith('\r\n') and not any(ord(c)<32 for c in line[:-2]),'physical line controls')
  m=re.fullmatch(r'([A-Za-z0-9_]+)([ \t]*=[ \t]*")(.*)("[ \t]*\r\n)',line)
  ck(m is not None,'primary grammar');key,pre,val,suf=m.groups();ck(key not in seen,'duplicate key');seen.add(key)
  b=line.encode('utf-16le');out.append(dict(id='global_en:'+key,key=key,line_offset=pos,line_size=len(b),raw_line_hex=b.hex(),raw_value=val,prefix=key+pre,suffix=suf));pos+=len(b)
 ck(pos==len(raw),'primary complete coverage');return out
base=js('workspace/text/source/global_en_strings.json');raw=read(base['source_path']);rows=primary(raw);ck(rows==base['records'] and len(rows)==1115,'independent extraction equivalence');byid={r['id']:r for r in rows}
cat=js('workspace/text/reports/draft_worklist_017.json');aud=js('work/analysis/ui_font_requirements_018.json');ck(cat['records']==aud['catalog_bindings'],'catalog audit binding')
cb={r['id']:r for r in cat['records']};ck(len(cb)==len(cat['records'])==1032,'catalog unique')
percent={'global_en:'+x for x in ['STAT_STUNTMEN_ACCURACY','STAT_NINJA_KNOCK_ACCURACY','STAT_GOLD_STOLEN','STAT_NINJA_SAVE_ACCURACY','STAT_PIRANHA_HIT_ACCURACY','STAT_TAUNT_SUCCESS']}
decades={'global_en:FILM_EFFECT_50S':('Fifties','50년대'),'global_en:FILM_EFFECT_70S':('Seventies','70년대')}
def controls(identity,t):
 ck(isinstance(t,str) and t,'nonempty prose');t.encode('utf-16le');ck(not any(ord(c)<32 or c in '\u0085\u2028\u2029' for c in t),'physical prose control')
 ck('%' not in t or identity in percent and t.count('%')==1,'percent exception scope')
 tokens=[];pos=0
 while pos<len(t):
  c=t[pos]
  if c=='\\':
   ck(pos+1<len(t) and t[pos+1] in 'nhfarsjtgbx','escape grammar');tokens.append(t[pos:pos+2]);pos+=2
  elif c in '<>':
   ck(pos==0 and t[:5] in ['<0.7>','<0.8>','<0.9>'],'prefix grammar');tokens.append(t[:5]);pos+=5
  else:ck(c not in '{}','format grammar');pos+=1
 prose=t[5:] if tokens and tokens[0].startswith('<') else t
 return tokens,[x=='' for x in prose.split(r'\n')]
def contract(i,a,b):
 ck(controls(i,a)==controls(i,b),'token sequence/blank structure')
 if i in decades:ck((a,b)==decades[i],'exact decade conversion')
 else:ck(re.findall(r'\d+',a)==re.findall(r'\d+',b),'numeric sequence')
 aa=a.split(r'\n');bb=b.split(r'\n')
 for c in ['"','\xa0','%']:ck([x.count(c) for x in aa]==[x.count(c) for x in bb],'row punctuation')
 for fn in ['lstrip','rstrip']:ck([len(x)-len(getattr(x,fn)(' ')) for x in aa]==[len(x)-len(getattr(x,fn)(' ')) for x in bb],'boundary spaces')
 for c in ['START','BACK']:ck(a.count(c)==b.count(c),'button literal')
 if i=='global_en:IDS_CHAMP_INTRO':ck([re.findall(' {2,}',x) for x in aa]==[re.findall(' {2,}',x) for x in bb],'champion columns')
selected={};unknown=[];drafts={}
for e in aud['entries']:
 i=e['id'];c=cb[i];r=byid[i];ck((e['wording_id'],e['draft_text'])==(c['wording_id'],c['draft_text']),'wording identity')
 ck(c['source_key']==r['key'] and c['source_text']==r['raw_value'] and c['source_line_sha256']==h(bytes.fromhex(r['raw_line_hex'])),'source binding')
 p=c['draft_path']
 if p not in drafts:drafts[p]=js(p)
 ck(pins[p]==c['draft_sha256'],'draft pin');matches=[x for x in drafts[p]['entries'] if x['id']==i];ck(len(matches)==1 and matches[0]['draft_text']==c['draft_text'],'authored prose exact')
 ck(c['human_approval']=='not_received' and not c['distribution_eligible'],'unapproved boundary')
 contract(i,r['raw_value'],e['draft_text'])
 if e['required_font_families']:ck(not e['unknown_route'],'route');selected[i]=e['draft_text']
 else:unknown.append(i)
ck(len(selected)==1010 and len(unknown)==22 and len(set(byid)-set(cb))==83,'1010/22/83 denominator')
ck(sum(v.count('%') for v in selected.values())==6,'six literal percents')
def textcompose(values):
 ck(set(values)<=set(byid),'unknown selected key');b=bytearray(raw[:24])
 for r in rows:b.extend((r['prefix']+values.get(r['id'],r['raw_value'])+r['suffix']).encode('utf-16le'))
 return bytes(b)
text=textcompose(selected);ck(textcompose({})==raw,'primary unchanged roundtrip');ck(read(P+'strings.inf')==text,'final INF source-first bytes');outrows=primary(text)
ck([r['id'] for r in outrows]==[r['id'] for r in rows],'output keys order')
ck(sum(a['raw_line_hex']==b['raw_line_hex'] for a,b in zip(rows,outrows))==105,'105 raw unchanged')
ck(textcompose({r['id']:r['raw_value'] for r in rows})==raw,'primary inverse')
for i in percent:reject('percent contract '+i,lambda i=i:contract(i,byid[i]['raw_value'],selected[i].replace('%','')))
for i,(a,b) in decades.items():reject('decade bound '+i,lambda i=i,a=a,b=b:contract(i,a,b.replace('0','1',1)))
for label,a,b in [('control','a\\nb','ab'),('unknown escape','abc','ab\\q'),('numeric','3 stars','4 stars'),('boundary space','a ','a'),('raw newline','abc','ab\nc'),('undeclared percent','abc','abc%'),('new formatting','abc','{abc}')]:reject(label,lambda a=a,b=b:contract('global_en:TEST',a,b))
fonts={n:read('work/expanded_font_dictionary_007_three_font/assets/'+n) for n in ['global_en.txd','fe_font_simple.abc','fe_font_ornate.abc','fe_font_system.abc']}
fa=js('work/expanded_font_dictionary_007_three_font/independent_verification.json')
ck(h(fonts['global_en.txd'])==fa['result']['sha256']=='14ed8c9c515d9e63c990d1ea88ec9266b444908838779143b3326aed46986602','dictionary identity')
ck(fa['result']['texture_count']==73 and fa['result']['unchanged_count']==70,'dictionary texture scope')
for binding in fa['matching_ABC']:ck(h(fonts[binding['name']])==binding['sha256'],'ABC exact identity')
aliases=js('work/analysis/level_save_alias_compatibility_001.json')['source_alias_fallback_population']
ck(len(aliases)==14 and all(a['id'] not in selected for a in aliases),'save aliases unselected')
for a in aliases:ck(byid[a['id']]['raw_line_hex']==a['original_line_hex'],'save aliases unchanged')
# Source-first whole-archive assembly with every header and payload byte accounted for.
def reconstruct(src,repl,count,head):
 mm=archive(src,count,head);ck(set(repl)<={x['name'] for x in mm},'undeclared replacement')
 header=bytearray(src[:head]);body=bytearray();fields=[]
 for m in mm:
  value=repl.get(m['name'],m['data']);ck(value and len(value)<2**31,'replacement size');off=head+len(body);d=m['record'];fields.append((d+8,8));header[d+8:d+16]=packu(off//2048)+packu(len(value));body.extend(value);body.extend(bytes((-len(body))%2048))
 header[8:12]=packu(len(body));fields.append((8,4));return bytes(header+body),sorted(fields)
def verifyarchive(src,output,repl,count,head):
 a=archive(src,count,head);b=archive(output,count,head);ck([x['name'] for x in a]==[x['name'] for x in b],'member order')
 expected,fields=reconstruct(src,repl,count,head);ck(output==expected,'whole bytes source-first reconstruction')
 pos=0;inverse=bytearray(output[:head]);protected=[]
 for off,n in fields:
  ck(off>=pos and output[pos:off]==src[pos:off],'protected prefix');protected.append([pos,off]);inverse[off:off+n]=src[off:off+n];pos=off+n
 ck(output[pos:head]==src[pos:head] and bytes(inverse)==src[:head],'protected header inverse');protected.append([pos,head])
 for x,y in zip(a,b):ck(y['data']==repl.get(x['name'],x['data']),'allowed payload')
 inv,_=reconstruct(output,{x['name']:x['data'] for x in a},count,head);ck(inv==src,'whole archive inverse');noop,_=reconstruct(src,{},count,head);ck(noop==src,'whole archive unchanged roundtrip')
 return dict(bytes=len(output),sha256=h(output),member_count=count,changed=sum(x['data']!=y['data'] for x,y in zip(a,b)),unchanged=sum(x['data']==y['data'] for x,y in zip(a,b)),protected_prefix_ranges=protected,allowed_header_fields=[list(x) for x in fields],source_roundtrip=True,inverse_roundtrip=True,whole_final_bytes_explained=True,members=[dict(name=x['name'],source_offset=x['offset'],output_offset=y['offset'],source_size=x['size'],output_size=y['size'],source_sha256=h(x['data']),output_sha256=h(y['data']),writer='approved_component_input' if x['name'] in repl else 'source_byte_copy') for x,y in zip(a,b)])
archives={}
for suffix,source,count,head,repl in [('global_en.group','global_en',58,4096,{**fonts,'strings.inf':text})]:
 repl=dict(repl)
 if source=='front_end_en':
  spacing=int(suffix[7]);fes=read('extracted/jam/front_end_en/specialcredits.fes');needle=b'textfile="credits.inf"';ck(fes.count(needle)==1 and b'linespacing' not in fes,'single insertion site');repl['specialcredits.fes']=fes.replace(needle,('linespacing="%d" '%spacing).encode()+needle)
  ck(b'timeout="185.0"' in repl['specialcredits.fes'] and b'countdowntime="185"' in repl['specialcredits.fes'],'185 unchanged')
 output=read(P+suffix);src=sources[source];ar=verifyarchive(src,output,repl,count,head);ck(ar['changed']==(5 if source=='global_en' else 11),'changed scope');archives[suffix]=ar
 parsed=archive(output,count,head);pad=next(m['offset']+m['size'] for m in parsed if m['size']%2048)
 points={'protected prefix':16,'directory name offset':560,'member sector':564,'member size':568,'first member':head,'padding':pad,'last byte':len(output)-1}
 # Mutate every member, not only one representative payload.
 points.update({'member '+m['name']:m['offset'] for m in parsed})
 for label,off in points.items():
  bad=bytearray(output);bad[off]^=1;reject(suffix+' '+label,lambda bad=bytes(bad):verifyarchive(src,bad,repl,count,head))
 for label,bad in [('appended sector',output+bytes(2048)),('truncated tail',output[:-1])]:reject(suffix+' '+label,lambda bad=bad:verifyarchive(src,bad,repl,count,head))
 badrepl={**repl,'unregistered.file':b'x'};reject(suffix+' unknown writer',lambda:reconstruct(src,badrepl,count,head))
# All checks occur before report writes; frozen bytes cannot drift silently.
for p,v in pins.items():ck(h((R/p).read_bytes())==v,'concurrent dependency drift '+p)
flags=dict(human_approved=False,product_approved=False,release_candidate=False,distribution_eligible=False,runtime_verified=False,GPU_2048_verified=False,residency_verified=False,full_scene_verified=False)
report=dict(status='PASS_SOURCE_FIRST_STATIC_GLOBAL_ONLY',source_iso_sha256=digest,source_iso_slice_equivalence=True,all_58_extracted_member_payloads_equal_ISO=True,primary=dict(total=1115,selected=1010,raw_unchanged=105,not_catalog=83,unknown_routes_retained=unknown,literal_percents=6,decade_exceptions=list(decades),exact_authored_fulltext=True,unchanged_roundtrip=True,inverse_roundtrip=True,save_aliases_unchanged=14),archives=archives,mutation_rejections=tests,**flags,standalone_runtime_safe=False,loader_integration_required=True,limits=['Standalone global resource is NOT runtime safe or release ready. Original INF count-overread requires separate recorded corrected-XBE/loader integration decision.', 'Source-first checker imports or executes no producer code. Static bytes only, no GPU/full-widget/runtime proof.', 'Frontend005 alternatives remain separately frozen and untouched, not repacked or human-selected.', 'Current geometry interpretation/addendum remains binding, including five new sampled-alpha credit collisions.'])

outputs={'acceptance.json':enc(report),'input_pins.json':enc(pins)}
outputs['repro.json']=enc(dict(verifier_sha256=h(pathlib.Path(__file__).read_bytes()),outputs={n:h(b) for n,b in outputs.items()},**flags))
for n,b in outputs.items():
 q=O/n
 if '--verify' in sys.argv:ck(q.read_bytes()==b,'report replay '+n)
 else:
  with q.open('xb') as f:f.write(b)
  ck(q.read_bytes()==b,'report readback '+n)
print(json.dumps(dict(status=report['status'],mutation_rejections=len(tests),archives={n:{k:v[k] for k in ['bytes','sha256','member_count','changed','unchanged']} for n,v in archives.items()},acceptance_sha256=h(outputs['acceptance.json']))))
