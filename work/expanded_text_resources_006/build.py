"""Create-only data resource assembly. No ISO/UI/executable/save operations."""
from pathlib import Path
import sys,json,hashlib,struct,re,importlib.util,copy,ast
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parents[2]; OUT=Path(__file__).resolve().parent
S=2048
H=lambda b:hashlib.sha256(b).hexdigest()
U=lambda b,o:struct.unpack_from('<I',b,o)[0]
def ck(v,m):
 if not v:raise ValueError(m)
def enc(v):return (json.dumps(v,ensure_ascii=False,indent=2,allow_nan=False)+'\n').encode()
def read(p):return (ROOT/p).read_bytes()
def js(p):return json.loads(read(p))
def put(p,b):
 p=OUT/p;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b)
 ck(p.read_bytes()==b,'readback '+str(p))
def mod(p):
 s=importlib.util.spec_from_file_location('m'+str(len(sys.modules)),ROOT/p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
CAT='workspace/text/reports/draft_worklist_017.json'; AUD='work/analysis/ui_font_requirements_018.json'
DP='work/expanded_font_dictionary_007_three_font/assets/'
FP='work/frontend_longtext_candidate_001/'
FONTS=['global_en.txd','fe_font_simple.abc','fe_font_ornate.abc','fe_font_system.abc']
EXPECTED={CAT:'85298eac111c6227e3f2066fbfb5e56ac615aacf2efd721006f47755bee70ec8',AUD:'a611d7885dbe05aad607f2c9c3c1d152ee4cc8a672c5ddacfb8d068fab593f55','qa/logs/draft_text_preflight_011.json':'478b02597042a171e201f1a7eb0bd64803955f4a97d07d363ef183282b769b41','work/catalog017_parent_verify_001/verification.json':'722dbb35a0f9caed8c5fba64c16e728eb33892db22da018b81b32da1b4581d0c','work/expanded_font_dictionary_007_three_font/independent_verification.json':'a23f06e8cabccdb886e8baa58efcacc4495ab77d8ac0da04caf199f1a59f0b9b',DP+'global_en.txd':'14ed8c9c515d9e63c990d1ea88ec9266b444908838779143b3326aed46986602','work/text_layout_1032_007/result.json':'4b4b50be27aaceaf997ebe34ebda39df18c462f50ca7e9f2718d3bdbd0866c16','work/text_layout_1032_007/verification.json':'6c0960ba3b3f9a508ec1ac8bac9575962338e5f8a7848b4350d7d832b120ba92','work/text_layout_1032_007/current_interpretation.json':'cbc2eec6ff404b2a5d502344589ae8e651861838e3574fc195459471ac639368','work/text_layout_1032_007/CURRENT_FINDINGS.md':'67b15d99fa528c3efb25e0ad0b9abf6ef18f58d1c6806a7870d3cb2e7cf5ccc5','work/frontend_longtext_independent_verify_001/acceptance.json':'9324a4b8bd906954d85124d33ef9aa26d15c3eb41a973557e3084cb4bc2de143'}
PROFILES={'global_en':(4096,58,'eb012dd456b59bb37d6e07f39bd2ca8dbba59cbbf62dc65ab42909adc850d9f8',230103040),'front_end_en':(6144,109,None,205365248)}
FLAGS=dict(human_approved=False,product_approved=False,release_candidate=False,distribution_eligible=False,runtime_verified=False,full_widget_layout_verified=False,GPU_2048_verified=False,residency_verified=False)
LIMITS=['Standalone development global_en resource only; NOT runtime safe or release ready. Original INF loader count-overread requires a separately recorded corrected-XBE/loader integration decision. No XBE is included.', '1010 conditional known-route drafts are not human-approved; 22 unknown-route drafts and 83 source-only rows remain original. No release scope exclusions.', '1322 profiles and zero missing glyph rows do not prove full widget layout, GPU 2048 support, allocation, residency or runtime consumption.', 'Existing frontend005 alternatives, 119 biography units and 80 changed credit rows are frozen references only; no frontend repacking or human spacing selection.', 'Current geometry interpretation is mandatory: plan005 is development-selected, not human-approved; 11 raw bio width warnings versus zero reflowed overflows; 5 new sampled-alpha credit collisions persist despite zero new bbox pairs.', 'No ISO, executable, game install, save alias, actual save, title image, UI or emulator changes.']

def freeze():
 ck(not (OUT/'pins.json').exists(),'pins already exist')
 pins=dict(EXPECTED)
 def add(p,h=None):
  got=H(read(p));ck(h is None or got==h,'freeze hash '+p)
  ck(p not in pins or pins[p]==got,'pin conflict '+p);pins[p]=got
 for p,h in list(pins.items()):add(p,h)
 for p in ['extracted/disc/global_en.group','extracted/disc/front_end_en.group','workspace/text/source/global_en_strings.json','workspace/text/translation/ko_strings.json','docs/jam_loading_constraints_001.md','work/analysis/jam_loading_constraints_001.json','workspace/scripts/build_menu_resource_candidate_003.py','workspace/scripts/build_ui667_resource_004.py','work/ui667_independent_verify_004/verify.py','workspace/scripts/preflight_draft_text_001.py','workspace/scripts/prepare_translation_context.py','work/analysis/level_save_alias_compatibility_001.json','work/text_layout_1032_007/audit.py','work/text_layout_1032_007/result.json','work/text_layout_1032_007/pins.json','work/frontend_longtext_independent_verify_001/verify.py']:
  add(p)
 for p in ['work/expanded_text_resources_005/spacing1/front_end_en.group','work/expanded_text_resources_005/spacing2/front_end_en.group','work/expanded_text_resources_005/verification.json','work/expanded_text_resources_independent_verify_005/verify.py'] :add(p)
 for p in (ROOT/'workspace/scripts').glob('*.py'):add(p.relative_to(ROOT).as_posix())
 for p,h in js(AUD)['source_hashes'].items():add(p,h)
 for p,h in js(FP+'frozen_pins.json').items():add(p,h)
 for p,h in js('work/text_layout_1032_007/pins.json').items():add(p,h)
 for p,h in js('work/frontend_longtext_independent_verify_001/acceptance.json')['output_hashes'].items():add(FP+p,h)
 cat=js(CAT);base=js('workspace/text/source/global_en_strings.json');add(base['source_path'],base['source_sha256'])
 for b in cat['records']:add(b['draft_path'],b['draft_sha256'])
 for name in FONTS:add(DP+name)
 put('pins.json',enc(pins))
def checkpins():
 pins=json.loads((OUT/'pins.json').read_bytes())
 for p,h in pins.items():ck(H(read(p))==h,'Pinned input drift '+p)
 return pins

def parse(b,profile):
 header,count=profile[:2]
 ck(b[:4]==b'JAM1' and U(b,4)==header and U(b,540)==0 and U(b,544)==count and U(b,548)==24,'JAM source profile')
 ck(header+U(b,8)==len(b) and len(b)%S==0,'JAM length')
 cursor=header;out={}
 for i in range(count):
  o=556+28*i;np=o+U(b,o+4);ck(556+28*count<=np<header,'name bounds');end=b.find(b'\0',np,header);ck(end>=np,'name end');name=b[np:end].decode('ascii')
  ck(name not in out and Path(name).name==name and ':'not in name,'name identity')
  size=U(b,o+12);off=U(b,o+8)*S;stop=cursor+((size+S-1)//S)*S
  ck(0<size<2**31 and off==cursor and stop<=len(b),'sequential extent')
  ck(b[cursor+size:stop]==bytes(stop-cursor-size),'alignment bytes')
  out[name]=dict(record=o,offset=off,size=size,data=b[off:off+size]);cursor=stop
 ck(cursor==len(b),'sequential EOF');return out

def pack(source,repl,profile):
 members=parse(source,profile);ck(set(repl)<=set(members),'undeclared replacement');header=profile[0];writes=[];body=[];cursor=header
 for name,m in members.items():
  data=repl.get(name,m['data']);ck(0<len(data)<2**31 and cursor<2**31,'signed extent')
  o=m['record']+8;writes.append(dict(offset=o,before=source[o:o+8].hex(),after=struct.pack('<II',cursor//S,len(data)).hex(),reason=name+' sector/size'))
  body.append(dict(offset=cursor,size=len(data),sha256=H(data),kind='member',name=name,source_offset=m['offset'],source_size=m['size'],source_sha256=H(m['data'])));cursor+=len(data)
  pad=(-cursor)%S
  if pad:body.append(dict(offset=cursor,size=pad,sha256=H(bytes(pad)),kind='zero_padding'));cursor+=pad
 ck(cursor-header<2**31,'signed payload');writes.append(dict(offset=8,before=source[8:12].hex(),after=struct.pack('<I',cursor-header).hex(),reason='payload length'));writes.sort(key=lambda x:x['offset'])
 out=bytearray(source[:header]);end=0
 for w in writes:
  o=w['offset'];a=bytes.fromhex(w['after']);b=bytes.fromhex(w['before']);ck(end<=o and o+len(b)<=header and len(a)==len(b) and source[o:o+len(b)]==b,'writer conflict');out[o:o+len(a)]=a;end=o+len(a)
 for span in body:
  ck(len(out)==span['offset'],'body placement');out.extend(repl.get(span['name'],members[span['name']]['data']) if span['kind']=='member' else bytes(span['size']))
 out=bytes(out);verify(source,out,repl,profile,writes,body);return out,writes,body

def verify(source,out,repl,profile,writes,body):
 before=parse(source,profile);after=parse(out,profile);ck(list(before)==list(after),'directory identities/order');header=profile[0];allowed={8:4,**{m['record']+8:8 for m in before.values()}}
 ck(len(writes)==len(allowed) and {w['offset']:len(bytes.fromhex(w['after']))for w in writes}==allowed,'field whitelist')
 cursor=0;inverse=bytearray(out[:header])
 for w in writes:
  o=w['offset'];old=bytes.fromhex(w['before']);new=bytes.fromhex(w['after']);ck(cursor<=o and old==source[o:o+len(old)] and new==out[o:o+len(new)],'write bytes')
  ck(source[cursor:o]==out[cursor:o],'protected prefix');inverse[o:o+len(old)]=old;cursor=o+len(new)
 ck(source[cursor:header]==out[cursor:header] and bytes(inverse)==source[:header],'protected prefix/inverse')
 cursor=header
 for s in body:
  ck(s['offset']==cursor and H(out[cursor:cursor+s['size']])==s['sha256'],'complete body coverage');cursor+=s['size']
 ck(cursor==len(out),'unexplained final tail')
 for name,m in before.items():ck(after[name]['data']==repl.get(name,m['data']),'exact payload '+name)
 return dict(members=len(before),changed=sum(before[n]['data']!=after[n]['data']for n in before),preserved=sum(before[n]['data']==after[n]['data']for n in before),prefix_bytes=header,complete_final_byte_coverage=True,exact_directory_order=True,sequential_and_directory_views_agree=True,member_checks=[dict(name=n,source_sha256=H(before[n]['data']),output_sha256=H(after[n]['data']),source_size=before[n]['size'],output_size=after[n]['size'])for n in before])

def recompose(raw,rows,selected):
 out=bytearray();cursor=0;plan=[]
 ck(set(selected)<={r['id']for r in rows},'unknown text ID')
 for r in rows:
  start=r['line_offset'];stop=start+r['line_size'];ck(cursor<=start,'overlapping text writer');out.extend(raw[cursor:start]);offset=len(out)
  data=(r['prefix']+selected[r['id']]+r['suffix']).encode('utf-16le')if r['id']in selected else raw[start:stop]
  out.extend(data);plan.append((r,offset,len(data)));cursor=stop
 out.extend(raw[cursor:]);return bytes(out),plan

def build():
 pins=checkpins();sys.path.insert(0,str(ROOT/'workspace/scripts'))
 from preflight_draft_text_001 import verify_parse
 from draft_checkpoint_007 import check_text,preflight
 from prepare_translation_context import validate_baseline
 cat=js(CAT);audit=js(AUD);base=js('workspace/text/source/global_en_strings.json');raw=read(base['source_path']);rows=validate_baseline(base,raw);rb={r['id']:r for r in rows};cb={r['id']:r for r in cat['records']}
 ck(len(rows)==1115 and len(cb)==1032 and audit['catalog_bindings']==cat['records'],'catalog population/binding')
 pf=preflight(raw,rows,cat['records']); prior=js('qa/logs/draft_text_preflight_011.json')
 for k,v in pf.items():ck(prior[k]==v,'current preflight011 replay '+k)
 selected={};bindings=[];unknown=[]
 for e in audit['entries']:
  b=cb[e['id']];r=rb[e['id']];ck(b['wording_id']==e['wording_id'] and b['draft_text']==e['draft_text'],'exact current wording')
  ck(b['source_line_sha256']==H(bytes.fromhex(r['raw_line_hex'])) and b['source_text']==r['raw_value'] and b['source_key']==r['key'],'source binding')
  d=js(b['draft_path']);matches=[x for x in d['entries']if x['id']==e['id']];ck(len(matches)==1 and matches[0]['draft_text']==b['draft_text'],'authored exact value')
  ck(b['distribution_eligible']is False and b['human_approval']=='not_received','approval boundary')
  if not e['required_font_families']:unknown.append(e['id']);continue
  ck(not e['unknown_route'],'route classification');check_text(e['id'],r['raw_value'],e['draft_text'])
  ck(r['raw_value'].count('"')==e['draft_text'].count('"'),'quotes')
  ck([len(v)-len(v.rstrip(' '))for v in r['raw_value'].split(r'\n')]==[len(v)-len(v.rstrip(' '))for v in e['draft_text'].split(r'\n')],'segment spaces')
  for token in ['START','BACK']:ck(r['raw_value'].count(token)==e['draft_text'].count(token),'button label')
  selected[e['id']]=e['draft_text'];bindings.append(b)
 ck(len(selected)==1010 and len(unknown)==22 and len(set(rb)-set(cb))==83,'selection denominator')
 aliases=js('work/analysis/level_save_alias_compatibility_001.json')['source_alias_fallback_population']
 for a in aliases:ck(a['id']not in selected and rb[a['id']]['raw_line_hex']==a['original_line_hex'],'save alias preservation')
 noop,np=recompose(raw,rows,{});ck(noop==raw and verify_parse(noop,rows,{},np)==1115,'source roundtrip')
 text,plan=recompose(raw,rows,selected);ck(verify_parse(text,rows,selected,plan)==105,'unselected exact bytes')
 inverse=[];segments=[];spos=opos=0
 for r,o,n in plan:
  start=r['line_offset'];end=start+r['line_size'];ck(raw[spos:start]==text[opos:o],'protected INF gap');inverse.extend([text[opos:o],raw[start:end]])
  segments.append(dict(id=r['id'],selected=r['id']in selected,source_offset=start,source_size=end-start,output_offset=o,output_size=n,source_sha256=H(raw[start:end]),output_sha256=H(text[o:o+n])));spos=end;opos=o+n
 ck(raw[spos:]==text[opos:],'INF tail');inverse.append(text[opos:]);ck(b''.join(inverse)==raw,'INF inverse')
 # Recompute accepted metric graph against frozen inputs; no report writes.
 metric=mod('work/text_layout_1032_007/audit.py');fresh=metric.run();ck(enc(fresh)==read('work/text_layout_1032_007/result.json'),'fresh metrics exact replay')
 for p,h in metric.PINS.items():ck(p in pins and pins[p]==h,'unpinned metric dependency '+p)
 sm=fresh['summary'];ck(sm['known']==1010 and sm['unknown']==22 and sm['profiles']==1322 and sm['missing_glyph_rows']==0 and sm['primary_nominal_overflows']==0,'individual metrics')
 sources={k:read('extracted/disc/'+k+'.group')for k in PROFILES}
 iso=ROOT/'original/Kung Fu Chaos (USA, Asia) (En,Fr,De).iso';ck(iso.stat().st_size==3478323200,'source ISO size')
 with iso.open('rb')as f:
  ck(hashlib.file_digest(f,'sha256').hexdigest()=='3056e92c978abe7a3473b1f4d2833f00437c689690c853487583d74f1c8680f2','source ISO identity')
  for k,pr in PROFILES.items():
   f.seek(pr[3]);ck(f.read(len(sources[k]))==sources[k],'immutable ISO archive '+k)
 replacements={'global_en':{**{n:read(DP+n)for n in FONTS},'strings.inf':text}}
 outputs={'strings.inf':text};reports={};tests=[]
 for key,repl in replacements.items():
  group='global_en'if key=='global_en'else'front_end_en';source=sources[group];pr=PROFILES[group]
  ck(pr[2]is None or H(source)==pr[2],'global profile hash')
  no,nw,nb=pack(source,{},pr);ck(no==source,'archive source roundtrip')
  result,w,b=pack(source,repl,pr);vr=verify(source,result,repl,pr,w,b);ck(vr['changed']==(5 if group=='global_en'else 11),'changed member denominator')
  replay,ww,bb=pack(source,repl,pr);ck(result==replay and w==ww and b==bb,'byte-identical replay')
  inverse_repl={n:m['data']for n,m in parse(source,pr).items()};inv,_,_=pack(result,inverse_repl,pr);ck(inv==source,'full source inverse archive')
  def rejected(label,blob,wp=w,bp=b):
   try:verify(source,blob,repl,pr,wp,bp)
   except (ValueError,UnicodeError,struct.error):tests.append(dict(artifact=key,mutation=label,rejected=True));return
   raise ValueError('mutation accepted '+label)
  for label,offset in [('protected_header',16),('directory_sector',564),('directory_size',568),('payload',pr[0]),('padding',next(x['offset']for x in b if x['kind']=='zero_padding'))]:
   bad=bytearray(result);bad[offset]^=1;rejected(label,bytes(bad))
  rejected('unexplained_tail',result+b'\0'*S);rejected('truncation',result[:-1]);bad=copy.deepcopy(w);bad.insert(1,copy.deepcopy(bad[0]));rejected('overlapping_writer',result,bad)
  name='global_en.group'if group=='global_en'else f'spacing{key[-1]}/front_end_en.group';outputs[name]=result
  reports[name]=dict(source='extracted/disc/'+group+'.group',source_sha256=H(source),output_sha256=H(result),output_bytes=len(result),source_roundtrip=True,source_inverse_roundtrip=True,byte_identical_replay=True,writes=w,body=b,**vr)
 ck(checkpins()==pins,'concurrent drift')
 report=dict(status='PASS_STATIC_DATA_RESOURCE_CANDIDATES_ONLY',policy='development_only_exact1010_standalone_global_resource_not_runtime_safe',**FLAGS,source_iso_sha256='3056e92c978abe7a3473b1f4d2833f00437c689690c853487583d74f1c8680f2',primary_total=1115,selected_primary=1010,retained_primary=105,unknown_route_retained=unknown,untranslated_retained=sorted(set(rb)-set(cb)),save_aliases_retained=14,release_scope_exclusions=[],metric_summary=sm,frontend_reference_only=dict(biography_units=119,credits_changed=80,spacing_options=[1,2],repacked=False,human_selected=False),loader_integration_required=True,standalone_runtime_safe=False,wording_bindings=bindings,inf_segments=segments,archives=reports,mutation_tests=tests,inputs=pins,producer_sha256=H(Path(__file__).read_bytes()),limits=LIMITS)
 outputs['verification.json']=enc(report);outputs['NON_DISTRIBUTABLE.txt']=('\n'.join(LIMITS)+'\n').encode();return outputs,report
if __name__=='__main__':
 if '--freeze'in sys.argv:freeze()
 else:
  outputs,report=build()
  if '--verify'in sys.argv:
   for n,b in outputs.items():ck((OUT/n).read_bytes()==b,'replay output '+n)
  else:
   ck(not any((OUT/n).exists()for n in outputs),'output collision')
   for n,b in outputs.items():put(n,b)
  print(json.dumps(dict(status=report['status'],archives={n:{k:r[k]for k in ['output_sha256','output_bytes','members','changed','preserved']}for n,r in report['archives'].items()},tests=len(report['mutation_tests'])),indent=2))
