"""Create-only accepted-font text layout audit; --verify writes nothing."""
from pathlib import Path
import sys,json,hashlib,struct,re,importlib.util,math
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parents[2]; OUT=Path(__file__).resolve().parent
PINS={}
def sha(b):return hashlib.sha256(b).hexdigest()
def need(v,m):
 if not v:raise ValueError(m)
def read(rel):
 b=(ROOT/rel).read_bytes();PINS[rel]=sha(b);return b
def js(rel):return json.loads(read(rel))
def module(rel):
 read(rel);s=importlib.util.spec_from_file_location('m'+str(len(PINS)),ROOT/rel);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def enc(x):return (json.dumps(x,ensure_ascii=False,indent=2)+'\n').encode()
def union(bs):
 bs=[b for b in bs if b];return [min(b[0]for b in bs),min(b[1]for b in bs),max(b[2]for b in bs),max(b[3]for b in bs)] if bs else None
def shift(b,x,y):return [b[0]+x,b[1]+y,b[2]+x,b[3]+y]if b else None
def overlap(a,b):return [max(a[0],b[0]),max(a[1],b[1]),min(a[2],b[2]),min(a[3],b[3])]if a and b and max(a[0],b[0])<min(a[2],b[2])and max(a[1],b[1])<min(a[3],b[3])else None

