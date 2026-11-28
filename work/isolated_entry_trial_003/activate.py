"""DEFAULT OFF. No live CLI. Only a trusted caller with current conversation scope may call activate.
A file, boolean, previous discovery grant, or this module is not authorization.
"""
from pathlib import Path
import hashlib,json,types,time
ROOT=Path(__file__).resolve().parent
PRODUCER=ROOT.parent/'entry_identity_probe_003'
PREVIOUS=ROOT.parent/'isolated_entry_trial_001'
CODE_REVIEW=ROOT.parent/'entry_identity_probe_review_003'
PRODUCER_SHA='734d7fb8a639c8a5fb94294f501587fecdf5fe73af70dd4ff9aa15aefaa19bb4'
CODE_REVIEW_SHA='fd9c73ae50fb4e9b2d4cfac4541058780ac744d3deb9e6e26ef9693d62f66ed6'
REPORT_SHA='80fc6195d55a4b1677e99dca085aedb37484d8d00ae3e4cc065e4e6d892f86d6'
RUNTIME_NAMES=('owner_controller.py','windows_owned_transport.py','discovery_adapter.py','entry_probe.py','input_pins.json')
SCOPE=('owned_tcg_entry_identity_once','actual_discovery_and_virtual_mode','one_Z1_entry_one_plain_c_natural_T05_g_344','seven_identity_reads_96_bytes_z1_entry_reread_24_bytes','close_transport_and_terminate_original_owned_handle')
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def check(p,h):
 if sha(p)!=h:raise RuntimeError('Pin mismatch: '+str(p))
def check_scope(evidence):
 if not isinstance(evidence,dict):raise RuntimeError('Trusted scope evidence mapping required')
 for k in ('message_id','transcript','transcript_sha256','approval_record'):
  if not isinstance(evidence.get(k),str) or not evidence[k].strip():raise RuntimeError('Actual current source evidence required: '+k)
 if hashlib.sha256(evidence['transcript'].encode()).hexdigest()!=evidence['transcript_sha256']:raise RuntimeError('Transcript binding mismatch')
 if tuple(evidence.get('scope',()))!=SCOPE:raise RuntimeError('Current entry scope required, not discovery-only')
 return {k:evidence[k] for k in ('message_id','transcript_sha256','approval_record')}
def validate_preparation(review_path,review_sha256):
 # Hash of the final external review comes from trusted caller, never a local self-approval.
 check(PREVIOUS/'PACKAGE_FREEZE.json','3de3d21a3cb89bc8d40479d171f923c869769b930af2d464d0647f91d21b203d')
 review_path=Path(review_path);check(review_path,review_sha256)
 review=json.loads(review_path.read_text(encoding='utf-8-sig'))
 if review.get('verdict')!='PASS_ENTRY_PREPARATION_BINDING':raise RuntimeError('Independent preparation review required')
 check(ROOT/'PACKAGE_FREEZE.json',review['preparation_freeze_sha256'])
 freeze=json.loads((ROOT/'PACKAGE_FREEZE.json').read_text())['files']
 for n,h in freeze.items():check(ROOT/n,h)
 check(PRODUCER/'PACKAGE_FREEZE.json',PRODUCER_SHA)
 pf=json.loads((PRODUCER/'PACKAGE_FREEZE.json').read_text())['files']
 for n,h in pf.items():check(PRODUCER/n,h)
 for n in RUNTIME_NAMES:check(ROOT/n,pf[n])
 check(CODE_REVIEW/'REVIEW_FREEZE.json',CODE_REVIEW_SHA);check(CODE_REVIEW/'REPORT.md',REPORT_SHA)
 for relative,h in json.loads((ROOT/'input_pins.json').read_text()).items():check(ROOT.parent.parent/relative,h)
 raw=(ROOT/'owner_controller.py').read_bytes();check(ROOT/'owner_controller.py',pf['owner_controller.py'])
 if hashlib.sha256(raw).hexdigest()!=pf['owner_controller.py']:raise RuntimeError('Controller snapshot changed')
 controller=types.ModuleType('_entry_trial_controller');controller.__file__=str(ROOT/'owner_controller.py')
 exec(compile(raw,controller.__file__,'exec'),controller.__dict__)
 controller.validate_files_before_launch()
 ready=controller.dry_run();assets=json.loads((ROOT/'PREPARED_ASSETS.json').read_text())
 for item in assets:
  st=Path(item['destination']).stat()
  if st.st_ino!=item['destination_file_id'] or st.st_dev!=item['device'] or bool(st.st_file_attributes&1)!=item['readonly']:raise RuntimeError('Private identity/attribute changed')
 expected_files={Path(x['destination']).name for x in assets}
 if {p.name for p in Path(ready['paths']['root']).iterdir() if p.is_file()}!=expected_files:raise RuntimeError('Unexpected instance file')
 for name in ('games','screenshots'):
  if list((Path(ready['paths']['root'])/name).iterdir()):raise RuntimeError('Instance directory already used')
 return controller,ready,assets,freeze

