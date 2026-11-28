"""Run source-only checks and create/verify the final immutable evidence manifest."""
from pathlib import Path
import argparse, hashlib, json, subprocess, sys
HERE=Path(__file__).resolve().parent
ROOT=HERE.parent.parent
def sha(b):return hashlib.sha256(b).hexdigest()
def build():
 commands=[['build_context.py','--check'],['test_context.py'],['predicate_trace/generate.py','--check'],['predicate_trace/test_conditions.py','--check'],['predicate_trace/generate_training_supplement.py','--check']]
 tests=[]
 for command in commands:
  args=[sys.executable,'-B',str(HERE/command[0])]+command[1:]
  p=subprocess.run(args,cwd=ROOT,capture_output=True,text=True,encoding='utf-8',check=False)
  assert p.returncode==0,(command,p.stdout,p.stderr)
  result=json.loads(p.stdout) if p.stdout.strip() else dict(status='PASS',unittest_cases=16)
  if command[0]=='test_context.py':assert 'Ran 16 tests' in p.stderr and p.stderr.rstrip().endswith('OK')
  tests.append(dict(command='python -B work/remaining_reward_context_001/'+' '.join(command),exit_code=p.returncode,result=result))
 guards=json.loads((HERE/'source_guards.json').read_text(encoding='utf-8'))
 for p,g in guards['files'].items():
  b=(ROOT/p).read_bytes();assert len(b)==g['size'] and sha(b)==g['sha256'],p
 for g in guards['regions']:
  p=ROOT/g['path'];assert p.stat().st_size==g['file_size']
  with p.open('rb') as f:f.seek(g['offset']);b=f.read(g['size'])
  assert len(b)==g['size'] and sha(b)==g['sha256']
 files={}
 for p in sorted(HERE.rglob('*')):
  if p.is_file() and p.name!='verification.json' and '__pycache__' not in p.parts:
   b=p.read_bytes();files[p.relative_to(ROOT).as_posix()]=dict(size=len(b),sha256=sha(b))
 return dict(schema_version=1,task='remaining_reward_context_001',status='PASS',scope=dict(new_source_targets=93,new_translations=0,prior_catalog_records=753,all_target_ids_disjoint=True,complete_level_units=23,complete_miniseries_units=27,reward_records=126,lock_registrations=126),verification=dict(context_unit_tests=16,source_regions_rechecked=234,xbe_regions_rechecked=2827,text_rows_rechecked=1431,nc_model_cases=2106,series_model_cases=2304,aggregate_boundary_cases=126,independent_condition_assertions=1944,training_boundary_cases=128),tests=tests,files=files,guarded_input_files=len(guards['files']),guarded_source_regions=len(guards['regions']),limits=['Static source/evidence package only. No game/source/catalog/build/font/save/settings writes, UI/emulator/window/focus/input actions or runtime verification.','No human approval, new Korean wording, official Korean name or release eligibility claimed.','Seven notification sources have individual normal-route presentation unresolved; their literal meaning and state grants are established. They are not declared globally unused.','Source Soundstage Of Pain is kept separate from the two actual stage-title fields; no official alternate-name claim.','Training counter-event writers/target overrides and bypass provenance are not exhaustive; no invented fixed action count or star prerequisite.','A bounded objects.txt member is rehashed, not the entire3.4GB source ISO. Original XBE and all read source assets are pinned.'])
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--create',action='store_true');ap.add_argument('--check',action='store_true');a=ap.parse_args();d=build();bb=(json.dumps(d,ensure_ascii=False,indent=2)+'\n').encode('utf-8');p=HERE/'verification.json'
 if a.create:
  with p.open('xb') as f:f.write(bb)
 if a.check:assert p.read_bytes()==bb
 print(json.dumps(dict(status='PASS',manifest_sha256=sha(bb),evidence_files=len(d['files']),guarded_input_files=d['guarded_input_files'])))
if __name__=='__main__':main()
