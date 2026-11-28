"""Inert preparation binding. Only a current explicitly approved caller may activate.
No saved record, timestamp, old approval, test double or callback creates permission.
"""
from pathlib import Path
import hashlib,json,time,types
BIND_ROOT=Path(__file__).resolve().parent
ROOT=BIND_ROOT.parent/'isolated_en_trial_002'
TRIAL='isolated_en_trial_002'
SCOPE=('fresh_iso017_tcg_owned_en_acquisition_once','visible_window_possible_no_automated_ui_input','entry_identity_96_bytes_remove_entry_trap_same_channel','retain_existing_seven_selected_registers_and_bounded_control_reply','bounded_reader_and_dictionary_breakpoints_metadata_only','one_tcp_no_retry_no_reconnect','close_channel_terminate_original_owned_handle_within_90_seconds')
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def check(p,h):
 if sha(p)!=h:raise RuntimeError('Pin mismatch: '+str(p))
def jsonread(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def safe(p):
 for a in (p,*p.parents):
  if a.exists() and a.lstat().st_file_attributes&0x400:raise RuntimeError('Reparse alias: '+str(a))
 if p.exists() and p.is_file() and p.stat().st_nlink!=1:raise RuntimeError('Hardlink alias: '+str(p))
def unused():
 for directory in (BIND_ROOT,ROOT,ROOT/'instance'):
  for name in ('ATTEMPT_STARTED.json','CONSUMED.json','CONTROLLER_ENTERED.json'):
   if (directory/name).exists():raise RuntimeError('Attempt consumed; no retry or old activation reuse')
def check_scope(evidence,freeze_sha):
 if not isinstance(evidence,dict):raise RuntimeError('Current actual conversation evidence required')
 for k in ('message_id','transcript','transcript_sha256','approval_record'):
  if not isinstance(evidence.get(k),str) or not evidence[k].strip():raise RuntimeError('Missing current evidence '+k)
 if evidence['approval_record']!=str(BIND_ROOT/'CURRENT_AUTHORIZATION.json'):raise RuntimeError('New retry authorization path required; old file forbidden')
 context=jsonread(BIND_ROOT/'RETRY_CONTEXT.json')
 if evidence['message_id']!=context['original_message_id'] or evidence['transcript']!=context['original_transcript']:raise RuntimeError('Only exact original approval for this scoped retry')
 if evidence.get('retry_context_sha256')!=sha(BIND_ROOT/'RETRY_CONTEXT.json') or evidence.get('retry_id')!=context['retry_id']:raise RuntimeError('Exact one-retry context required')
 if evidence.get('parent_retry_instruction')!=context['parent_retry_instruction'] or evidence.get('parent_instruction_is_user_quote') is not False:raise RuntimeError('Parent retry instruction must be separately attributed')
 if hashlib.sha256(evidence['transcript'].encode()).hexdigest()!=evidence['transcript_sha256']:raise RuntimeError('Transcript mismatch')
 if evidence.get('trial_id')!=TRIAL or evidence.get('preparation_freeze_sha256')!=freeze_sha:raise RuntimeError('Wrong trial or freeze')
 if tuple(evidence.get('scope',()))!=SCOPE or evidence.get('launch_total_seconds')!=90:raise RuntimeError('Wrong concrete scope/budget')
 return {k:evidence[k] for k in ('message_id','transcript_sha256','approval_record')}
def validate_base_preparation(review_path,review_sha256):
 unused();safe(ROOT);review_path=Path(review_path);safe(review_path);check(review_path,review_sha256)
 review=jsonread(review_path)
 if review.get('verdict')!='PASS_EN_PREPARATION_BINDING':raise RuntimeError('Independent EN preparation review required')
 freeze_sha=review['preparation_freeze_sha256'];check(ROOT/'PACKAGE_FREEZE.json',freeze_sha)
 freeze=jsonread(ROOT/'PACKAGE_FREEZE.json')['files']
 for n,h in freeze.items():safe(ROOT/n);check(ROOT/n,h)
 for n,h in jsonread(ROOT/'input_pins.json').items():check(ROOT.parent.parent/n,h)
 raw=(ROOT/'owner_controller.py').read_bytes()
 if hashlib.sha256(raw).hexdigest()!=freeze['owner_controller.py']:raise RuntimeError('Exact owner bytes changed')
 controller=types.ModuleType('_en_trial_owner');controller.__file__=str(ROOT/'owner_controller.py')
 exec(compile(raw,controller.__file__,'exec'),controller.__dict__)
 controller.validate_files_before_launch();ready=controller.dry_run()
 if ready['blockers']:raise RuntimeError('Preparation blockers remain')
 assets=jsonread(ROOT/'PREPARED_ASSETS.json')
 for item in assets:
  p=Path(item['destination']);safe(p);st=p.stat()
  if (st.st_dev,st.st_ino,st.st_nlink)!=(item['device'],item['destination_file_id'],1) or bool(st.st_file_attributes&1)!=item['readonly']:raise RuntimeError('Private identity/attribute changed')
 expected={Path(x['destination']).name for x in assets}
 if {p.name for p in Path(ready['paths']['root']).iterdir() if p.is_file()}!=expected:raise RuntimeError('Unexpected instance file')
 for name in ('games','screenshots'):
  if list((Path(ready['paths']['root'])/name).iterdir()):raise RuntimeError('Instance directory already used')
 return controller,ready,assets,freeze,freeze_sha

def validate_preparation(review_path,review_sha256):
 # Independent review binds this NEW activation while base002 remains unchanged.
 unused();review_path=Path(review_path);check(review_path,review_sha256)
 review=jsonread(review_path)
 if review.get('verdict')!='PASS_EN_RETRY_ACTIVATION':raise RuntimeError('Independent narrow retry activation review required')
 check(BIND_ROOT/'PACKAGE_FREEZE.json',review['retry_activation_freeze_sha256'])
 for n,h in jsonread(BIND_ROOT/'PACKAGE_FREEZE.json')['files'].items():safe(BIND_ROOT/n);check(BIND_ROOT/n,h)
 c=jsonread(BIND_ROOT/'RETRY_CONTEXT.json')
 if c['retry_id']!='en_trial_retry_activation_001' or c['trial_id']!=TRIAL or c['one_retry_only'] is not True or c['launch_total_seconds']!=90 or c['parent_instruction_is_user_quote'] is not False:raise RuntimeError('Narrow retry context changed')
 check(ROOT.parent.parent/c['original_outcome'],c['original_outcome_sha256'])
 outcome=jsonread(ROOT.parent.parent/c['original_outcome'])
 if outcome['ticket']['message_id']!=c['original_message_id'] or outcome['ticket']['transcript_sha256']!=c['original_transcript_sha256'] or outcome['result']['error']!='Stop: STEP_WRONG_PC' or outcome['cleanup']!='owned_process_exit_observed':raise RuntimeError('Wrong original retry outcome')
 check(ROOT/'PACKAGE_FREEZE.json',c['base_preparation_freeze_sha256'])
 return validate_base_preparation(ROOT.parent.parent/c['base_review'],c['base_review_sha256'])

def activate(*,trusted_current_scope_verifier=None,review_path=None,review_sha256=None):
 if not callable(trusted_current_scope_verifier) or not review_path or not review_sha256:raise RuntimeError('Disabled: real current scope and final independent binding required')
 controller,ready,assets,freeze,freeze_sha=validate_preparation(review_path,review_sha256)
 intent=dict(trial_id=TRIAL,paths=ready['paths'],port=ready['port'],scope=list(SCOPE),acceleration='tcg',startup='-S',launch_total_seconds=90,probe_absolute_cutoff_seconds=80,cleanup_reserve_seconds=10,ui=ready['ui'],audio=ready['audio'],input=ready['input'],preparation_freeze_sha256=freeze_sha)
 original=trusted_current_scope_verifier(intent,None,None);approval=check_scope(original,freeze_sha)
 approval.update(storage_record=str(ROOT/'PREPARED_ASSETS.json'),preparation_record=str(review_path))
 refs={ROOT/n:h for n,h in freeze.items()};refs.update({ROOT/'PACKAGE_FREEZE.json':freeze_sha,Path(review_path):review_sha256})
 refs[BIND_ROOT/'PACKAGE_FREEZE.json']=sha(BIND_ROOT/'PACKAGE_FREEZE.json')
 refs.update({BIND_ROOT/n:h for n,h in jsonread(BIND_ROOT/'PACKAGE_FREEZE.json')['files'].items()})
 retry_context=jsonread(BIND_ROOT/'RETRY_CONTEXT.json')
 refs[ROOT.parent.parent/retry_context['original_outcome']]=retry_context['original_outcome_sha256']
 refs[ROOT.parent.parent/retry_context['base_review']]=retry_context['base_review_sha256']
 for n,h in jsonread(ROOT/'input_pins.json').items():refs[ROOT.parent.parent/n]=h
 retained=[]
 def revalidate():
  # Stage-only source pins. Never reread mutable guest storage after launch.
  for path,h in refs.items():check(path,h)
  for item in assets:
   p=Path(item['destination']);safe(p);st=p.stat()
   if (st.st_dev,st.st_ino,st.st_nlink)!=(item['device'],item['destination_file_id'],1) or bool(st.st_file_attributes&1)!=item['readonly']:raise RuntimeError('Private input identity changed')
 def verify(process,instance):
  # Per-byte transport validation must remain bounded; loaded code is exact-byte
  # pinned and retained process/listener/current scope are checked by the broker.
  if process is None or not retained:revalidate()
  current=trusted_current_scope_verifier(intent,process,instance)
  if current!=original or check_scope(current,freeze_sha)!={k:approval[k] for k in ('message_id','transcript_sha256','approval_record')}:raise RuntimeError('Current authorization changed')
  if process is None:
   if instance is not None or retained:raise RuntimeError('Unexpected prelaunch state')
  else:
   import subprocess
   from dataclasses import asdict
   expected=[ready['paths']['executable'],'-config_path',ready['paths']['config'],'-gdb',f"tcp:127.0.0.1:{ready['port']}",'-accel','tcg','-S']
   if type(process) is not subprocess.Popen or process.args!=expected or asdict(instance.paths)!=ready['paths'] or instance.host!='127.0.0.1' or instance.port!=ready['port']:raise RuntimeError('Unexpected retained owner')
   if not retained:retained.append((process,instance))
   elif retained[0][0] is not process or retained[0][1]!=instance:raise RuntimeError('Original owner replaced')
  return approval.copy()
 verify.revalidate_preparation=revalidate
 verify(None,None);unused()
 # Both activation and physical instance are consumed before any launch. Failed
 # second exclusive creation leaves the first marker in place and never retries.
 marker=dict(started_ns=time.time_ns(),trial_id=TRIAL,message_id=approval['message_id'],no_retry=True,preparation_freeze_sha256=freeze_sha)
 marker['retry_id']='en_trial_retry_activation_001'
 marker['retry_context_sha256']=sha(BIND_ROOT/'RETRY_CONTEXT.json')
 with (BIND_ROOT/'ATTEMPT_STARTED.json').open('x',encoding='utf-8') as f:json.dump(marker,f)
 with (ROOT/'instance/ATTEMPT_STARTED.json').open('x',encoding='utf-8') as f:json.dump(marker,f)
 with (ROOT/'ATTEMPT_STARTED.json').open('x',encoding='utf-8') as f:json.dump(marker,f)
 try:return controller.run_once(verify)
 finally:
  # Attempt markers are authoritative even if completion logging fails.
  for directory in (BIND_ROOT,ROOT,ROOT/'instance'):
   try:
    with (directory/'CONSUMED.json').open('x',encoding='utf-8') as f:json.dump(marker,f)
   except OSError:pass
if __name__=='__main__':
 import sys
 if len(sys.argv)!=1:raise SystemExit('No activation CLI here.')
 print('PREPARED_NOT_RUN. No permission or runtime action. Use reviewed explicit future runner only.')