def activate(*,trusted_current_scope_verifier=None,review_path=None,review_sha256=None):
 """Future-only call. Verifier must check real CURRENT conversation, not accept supplied booleans.
 It receives the complete intent and later original Popen/OwnedInstance. Return the same real
 message_id, verbatim transcript, its digest, approval_record and exact SCOPE each time.
 The caller must first independently establish authority including visible UI/guest run/pause
 and original-handle termination. No saved discovery-only approval is sufficient.
 """
 if not callable(trusted_current_scope_verifier) or not review_path or not review_sha256:raise RuntimeError('Disabled: trusted current scope and final independent binding required')
 if any((p/'ATTEMPT_STARTED.json').exists() for p in (ROOT,PREVIOUS)):raise RuntimeError('One-use attempt consumed; never retry this instance')
 controller,ready,assets,freeze=validate_preparation(review_path,review_sha256)
 intent={'paths':ready['paths'],'port':ready['port'],'scope':list(SCOPE),'acceleration':'tcg','startup':'-S; CPU initially stopped; exact c is first intentional execution','stop_wait_seconds':60,'probe_seconds':65,'launch_total_seconds':90,'probe_absolute_cutoff_seconds':80,'startup_seconds':15,'cleanup_seconds':5,'ui':ready['ui'],'audio':ready['audio'],'input':ready['input'],'producer_freeze_sha256':PRODUCER_SHA}
 original=trusted_current_scope_verifier(intent,None,None)
 approval=check_scope(original)
 approval.update(storage_record=str(ROOT/'PREPARED_ASSETS.json'),preparation_record=str(Path(review_path)))
 refs={ROOT/n:h for n,h in freeze.items()}
 refs[PREVIOUS/'PACKAGE_FREEZE.json']='3de3d21a3cb89bc8d40479d171f923c869769b930af2d464d0647f91d21b203d'
 refs.update({ROOT/'PACKAGE_FREEZE.json':sha(ROOT/'PACKAGE_FREEZE.json'),Path(review_path):review_sha256,PRODUCER/'PACKAGE_FREEZE.json':PRODUCER_SHA,CODE_REVIEW/'REVIEW_FREEZE.json':CODE_REVIEW_SHA,CODE_REVIEW/'REPORT.md':REPORT_SHA})
 for n,h in json.loads((ROOT/'input_pins.json').read_text()).items():refs[ROOT.parent.parent/n]=h
 retained=[]
 def verify(process,instance):
  for path,h in refs.items():check(path,h)
  for item in assets:
   p=Path(item['destination']);st=p.stat()
   if (st.st_dev,st.st_ino,st.st_nlink)!=(item['device'],item['destination_file_id'],1):raise RuntimeError('Private input identity changed')
   if any(q.lstat().st_file_attributes&0x400 for q in (p,*p.parents)):raise RuntimeError('Private input alias')
   if bool(st.st_file_attributes&1)!=item['readonly']:raise RuntimeError('Private attribute changed')
  current=trusted_current_scope_verifier(intent,process,instance)
  if current!=original or check_scope(current)!={k:approval[k] for k in ('message_id','transcript_sha256','approval_record')}:raise RuntimeError('Current authorization changed')
  if process is None:
   if instance is not None or retained:raise RuntimeError('Unexpected prelaunch state')
  else:
   import subprocess
   from dataclasses import asdict
   expected=[ready['paths']['executable'],'-config_path',ready['paths']['config'],'-gdb',f"tcp:127.0.0.1:{ready['port']}",'-accel','tcg','-S']
   if type(process) is not subprocess.Popen or process.args!=expected or asdict(instance.paths)!=ready['paths'] or instance.host!='127.0.0.1' or instance.port!=ready['port']:raise RuntimeError('Unexpected retained launch')
   if not retained:retained.append((process,instance))
   elif retained[0][0] is not process or retained[0][1]!=instance:raise RuntimeError('Original owner replaced')
  return approval.copy()
 verify(None,None)
 # Consume the shared previously unused instance in BOTH bindings. If second write
 # fails, the first marker remains: fail closed, no retry and no process launch.
 with (PREVIOUS/'ATTEMPT_STARTED.json').open('x',encoding='utf-8') as f:
  json.dump({'started_ns':time.time_ns(),'leased_to':str(ROOT),'message_id':approval['message_id'],'no_retry':True},f)
 with (ROOT/'ATTEMPT_STARTED.json').open('x',encoding='utf-8') as f:
  json.dump({'started_ns':time.time_ns(),'message_id':approval['message_id'],'transcript_sha256':approval['transcript_sha256'],'no_retry':True},f)
 # Original Popen stays in exact reviewed controller; its finally owns cleanup even on log errors.
 return controller.run_once(verify)

if __name__=='__main__':
 import sys
 if len(sys.argv)!=1:raise SystemExit('No live CLI. All arguments rejected.')
 print('DEFAULT OFF. Prepared only; requires independent binding and real current task-scope verifier.')
