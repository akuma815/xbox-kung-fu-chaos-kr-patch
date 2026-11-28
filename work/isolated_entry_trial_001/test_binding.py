from pathlib import Path
import hashlib,importlib.util,json,tomllib
R=Path(__file__).resolve().parent
s=importlib.util.spec_from_file_location('trial_inert',R/'activate.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
passed=[]
for kwargs in ({},{'trusted_current_scope_verifier':True}):
 try:m.activate(**kwargs)
 except RuntimeError:pass
 else:raise AssertionError('Default accepted')
passed.append('Import and disabled activation perform no runtime action')
for x in ({},True,{'message_id':'offline-test','transcript':'in-memory fixture','transcript_sha256':'0'*64,'approval_record':'fixture','scope':m.SCOPE}):
 try:m.check_scope(x)
 except RuntimeError:pass
 else:raise AssertionError('Invalid scope accepted')
passed.append('Malformed and fake scope binding rejected before action')
pf=json.loads((R.parent/'entry_identity_probe_001/PACKAGE_FREEZE.json').read_text())['files']
for n in m.RUNTIME_NAMES:assert m.sha(R/n)==pf[n]
passed.append('Five copied runtime/input-pin files match reviewed producer')
ready=json.loads((R/'READINESS.json').read_text());cfg=tomllib.loads(Path(ready['paths']['config']).read_text())
assert cfg['audio']['volume_limit']==0 and not cfg['input']['auto_bind'] and not cfg['input']['background_input_capture'] and not cfg['input']['allow_vibration']
assert all(v=='' for v in cfg['input']['bindings'].values())
assert not cfg['net']['enable'] and not cfg['general']['updates']['check'] and not cfg['perf']['cache_shaders']
passed.append('New generated config has specified zero gain and isolation intent')
assert not (R/'ATTEMPT_STARTED.json').exists() and not list(R.glob('runtime_*.json'))
passed.append('No activation marker or runtime record')
(R/'BINDING_TESTS.json').write_text(json.dumps(dict(status='PASS_SMALL_OFFLINE_BINDING_TESTS',runtime=False,tests=passed),indent=2))
print(json.dumps(passed,indent=2))
