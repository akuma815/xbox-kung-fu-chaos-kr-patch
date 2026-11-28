import json,hashlib,struct
from pathlib import Path
p=Path(__file__).parent
r=json.loads((p/'report.json').read_text())
text=(p/'report.md').read_text(encoding='utf-8-sig')
r['human_conclusions']=text
r['scope_limits']=['No UI, emulator, process or input work','No complete whole-program writer coverage','Exploratory reference windows are not accepted evidence','No Korean drafting','No release or runtime verification claim']
r['reproduction']='python -B work/results_statistics_context_001/value_trace/build_value_report.py'
r['companion_hashes']={n:hashlib.sha256((p/n).read_bytes()).hexdigest() for n in ['report.json','report.md','build_value_report.py']}
with (p/'value_context.json').open('x',encoding='utf-8') as f:json.dump(r,f,indent=2)
print(hashlib.sha256((p/'value_context.json').read_bytes()).hexdigest())
