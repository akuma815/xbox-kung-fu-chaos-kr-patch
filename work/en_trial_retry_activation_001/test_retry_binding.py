from pathlib import Path
import hashlib,json,types,unittest,tempfile
B=Path(__file__).resolve().parent
m=types.ModuleType('file_only_retry_binding_tests');m.__file__=str(B/'activate_retry.py');exec(compile((B/'activate_retry.py').read_bytes(),m.__file__,'exec'),m.__dict__)
class RetryTests(unittest.TestCase):
 def evidence(self):
  c=m.jsonread(B/'RETRY_CONTEXT.json')
  return dict(message_id=c['original_message_id'],transcript=c['original_transcript'],transcript_sha256=c['original_transcript_sha256'],approval_record=str(B/'CURRENT_AUTHORIZATION.json'),trial_id=m.TRIAL,preparation_freeze_sha256=c['base_preparation_freeze_sha256'],scope=list(m.SCOPE),launch_total_seconds=90,retry_id=c['retry_id'],retry_context_sha256=m.sha(B/'RETRY_CONTEXT.json'),parent_retry_instruction=c['parent_retry_instruction'],parent_instruction_is_user_quote=False)
 def test_default_disabled(self):
  with self.assertRaisesRegex(RuntimeError,'Disabled'):m.activate()
 def test_exact_original_evidence_narrow_context(self):
  e=self.evidence();self.assertEqual(m.check_scope(e,e['preparation_freeze_sha256'])['message_id'],e['message_id'])
 def test_old_file_general_id_and_context_rejected(self):
  e=self.evidence()
  for k,v in [('approval_record',str(B.parent/'isolated_en_trial_001/CURRENT_AUTHORIZATION.json')),('message_id','other-old-approval'),('retry_id','another-retry'),('retry_context_sha256','0'*64),('parent_instruction_is_user_quote',True),('parent_retry_instruction','invented new user approval'),('scope',[]),('launch_total_seconds',91),('trial_id','isolated_en_trial_001')]:
   with self.subTest(k=k),self.assertRaises(RuntimeError):m.check_scope(dict(e,**{k:v}),e['preparation_freeze_sha256'])
 def test_all_three_consumption_domains(self):
  old=(m.BIND_ROOT,m.ROOT)
  with tempfile.TemporaryDirectory(prefix='fake_en_retry_gate_') as tmp:
   m.BIND_ROOT=Path(tmp)/'binding';m.ROOT=Path(tmp)/'trial';m.BIND_ROOT.mkdir();(m.ROOT/'instance').mkdir(parents=True)
   try:
    for d in (m.BIND_ROOT,m.ROOT,m.ROOT/'instance'):
     for name in ('ATTEMPT_STARTED.json','CONTROLLER_ENTERED.json','CONSUMED.json'):
      p=d/name;p.write_text('SYNTHETIC_TEST_ONLY')
      with self.assertRaisesRegex(RuntimeError,'consumed'):m.unused()
      p.unlink()
   finally:m.BIND_ROOT,m.ROOT=old
 def test_base002_frozen_files_unchanged(self):
  p=m.ROOT/'PACKAGE_FREEZE.json';c=m.jsonread(B/'RETRY_CONTEXT.json');self.assertEqual(m.sha(p),c['base_preparation_freeze_sha256'])
  for n,h in m.jsonread(p)['files'].items():self.assertEqual(m.sha(m.ROOT/n),h,n)
 def test_no_actual_auth_or_markers(self):
  for d in (B,m.ROOT,m.ROOT/'instance'):
   for n in ('CURRENT_AUTHORIZATION.json','ATTEMPT_STARTED.json','CONTROLLER_ENTERED.json','CONSUMED.json'):self.assertFalse((d/n).exists())
 def test_original_outcome_and_scope_unchanged(self):
  c=m.jsonread(B/'RETRY_CONTEXT.json');p=B.parent.parent/c['original_outcome'];self.assertEqual(m.sha(p),c['original_outcome_sha256']);o=m.jsonread(p)
  self.assertEqual(o['ticket']['message_id'],c['original_message_id']);self.assertEqual(o['ticket']['transcript_sha256'],c['original_transcript_sha256']);self.assertEqual(o['result']['error'],'Stop: STEP_WRONG_PC');self.assertEqual(o['cleanup'],'owned_process_exit_observed')
if __name__=='__main__':unittest.main(verbosity=2)
