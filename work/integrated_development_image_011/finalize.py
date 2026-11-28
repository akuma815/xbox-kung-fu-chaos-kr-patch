"""Create-only recheck evidence and package freeze. Does not modify builder or artifact."""
import pathlib,json,hashlib,subprocess,sys
R=pathlib.Path(__file__).resolve().parents[2];W=pathlib.Path(__file__).resolve().parent;B=R/'build/poc_integrated_1010_011'
def put(p,b):
 with p.open('xb') as f:f.write(b)
def enc(x):return (json.dumps(x,ensure_ascii=False,indent=2)+'\n').encode('utf8')
def h(p):
 q=hashlib.sha256()
 with p.open('rb') as f:
  while b:=f.read(8*1024*1024):q.update(b)
 return q.hexdigest()
assert not (W/'PACKAGE_FREEZE.json').exists()
before={str(p.relative_to(R)):h(p) for d in (W,B) for p in d.rglob('*') if p.is_file()}
a=subprocess.run([sys.executable,'-X','utf8','-B',str(W/'build.py'),'--verify'],cwd=R,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
print(a.stdout.decode('utf8'),flush=True)
assert a.returncode==0,'read-only recheck failed'
after={p:h(R/p) for p in before};assert before==after,'read-only modified package'
put(B/'read_only_recheck_stdout.txt',a.stdout)
put(B/'read_only_recheck.json',enc(dict(status='READ_ONLY_PASS',returncode=a.returncode,all_preexisting_package_files_unchanged=True,files=before)))
files={str(p.relative_to(R)).replace('\\','/'):h(p) for d in (W,B) for p in d.rglob('*') if p.is_file()}
put(W/'PACKAGE_FREEZE.json',enc(dict(status='FROZEN',classification='NON_DISTRIBUTABLE_DEVELOPMENT',runtime='NOT_RUN',human_presentation='PENDING',independent_final_review='PENDING_SEPARATE_REVIEW',files=files,excluded_self=str((W/'PACKAGE_FREEZE.json').relative_to(R)),policy='Existing files will not be modified; any follow-up evidence goes in a separate directory.')))
print('PACKAGE_FREEZE '+h(W/'PACKAGE_FREEZE.json'),flush=True)
