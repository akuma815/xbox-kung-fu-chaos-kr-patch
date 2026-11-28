from pathlib import Path
import json,hashlib
D=Path(__file__).resolve().parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
p=json.loads((D/'pins.json').read_text())
p['project_inputs']={'workspace/text/translation/save_alias_authored_001.json':'05ff0976b99d94ee467212cfde56cfc916596630e0a363cff50aee10df1e1b97','extracted/disc/default.xbe':'ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635'}
for rel,h in p['project_inputs'].items():assert sha(D.parent.parent/rel)==h,rel
p['tooling']={str(x):sha(x) for x in [Path(r'C:\Windows\Microsoft.NET\Framework\v4.0.30319\csc.exe')]}
p['outputs']={n:sha(D/n) for n in ['Harness.cs','Harness.exe','prepare.py','assembly.json','cases.tsv']}
(D/'pins.json').write_text(json.dumps(p,indent=2),encoding='utf-8')
