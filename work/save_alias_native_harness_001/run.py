from pathlib import Path
import subprocess,json,time,sys,hashlib
D=Path(__file__).resolve().parent
pins=json.loads((D/'pins.json').read_text(encoding='utf-8'))
for group,base in [('inputs',D.parent),('project_inputs',D.parent.parent),('outputs',D),('tooling',Path())]:
    for rel,expected in pins[group].items():
        assert hashlib.sha256((base/rel).read_bytes()).hexdigest()==expected, 'PIN MISMATCH: '+rel
mode=sys.argv[1] if len(sys.argv)>1 else 'smoke'
assert mode in ('smoke','full')
args=[str(D/'Harness.exe'),str(D/'cases.tsv')]+(['1'] if mode=='smoke' else [])
t=time.time()
try:
    p=subprocess.run(args,cwd=D,capture_output=True,text=True,encoding="utf-8",errors="replace",timeout=90,creationflags=subprocess.CREATE_NO_WINDOW)
    r={'mode':mode,'returncode':p.returncode,'stdout':p.stdout,'stderr':p.stderr,'seconds':round(time.time()-t,3),'timeout':False}
except subprocess.TimeoutExpired as e:
    r={'mode':mode,'timeout':True,'seconds':round(time.time()-t,3),'stdout':str(e.stdout),'stderr':str(e.stderr)}
r['harness_sha256']=hashlib.sha256((D/'Harness.exe').read_bytes()).hexdigest()
(D/(mode+'_result.json')).write_text(json.dumps(r,indent=2),encoding='utf-8')
print(json.dumps(r,indent=2));sys.exit(0 if r.get('returncode')==0 else 1)


