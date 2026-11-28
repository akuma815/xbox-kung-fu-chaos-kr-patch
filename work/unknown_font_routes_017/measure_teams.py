import sys
sys.dont_write_bytecode=True
from pathlib import Path
import runpy,json,hashlib
D=Path(__file__).resolve().parent;R=D.parent.parent
sha=lambda b:hashlib.sha256(b).hexdigest()
pins={}
def read(p):
 b=(R/p).read_bytes();pins[p]=sha(b);return b
a=json.loads(read('work/analysis/ui_font_requirements_016.json'));e=json.loads(read('work/unknown_font_routes_017/evidence.json'))
p='workspace/scripts/analyze_ui_font_requirements_015.py';read(p);m=runpy.run_path(str(R/p))
prefix='work/ornate_expanded_candidate_005/assets/'
manifest=json.loads(read(prefix+'manifest.json'));raw=read(prefix+'fe_font_ornate.abc');assert sha(raw)==manifest['payload_hashes']['fe_font_ornate.abc']
glyphs={'FONT_ORNATE':m['abc'](raw)}
ids={x['id'] for x in e['entries'] if x['styles']};rows=[]
for x in a['unknown_route_entries']:
 if x['id'] not in ids:continue
 profiles=[m['metrics'](x['draft_text'],a['style_evidence'][str(i)],glyphs,{}) for i in [11,13]]
 rows.append(dict(id=x['id'],wording_id=x['wording_id'],draft_text=x['draft_text'],profiles=profiles))
r=dict(status='STATIC_CONDITIONAL_NOT_WIDGET_FIT',font='ORNATE005',rows=rows,inputs=pins,unknown_remaining=18,assets_changed=False)
raw=(json.dumps(r,ensure_ascii=False,indent=2)+'\n').encode('utf8');p=D/'team_metrics.json'
if '--check' in sys.argv:assert p.read_bytes()==raw
else:
 with p.open('xb') as f:f.write(raw)
print(json.dumps([dict(id=x['id'],complete=[p['all_glyph_metrics_supplied'] for p in x['profiles']],widths=[p['max_width_range'] for p in x['profiles']],height=[p['actual_height'] for p in x['profiles']],missing=[[r['missing'] for r in p['rows']] for p in x['profiles']]) for x in rows],ensure_ascii=False))
