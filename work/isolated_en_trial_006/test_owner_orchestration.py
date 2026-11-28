"""Outer owner orchestration fault tests. Every process/API/channel is an in-memory fake.
Temporary synthetic markers never authorize a run and stay in reviewer test temp files.
"""
from pathlib import Path
import sys,types,unittest,tempfile,json,hashlib,importlib.util
from unittest.mock import patch
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
import discovery_adapter as da
spec=importlib.util.spec_from_file_location('review_owner',ROOT/'owner_controller.py')
o=importlib.util.module_from_spec(spec);spec.loader.exec_module(o)

class OuterOwnerTests(unittest.TestCase):
 def attempt(self,scenario):
  helper=types.ModuleType('__review_runtime'); helper.EXE_SHA256=da.EXE_SHA256
  for n in ['DedicatedPaths','OwnedInstance','ScopeEvidence','DISCOVERY_SCOPE']:setattr(helper,n,getattr(da,n))
  helper._validate_scope=lambda *a:'fake-scope-digest'
  helper._validate_attestation=lambda *a:None
  helper.PreparationProof=lambda *a:None
  events=[];clock=[0.];closed=[False]
  class Process:
   pid=123
   def __init__(self,args,**kwargs):self.args=args;self.returncode=None;self._handle=self;events.append('created')
   def poll(self):return self.returncode
   def terminate(self):events.append('terminated')
   def wait(self,timeout):events.append('waited');self.returncode=-1
   def Close(self):events.append('handle_closed');closed[0]=True
  class API:
   def __init__(self):
    if scenario=='api_failure':raise RuntimeError('synthetic API failure')
   def process_identity(self,p):
    if scenario=='identity_failure':raise RuntimeError('synthetic identity failure')
    return (p.pid,456,p.args[0])
   def executable_sha256(self,path):return da.EXE_SHA256
  class Channel:
   is_closed=False
   def close(self,timeout):
    if not self.is_closed:events.append('channel_closed');self.is_closed=True
   def arm_en(self,*a):events.append('en_armed')
  class Broker:
   def __init__(self,p,verify):self.p=p
   def claim(self,*a):return object()
   def open_owned(self,*a):events.append('connected_fake');return Channel()
  class Entry:
   phase='complete';ledger='cleared_acknowledged';capture=None;retained_annex=b'fake'
   def __init__(self,ch,**kwargs):self.ch=ch;self.continuation_ready=True
   def run(self):
    events.append('entry')
    if scenario=='entry_failure':self.continuation_ready=False;return {'status':'UNRESOLVED'}
    self.capture={'provenance':'synthetic','stopped_context_token':'synthetic-entry'}
    return {'status':'SYNTHETIC_ENTRY_SEQUENCE_PASS','identity':{'capture_provenance':'synthetic','runtime_provenance_attested':False}}
  class Probe:
   def __init__(self,ch,*a,**kw):self.ch=ch;events.append(('probe_kwargs',tuple(sorted(kw.items()))))
   def run(self):
    events.append('en');self.ch.close(2)
    return {'status':{'frame_ok':'EN_FRAME_TRACE_SEQUENCE_UNATTESTED','frame_partial':'EN_DICTIONARY_FRAME_UNRESOLVED_UNATTESTED'}.get(scenario,'EN_ACQUISITION_DICTIONARY_SEQUENCE_UNATTESTED')}
  for name,obj in [('_WindowsAPI',API),('WindowsOwnedBroker',Broker),('EntryProbe',Entry),('Probe',Probe)]:setattr(helper,name,obj)
  original_modules={n:sys.modules.get(n) for n in ['discovery_adapter','windows_owned_transport','entry_probe','probe','__review_runtime']}
  original_write=Path.write_text;write_count=[0];real_cleanup=o.cleanup_owned
  def write(path,*args,**kw):
   if path.name.startswith('runtime_'):
    write_count[0]+=1
    if scenario=='initial_log_failure' or (scenario=='later_log_failure' and write_count[0]>=2) or (scenario=='transient_log_failure' and write_count[0]==2):raise OSError('synthetic evidence disk failure')
   return original_write(path,*args,**kw)
  def monotonic():
   if scenario=='final_clock_failure' and closed[0]:raise RuntimeError('synthetic final clock failure')
   return clock[0]
  tmpbase=Path(__file__).resolve().parent/'temp';tmpbase.mkdir(exist_ok=True)
  try:
   for n in original_modules:sys.modules.pop(n,None)
   sys.modules['__review_runtime']=helper
   with tempfile.TemporaryDirectory(dir=tmpbase,prefix='synthetic_owner_') as tmp:
    folder=Path(tmp);inst=folder/'instance';inst.mkdir()
    keys=('executable','config','hdd','eeprom','iso','bios','bootrom','log')
    paths={'root':str(inst),**{k:str(inst/k) for k in keys}}
    ready={'paths':paths,'port':12345,'blockers':[]}
    marker={'trial_id':'isolated_en_trial_006','message_id':'SYNTHETIC_TEST_NO_PERMISSION'}
    for d in (folder,inst):(d/'ATTEMPT_STARTED.json').write_text(json.dumps(marker))
    source=b'from __review_runtime import *\nfrom __review_runtime import _WindowsAPI, _validate_scope, _validate_attestation\n'
    files={}
    for n in ['discovery_adapter','windows_owned_transport','entry_probe','probe']:
     (folder/(n+'.py')).write_bytes(source);files[n+'.py']=hashlib.sha256(source).hexdigest()
    (folder/'PACKAGE_FREEZE.json').write_text(json.dumps({'files':files}))
    def verify(*args):return dict(message_id=marker['message_id'],transcript_sha256='synthetic',approval_record='synthetic',storage_record='synthetic',preparation_record='synthetic')
    def revalidate():
     if scenario=='handoff_failure':raise RuntimeError('synthetic handoff failure')
    verify.revalidate_preparation=revalidate
    with patch.object(o,'ROOT',folder),patch.object(o,'dry_run',lambda:ready),patch.object(o,'validate_files_before_launch',lambda:True),patch.object(o,'wait_for_owned_listener',lambda *a,**kw:None),patch('subprocess.Popen',Process),patch('time.monotonic',monotonic),patch.object(o,'cleanup_owned',lambda *a,**kw:real_cleanup(*a,**kw,clock=monotonic)),patch.object(Path,'write_text',write):
     result=o.run_once(verify)
     saved=list(folder.glob('runtime_*.json'))
     if saved:result['_review_persisted']=json.loads(saved[0].read_text())
  finally:
   for n,v in original_modules.items():
    sys.modules.pop(n,None)
    if v is not None:sys.modules[n]=v
  return result,events
 def test_owner_enables_frame_trace_and_maps_statuses(self):
  for scenario,status in (('frame_ok','EN_FRAME_TRACE_OBSERVED'),('frame_partial','EN_DICTIONARY_OBSERVED_FRAME_UNRESOLVED')):
   with self.subTest(scenario=scenario):
    r,e=self.attempt(scenario);self.assertEqual(r['result']['status'],status,r)
    self.assertIn(('probe_kwargs',(('frame_trace',True),)),e)
    self.assertFalse(r['result']['owned_process_cleanup_required'])
 def test_observed_statuses_downgrade_without_owned_exit(self):
  import owner_controller as o
  self.assertEqual(set(o.OBSERVED_STATUS.values()),{'EN_ACQUISITION_DICTIONARY_OBSERVED','EN_FRAME_TRACE_OBSERVED','EN_DICTIONARY_OBSERVED_FRAME_UNRESOLVED'})
  import inspect;src=inspect.getsource(o.run_once)
  self.assertIn("in OBSERVED_STATUS.values() and record['cleanup']!='owned_process_exit_observed'",src)
  self.assertIn('Probe(channel,attempt.retained_annex,launch_deadline,frame_trace=True)',src)
 def test_complete_outer_flow_same_fake_owner(self):
  r,e=self.attempt('ok');self.assertEqual(r['result']['status'],'EN_ACQUISITION_DICTIONARY_OBSERVED',r)
  self.assertEqual(r['entry_result']['status'],'ENTRY_IDENTITY_REMOVAL_OBSERVED')
  self.assertEqual(r['entry_result']['provenance'],'runtime')
  self.assertFalse(r['entry_result']['owned_process_cleanup_required'])
  self.assertEqual(r['entry_result']['identity']['capture_provenance'],'observed_unattested')
  self.assertFalse(r['entry_result']['identity']['runtime_provenance_attested'])
  self.assertEqual(r['capture']['provenance'],'observed_unattested')
  self.assertEqual(e.count('created'),1);self.assertEqual(e.count('connected_fake'),1)
  self.assertEqual(e.count('channel_closed'),1);self.assertEqual(e[-3:],['terminated','waited','handle_closed'])
 def test_handoff_failure_still_records_owned_entry_provenance(self):
  r,e=self.attempt('handoff_failure')
  self.assertEqual(r['entry_result']['status'],'ENTRY_IDENTITY_REMOVAL_OBSERVED')
  self.assertEqual(r['entry_result']['provenance'],'runtime')
  self.assertFalse(r['entry_result']['owned_process_cleanup_required'])
  self.assertEqual(r['entry_result']['identity']['capture_provenance'],'observed_unattested')
  self.assertFalse(r['entry_result']['identity']['runtime_provenance_attested'])
  self.assertNotIn('en_armed',e);self.assertNotIn('en',e)
  self.assertEqual(r['cleanup'],'owned_process_exit_observed')
 def test_api_and_identity_failure_still_terminate_original(self):
  for failure in ['api_failure','identity_failure']:
   r,e=self.attempt(failure);self.assertEqual(r['cleanup'],'owned_process_exit_observed',r)
   self.assertEqual(e,['created','terminated','waited','handle_closed'])
 def test_initial_log_failure_prevents_creation(self):
  r,e=self.attempt('initial_log_failure');self.assertEqual(e,[]);self.assertIn('record_write_failures',r)
 def test_later_log_failure_preserves_cleanup_and_downgrades(self):
  r,e=self.attempt('later_log_failure');self.assertEqual(r['cleanup'],'owned_process_exit_observed',r)
  self.assertNotEqual(r['result']['status'],'EN_ACQUISITION_DICTIONARY_OBSERVED');self.assertIn('record_write_failures',r)
 def test_transient_log_failure_persisted_outcome_is_unresolved(self):
  r,e=self.attempt('transient_log_failure')
  self.assertEqual(r['cleanup'],'owned_process_exit_observed')
  self.assertEqual(r['result']['status'],'UNRESOLVED_EVIDENCE_PERSISTENCE')
  self.assertEqual(r['_review_persisted']['result']['status'],'UNRESOLVED_EVIDENCE_PERSISTENCE')
 def test_entry_failure_never_enters_en(self):
  r,e=self.attempt('entry_failure');self.assertNotIn('en',e);self.assertNotIn('en_armed',e)
  self.assertEqual(r['cleanup'],'owned_process_exit_observed')
 def test_final_clock_failure_retains_cleanup_report(self):
  r,e=self.attempt('final_clock_failure');self.assertEqual(r['cleanup'],'owned_process_exit_observed',r)
  self.assertEqual(r['result']['status'],'UNRESOLVED_LAUNCH_CLOCK')

if __name__=='__main__':unittest.main(verbosity=2)


