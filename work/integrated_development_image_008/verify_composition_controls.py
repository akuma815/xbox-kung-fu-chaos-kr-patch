"""Read-only focused composition gate; optional create-only evidence output."""
import sys,json,pathlib,importlib.util
sys.dont_write_bytecode=True
W=pathlib.Path(__file__).resolve().parent
s=importlib.util.spec_from_file_location('integration008',W/'build.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
f=m.load('film_controls',m.R/'work/film_banner_native_002_lights_revision/pipeline.py')
r=m.load('rank_controls',m.R/'work/rank_penalty_native_001/pipeline.py')
t,base,member,members,a=f.baseline();combined,txd,writes,allowed,pins,gate=m.compose(base,[f,r]);m.ck(combined==(W/'global_en.group').read_bytes() and txd==(W/'global_en.txd').read_bytes(),'persisted composition')
rejected=[]
def reject(name,fn):
 try:fn()
 except (ValueError,KeyError):rejected.append(name)
 else:raise ValueError('Accepted '+name)
def synthetic(o,writer):
 x=base[o:o+16];return dict(offset=o,writer=writer,before_hex=x.hex(),after_hex=(bytes([x[0]^1])+x[1:]).hex())
for mod in [f,r]:
 _,_,_,_,assets=mod.baseline()
 for name,a in assets.items():
  protected=next(n for n in range(len(a['payload'])//16) if n not in a['edit'])
  o=member['offset']+a['s']+92+protected*16
  reject(name+'_protected_payload',lambda o=o,name=name:m.validate_writes(base,[synthetic(o,name)],allowed))
  o=member['offset']+a['s']
  reject(name+'_native_header',lambda o=o,name=name:m.validate_writes(base,[synthetic(o,name)],allowed))
report=dict(status='PASS',valid_exact_composition=True,rejected=rejected,controls=22,producer_sha256=m.fh(W/'build.py'),composed_group_sha256=m.H(combined),gate=gate,readonly_default=True)
if '--record' in sys.argv:m.put(W/'composition_controls.json',m.enc(report))
print(json.dumps(report,ensure_ascii=True))
