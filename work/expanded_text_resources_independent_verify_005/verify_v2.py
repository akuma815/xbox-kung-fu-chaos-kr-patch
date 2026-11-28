"""Independent source-first archive verification. No producer imports or execution.
Writes only new reports beside this script; --verify compares existing reports.
"""
import pathlib,hashlib,json,struct,re,sys
R=pathlib.Path(__file__).resolve().parents[2]; O=pathlib.Path(__file__).resolve().parent
P='work/expanded_text_resources_005/'; pins={}; tests=[]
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
fixed={'workspace/text/reports/draft_worklist_015.json':'aa098d702c0d0f424ca259fac2a3b7454d2dd084fb6db0e0ec8284a4a8f0390b','work/analysis/ui_font_requirements_016.json':'94325f3a86a36542e7526d37fe505811ab1e2d251114ba47069ceefd292fac76','work/text_layout_1017_005/acceptance.json':'6864177759371c3ea2cb6c9c5cd1f64a3648f4939bae9378fc0e9797fdc4e33e','work/frontend_longtext_independent_verify_001/acceptance.json':'9324a4b8bd906954d85124d33ef9aa26d15c3eb41a973557e3084cb4bc2de143','work/expanded_font_dictionary_005_three_font/assets/global_en.txd':'06370054d90aa36149c3a13e621e898736bd9b887063b609b0345a4ef28af028','extracted/disc/global_en.group':'eb012dd456b59bb37d6e07f39bd2ca8dbba59cbbf62dc65ab42909adc850d9f8','extracted/disc/front_end_en.group':'7f96ff60d2eec7fcc91e7670f89aebba61e648b819a2ec89577b9c52d8cc9e64',P+'global_en.group':'d86ba625809831c9fe57859f7fb4ac89c5586c0c893f35f2a92c792f3e6049e7',P+'spacing1/front_end_en.group':'5df0e3e7f23d095054b99074a556519f2d9617d88cd7043f7a24a714678164b0',P+'spacing2/front_end_en.group':'9557e551705ca50b95bf32be4adc5614a6ec22cd550926cc5012da970941a356'}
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
 for name,off,count,head in [('global_en',230103040,58,4096),('front_end_en',205365248,109,6144)]:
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
cat=js('workspace/text/reports/draft_worklist_015.json');aud=js('work/analysis/ui_font_requirements_016.json');ck(cat['records']==aud['catalog_bindings'],'catalog audit binding')
cb={r['id']:r for r in cat['records']};ck(len(cb)==len(cat['records'])==1017,'catalog unique')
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
ck(len(selected)==995 and len(unknown)==22 and len(set(byid)-set(cb))==98,'995/22/98 denominator')
ck(sum(v.count('%') for v in selected.values())==6,'six literal percents')
def textcompose(values):
 ck(set(values)<=set(byid),'unknown selected key');b=bytearray(raw[:24])
 for r in rows:b.extend((r['prefix']+values.get(r['id'],r['raw_value'])+r['suffix']).encode('utf-16le'))
 return bytes(b)
text=textcompose(selected);ck(textcompose({})==raw,'primary unchanged roundtrip');ck(read(P+'strings.inf')==text,'final INF source-first bytes');outrows=primary(text)
ck([r['id'] for r in outrows]==[r['id'] for r in rows],'output keys order')
ck(sum(a['raw_line_hex']==b['raw_line_hex'] for a,b in zip(rows,outrows))==120,'120 raw unchanged')
ck(textcompose({r['id']:r['raw_value'] for r in rows})==raw,'primary inverse')
for i in sorted(percent):reject('percent contract '+i,lambda i=i:contract(i,byid[i]['raw_value'],selected[i].replace('%','')))
for i,(a,b) in decades.items():reject('decade bound '+i,lambda i=i,a=a,b=b:contract(i,a,b.replace('0','1',1)))
for label,a,b in [('control','a\\nb','ab'),('unknown escape','abc','ab\\q'),('numeric','3 stars','4 stars'),('boundary space','a ','a'),('raw newline','abc','ab\nc'),('undeclared percent','abc','abc%'),('new formatting','abc','{abc}')]:reject(label,lambda a=a,b=b:contract('global_en:TEST',a,b))
# Independent long-text parser and exact authored semantic-unit reconstruction.
def longrows(b):
 ck(b[:2]==b'\xff\xfe','longtext BOM');t=b[2:].decode('utf-16le');ck(t.endswith('\r\n') and not re.search(r'(?<!\r)\n|\r(?!\n)|\x00',t),'longtext lines')
 rows=[];pos=2;style=None;slots={}
 for n,line in enumerate(t[:-2].split('\r\n'),1):
  m=re.match(r'\{[^}]+\}',line);ctrl=m[0] if m else '';body=line[len(ctrl):];ck(not any(c in body for c in '{}\\<>'),'longtext controls')
  if ctrl:
   if re.fullmatch(r'\{t\d\}',ctrl):style=slots[int(ctrl[2])]
   else:
    m=re.fullmatch(r'\{h[lc] f([02]) s([\d.]+) r[\d.]+ +g[\d.]+ +b[\d.]+ +T(\d)\}',ctrl);ck(m is not None,'style grammar');style=(int(m[1]),struct.unpack('<f',struct.pack('<f',float(m[2])))[0]);slots[int(m[3])]=style
  ck(style is not None,'style initialized');rawline=(line+'\r\n').encode('utf-16le');rows.append(dict(n=n,off=pos,raw=rawline,ctrl=ctrl,body=body,line=line,style=style,emitted=bool(body) or not ctrl));pos+=len(rawline)
 ck(pos==len(b),'longtext extent');return rows
