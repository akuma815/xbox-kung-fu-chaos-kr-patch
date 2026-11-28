from pathlib import Path
import json,hashlib,types,unittest,tempfile
R=Path(__file__).resolve().parent
raw=(R/'activate.py').read_bytes();a=types.ModuleType('activation_test');a.__file__=str(R/'activate.py');exec(compile(raw,a.__file__,'exec'),a.__dict__)
class BindingTests(unittest.TestCase):
 def test_default_disabled(self):
  with self.assertRaisesRegex(RuntimeError,'Disabled'):a.activate()
 def test_boolean_not_permission(self):
  with self.assertRaises(RuntimeError):a.check_scope(True,'0'*64)
 def test_consumed_approvals_rejected(self):
  for mid in ('Sentinel_cb39f1077ac48191b52ff709a8e1914e','Sentinel_42fd867e35648191b96a095006056c7d','claude_session_011A1V5tQWnkU1ycS8NGYz79_user_reply_20261111T1220KST','claude_session_011A1V5tQWnkU1ycS8NGYz79_user_reply_20261111T1357KST','claude_session_011A1V5tQWnkU1ycS8NGYz79_user_reply_20261111T1442KST'):
   evidence=dict(message_id=mid,transcript='synthetic nonpermission',transcript_sha256='0'*64,approval_record='test only')
   with self.assertRaisesRegex(RuntimeError,'Consumed entry'):a.check_scope(evidence,'0'*64)
 def test_future_scope_bound(self):
  evidence=dict(message_id='TEST_ONLY_NOT_PERMISSION',transcript='synthetic nonpermission',transcript_sha256=hashlib.sha256(b'synthetic nonpermission').hexdigest(),approval_record='test only',trial_id=a.TRIAL,preparation_freeze_sha256='0'*64,scope=list(a.SCOPE),launch_total_seconds=90)
  self.assertEqual(a.check_scope(evidence,'0'*64)['message_id'],'TEST_ONLY_NOT_PERMISSION')
  for field,val in [('trial_id','isolated_entry_trial_003'),('trial_id','isolated_en_trial_002'),('trial_id','isolated_en_trial_003'),('trial_id','isolated_en_trial_004'),('trial_id','isolated_en_trial_005'),('scope',[s.replace('max48','max8') for s in a.SCOPE]),('scope',[s for s in a.SCOPE if not s.startswith('post_dictionary')]),('scope',[s.replace('3_frames','4_frames') for s in a.SCOPE]),('scope',[s for s in a.SCOPE if not s.startswith('once_per_txd')]),('preparation_freeze_sha256','1'*64),('scope',[]),('scope',[s for s in a.SCOPE if not s.startswith('zero_progress')]),('launch_total_seconds',120)]:
   with self.subTest(field=field),self.assertRaises(RuntimeError):a.check_scope(dict(evidence,**{field:val}),'0'*64)
 def test_no_attempt_markers_or_approval(self):
  for folder in (R,R/'instance'):
   for n in ('ATTEMPT_STARTED.json','CONSUMED.json','CONTROLLER_ENTERED.json','CURRENT_AUTHORIZATION.json'):
    self.assertFalse((folder/n).exists())
 def test_both_marker_domains_fail_closed(self):
  original=a.ROOT
  with tempfile.TemporaryDirectory(prefix='en_binding_offline_') as temp:
   a.ROOT=Path(temp);(a.ROOT/'instance').mkdir()
   try:
    for folder in (a.ROOT,a.ROOT/'instance'):
     for name in ('ATTEMPT_STARTED.json','CONSUMED.json','CONTROLLER_ENTERED.json'):
      p=folder/name;p.write_text('SYNTHETIC_TEST_ONLY')
      with self.assertRaisesRegex(RuntimeError,'consumed'):a.unused()
      p.unlink()
   finally:a.ROOT=original
 def test_inputs_private_attributes_and_config(self):
  import tomllib
  assets=json.loads((R/'PREPARED_ASSETS.json').read_text());ids=set()
  for item in assets:
   p=Path(item['destination']);a.safe(p);s=p.stat()
   self.assertEqual((s.st_dev,s.st_ino,s.st_nlink),(item['device'],item['destination_file_id'],1));self.assertEqual(bool(s.st_file_attributes&1),item['readonly'])
   self.assertNotIn((s.st_dev,s.st_ino),ids);ids.add((s.st_dev,s.st_ino))
  cfg=tomllib.loads((R/'instance/xemu.toml').read_text())
  self.assertFalse(cfg['net']['enable']);self.assertFalse(cfg['general']['updates']['check']);self.assertFalse(cfg['perf']['cache_shaders']);self.assertEqual(cfg['audio']['volume_limit'],0)
  self.assertFalse(cfg['input']['auto_bind']);self.assertFalse(cfg['input']['background_input_capture']);self.assertTrue(all(v=='' for v in cfg['input']['bindings'].values()))
if __name__=='__main__':unittest.main(verbosity=2)