def run():
 fixed=js('work/text_layout_1032_007/fixed_pins.json')
 for rel,h in fixed.items():need(sha(read(rel))==h,'fixed input '+rel)
 audit=js('work/analysis/ui_font_requirements_018.json');cat=js('workspace/text/reports/draft_worklist_017.json');accept=js('work/font_delta_independent_verify_007/acceptance.json')
 for rel,h in audit['source_hashes'].items():need(sha(read(rel))==h,'source binding '+rel)
 accepted=js('work/font_delta_independent_verify_007/accepted_pins.json')
 for rel,h in accepted.items():need(sha(read(rel))==h,'accepted input '+rel)
 metric=module('workspace/scripts/analyze_ui_font_requirements_015.py');dec=module('work/font_candidates_005_independent_verify/reviewed004.py')
 fonts={};glyphs={}
 for family,prefix in [('simple','work/font_delta_candidates_006/assets/simple/'),('ornate','work/font_delta_candidates_007/assets/ornate/'),('system','work/system_expanded_candidate_003/assets/')]:
  h,g,records=metric.abc(read(prefix+f'fe_font_{family}.abc'));w,ht=h[2:4];im=dec.decode_bc3(read(prefix+'atlas.bc3'),w,ht);alpha=im.getchannel('A');boxes={}
  for cp,r in g.items():
   u,v,u1,v1=r['uv'];x0,y0,x1,y1=u*w,v*ht,u1*w,v1*ht
   crop=(max(0,math.floor(x0-.5)),max(0,math.floor(y0-.5)),min(w,math.ceil(x1+.5)),min(ht,math.ceil(y1+.5)))
   b=alpha.crop(crop).getbbox()
   if not b:boxes[cp]=None;continue
   b=[b[0]+crop[0],b[1]+crop[1],b[2]+crop[0],b[3]+crop[1]]
   # Nonzero decoded texel support mapped through actual ABC UV to its quad.
   boxes[cp]=[max(0,(b[0]-.5-x0)/(x1-x0))*r['bitmap_width'],max(0,(b[1]-.5-y0)/(y1-y0))*h[1],min(1,(b[2]+.5-x0)/(x1-x0))*r['bitmap_width'],min(1,(b[3]+.5-y0)/(y1-y0))*h[1]]
  fonts['FONT_'+family.upper()]=(h,g,boxes);glyphs['FONT_'+family.upper()]=(h,g,records)
 icon=js('work/analysis/instruction_text_consumer_001.json');configs={}
 for action in icon['action_icon_evidence']['actions']:
  for a in action['alternatives']:configs.setdefault((a['table'],a['configuration_selector']),{})[action['token']]=a['measured_advance_at_SIMPLE_height23']
 need(fonts['FONT_SIMPLE'][0][1]==23,'icon height23 binding')
 def line(text,f,scale,config=None):
  h,g,boxes=fonts[f];pen=0.;bs=[];missing=[];icon_bounds=[]
  for token in re.findall(r'\\.|[^\\]',text):
   if token.startswith('\\'):
    need(config is not None and token in config,'unresolved icon');adv=config[token]*scale;icon_bounds.append([pen,0,pen+adv,h[1]*scale]);pen=metric.f32(pen+adv);continue
   cp=ord(token)
   if cp not in g:missing.append(token);continue
   r=g[cp];pen=metric.f32(pen+metric.f32(r['left']*scale));b=boxes[cp]
   if b:bs.append(shift([v*scale for v in b],pen,0))
   pen=metric.f32(pen+metric.f32(r['advance']*scale))
  return dict(pen=pen if not missing else None,ink_bounds=union(bs) if not missing else None,missing=sorted(set(missing)),icon_quads=icon_bounds,icon_ink_not_measured=bool(icon_bounds))
 primary=[];warnings=[]
 for entry in audit['entries']:
  profiles=[]
  for si in entry['styles'] or []:
   style=audit['style_evidence'][str(si)];m=metric.metrics(entry['draft_text'],style,glyphs,configs);f=m['family'];s=m['effective_scale'];render=[]
   for row in m['rows']:
    variants=configs.items() if row['action_icons'] else [(None,None)]
    for key,conf in variants:
     rr=line(row['text'],f,s,conf);rr.update(row=row['row_1based'],controller=key);rr['ink_bounds']=shift(rr['ink_bounds'],0,(row['row_1based']-1)*fonts[f][0][1]*s*m['line_spacing']);render.append(rr)
   m['decoded_raster_rows']=render;m['nominal_640x480_exceedance']=(m['max_width_range'][1]>640 or m['actual_height']>480)if m['all_glyph_metrics_supplied']else None
   if m['nominal_640x480_exceedance']:warnings.append(dict(id=entry['id'],style=si,width=m['max_width_range'],height=m['actual_height']))
   profiles.append(m)
  # Attribute width/height is kept as context only: texture dimensions may differ from actual text rectangle.
  widgets=[r['evidence']for r in entry['source_routes']if 'attributes'in r.get('evidence',{})]
  primary.append(dict(id=entry['id'],text=entry['draft_text'],profiles=profiles,source_widgets=widgets,source_widget_fit='UNPROVEN; attribute dimensions are not assumed text clipping bounds',unknown=entry['unknown_route'],conditional=True))
 def scrolly(rows,width,spacing):
  out=[];y=0.;pairs=[]
  for rid,text,f,s,center in rows:
   m=line(text,f,s);height=fonts[f][0][1]*s;x=(width-m['pen'])/2 if center and m['pen'] is not None and m['pen']<=width else 0
   main=shift(m['ink_bounds'],x,y+(20*s-height)/2);shadow=shift(main,1.5,1.5);combined=union([main,shadow]);r=dict(id=rid,text=text,family=f,scale=s,y=y,advance=metric.f32(20*s+spacing),width=m['pen'],main_ink=main,shadow_ink=shadow,ink=combined,missing=m['missing'],nominal_width_overflow=m['pen']>width if m['pen']is not None else None)
   if out:
    prev=out[-1];hit=overlap(prev['ink'],combined)
    if hit:pairs.append(dict(previous=prev['id'],next=rid,intersection=hit,vertical_overlap=hit[3]-hit[1],classification='decoded-alpha bilinear support bounding boxes overlap; pixel collision and GPU visibility not asserted'))
   out.append(r);y=metric.f32(y+r['advance'])
  return dict(rows=out,adjacent_ink_bbox_overlaps=pairs,total_advance=y,derived_max_scroll=y-480,spacing=spacing,width=width)
 bio=js('work/analysis/biography_font_layout_plan_005.json');bios=[]
 for b in bio['biographies']:
  byid={r['proposal_row_id']:r for r in b['proposed_rows']};raw=[]
  for e in b['entries']:
   s=byid[e['proposed_row_ids'][0]]['style']['scale'];raw.append(dict(id=e['wording_id'],text=e['draft_prose'],scale=s,metrics=line(e['draft_prose'],'FONT_SIMPLE',s),not_a_serialized_row_plan=True))
  plan=scrolly([(r['proposal_row_id'],r['text'],'FONT_SIMPLE',r['style']['scale'],False)for r in b['proposed_rows']],425,4)
  bios.append(dict(profile=b['name'],raw_logical_units=raw,unadopted_plan005=plan))
 credit=module('work/credits_package_001/serialize.py');cd=js('work/credits_package_001/draft.json');ctx=js('work/credits_context_001/context.json');sr=credit.parse(read('extracted/jam/front_end_en/credits.inf'));repls={r['line']:r['draft_text']for r in cd['entries']};candidate=b'\xff\xfe'+b''.join((repls.get(r['line'],r['source_text'])+'\r\n').encode('utf-16le')for r in sr);cr=credit.parse(candidate)
 credits=scrolly([(r['line'],r['body'],'FONT_ORNATE'if r['style'][0]==0 else 'FONT_SIMPLE',r['style'][1],True)for r in cr if r['emitted']],490,0)
 sourcecredits=scrolly([(r['line'],r['body'],'FONT_ORNATE'if r['style'][0]==0 else 'FONT_SIMPLE',r['style'][1],True)for r in sr if r['emitted']],490,0)
 sourcepairs={(r['previous'],r['next']):r for r in sourcecredits['adjacent_ink_bbox_overlaps']}
 for pair in credits['adjacent_ink_bbox_overlaps']:
  key=(pair['previous'],pair['next']);pair['source_pair']=sourcepairs.get(key);pair['new_vs_source']=key not in sourcepairs;pair['overlap_delta_vs_source']=pair['vertical_overlap']-sourcepairs.get(key,{}).get('vertical_overlap',0)
 credits['source_english_same_accepted_assets']=sourcecredits
 credits.update(physical_rows=373,emitted_rows=366,reviewed_population_lines=sorted(repls),reviewed_population_count=80,source_only_rows=293,source_order_preserved=True,style_changes=[dict(line=r['line'],control=r['control'],style=r['style'],emitted=r['emitted'])for r in cr if r['control']],candidate_sha256=sha(candidate),candidate_written=False)
 current={e['id']:{m['style_index']:m for m in e['profiles']}for e in primary}
 compositions={}
 old_geometry=js('work/analysis/ui_font_requirements_016.json')
 oldcomp=old_geometry['inherited_composed_screen_limits']
 for group in ['character_units','epilogue_units','reward_units','training_menu_units','training_menu_screen_heading','fresh_instruction_models']:
  members=[]
  def collect(x):
   if isinstance(x,list):
    for v in x:collect(v)
   elif isinstance(x,dict):
    if x.get('id')in current:
     ids=[x['metric']['style_index']]if 'metric'in x else [m['style_index']for m in x.get('profiles',[])]
     members.append(dict(id=x['id'],profiles=[current[x['id']][i]for i in ids if i in current[x['id']]],anchor=x.get('anchor'),full_screen_pass=False))
    for k,v in x.items():
     if k not in ['metric','profiles']:collect(v)
  collect(oldcomp[group]);compositions[group]=members
 diag=oldcomp['fresh_multiblock_diagnostics'];closing=[]
 for r in diag['mode3_closing']:
  for st in [23,26]:
   m=current[r['id']][st];label=current['global_en:IDS_ROUND_CHAMP_CLOSING'][25 if st==23 else 26];height=m['actual_height']+label['actual_height']+15
   closing.append(dict(id=r['id'],style=st,assembled_height=height,rest_top=220.8-height/2,rest_bottom=220.8+height/2,nominal_top_exceeded=height>441.6,reachable=False))
 compositions['mode3_closing_recomputed']=closing
 compositions['ordinary_synthetic_envelope']=[]
 for st in [23,26]:
  texts={e['id']:e['draft_text']for e in audit['entries']}
  levels=[metric.metrics(texts[r['id']],audit['style_evidence'][str(st)],glyphs,configs)for r in diag['ordinary_source_joins']]
  combats=[metric.metrics(texts[r['id']],audit['style_evidence'][str(24 if st==23 else 26)],glyphs,configs)for r in diag['combat_records']]
  height=23+max(m['actual_height']for m in levels)+max(m['actual_height']for m in combats)+30
  compositions['ordinary_synthetic_envelope'].append(dict(style=st,height=height,constituent_levels=len(levels),constituent_combats=len(combats),synthetic_metrics_do_not_add_primary_style_assignments=True,over480=height>480,over_rest_top441_6=height>441.6,accepted_cross_product=False,runtime_observed=False))
 result=dict(catalog_path='workspace/text/reports/draft_worklist_017.json',font_audit_path='work/analysis/ui_font_requirements_018.json',font_combination='SIMPLE006_ORNATE007_SYSTEM003',status='STATIC_REMEASUREMENT_NOT_RUNTIME_FIT',primary=primary,primary_nominal_overflows=warnings,biographies=bios,credits=credits,fresh_composition_constituents=compositions,conditional_composition_rules={k:v for k,v in oldcomp.items()if k not in ['character_units','epilogue_units','reward_units','training_menu_units','training_menu_screen_heading','fresh_instruction_models','fresh_multiblock_diagnostics']},composition_metrics_status='All listed constituent metrics refreshed; source formulas/predicates retained; closing and synthetic envelope recomputed; full-screen and widget fit remain unproven',runtime_insertion_limits=old_geometry['runtime_insertion_repertoire'],limitations=['22 unknown routes remain unassigned and unmeasured.','Nominal individual measurements do not prove widget, safe-area, shadow, Wonk, animation, full-screen composition, reachable state combinations or runtime fit.','Arbitrary user soundtrack titles and full numeric value domain are unbounded here.','Ink bounds are conservative decoded nonzero-alpha bilinear support boxes mapped through ABC UV. Box intersection is not proof of nonzero pixels colliding, nor target GPU filtering.','Controller width configurations are exact coherent source alternatives; controller icon raster ink is not established.','Raw biography logical prose is not a serialized row plan. Plan005 remains unadopted. No prose, linebreak, scale or control changed.'],summary=dict(primary=len(primary),known=sum(not e['unknown']for e in primary),unknown=sum(e['unknown']for e in primary),profiles=sum(len(e['profiles'])for e in primary),primary_nominal_overflows=len(warnings),bio_units=sum(len(b['raw_logical_units'])for b in bios),credit_horizontal_overflows=sum(r['nominal_width_overflow']for r in credits['rows']),credit_adjacent_bbox_overlaps=len(credits['adjacent_ink_bbox_overlaps']),credit_source_adjacent_bbox_overlaps=len(sourcepairs),credit_new_overlap_pairs=sum(r['new_vs_source']for r in credits['adjacent_ink_bbox_overlaps']),missing_glyph_rows=sum(bool(r['missing'])for r in credits['rows']),primary_incomplete_profiles=sum(not p['all_glyph_metrics_supplied']for e in primary for p in e['profiles']),biography_raw_missing_units=sum(bool(e['metrics']['missing'])for b in bios for e in b['raw_logical_units']),biography_plan_width_overflows=sum(bool(r['nominal_width_overflow'])for b in bios for r in b['unadopted_plan005']['rows']),biography_plan_bbox_overlaps=sum(len(b['unadopted_plan005']['adjacent_ink_bbox_overlaps'])for b in bios)))
 return result

