import json,hashlib
from pathlib import Path
O=Path(__file__).resolve().parent;R=O.parents[1];H=lambda b:hashlib.sha256(b).hexdigest()
fn='workspace/text/translation/lives_numeric_suffix_proposal_001.json';b=(R/fn).read_bytes();assert H(b)=='6d05a86aba3086b938d1d92b8d441018ec4f6ff371adaf92a1661535f2466966'
p=json.loads(b);s=json.loads((O/'selection.json').read_text('utf8'));assert p['draft_text']==s['assets']['hud_lives']['literal'];s['pins'][fn]=H(b);s['parent_authored_selection']=fn
for name in ['selection.json','pipeline.py','verify_independent.py']:
 with (O/('initial_'+name)).open('xb') as f:f.write((O/name).read_bytes())
(O/'selection.json').write_text(json.dumps(s,ensure_ascii=False,indent=2),'utf8')
p=O/'pipeline.py';t=p.read_text('utf8');a=t.index('SELECTION_SHA=');z=t.index('\n',a);t=t[:a]+'SELECTION_SHA='+repr(H((O/'selection.json').read_bytes()))+t[z:];p.write_text(t,'utf8')
p=O/'verify_independent.py';t=p.read_text('utf8').replace("D=O/'candidate_001'","D=O/'candidate_002'").replace("O/'independent_review.json'","O/'independent_review_002.json'").replace("'comparison_'+mode+'.png'","'comparison_002_'+mode+'.png'");p.write_text(t,'utf8')
print('Bound explicit parent wording record; candidate_001 preliminary superseded by reproducible candidate_002')
