"""One narrow same-approved-task retry. Default inert; no blanket old approval reuse."""
from pathlib import Path
import hashlib,json,sys,types
BIND=Path(__file__).resolve().parent
ROOT=BIND.parent/'isolated_en_trial_002'
def main():
 if len(sys.argv)==1:print('INERT. Separately reviewed one-retry binding required.');return
 if len(sys.argv)!=5 or sys.argv[1]!='--run-once':raise SystemExit('Required: --run-once AUTH_SHA REVIEW_PATH REVIEW_SHA')
 auth_sha,review_path,review_sha=sys.argv[2:]
 for h in (auth_sha,review_sha):
  if len(h)!=64 or any(c not in '0123456789abcdef' for c in h):raise RuntimeError('Exact SHA256 required')
 def check(p,h):
  raw=p.read_bytes()
  if hashlib.sha256(raw).hexdigest()!=h:raise RuntimeError('Changed binding: '+str(p))
  return raw
 review_path=Path(review_path);review=json.loads(check(review_path,review_sha))
 if review.get('verdict')!='PASS_EN_RETRY_ACTIVATION':raise RuntimeError('Narrow retry review required')
 freeze=json.loads(check(BIND/'PACKAGE_FREEZE.json',review['retry_activation_freeze_sha256']))['files']
 for n,h in freeze.items():check(BIND/n,h)
 raw=check(BIND/'activate_retry.py',freeze['activate_retry.py'])
 m=types.ModuleType('_reviewed_en_retry_activation');m.__file__=str(BIND/'activate_retry.py');exec(compile(raw,m.__file__,'exec'),m.__dict__)
 auth_path=BIND/'CURRENT_AUTHORIZATION.json';approval=json.loads(check(auth_path,auth_sha))
 c=m.jsonread(BIND/'RETRY_CONTEXT.json');base_sha=c['base_preparation_freeze_sha256'];m.check_scope(approval,base_sha)
 expected_paths=m.jsonread(ROOT/'READINESS.json')['paths']
 def verify_current_scope(intent,process,instance):
  if json.loads(check(auth_path,auth_sha))!=approval:raise RuntimeError('Current retry context changed')
  if intent['trial_id']!=m.TRIAL or intent['paths']!=expected_paths or intent['port']!=43217 or intent['acceleration']!='tcg' or intent['startup']!='-S' or intent['launch_total_seconds']!=90 or intent['probe_absolute_cutoff_seconds']!=80 or intent['cleanup_reserve_seconds']!=10 or intent['scope']!=list(m.SCOPE) or intent['preparation_freeze_sha256']!=base_sha:raise RuntimeError('Outside reviewed same-scope retry')
  return approval.copy()
 result=m.activate(trusted_current_scope_verifier=verify_current_scope,review_path=review_path,review_sha256=review_sha)
 encoded=json.dumps(result,indent=2,default=lambda v:{'hex':v.hex()} if isinstance(v,bytes) else str(v))
 for p in (BIND/'OUTCOME.json',ROOT/'OUTCOME.json'):
  try:
   with p.open('x',encoding='utf-8') as f:f.write(encoded)
  except BaseException as error:print('Outcome save failed after owner cleanup: '+repr(error),flush=True)
 print(encoded,flush=True)
if __name__=='__main__':main()
