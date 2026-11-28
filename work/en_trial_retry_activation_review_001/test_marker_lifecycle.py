# Extra standalone fake-controller lifecycle coverage; no actual owner call.
from test_retry_independent import *
from contextlib import ExitStack

class MarkerLifecycle(unittest.TestCase):
 def exercise(self, fail_index=None):
  m=load()
  with tempfile.TemporaryDirectory(dir=HERE) as td:
   bind=Path(td)/'binding';root=Path(td)/'trial';bind.mkdir();(root/'instance').mkdir(parents=True)
   ready=dict(paths={},port=43217,ui={},audio={},input={})
   calls=[];controller=types.SimpleNamespace(run_once=lambda verify: calls.append('fake_controller') or {'synthetic':True})
   approval=dict(message_id='synthetic',transcript_sha256='0'*64,approval_record='synthetic')
   ctx=dict(original_outcome='synthetic_outcome',original_outcome_sha256='0'*64,base_review='synthetic_review',base_review_sha256='0'*64)
   def jr(path):
    if path.name=='PACKAGE_FREEZE.json':return {'files':{}}
    if path.name=='RETRY_CONTEXT.json':return ctx
    return {}
   original_open=Path.open;opens=[]
   def op(path,*args,**kw):
    if path.name=='ATTEMPT_STARTED.json' and args and args[0]=='x':
     opens.append(path)
     if len(opens)==fail_index:raise OSError('synthetic exclusive marker failure')
    return original_open(path,*args,**kw)
   with ExitStack() as s:
    for k,v in dict(ROOT=root,BIND_ROOT=bind,validate_preparation=lambda *args:(controller,ready,[],{},'0'*64),check_scope=lambda *args:approval.copy(),check=lambda *args:None,sha=lambda *args:'0'*64,jsonread=jr).items():s.enter_context(patch.object(m,k,v))
    s.enter_context(patch.object(Path,'open',op));s.enter_context(patch('subprocess.Popen',side_effect=AssertionError('Forbidden actual process')));s.enter_context(patch('socket.socket',side_effect=AssertionError('Forbidden socket')))
    kwargs=dict(trusted_current_scope_verifier=lambda *args:{'synthetic':True},review_path=bind/'fake_review.json',review_sha256='0'*64)
    if fail_index:
     with self.assertRaises(OSError):m.activate(**kwargs)
     self.assertEqual(calls,[])
     self.assertTrue((bind/'ATTEMPT_STARTED.json').exists())
    else:
     self.assertEqual(m.activate(**kwargs),{'synthetic':True});self.assertEqual(calls,['fake_controller'])
     for d in (bind,root,root/'instance'):
      self.assertTrue((d/'ATTEMPT_STARTED.json').exists());self.assertTrue((d/'CONSUMED.json').exists())
    with self.assertRaises(RuntimeError):m.activate(**kwargs)
    self.assertEqual(len(calls),0 if fail_index else 1)
 def test_fake_success_consumes_three_locations(self):self.exercise()
 def test_second_marker_failure_stops_before_controller(self):self.exercise(2)
 def test_third_marker_failure_stops_before_controller(self):self.exercise(3)

if __name__=='__main__':unittest.main(verbosity=2)