front={};bioreports=[];unitcount=0
bc=js('workspace/text/reports/biography_worklist_001.json');plan=js(bc['conditional_layout_plan']);ck('005' in bc['conditional_layout_plan'] and pins[bc['conditional_layout_plan']]==bc['conditional_layout_plan_sha256'],'current plan005')
for profile,bio in zip(bc['profiles'],plan['biographies']):
 ck(profile['actor']==bio['name'] and profile['draft_path']==bio['draft_path'],'bio profile order');draft=js(bio['draft_path']);ck(pins[bio['draft_path']]==profile['draft_sha256']==plan['inputs'][bio['draft_path']],'bio prose pin')
 src=read('extracted/jam/front_end_en/'+bio['source_asset']);sr=longrows(src);index={r['off']:r for r in sr};pr={r['proposal_row_id']:r for r in bio['proposed_rows']};ck(len(pr)==len(bio['proposed_rows']),'unique proposed rows');replace={};covered=set();used=[]
 ck(len(draft['entries'])==len(bio['entries']),'bio units count')
 for e,p in zip(draft['entries'],bio['entries']):
  ck(e['wording_id']==p['wording_id'] and e['draft_prose']==p['draft_prose'] and e['original_row_ids']==p['original_row_ids'],'unit identity')
  offs=[int(x.split('@')[1],16) for x in e['original_row_ids']];rr=[index[x] for x in offs]
  ck(h(b''.join(x['raw'] for x in rr))==e['source_raw_sha256'],'unit source identity');ck([x['n'] for x in rr]==list(range(rr[0]['n'],rr[-1]['n']+1)),'contiguous unit');ck(not covered.intersection(offs),'unit overlap');covered.update(offs)
  parts=[pr[x] for x in p['proposed_row_ids']];used+=p['proposed_row_ids'];ck(''.join(x['text'] for x in parts)==e['draft_prose'],'exact full prose')
  ck(rr[0]['ctrl'] and all(not x['ctrl'] for x in rr[1:]),'unit control topology');pos=0
  for j,x in enumerate(parts):
   units=len(x['text'].encode('utf-16le'))//2;ck(x['prose_span_utf16']==[pos,pos+units],'UTF16 prose span');pos+=units
   ck(x['prefix_token']==(rr[0]['ctrl'] if j==0 else None),'single original prefix');ck((x['style']['font'],x['style']['scale'])==rr[0]['style'],'source style');ck(j==len(parts)-1 or x['text'].endswith(' '),'existing wrap space')
  replace[offs[0]]=b''.join(((x['prefix_token'] or '')+x['text']+'\r\n').encode('utf-16le') for x in parts);unitcount+=1
 ck(covered=={x['off'] for x in sr[3:] if x['body']},'complete source prose population');ck(len(used)==len(set(used)),'unit target uniqueness')
 output=b'\xff\xfe'+b''.join(replace[x['off']] if x['off'] in replace else b'' if x['off'] in covered else x['raw'] for x in sr)
 tr=longrows(output);ck([x['ctrl'] for x in sr if x['ctrl']]==[x['ctrl'] for x in tr if x['ctrl']],'control sequence');ck(sum(x['emitted'] for x in tr)<=512 and all(len(x['body'].encode('utf-16le'))//2<=79 for x in tr),'longtext slots')
 front[bio['source_asset']]=output;bioreports.append(dict(asset=bio['source_asset'],units=len(draft['entries']),sha256=h(output),physical_rows=len(tr)))
ck(len(front)==9 and unitcount==119,'nine bios 119 units')
cs=read('extracted/jam/front_end_en/credits.inf');sr=longrows(cs);cd=js('work/credits_package_001/draft.json');ca=js('workspace/text/translation/credits_authored_001.json');ctx=js('work/credits_context_001/context.json');replacements={e['line']:e for e in cd['entries']}
ck(len(replacements)==len(cd['entries'])==80 and {e['line']:e['draft_text'] for e in ca['entries']}=={n:e['draft_text'] for n,e in replacements.items()},'80 exact authored credits')
cr=bytearray(b'\xff\xfe')
for x in sr:
 if x['n'] in replacements:
  e=replacements[x['n']];ck((e['source_raw_hex'],e['source_offset'],e['source_text'],e['control'])==(x['raw'].hex(),x['off'],x['line'],x['ctrl']),'credit source binding');cr.extend((e['draft_text']+'\r\n').encode('utf-16le'))
 else:cr.extend(x['raw'])
cr=bytes(cr);tr=longrows(cr);ck(len(tr)==373 and sum(x['emitted'] for x in tr)==366,'credits physical/emitted')
ck({a['n'] for a,b in zip(sr,tr) if a['raw']!=b['raw']}==set(replacements),'80 changed 293 unchanged')
legal=[x['line'] for x in ctx['languages']['en']['rows'] if x['classification']=='protected_legal_attribution'];ck(len(legal)==19 and all(sr[n-1]['raw']==tr[n-1]['raw'] for n in legal),'19 legal raw unchanged')
ck([(x['ctrl'],x['style'],x['emitted']) for x in sr]==[(x['ctrl'],x['style'],x['emitted']) for x in tr],'credits controls');front['credits.inf']=cr
la=js('work/frontend_longtext_independent_verify_001/acceptance.json')
for name,data in front.items():ck(h(data)==la['output_hashes']['assets/front_end_en/'+name],'accepted longtext bytes '+name)
fonts={n:read('work/expanded_font_dictionary_005_three_font/assets/'+n) for n in ['global_en.txd','fe_font_simple.abc','fe_font_ornate.abc','fe_font_system.abc']}
fa=js('work/expanded_font_dictionary_005_parent_verify/verification.json')
for p,v in fa['inputs'].items():ck(h(read(p))==v,'accepted dictionary dependency '+p)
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
for suffix,source,count,head,repl in [('global_en.group','global_en',58,4096,{**fonts,'strings.inf':text}),('spacing1/front_end_en.group','front_end_en',109,6144,front),('spacing2/front_end_en.group','front_end_en',109,6144,front)]:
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
report=dict(status='PASS_INDEPENDENT_STATIC_FILE_ONLY',release_scope_exclusions=[],retained_rows_are_approved_release_exclusions=False,later_four_team_routes_incorporated=False,source_iso_sha256=digest,source_iso_slice_equivalence=True,all_167_extracted_member_payloads_equal_ISO=True,primary=dict(total=1115,selected=995,raw_unchanged=120,not_catalog=98,unknown_routes_retained=unknown,literal_percents=6,decade_exceptions=list(decades),exact_authored_fulltext=True,unchanged_roundtrip=True,inverse_roundtrip=True),biographies=bioreports,biography_semantic_units=unitcount,credits=dict(physical=373,emitted=366,changed=80,raw_unchanged=293,legal_unchanged=19,timeout=185,spacing_variants=[1,2]),archives=archives,mutation_rejections=tests,**flags,limits=['Static FILE-ONLY data archive verification, not playable integration or release.','No ISO, XBE, saves, title graphics, new keys, source prose or existing artifact modified.','Current 995 selection is frozen to catalog015/audit016; no routes017, save aliases14 or sound/title8 added.','Existing font and text-metric acceptance is bound by exact input hashes, not rerun or generalized into GPU, full-scene or runtime acceptance.','Spacing choices remain unadopted; semantic, human and product acceptance remain false.'])
outputs={'acceptance_v2.json':enc(report),'input_pins_v2.json':enc(pins),'README_v2.md':b'Independent source-first static verification only. Run python -B verify.py --verify for byte-identical report replay. No producer imports or executions. No runtime, GPU, full-scene, human, product or release acceptance.\n'}
outputs['repro_v2.json']=enc(dict(verifier_sha256=h(pathlib.Path(__file__).read_bytes()),outputs={n:h(b) for n,b in outputs.items()},**flags))
for n,b in outputs.items():
 q=O/n
 if '--verify' in sys.argv:ck(q.read_bytes()==b,'report replay '+n)
 else:
  with q.open('xb') as f:f.write(b)
  ck(q.read_bytes()==b,'report readback '+n)
print(json.dumps(dict(status=report['status'],mutation_rejections=len(tests),archives={n:{k:v[k] for k in ['bytes','sha256','member_count','changed','unchanged']} for n,v in archives.items()},acceptance_sha256=h(outputs['acceptance_v2.json']))))
