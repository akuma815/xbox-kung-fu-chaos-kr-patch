import pathlib,json,hashlib,shutil
W=pathlib.Path(__file__).resolve().parent;H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
for n in ['build.py','RUNTIME_CHECKLIST.md']:
 shutil.copyfile(W/n,W/'prepared'/('graph_'+n))
pins=json.loads((W/'prepared/input_pins.json').read_bytes())
for n in ['build.py','RUNTIME_CHECKLIST.md']:
 old=str(W/n);h=pins.pop(old);p=W/'prepared'/('graph_'+n);assert H(p)==h;pins[str(p)]=h
files={str(p):H(p) for p in (W/'prepared').iterdir() if p.is_file()}
obj=dict(status='COMPLETED_PRIMARY_SOURCE_GRAPH',files=files,input_pins=pins,output_size=3482644480,blocks=3899,changed_bytes_from_011=50259,ISO_emitted=False)
p=W/'PREPARED_GRAPH_FREEZE.json'
with p.open('x',encoding='utf-8') as f:json.dump(obj,f,indent=2)
print(H(p))
