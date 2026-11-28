from pathlib import Path
import hashlib,importlib.util,json,tomllib,ast
R=Path(__file__).resolve().parent;OLD=R.parent/'isolated_entry_trial_001'
s=importlib.util.spec_from_file_location('trial003_inert',R/'activate.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
passed=[]
for kwargs in ({},{'trusted_current_scope_verifier':True}):
 try:m.activate(**kwargs)
 except RuntimeError:pass
 else:raise AssertionError('Default accepted')
passed.append('Import/default remain disabled without trusted current verifier/review')
for x in ({},True,{'message_id':'offline-test','transcript':'in-memory fixture','transcript_sha256':'0'*64,'approval_record':'fixture','scope':m.SCOPE}):
 try:m.check_scope(x)
 except RuntimeError:pass
 else:raise AssertionError('Invalid scope accepted')
passed.append('Malformed scope data rejected')
pf=json.loads((R.parent/'entry_identity_probe_003/PACKAGE_FREEZE.json').read_text())['files']
for n in m.RUNTIME_NAMES:assert m.sha(R/n)==pf[n]
passed.append('Five modules/input-pin copies exact producer003 bytes')
ready=json.loads((R/'READINESS.json').read_text());previous=json.loads((OLD/'READINESS.json').read_text());assert ready['paths']==previous['paths']
assert (R/'PREPARED_ASSETS.json').read_bytes()==(OLD/'PREPARED_ASSETS.json').read_bytes()
assert m.sha(OLD/'PACKAGE_FREEZE.json')=='3de3d21a3cb89bc8d40479d171f923c869769b930af2d464d0647f91d21b203d'
passed.append('Same unused private instance and original preparation freeze preserved')
for folder in (R,OLD):assert not (folder/'ATTEMPT_STARTED.json').exists() and not list(folder.glob('runtime_*.json'))
source=(R/'activate.py').read_text();assert source.index("with (PREVIOUS/'ATTEMPT_STARTED.json').open('x'")<source.index("with (ROOT/'ATTEMPT_STARTED.json').open('x'")<source.index('return controller.run_once(verify)')
passed.append('Both absent exclusive one-use markers precede controller invocation')
for name in ('owner_controller.py','windows_owned_transport.py','activate.py'):
 tree=ast.parse((R/name).read_text(encoding='utf-8-sig'))
 lists=[n for n in ast.walk(tree) if isinstance(n,ast.List) and len(n.elts)>=3 and all(isinstance(x,ast.Constant) for x in n.elts[-3:]) and [x.value for x in n.elts[-3:]]==['-accel','tcg','-S']]
 assert lists,name
passed.append('Controller/broker/activation exact acceleration/start-paused suffix agrees')
(R/'BINDING_TESTS.json').write_text(json.dumps(dict(status='PASS_SMALL_OFFLINE_BINDING_TESTS',runtime=False,tests=passed),indent=2))
print(json.dumps(passed,indent=2))
