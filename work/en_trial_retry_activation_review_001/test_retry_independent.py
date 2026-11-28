from pathlib import Path
import ast, copy, hashlib, json, tempfile, types, unittest
from unittest.mock import patch
HERE=Path(__file__).resolve().parent
WORK=HERE.parent
TARGET=WORK/'en_trial_retry_activation_001'
BASE=WORK/'isolated_en_trial_002'

def load():
 m=types.ModuleType('retry_review_target');m.__file__=str(TARGET/'activate_retry.py')
 exec(compile((TARGET/'activate_retry.py').read_bytes(),m.__file__,'exec'),m.__dict__)
 return m

class RetryReview(unittest.TestCase):
 def setUp(self):
  self.m=load();self.c=self.m.jsonread(TARGET/'RETRY_CONTEXT.json')
  c=self.c
  self.e=dict(message_id=c['original_message_id'],transcript=c['original_transcript'],transcript_sha256=c['original_transcript_sha256'],approval_record=str(TARGET/'CURRENT_AUTHORIZATION.json'),retry_context_sha256=self.m.sha(TARGET/'RETRY_CONTEXT.json'),retry_id=c['retry_id'],parent_retry_instruction=c['parent_retry_instruction'],parent_instruction_is_user_quote=False,trial_id=self.m.TRIAL,preparation_freeze_sha256=c['base_preparation_freeze_sha256'],scope=list(self.m.SCOPE),launch_total_seconds=90)
 def test_exact_original_evidence_only(self):
  self.m.check_scope(self.e,self.c['base_preparation_freeze_sha256'])
  variants={'message_id':['Sentinel_cb39f1077ac48191b52ff709a8e1914e','invented',''], 'transcript':[self.e['transcript']+'\nUser: retry'], 'transcript_sha256':['0'*64], 'retry_context_sha256':['0'*64], 'retry_id':['other'], 'parent_retry_instruction':['new user instruction'], 'parent_instruction_is_user_quote':[True,None], 'trial_id':['isolated_en_trial_003'], 'preparation_freeze_sha256':['0'*64], 'scope':[[],self.e['scope']+['extra_read']], 'launch_total_seconds':[91,180], 'approval_record':[str(WORK/'isolated_en_trial_001/CURRENT_AUTHORIZATION.json')]}
  for key,values in variants.items():
   for value in values:
    with self.subTest(key=key,value=value):
     e=copy.deepcopy(self.e);e[key]=value
     with self.assertRaises(RuntimeError):self.m.check_scope(e,self.c['base_preparation_freeze_sha256'])
 def test_exact_original_transcript_and_outcome(self):
  old=json.loads((WORK/'isolated_en_trial_001/CURRENT_AUTHORIZATION.json').read_text(encoding='utf-8-sig'))
  self.assertEqual(self.c['original_transcript'],old['transcript'])
  self.assertEqual(self.c['original_message_id'],old['message_id'])
  self.assertEqual(hashlib.sha256(self.c['original_transcript'].encode()).hexdigest(),old['transcript_sha256'])
  outcome=WORK.parent/self.c['original_outcome'];self.assertEqual(self.m.sha(outcome),self.c['original_outcome_sha256'])
  d=json.loads(outcome.read_text());self.assertEqual(d['result']['error'],'Stop: STEP_WRONG_PC');self.assertEqual(d['cleanup'],'owned_process_exit_observed')
 def test_every_marker_blocks_each_location(self):
  with tempfile.TemporaryDirectory(dir=HERE) as td:
   root=Path(td)/'base';bind=Path(td)/'bind';(root/'instance').mkdir(parents=True);bind.mkdir()
   with patch.object(self.m,'ROOT',root),patch.object(self.m,'BIND_ROOT',bind):
    self.m.unused()
    for directory in (bind,root,root/'instance'):
     for name in ('ATTEMPT_STARTED.json','CONSUMED.json','CONTROLLER_ENTERED.json'):
      p=directory/name;p.write_text('{}')
      with self.subTest(path=str(p)),self.assertRaises(RuntimeError):self.m.unused()
      p.unlink()
 def test_base_validation_and_scope_unchanged(self):
  a=ast.parse((BASE/'activate.py').read_text());b=ast.parse((TARGET/'activate_retry.py').read_text())
  original=next(n for n in a.body if isinstance(n,ast.FunctionDef) and n.name=='validate_preparation')
  new=next(n for n in b.body if isinstance(n,ast.FunctionDef) and n.name=='validate_base_preparation');new.name='validate_preparation'
  self.assertEqual(ast.dump(original),ast.dump(new))
  old=types.ModuleType('old');old.__file__=str(BASE/'activate.py');exec(compile((BASE/'activate.py').read_bytes(),old.__file__,'exec'),old.__dict__)
  self.assertEqual(old.SCOPE,self.m.SCOPE)
 def test_inert_without_bindings(self):
  with patch('subprocess.Popen',side_effect=AssertionError('No process permitted')),patch('socket.socket',side_effect=AssertionError('No socket permitted')):
   with self.assertRaises(RuntimeError):self.m.activate()
 def test_base_frozen_files_unchanged(self):
  self.assertEqual(self.m.sha(BASE/'PACKAGE_FREEZE.json'),'b6866a017ac9f8fcc8b73b0277eadf2bb959143920b2f56bffc446e27445332d')
  for n,h in self.m.jsonread(BASE/'PACKAGE_FREEZE.json')['files'].items():
   with self.subTest(file=n):self.assertEqual(self.m.sha(BASE/n),h)

if __name__=='__main__':unittest.main(verbosity=2)
