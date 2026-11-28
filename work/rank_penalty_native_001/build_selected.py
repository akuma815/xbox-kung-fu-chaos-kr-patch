import sys,json
sys.dont_write_bytecode=True
import pipeline as p
f=p.R/'work/rank_penalty_font_001/development_selection_001.json'
p.require(p.H(f.read_bytes())=='6ae63f77af88a847654c221bac3f324c017630e79d2f7713984800f392873001','Selection drift')
s=json.loads(f.read_text('utf8'))
p.require(p.H((p.R/s['artwork_manifest_path']).read_bytes())==s['artwork_manifest_sha256']=='afcb27d27889f214ccd03b944f661630e7c72656c90fe3da3ceecdc5edf2feec','Manifest drift')
p.require(p.H(p.P.read_bytes())==s['source_plan_sha256'],'Source plan drift')
expected=dict(zip(p.N,['1위','2위','3위','4위','벌칙 +3초','벌칙 +6초']))
assets={}
for a in s['selected_artworks']:
 p.require(a['variant']=='bold_native' and a['literal']==expected[a['name']] and a['name'] not in assets,'Selection wording or variant')
 assets[a['name']]={'path':a['project_path'],'sha256':a['png_sha256'],'literal':a['literal']}
n={'alpha_mode':'straight','clean_reference':'transparent_inside_source_exact_outside','assets':assets,'selection_path':str(f.relative_to(p.R)),'selection_sha256':p.H(f.read_bytes()),'human_approval':False,'distribution_eligible':False}
p.js(p.O/'normalized_selection.json',n)
p.build(p.O/'candidate_001',n)
