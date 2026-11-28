"""Two focused offline regressions. No emulator, Windows API or socket calls."""
from pathlib import Path
import ast,json,types,time
R=Path(__file__).resolve().parent
source=(R/'owner_controller.py').read_text();tree=ast.parse(source)
run=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='run_once')
save_node=next(n for n in run.body if isinstance(n,ast.FunctionDef) and n.name=='save')
class BrokenPath:
 def write_text(self,*args,**kwargs):raise OSError('synthetic disk full')
class FakeHandle:
 def __init__(self):self.closed=False
 def Close(self):self.closed=True
class FakeProcess:
 def __init__(self):self._handle=FakeHandle();self.returncode=None;self.terminated=False;self.waited=False
 def poll(self):return self.returncode
 def terminate(self):self.terminated=True
 def wait(self,timeout):assert timeout==5;self.waited=True;self.returncode=1
class FakeApi:
 def process_identity(self,p):return (123,456,'dedicated.exe')
record={'cleanup':'not_started'};p=FakeProcess()
env=dict(record=record,record_path=BrokenPath(),json=json,time=time,p=p,api=FakeApi(),identity=(123,456,'dedicated.exe'),attempt=None)
exec(compile(ast.fix_missing_locations(ast.Module(body=[save_node],type_ignores=[])),'<extracted save>','exec'),env)
assert env['save']() is False
try_node=next(n for n in run.body if isinstance(n,ast.Try))
exec(compile(ast.fix_missing_locations(ast.Module(body=try_node.finalbody,type_ignores=[])),'<extracted cleanup>','exec'),env)
assert p.terminated and p.waited and p._handle.closed
assert record['cleanup']=='owned_process_exit_observed' and len(record['record_write_failures'])==3
# Run the actual pre-load rejection expression with both hostile and same-path
# cached module identities. It rejects before either module can be reused.
cache_if=next(n for n in run.body if isinstance(n,ast.If) and 'already loaded' in ast.unparse(n))
for cached_name in ['discovery_adapter','windows_owned_transport']:
 for module in [object(),types.SimpleNamespace(__file__=str(R.parent/'ending_rsp_discovery_adapter_001'/(cached_name+'.py')))]:
  e={'sys':types.SimpleNamespace(modules={cached_name:module}),'names':('discovery_adapter','windows_owned_transport')}
  try:exec(compile(ast.fix_missing_locations(ast.Module(body=[cache_if],type_ignores=[])),'<cache rejection>','exec'),e)
  except RuntimeError:pass
  else:raise AssertionError('Cached module admitted')
assert 'sys.path.insert' not in source and 'exec(compile(source,str(adapter/filename)' in source
result={'status':'PASS_OFFLINE_ONLY','cleanup_under_record_failure':'Original fake handle terminated, waited, closed despite 3 write failures; failures retained in returned record','cached_modules':'Both names rejected with foreign object or claimed pinned path, 4 cases','module_loading':'Static assertion: no sys.path insertion, compile executes exact just-hashed bytes','real_process_or_socket_calls':False,'original_freeze_preserved':'history/pre_review_001/PACKAGE_FREEZE.json'}
(R/'REVIEW_FIX_TESTS.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
