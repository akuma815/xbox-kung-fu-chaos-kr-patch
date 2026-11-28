"""Default inert. Future operator must verify current conversation immediately before use.
A local authorization record does not itself grant permission; this runner only binds
that independently obtained approval to one reviewed exact preparation.
"""
from pathlib import Path
import hashlib,json,sys,types
ROOT=Path(__file__).resolve().parent

def main():
 if len(sys.argv)==1:
  print('PREPARED_NOT_RUN. No launch. Fresh user approval and final review required.');return
 if len(sys.argv)!=5 or sys.argv[1]!='--run-once':raise SystemExit('Required future syntax: --run-once CURRENT_AUTH_SHA256 REVIEW_PATH REVIEW_SHA256')
 auth_sha,review_path,review_sha=sys.argv[2:]
 for h in (auth_sha,review_sha):
  if len(h)!=64 or any(c not in '0123456789abcdef' for c in h):raise RuntimeError('Exact SHA256 required')
 def check(p,h):
  raw=p.read_bytes()
  if hashlib.sha256(raw).hexdigest()!=h:raise RuntimeError('Changed binding: '+str(p))
  return raw
 review_path=Path(review_path);review=json.loads(check(review_path,review_sha))
 freeze_sha=review['preparation_freeze_sha256'];freeze=json.loads(check(ROOT/'PACKAGE_FREEZE.json',freeze_sha))['files']
 raw=check(ROOT/'activate.py',freeze['activate.py'])
 module=types.ModuleType('_current_en_activation');module.__file__=str(ROOT/'activate.py');exec(compile(raw,module.__file__,'exec'),module.__dict__)
 auth_path=ROOT/'CURRENT_AUTHORIZATION.json';approval=json.loads(check(auth_path,auth_sha))
 module.check_scope(approval,freeze_sha)
 expected_paths=json.loads((ROOT/'READINESS.json').read_text())['paths']
 def verify_current_scope(intent,process,instance):
  if json.loads(check(auth_path,auth_sha))!=approval:raise RuntimeError('Current scope changed')
  if intent['trial_id']!=module.TRIAL or intent['paths']!=expected_paths or intent['port']!=43217 or intent['acceleration']!='tcg' or intent['startup']!='-S' or intent['launch_total_seconds']!=90 or intent['probe_absolute_cutoff_seconds']!=80 or intent['cleanup_reserve_seconds']!=10 or intent['scope']!=list(module.SCOPE) or intent['preparation_freeze_sha256']!=freeze_sha:raise RuntimeError('Outside current one-shot scope')
  return approval.copy()
 result=module.activate(trusted_current_scope_verifier=verify_current_scope,review_path=review_path,review_sha256=review_sha)
 encoded=json.dumps(result,indent=2,default=lambda v:{'hex':v.hex()} if isinstance(v,bytes) else str(v))
 try:(ROOT/'OUTCOME.json').write_text(encoded,encoding='utf-8')
 except BaseException as e:print('Outcome save failed after owned cleanup: '+repr(e),flush=True)
 print(encoded,flush=True)
if __name__=='__main__':main()