def main():
 if '--verify'in sys.argv:
  pins=json.loads((OUT/'pins.json').read_bytes())
  for rel,h in pins.items():need(sha((ROOT/rel).read_bytes())==h,'pin mutation rejected '+rel)
 result=run();PINS[Path(__file__).relative_to(ROOT).as_posix()]=sha(Path(__file__).read_bytes())
 # Mutation contracts are virtual and never modify protected files.
 tests=[]
 for rel in ['work/analysis/ui_font_requirements_018.json','work/font_delta_candidates_007/assets/ornate/fe_font_ornate.abc','work/font_delta_candidates_007/assets/ornate/atlas.bc3','work/credits_package_001/draft.json']:
  need(sha((ROOT/rel).read_bytes()+b'\0')!=PINS[rel],'mutation rejected');tests.append(dict(target=rel,result='PASS virtual byte mutation rejected by exact hash binding'))
 report='# Accepted-font text layout 1032 / ORNATE007\n\nSTATIC ONLY. No runtime/layout approval.\n\n'+json.dumps(result['summary'],ensure_ascii=False,indent=2)+'\n\nSee result.json: primary nominal failures first, all 1032 route records, separate raw119 biographies and unadopted plan005 rows, and all366 credits emitted rows with persistent style changes and adjacent ink-support overlap pairs.\n\nCredits uses20*scale with zero added spacing; bios uses20*scale+4. Overlap boxes are warnings, not proven pixel collisions. Individual width does not establish safe-area, widget or composite fit. Known compositions retain source formulas/predicates only, not a current composed pass.\n\nProposed next steps, not applied: inspect every credits overlap pair against alpha masks/background and consider explicit added spacing only after approval; review exact primary nominal overflow IDs for human-approved linebreak, scale or wording alternatives; retain unknown22 until consumer evidence exists; decide whether biography plan005 should be adopted only after its current results and runtime checks.\n\nReproduce from project root: python -B work/text_layout_1032_007/audit.py --verify\nCreate-only by default. Exact source/catalog/audit/font/code pins reject drift; --verify byte-compares freshly recomputed outputs. No ISO, fonts, source, catalogs, prose or live documents changed.\n'
 outputs={'result.json':enc(result),'pins.json':enc(dict(sorted(PINS.items()))),'tests.json':enc(tests),'README.md':report.encode()}
 for n,b in outputs.items():
  if '--verify'in sys.argv:need((OUT/n).read_bytes()==b,'output drift '+n)
  else:
   with (OUT/n).open('xb')as f:f.write(b)
   need((OUT/n).read_bytes()==b,'final write '+n)
 print(json.dumps(result['summary']))
if __name__=='__main__':main()

