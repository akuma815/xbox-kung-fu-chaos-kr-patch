from pathlib import Path
import json,hashlib,struct,re,sys,importlib.util,copy
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).resolve().parent
FLAGS=dict(candidate_approved=False,release_candidate=False,human_approval=False,selected_for_build=False,distribution_eligible=False,runtime_verified=False,product_layout_accepted=False)
def sha(b):return hashlib.sha256(b).hexdigest()
def enc(x):return (json.dumps(x,ensure_ascii=False,indent=2)+'\n').encode()
def need(v,m):
 if not v:raise ValueError(m)
def js(p):return json.loads((ROOT/p).read_bytes())
def module(p):
 s=importlib.util.spec_from_file_location('m'+str(len(sys.modules)),ROOT/p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def f32(v):return struct.unpack('<f',struct.pack('<f',v))[0]
def check_pins(pins):
 for p,h in pins.items():need(sha((ROOT/p).read_bytes())==h,'Input mismatch: '+p)
def bio_contract(b,d,s,source):
 need(source[:2]==b'\xff\xfe','bio BOM')
 rawrows=source[2:].decode('utf-16le').split('\r\n');need(rawrows.pop()=='','final CRLF')
 need(len(rawrows)==s['physical_rows'],'source row count')
 src={r['source_row_id']:r for r in s['rows']};byrow={r['proposal_row_id']:r for r in b['proposed_rows']}
 need(len(byrow)==len(b['proposed_rows']),'duplicate layout rows')
 need([e['wording_id'] for e in d['entries']]==[e['wording_id'] for e in b['entries']],'wording order')
 owners={};maps=[]
 for e,p in zip(d['entries'],b['entries']):
  need(e['draft_prose']==p['draft_prose'] and sha(e['draft_prose'].encode())==p['prose_sha256'],'wording hash')
  need(e['original_row_ids']==p['original_row_ids'],'semantic source mapping')
  original=[src[k] for k in e['original_row_ids']]
  need(sha(b''.join(bytes.fromhex(r['source_raw_hex']) for r in original))==e['source_raw_sha256'],'raw semantic hash')
  need([r['source_row_1based'] for r in original]==list(range(original[0]['source_row_1based'],original[-1]['source_row_1based']+1)),'noncontiguous semantic run')
  rows=[byrow[k] for k in p['proposed_row_ids']];need(''.join(r['text'] for r in rows)==e['draft_prose'],'exact join')
  pos=0
  for i,r in enumerate(rows):
   need(r['wording_id']==e['wording_id'] and r['original_row_ids']==e['original_row_ids'],'row owner')
   need(r['prose_span_utf16']==[pos,pos+len(r['text'].encode('utf-16le'))//2],'span')
   pos=r['prose_span_utf16'][1]
   need(r['prefix_token']==(original[0]['prefix_token'] if i==0 else None),'prefix placement')
   need(r['style']==original[0]['style'] and all(x['style']==r['style'] for x in original),'style preserved')
   need(i==len(rows)-1 or r['text'].endswith(' '),'existing-space split')
  need(original[0]['prefix_token'] and all(r['prefix_token'] is None for r in original[1:]),'source controls')
  for r in original:need(r['source_row_id'] not in owners,'overlap');owners[r['source_row_id']]=e['wording_id']
  maps.append(dict(wording_id=e['wording_id'],context_unit_id=e['context_unit_id'],source_row_ids=e['original_row_ids'],source_raw_sha256=e['source_raw_sha256'],prose_sha256=p['prose_sha256'],exact_text=e['draft_prose'],words=re.findall(r'\S+',e['draft_prose']),target_rows=[dict(id=r['proposal_row_id'],span_utf16=r['prose_span_utf16'],text=r['text'],prefix=r['prefix_token']) for r in rows]))
 need(set(owners)=={k for k,r in src.items() if not r['blank_spacer']},'complete source prose coverage')
 need([r['original_row_ids'][0] for r in b['proposed_rows'] if r['blank_spacer']]==[k for k,r in src.items() if r['blank_spacer']],'blank order')
 expected_order=[]
 for r in s['rows']:
  key=r['source_row_id']
  if r['blank_spacer']:expected_order.append(('blank',key))
  elif not expected_order or expected_order[-1]!=('unit',owners[key]):expected_order.append(('unit',owners[key]))
 actual=[]
 for r in b['proposed_rows']:
  item=('blank',r['original_row_ids'][0]) if r['blank_spacer'] else ('unit',r['wording_id'])
  if item[0]=='blank' or not actual or actual[-1]!=item:actual.append(item)
 need(actual==expected_order,'semantic order')
 for r in s['rows']:
  need((rawrows[r['source_row_1based']-1]+'\r\n').encode('utf-16le')==bytes.fromhex(r['source_raw_hex']),'source row bytes')
 need(len(b['source_declarations'])==3,'three declarations')
 for i,r in enumerate(b['source_declarations']):need(rawrows[i].encode('utf-16le')==bytes.fromhex(r['raw_hex']),'declaration bytes')
 lines=rawrows[:3]+[(r['prefix_token'] or '')+r['text'] for r in b['proposed_rows']]
 target=b'\xff\xfe'+''.join(x+'\r\n' for x in lines).encode('utf-16le')
 need(re.findall(r'\{[^}]*\}',source[2:].decode('utf-16le'))==re.findall(r'\{[^}]*\}',target[2:].decode('utf-16le')),'all controls exact order')
 for r in b['proposed_rows']:
  if r['blank_spacer']:need((r['text']+'\r\n').encode('utf-16le')==bytes.fromhex(src[r['original_row_ids'][0]]['source_raw_hex']),'blank bytes')
 return target,maps

def build():
 pins=json.loads((OUT/'frozen_pins.json').read_bytes());check_pins(pins)
 cat=js('workspace/text/reports/biography_worklist_001.json');plan=js(cat['conditional_layout_plan']);consumer=js('work/analysis/character_bio_consumer_001.json')
 need(sha((ROOT/cat['conditional_layout_plan']).read_bytes())==cat['conditional_layout_plan_sha256'],'catalog plan hash')
 audit=module('work/text_layout_1017_005/audit.py');metric=audit.run()
 need(enc(metric)==(ROOT/'work/text_layout_1017_005/result.json').read_bytes(),'fresh accepted-font metrics')
 replay=module('work/credits_package_replay_001/replay.py');_,rr=replay.replay()
 outputs={};writeplan=[];reports=[];semantic=[];tests=[]
 fonts={}
 for family in ['simple','ornate']:
  raw=(ROOT/f'work/{family}_expanded_candidate_005/assets/fe_font_{family}.abc').read_bytes();n=struct.unpack_from('<I',raw,24)[0]
  fonts[family]={struct.unpack_from('<H',raw,28+i*24+22)[0]:struct.unpack_from('<hhh',raw,28+i*24+16) for i in range(1,n)}
 def width(text,f,scale):
  v=0.
  for c in text:
   need(ord(c) in fonts[f],'missing glyph');a,_,z=fonts[f][ord(c)];v=f32(v+f32(a*scale));v=f32(v+f32(z*scale))
  return v
 for profile,b,m in zip(cat['profiles'],plan['biographies'],metric['biographies']):
  need(profile['actor']==b['name']==m['profile'],'profile order');need(profile['draft_path']==b['draft_path'],'draft path');need(pins[b['draft_path']]==profile['draft_sha256']==plan['inputs'][b['draft_path']],'current wording pins')
  d=js(b['draft_path']);s=next(x for x in consumer['source_biographies'] if x['name']==b['source_asset']);rel='extracted/jam/front_end_en/'+b['source_asset'];source=(ROOT/rel).read_bytes();need(sha(source)==s['sha256'],'source hash')
  target,mapping=bio_contract(b,d,s,source);semantic.extend(mapping)
  lm=m['unadopted_plan005'];need(len(lm['rows'])==len(b['proposed_rows'])<=512,'512 slots');need(not lm['adjacent_ink_bbox_overlaps'],'bio bbox overlaps')
  rowmap=[];off=2+sum(len((x+'\r\n').encode('utf-16le')) for x in source[2:].decode('utf-16le').split('\r\n')[:3])
  for r,measured in zip(b['proposed_rows'],lm['rows']):
   need(measured['id']==r['proposal_row_id'] and measured['text']==r['text'],'metric row binding');units=len(r['text'].encode('utf-16le'))//2;need(units<=79,'79 payload');need(width(r['text'],'simple',r['style']['scale'])==measured['width']<=425,'bio width')
   raw=((r['prefix_token'] or '')+r['text']+'\r\n').encode('utf-16le');rowmap.append(dict(target_offset=off,size=len(raw),sha256=sha(raw),proposal_row_id=r['proposal_row_id'],source_row_ids=r['original_row_ids'],control=r['prefix_token'],style=r['style'],units=units,width=measured['width']));off+=len(raw)
  need(off==len(target),'target complete extent')
  name='assets/front_end_en/'+b['source_asset'];outputs[name]=target
  writeplan.append(dict(output=name,source=rel,source_sha256=sha(source),target_sha256=sha(target),preserved_prefix_bytes=rowmap[0]['target_offset'],rows=rowmap))
  reports.append(dict(profile=b['name'],semantic_units=len(mapping),physical_rows=len(rowmap)+3,emitted_slots=len(rowmap),max_payload=max(r['units'] for r in rowmap),max_width=max(r['width'] for r in rowmap),total_advance=lm['total_advance'],derived_max_scroll=lm['derived_max_scroll'],scroll_timing='User-driven biography scrolling unchanged; runtime and last-row visibility unverified',adjacent_bbox_overlaps=0))
  for label,mut in [('wording',lambda x:x['entries'][0].update(draft_prose='X')),('prefix',lambda x:x['proposed_rows'][4].update(prefix_token='{t2}')),('blank_loss',lambda x:x['proposed_rows'].pop(0))]:
   bad=copy.deepcopy(b);mut(bad)
   try:bio_contract(bad,d,s,source)
   except (ValueError,KeyError):tests.append(dict(profile=b['name'],mutation=label,rejected=True))
   else:raise ValueError('mutation accepted '+label)
 need(len(semantic)==119 and len(reports)==9,'119/9 scope')
 credit=module('work/credits_package_001/serialize.py');cd=js('work/credits_package_001/draft.json');ctx=js('work/credits_context_001/context.json');source=(ROOT/'extracted/jam/front_end_en/credits.inf').read_bytes();sr=credit.parse(source)
 baseline=credit.make_draft(js(credit.AUTH),ctx);target=credit.validate(cd,baseline,source,sr);cr=credit.parse(target);tests.extend(credit.tests(cd,source,sr));need(sha(target)==metric['credits']['candidate_sha256']==rr['candidate_in_memory_only']['sha256'],'credit byte binding')
 legal=[r['line'] for r in ctx['languages']['en']['rows'] if r['classification']=='protected_legal_attribution'];need(len(legal)==19 and all(sr[n-1]['raw_hex']==cr[n-1]['raw_hex'] for n in legal),'19 legal rows')
 for r,m in zip([r for r in cr if r['emitted']],metric['credits']['rows']):need(r['line']==m['id'] and width(r['body'],'ornate' if r['style'][0]==0 else 'simple',r['style'][1])==m['width']<=490,'credit accepted width')
 outputs['assets/front_end_en/credits.inf']=target
 writeplan.append(dict(output='assets/front_end_en/credits.inf',source='extracted/jam/front_end_en/credits.inf',source_sha256=sha(source),target_sha256=sha(target),preserved_prefix_bytes=2,rows=[dict(line=a['line'],source_offset=a['offset'],target_offset=b['offset'],source_raw_hex=a['raw_hex'],target_raw_hex=b['raw_hex'],changed=a['raw_hex']!=b['raw_hex'],reason='reviewed credits80 exact draft' if a['raw_hex']!=b['raw_hex'] else 'source byte preservation') for a,b in zip(sr,cr)]))
 fes=(ROOT/'extracted/jam/front_end_en/specialcredits.fes').read_bytes();needle=b'textfile="credits.inf"';need(fes.count(needle)==1 and b'linespacing' not in fes,'FES exact insertion anchor');variants=[]
 for spacing in [1,2]:
  insert=('linespacing="%d" '%spacing).encode();pos=fes.index(needle);variant=fes[:pos]+insert+fes[pos:];need(variant[:pos]+variant[pos+len(insert):]==fes,'sole FES insertion')
  name=f'variants/spacing{spacing}/specialcredits.fes';outputs[name]=variant;writeplan.append(dict(output=name,source='extracted/jam/front_end_en/specialcredits.fes',source_sha256=sha(fes),target_sha256=sha(variant),insertion_offset=pos,inserted_hex=insert.hex(),before='textfile',timeout_seconds=185))
  opt=next(x for x in js('work/text_layout_1017_005/credits_spacing_options.json')['results'] if x['linespacing']==spacing)
  y=0.;rows=[]
  for old in metric['credits']['rows']:
   r=copy.deepcopy(old);delta=y-r['y'];r['ink']=audit.shift(r['ink'],0,delta);r['y']=y;y=f32(y+f32(20*r['scale']+spacing));rows.append(r)
  need(y==opt['total_advance'] and not any(audit.overlap(a['ink'],b['ink']) for a,b in zip(rows,rows[1:])),'spacing static validation')
  gaps=[b['ink'][1]-a['ink'][3] for a,b in zip(rows,rows[1:]) if a['ink'] and b['ink']];variants.append(dict(**opt,minimum_adjacent_ink_vertical_gap=min(gaps),output=name,**FLAGS))
 report=dict(status='DEVELOPMENT_ONLY_FILE_RECONSTRUCTION_VERIFIED',scope='English source frontend only; French/German unchanged; no JAM/TXD/ISO integration',biographies=reports,biography_semantic_units=119,credits=dict(physical_rows=373,emitted_slots=366,reviewed_rows=80,unchanged_rows=293,legal_rows=legal,variants=variants),source_controls_preserved=True,source_bom_crlf_preserved=True,accepted_fonts='SIMPLE005 and ORNATE005, freshly measured and exact input bound',**FLAGS)
 outputs['semantic_mapping.json']=enc(semantic);outputs['write_plan.json']=enc(writeplan);outputs['verification.json']=enc(report);outputs['tests.json']=enc(tests)
 outputs['README.md']=('''# Frontend long-text development files 001

DEVELOPMENT ONLY. No human approval, product layout acceptance, release candidacy, runtime verification or distribution eligibility. Original English source supplies all bytes outside the 119 exact biography semantic replacements and the 80 exact credits replacements. French/German source files are untouched. No JAM/TXD/ISO integration.

Nine biographies use plan005 existing-space row slices with exact joins, original styles, all control prefixes, three declarations per file, and every original blank. semantic_mapping.json maps all119 prose units and exact UTF16 slices. write_plan.json provides every target row/source association and credits byte ranges. No prose normalization or repair occurs. Accepted SIMPLE005/ORNATE005 are verified and remeasured, not copied or changed.

Credits retain373 physical rows/366 emitted slots,293 byte-exact unselected rows, all19 legal rows, names, BOM, CRLF and185-second timeout. Two separate unadopted FES variants insert only linespacing before textfile (loading is immediate):
- spacing1: smallest tested change; minimum conservative ink gap about0.053px; 7690px extent,7210px max scroll,38.973px/s at185 seconds.
- spacing2: extra clearance; minimum gap about1.053px; 8056px extent,7576px max scroll,40.951px/s at185 seconds.
Neither variant is product-selected. Static clearance is not GPU filtering/readability/end-visibility acceptance. Original +1 analysis remains unchanged. Evidence: name0x2EB0B0, handler0x152A09, field+0x2288C, addition0x152FC1. Biographies retain their existing4px spacing and source FES behavior.

Reproduce read-only from project root: python -B work/frontend_longtext_candidate_001/build.py --verify
Without --verify, builder creates only absent deliverables inside this directory after all validation. frozen_pins.json binds fixed inputs; repro.json binds code and outputs. All119 joins, styles, controls, blanks,512-slot and79-UTF16 limits, accepted glyph coverage/width, height and credits timing pass static checks. Mutation tests reject wording, control, blank and credit structure changes. Runtime reachability, visual quality and human approval remain outstanding.
''').encode()
 check_pins(pins)
 outputs['repro.json']=enc(dict(builder_sha256=sha(Path(__file__).read_bytes()),frozen_pins_sha256=sha((OUT/'frozen_pins.json').read_bytes()),outputs={n:sha(v) for n,v in outputs.items()},**FLAGS))
 return outputs,report
if __name__=='__main__':
 outputs,report=build();verify='--verify' in sys.argv
 if not verify:need(not any((OUT/n).exists() for n in outputs),'create-only output collision')
 for n,b in outputs.items():
  if verify:need((OUT/n).read_bytes()==b,'reproduction '+n)
  else:
   (OUT/n).parent.mkdir(parents=True,exist_ok=True)
   with (OUT/n).open('xb') as f:f.write(b)
   need((OUT/n).read_bytes()==b,'final write '+n)
 print(json.dumps(dict(status='PASS',verify=verify,outputs=len(outputs),biographies=report['biographies'],variants=report['credits']['variants'])))
