from pathlib import Path
import json,hashlib,subprocess,sys
O=Path(__file__).resolve().parent;R=O.parent.parent;H=lambda b:hashlib.sha256(b).hexdigest()
b=(R/'extracted/disc/default.xbe').read_bytes();assert H(b)=='ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635'
for s in json.loads((O/'popup_source_slices.json').read_text('utf8')):
 raw=b[int(s['start'],16)-0x10000:int(s['end'],16)-0x10000];assert raw.hex()==s['bytes'] and H(raw)==s['sha256']
v=json.loads((O/'verification.json').read_text('utf8'));assert H((O/'render.py').read_bytes())==v['renderer_sha256']
baseline={str(p.relative_to(O)):H(p.read_bytes()) for p in O.rglob('*') if p.suffix=='.png' or p.name in ['verification.json','composition.json']}
subprocess.run([sys.executable,'-B',str(O/'render.py')],check=True);subprocess.run([sys.executable,'-B',str(O/'compose_verify.py')],check=True)
after={str(p.relative_to(O)):H(p.read_bytes()) for p in O.rglob('*') if p.suffix=='.png' or p.name in ['verification.json','composition.json']};assert baseline==after
for p,h in v['inputs'].items():assert H((R/p).read_bytes())==h
(O/'repeat_test.json').write_text(json.dumps({'complete_repeat_identical':True,'files':after,'source_slices_exact':True},indent=2),encoding='utf8');print('PASS complete repeat',len(after),'files')
