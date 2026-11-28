from pathlib import Path
import hashlib,json,types,sys,subprocess
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[2]
OUT=Path(__file__).resolve().parent
NEW=ROOT/'work/credits_package_replay_001'
OLD=ROOT/'work/credits_package_001'
sha=lambda b:hashlib.sha256(b).hexdigest()
read_bytes=Path.read_bytes
baseline=json.loads((OUT/'baseline.json').read_text('utf8'))
for rel,h in baseline['preserved_files'].items():assert sha((ROOT/rel).read_bytes())==h
assert sha((NEW/'replay.py').read_bytes())=='e288810bbd2daceb8863fe27f0e4577f30529ea716190ad2f79b38d7a180ebc8'
assert sha((NEW/'code_and_artifact_freeze.json').read_bytes())=='3b5a37ee1bd41550bbf51a9fe1f95a60c208d166f1d7856ad3c3643457a8739d'
freeze=json.loads((NEW/'code_and_artifact_freeze.json').read_text('utf8'))
for n,h in freeze.items():assert sha((NEW/n).read_bytes())==h
binding=json.loads((NEW/'fixed_inputs.json').read_text('utf8'))
assert binding==baseline['fixed_inputs']
assert binding==json.loads((OLD/'context.json').read_text('utf8'))['protected_inputs']
module=types.ModuleType('independent_replay_review');module.__file__=str(NEW/'replay.py')
exec(compile((NEW/'replay.py').read_text('utf8'),str(NEW/'replay.py'),'exec'),module.__dict__)
old_code=(OLD/'serialize.py').read_text('utf-8-sig').replace('\r\n','\n')
assert old_code.count(module.OLD_BLOCK)==1
changed=old_code.replace(module.OLD_BLOCK,module.NEW_BLOCK,1)
assert changed.replace(module.NEW_BLOCK,module.OLD_BLOCK,1)==old_code
# Existing package and previous review must stay immutable. Never run old review.py.
read_calls=[]
def track(path):
    read_calls.append(path.resolve());return read_bytes(path)
def no_discovery(*args,**kwargs):raise AssertionError('Unexpected directory discovery')
with patch.object(Path,'read_bytes',track),patch.object(Path,'rglob',no_discovery):
    actual_binding,replayed=module.replay()
assert actual_binding==binding
allowed={ (ROOT/rel).resolve() for rel in binding }|{p.resolve() for p in OLD.iterdir() if p.is_file()}
assert set(read_calls)<=allowed
assert len(replayed['reproduced_outputs'])==6
for name,h in replayed['reproduced_outputs'].items():assert sha((OLD/name).read_bytes())==h
assert replayed['candidate_in_memory_only']['sha256']=='048533599d8acfe8e52705758868d087b4a250904ef41d90b173dae0b7bb5292'
# Inject an unrelated catalog into original discovery, without creating or editing any project file.
extra='workspace/text/catalog/synthetic_unrelated_catalog015.json'
assert extra not in binding
class VirtualExtra:
    def is_file(self):return True
    def relative_to(self,root):assert root==ROOT;return Path(extra)
    def read_bytes(self):return b'{"unrelated":true}'
old_module=types.ModuleType('independent_original_reproduction');old_module.__file__=str(OLD/'serialize.py')
exec(compile(old_code,str(OLD/'serialize.py'),'exec'),old_module.__dict__)
original_rglob=Path.rglob
def with_extra(path,pattern):
    values=list(original_rglob(path,pattern))
    if path==ROOT/'workspace/text':values.append(VirtualExtra())
    return iter(values)
def read_with_extra(path):
    if path.resolve()==(ROOT/extra).resolve():return b'{"unrelated":true}'
    return read_bytes(path)
with patch.object(Path,'rglob',with_extra),patch.object(Path,'read_bytes',read_with_extra):
    old_outputs,_=old_module.outputs()
assert old_outputs['context.json']!=(OLD/'context.json').read_bytes()
assert extra in json.loads(old_outputs['context.json'])['protected_inputs']
with patch.object(Path,'rglob',with_extra):
    _,new_outputs=module.replay()
assert new_outputs['reproduced_outputs']==replayed['reproduced_outputs']
# Validation is tested for every fixed path, then actual replay for representative early/late inputs.
negatives=[]
for rel,h in binding.items():
    for mode in ['changed','deleted']:
        def reader(name):
            assert name==rel
            if mode=='deleted':raise FileNotFoundError(name)
            return b'independent changed bytes'
        try:module.validate_inputs({rel:h},reader)
        except ValueError as e:
            assert rel in str(e)
        else:raise AssertionError((rel,mode))
negatives.append({'test':'each fixed binding rejects changed and deleted contents','cases':len(binding)*2,'pass':True})
representatives=[next(iter(binding)), 'workspace/text/translation/ko_strings.json','work/simple_expanded_candidate_004/assets/fe_font_simple.abc']
for rel in representatives:
    target=(ROOT/rel).resolve()
    for mode in ['changed','deleted']:
        def mutated(path):
            if path.resolve()==target:
                if mode=='deleted':raise FileNotFoundError(str(path))
                return read_bytes(path)+b'\x00'
            return read_bytes(path)
        try:
            with patch.object(Path,'read_bytes',mutated):module.replay()
        except ValueError as e:
            assert rel in str(e)
            negatives.append({'test':'full replay fixed input '+mode,'path':rel,'pass':True,'diagnostic':str(e)})
        else:raise AssertionError(('accepted',rel,mode))
run=subprocess.run([sys.executable,'-B',str(NEW/'replay.py'),'--verify'],cwd=ROOT,capture_output=True,text=True,encoding='utf8')
assert run.returncode==0,run.stderr
for rel,h in baseline['preserved_files'].items():assert sha((ROOT/rel).read_bytes())==h
for rel,h in binding.items():assert sha((ROOT/rel).read_bytes())==h
for n,h in freeze.items():assert sha((NEW/n).read_bytes())==h
report={'status':'PASS','reviewed_code_sha256':freeze['replay.py'],'fixed_inputs':len(binding),'original_outputs_byte_exact':replayed['reproduced_outputs'],'original_discovery_defect_reproduced_with_virtual_extra':True,'new_replay_unchanged_with_same_virtual_extra':True,'rglob_forbidden_replay_passed':True,'read_paths_bounded_to_fixed_inputs_and_original_package':True,'sole_code_substitution_reversible':True,'negative_tests':negatives,'actual_command_stdout':run.stdout.strip(),'prior_package_and_review_files_unchanged':len(baseline['preserved_files']),'fixed_inputs_and_new_tool_unchanged':True,'limits':['No semantic changes or approval changes.','This verifies fixed-baseline replay only, not runtime, layout, complete credits, or release readiness.','Original serializer discovery defect remains in immutable package001; use the new replay tool.','Negative tests use read-only virtual interception; no real project files were modified or deleted.']}
(OUT/'report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n','utf8')
print(json.dumps(report,ensure_ascii=False,indent=2))
