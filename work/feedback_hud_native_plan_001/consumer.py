import json,struct,hashlib
from pathlib import Path
R=Path(__file__).resolve().parents[2];O=Path(__file__).resolve().parent
H=lambda b:hashlib.sha256(b).hexdigest()
J=lambda p:json.loads((R/p).read_text('utf8'))
pins={p:H((R/p).read_bytes()) for p in ['work/lifeup_branch_design_001/evidence.json','work/hud_graphics_consumer_context_001/context.json','workspace/text/translation/hud_feedback_authored_001.json','work/hud_feedback_wording_review_001/REPORT.md']}
assert pins['workspace/text/translation/hud_feedback_authored_001.json']=='29927b6f266e0a562a67913e33bdd3becf3ceac2d9f9f7286cda9a93a08ea931'
assert pins['work/hud_feedback_wording_review_001/REPORT.md']=='e310f90a682c4acfb96ad1d611801a152363d72063ab27cb0b7b6432301dddd6'
e=J('work/lifeup_branch_design_001/evidence.json');c=J('work/hud_graphics_consumer_context_001/context.json');b=(R/'extracted/disc/default.xbe').read_bytes()
assert H(b)==e['source_xbe_sha256']
with (R/e['current009_iso']).open('rb') as f:f.seek(91541504);cur=f.read(len(b))
assert H(cur)==e['current009_xbe_sha256']
def off(a):
 s=next(s for s in e['section_map'] if s[1]<=a<s[1]+s[4]);return s[3]+a-s[1]
def data(a,n):
 p=off(a);v=b[p:p+n];assert cur[p:p+n]==v;return dict(va=hex(a),file_offset=p,size=n,raw_hex=v.hex(),sha256=H(v),same_current009=True)
code=[]
for z in e['code']:
 if z['label'] in ['feedback_age','feedback_draw_call','feedback_draw']:
  assert data(int(z['va'],16),z['size'])['raw_hex']==z['raw_hex'];code.append(z)
for label in ['feedback_load','feedback_select']:
 z=c['evidence'][label];assert data(int(z['va'],16),z['size'])['raw_hex']==z['raw_hex'];code.append(dict(label=label,**z))
constants=[]
for a in [0x30a99c,0x30aa14,0x30ab40,0x30a9c0,0x30aa64,0x30acb8]:
 z=data(a,4);z['float']=struct.unpack('<f',bytes.fromhex(z['raw_hex']))[0];constants.append(z)
table=[]
for z in c['feedback7']:
 if z['texture'] not in ['hud_good','hud_amazing','hud_so_boring','hud_you_cool']:continue
 d=data(int(z['evidence']['va'],16),12);_,w,h=struct.unpack('<Iff',bytes.fromhex(d['raw_hex']));table.append(dict(name=z['texture'],enum=z['enum'],width=w,height=h,evidence=d))
out=dict(pins=pins,code=code,constants=constants,table=table,source_xbe_sha256=H(b),current009_xbe_sha256=H(cur),runtime='NOT_RUN',geometry='256x32 descriptor units; no dimension animation in complete draw; screen projection/sampling not established',timing='age increment, deactivate when ordered age>duration; duration for four producers unknown; draw alpha uses 255*(1-age/duration) then source conversion and low byte')
p=O/'consumer.json'
if p.exists():assert json.loads(p.read_text('utf8'))==out
else:p.write_text(json.dumps(out,indent=2)+'\n','utf8')
print(json.dumps(dict(constants=constants,table=table)))
