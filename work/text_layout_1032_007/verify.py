"""Read-only persisted replay and structural negative checks for current geometry."""
from pathlib import Path
import copy,json,hashlib,subprocess,sys
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).resolve().parent
sha=lambda b:hashlib.sha256(b).hexdigest()
enc=lambda x:(json.dumps(x,ensure_ascii=False,indent=2)+'\n').encode()
def need(x,m):
 if not x:raise ValueError(m)
def load(p):return json.loads((ROOT/p).read_bytes())
def validate(r,a):
 need(r['font_combination']=='SIMPLE006_ORNATE007_SYSTEM003','font combination')
 current={e['id']:e for e in r['primary']}; expected={e['id']:e for e in a['entries']}
 need(len(current)==len(r['primary'])==len(expected),'unique primary scope')
 need(set(current)==set(expected),'primary IDs')
 models={e['id']:e for e in a['actual_metric_models']}
 for i,e in current.items():
  need(e['text']==expected[i]['draft_text'],'exact wording')
  need([p['style_index']for p in e['profiles']]==(expected[i]['styles']or []),'exact route styles')
  need(e['unknown']==expected[i]['unknown_route'],'unknown classification')
  for p in e['profiles']:
   base=next(q for q in models[i]['profiles']if q['style_index']==p['style_index'])
   need(all(p[k]==v for k,v in base.items()),'current actual metric agreement')
   need(all(not row['missing']for row in p['decoded_raster_rows']),'decoded raster missing')
 s=r['summary'];need(s['known']==sum(not e['unknown']for e in current.values()),'derived known count')
 need(s['unknown']==sum(e['unknown']for e in current.values()),'derived unknown count')
 need(s['profiles']==sum(len(e['profiles'])for e in current.values()),'derived profiles count')
 credits=r['credits'];need(credits['candidate_written'] is False,'candidate must remain memory only')
 need(credits['reviewed_population_count']==80 and credits['physical_rows']==373 and len(credits['rows'])==366,'credits scope')
 need(s['credit_adjacent_bbox_overlaps']==len(credits['adjacent_ink_bbox_overlaps']),'credits overlaps derived')
 need(all(p['new_vs_source'] is False for p in credits['adjacent_ink_bbox_overlaps']),'new credits overlap')
 need(sum(len(b['raw_logical_units'])for b in r['biographies'])==119,'separate biography scope')
 for e in r['fresh_composition_constituents']['ordinary_synthetic_envelope']:
  need(e['accepted_cross_product'] is False and e['runtime_observed'] is False,'synthetic must not imply runtime')
 need(a['metric_summary']['whole_screen_fit_verified'] is False,'no whole-screen pass')
def run():
 r=load('work/text_layout_1032_007/result.json');a=load('work/analysis/ui_font_requirements_018.json');validate(r,a)
 negatives=[]
 def bad(label,mut):
  x=copy.deepcopy(r);mut(x)
  try:validate(x,a)
  except (ValueError,KeyError)as e:negatives.append(dict(case=label,rejected=str(e)));return
  raise ValueError('mutation accepted '+label)
 bad('duplicate primary',lambda x:x['primary'].append(copy.deepcopy(x['primary'][0])))
 bad('wording drift',lambda x:x['primary'][0].update(text='changed'))
 bad('known denominator drift',lambda x:x['summary'].update(known=1032))
 bad('unknown borrowed profile',lambda x:next(e for e in x['primary']if e['unknown'])['profiles'].append(copy.deepcopy(next(e for e in x['primary']if e['profiles'])['profiles'][0])))
 bad('metric width drift',lambda x:next(e for e in x['primary']if e['profiles'])['profiles'][0].update(max_width_range=[0,0]))
 bad('credits falsely emitted',lambda x:x['credits'].update(candidate_written=True))
 bad('invented new overlap',lambda x:x['credits']['adjacent_ink_bbox_overlaps'][0].update(new_vs_source=True))
 bad('synthetic runtime promotion',lambda x:x['fresh_composition_constituents']['ordinary_synthetic_envelope'][0].update(runtime_observed=True))
 cmd=[sys.executable,'-B','work/text_layout_1032_007/audit.py','--verify'];p=subprocess.run(cmd,cwd=ROOT,capture_output=True)
 need(p.returncode==0,'geometry replay '+p.stderr.decode(errors='replace'))
 pins={str(p.relative_to(ROOT)).replace('\\','/'):sha(p.read_bytes())for p in [OUT/'audit.py',OUT/'fixed_pins.json',OUT/'result.json',OUT/'pins.json',OUT/'tests.json',OUT/'README.md',Path(__file__)]}
 return dict(status='PASS_CURRENT_STATIC_METRICS_AND_REPLAY',summary=r['summary'],negative_checks=negatives,exact_replay=True,replay_stdout_sha256=sha(p.stdout),files=pins,full_screen_fit=False,runtime_verified=False,human_approval=False,release_eligible=False)
if __name__=='__main__':
 b=enc(run());p=OUT/'verification.json'
 if '--verify'in sys.argv:need(p.read_bytes()==b,'verification replay')
 else:
  with p.open('xb')as f:f.write(b)
 print(json.dumps(dict(status='PASS',sha256=sha(b))))
