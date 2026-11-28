from pathlib import Path
import subprocess,json
D=Path(__file__).resolve().parent
row=(D/'cases.tsv').read_text(encoding='utf-8').splitlines()[0].split('\t')
row[3]='6' # Deliberately wrong expected stage; payload stays exact.
(D/'negative_control.tsv').write_text('\t'.join(row)+'\n',encoding='utf-8')
p=subprocess.run([str(D/'Harness.exe'),str(D/'negative_control.tsv'),'1'],cwd=D,capture_output=True,text=True,encoding="utf-8",errors="replace",timeout=15,creationflags=subprocess.CREATE_NO_WINDOW)
r={'purpose':'Deliberately wrong expected stage must fail the observed row-byte checker; no payload mutation.','returncode':p.returncode,'stdout':p.stdout,'stderr':p.stderr,'expected_failure_detected':p.returncode==1 and 'row write 48' in p.stderr}
(D/'negative_control_result.json').write_text(json.dumps(r,indent=2),encoding='utf-8')
assert r['expected_failure_detected']; print(json.dumps(r,indent=2))

