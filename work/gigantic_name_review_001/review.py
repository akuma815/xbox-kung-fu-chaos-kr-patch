"""Isolated review; --check verifies reproducible JSON without writes."""
from pathlib import Path
import json,hashlib,importlib.util,sys,re
R=Path(__file__).resolve().parents[2]; O=Path(__file__).resolve().parent; pins={}
def read(p):
 b=(R/p).read_bytes(); pins[p]=hashlib.sha256(b).hexdigest(); return b
def js(p): return json.loads(read(p))
def emit(p,v):
 b=(json.dumps(v,ensure_ascii=False,indent=2)+'\n').encode()
 if '--check' in sys.argv: assert (O/p).read_bytes()==b,p
 else:
  with (O/p).open('xb') as f:f.write(b)
a=js('workspace/text/translation/gigantic_name_alternative_001.json')
assert pins['workspace/text/translation/gigantic_name_alternative_001.json']=='09426ffa6bd0e1112e7784d90aa1469567c69a3b826747c71422149ea3239f09'
for p in a['inputs']: assert hashlib.sha256(read(p['path'])).hexdigest()==p['sha256']
src=js('workspace/text/source/global_en_strings.json'); by={x['id']:x for x in src['records']}
raw=read('extracted/jam/global_en/strings.inf')
unit=[e for e in src['records'] if 'TITANIC' in e['key'] or 'Gigantic' in e['raw_value']]
for e in unit:
 assert raw[e['line_offset']:e['line_offset']+e['line_size']]==bytes.fromhex(e['raw_line_hex'])
for e in a['entries']:
 assert e['source_record']==by[e['id']]
 assert hashlib.sha256(bytes.fromhex(e['source_record']['raw_line_hex'])).hexdigest()==e['source_raw_line_sha256']
cat=js('workspace/text/reports/draft_worklist_016.json')
deps=[dict(catalog_record=e,source_record=by[e['id']]) for e in cat['records'] if '타이타닉' in e.get('draft_text','') or 'Gigantic' in by[e['id']]['raw_value']]
for d in deps:
 p=d['catalog_record'].get('context_path')
 if p: read(p)
routes=js('work/analysis/ui_font_requirements_015.json')
route17=js('work/analysis/ui_font_requirements_017.json')
accept=js('work/font_delta_independent_verify_006/acceptance.json')
ap=js('work/font_delta_independent_verify_006/accepted_pins.json')
assert accept['report_pins']['accepted_pins.json']==pins['work/font_delta_independent_verify_006/accepted_pins.json']
tool='workspace/scripts/analyze_ui_font_requirements_015.py'; read(tool)
spec=importlib.util.spec_from_file_location('existing_metrics',R/tool); m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
glyphs={}
for f in ('simple','ornate'):
 p=f'work/font_delta_candidates_006/assets/{f}/fe_font_{f}.abc'; b=read(p)
 assert hashlib.sha256(b).hexdigest()==ap[p.replace('/','\\')]
 glyphs['FONT_'+f.upper()]=m.abc(b)
styles=read('extracted/jam/global_en/fontstyle.txt'); configs={}
for i,name in [(0,'STYLE_TITLE'),(14,'STYLE_LEVEL_NAME'),(39,'STYLE_UNLOCK_LARGE'),(20,'STYLE_FINAL_CUT_TITLE')]:
 b=re.search(rb'CFontStyleTemplate\s+'+name.encode()+rb'\s*\{[^}]*\}',styles)[0]
 def scalar(n):return float(re.search(n.encode()+rb'\s*\(\s*([0-9.]+)',b)[1])
 configs[i]=dict(index=i,name=name,font=re.search(rb'Font\s*\(\s*FONT\s+(\w+)',b)[1].decode(),scale=scalar('FontScale'),line_spacing=scalar('LineSpacing'),raw_hex=b.hex())
measure=[]
for e in a['entries']:
 save=e['stage'] is not None; ids=[20] if save else ([14,39] if 'IDS_' in e['id'] else [0])
 cases=[(str(n)+'. '+e['draft_text'],n) for n in range(1,100)] if save else [(e['draft_text'],None)]
 measure.append(dict(id=e['id'],routes=ids,cases=[dict(text=t,slot=n,utf16_units=len(t.encode('utf-16le'))//2,metrics=[m.metrics(t,configs[i],glyphs,{}) for i in ids]) for t,n in cases]))
read('work/save_alias_candidate_review_001/REVIEW.md');read('work/save_alias_candidate_review_001/review.py')
read('work/analysis/level_save_alias_context_002.json');read('work/analysis/level_save_alias_compatibility_001.json')
read('work/gigantic_name_review_001/REVIEW.md');read('work/gigantic_name_review_001/review.py')
out=dict(status='independent_review_only',human_approval=False,selected_for_build=False,distribution_eligible=False,source_unit=unit,reviewed_proposals=a,dependencies=deps,known_title_routes=[e for e in routes['entries'] if e['id'] in {x['id'] for x in a['entries']}],audit017_bindings=[e for e in route17['entries'] if e['id'] in {x['id'] for x in a['entries']}],styles=configs,metrics=measure,ship_metric=None,ship_metric_reason='Texture artwork; no demonstrated font-style route or confirmed artwork placement budget.',limits=['Existing exact ABC metric functions reused, not the whole old audit rerun.','Conditional route evidence inherited and pinned, not re-proven by runtime.','Missing glyphs produce null width; no replacement glyph or estimated missing width.','Metric arithmetic is not clipping, fit, texture residency or GPU execution.','127 UTF16-unit composed-save contract is distinct from width; no save hook execution or original42 compatibility retest for this generation.','No candidate promoted to shipped history.'])
for p,h in pins.items():assert hashlib.sha256((R/p).read_bytes()).hexdigest()==h
emit('report.json',out);emit('pins.json',dict(sorted(pins.items())))
print(json.dumps(dict(dependencies=[d['source_record']['id'] for d in deps],missing={x['id']:sorted({c for case in x['cases'] for mm in case['metrics'] for row in mm['rows'] for c in row['missing']['characters']}) for x in measure},max_save_units=max(c['utf16_units'] for x in measure for c in x['cases'])),ensure_ascii=False))
