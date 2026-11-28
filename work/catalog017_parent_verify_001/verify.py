import json,hashlib,copy
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
OUT=Path(__file__).parent
H=lambda b:hashlib.sha256(b).hexdigest()
PINS={
'workspace/text/source/global_en_strings.json':'96b91e6ff7ed23badcce6ec275e83284fa0bd3517dae1e3662432cbdcc5ea149',
'extracted/jam/global_en/strings.inf':'7032e4d29aa45bf9b6765b1b6a3d2e498a7c28b66a5d7cfcdf16afad034e7441',
'workspace/text/reports/draft_worklist_016.json':'9fbf0c37ae425df25a5b087102d0d8a3b3b2eb216e28a68dd4d51c34da7d933c',
'workspace/text/reports/draft_worklist_017.json':'85298eac111c6227e3f2066fbfb5e56ac615aacf2efd721006f47755bee70ec8',
'workspace/text/translation/remaining_source_wording_authored_001.json':'b60f10b639f83c097016c64b9ea55554491f078b3908c868ab6766da4f422171',
'work/remaining_source_wording_review_001/review.json':'64ef88fac6a2eec1e81c4c34fd0d0d0a6f470674065993082bdf442241f0ec20',
'qa/logs/draft_text_preflight_011.json':'478b02597042a171e201f1a7eb0bd64803955f4a97d07d363ef183282b769b41',
'work/expanded_text_resources_005/strings.inf':'ff9bbb1cedd1fc30f3519724b0503caa6cb3eced158479052a87cc5c3364e8ab',
'workspace/text/translation/ko_strings.json':'d6086bbbfb8faa237c444ddcff95614c8f287e06523537d1f231b1f1e7045c24'}
for p,h in PINS.items():assert H((ROOT/p).read_bytes())==h,p
J=lambda p:json.loads((ROOT/p).read_text('utf-8'))
src=J('workspace/text/source/global_en_strings.json')['records']; sm={r['id']:r for r in src}
old=J('workspace/text/reports/draft_worklist_016.json'); new=J('workspace/text/reports/draft_worklist_017.json')
oldm={r['id']:r for r in old['records']}
auth=J('workspace/text/translation/remaining_source_wording_authored_001.json'); am={r['id']:r for r in auth['entries']}
pre=J('qa/logs/draft_text_preflight_011.json')
raw=(ROOT/'extracted/jam/global_en/strings.inf').read_bytes()
unknown={'global_en:IDS_TRAIN_WOOD_SUB','global_en:IDS_ACTION_TITLE','global_en:IDS_INSTRUCT_TITLE','global_en:IDS_C_RESULTS_LIFE_STAR'}
def validate(cat):
 rows=cat['records']; cm={r['id']:r for r in rows}
 assert len(rows)==len(cm)==1032
 assert set(cm)==set(oldm)|set(am) and not(set(oldm)&set(am))
 for k,v in oldm.items():assert cm[k]==v,('inherited_record',k)
 for k,a in am.items():
  r=cm[k];s=sm[k]
  assert a['source_record']==s
  assert r['draft_text']==a['draft_text']
  assert r['source_text']==s['raw_value']
  assert r['source_key']==s['key']
  assert r['source_line_offset']==s['line_offset'] and r['source_line_size']==s['line_size']
  assert r['source_line_sha256']==H(bytes.fromhex(s['raw_line_hex']))
  assert r['draft_text_utf8_sha256']==H(r['draft_text'].encode('utf-8'))
  assert not any(ch in r['draft_text'] or ch in s['raw_value'] for ch in ['\\','<','%','\r','\n','"'])
  assert r['state']=='needs_human_review' and r['human_approval']=='not_received'
  assert not any(r[k2] for k2 in ['distribution_eligible','selected_for_product_build','selected_for_development_build','selected_for_release_build'])
  assert r['review_historical_missing_glyph_findings_not_current_font_verdict'] is True
  if k in unknown:
   assert r['consumer_route_status']=='unresolved'
   assert r['styles'] is None and r['profiles'] is None and r['unknown_route_actual_width'] is None
  else:assert r['consumer_route_status']=='known_conditional'
 return cm
cm=validate(new)
def reconstruct(mapping):
 out=bytearray();pos=0
 for r in sorted(src,key=lambda v:v['line_offset']):
  start=r['line_offset'];end=start+r['line_size'];line=bytes.fromhex(r['raw_line_hex'])
  assert start>=pos and raw[start:end]==line
  expected=(r['prefix']+r['raw_value']+r['suffix']).encode('utf-16le');assert expected==line
  out+=raw[pos:start]
  out+=(r['prefix']+mapping[r['id']]['draft_text']+r['suffix']).encode('utf-16le') if r['id'] in mapping else line
  pos=end
 out+=raw[pos:];return bytes(out)
assert reconstruct({})==raw
sim=reconstruct(cm)
assert len(sim)==119822 and H(sim)==pre['proposal_simulation_sha256']=='0fd0ec9aa63a13bb2b101e4d2b0543e6af4c96252baa7770694ce0a96b329424'
assert set(sm)-set(cm)==set(pre['untouched_source_ids']) and len(set(sm)-set(cm))==83
# Parse the frozen INF independently at the last physical quote, not through publisher helpers.
def parse_inf(data):
 t=data.decode('utf-16');lines=t.split('\r\n');assert lines[0]=='[strings]' and lines[-1]==''
 d={}
 for line in lines[1:-1]:
  k,sep,v=line.partition('=');assert sep
  k=k.strip();v=v.lstrip(' \t');assert v.startswith('"') and v.endswith('"')
  ident='global_en:'+k;assert ident not in d;d[ident]=v[1:-1]
 assert len(d)==1115;return d
frozen=parse_inf((ROOT/'work/expanded_text_resources_005/strings.inf').read_bytes())
rawids=set(pre['frozen_candidate_accounting']['raw_source_ids']);selected=set(sm)-rawids
assert len(rawids)==120 and len(selected)==995
for k in selected:assert frozen[k]==cm[k]['draft_text']
for k in rawids:assert frozen[k]==sm[k]['raw_value']
assert len(set(cm)-selected)==37
# Meaningful in-memory catalog defects, leaving persisted inputs unchanged.
neg=[]
def reject(label,mut):
 q=copy.deepcopy(new);mut(q)
 try:validate(q)
 except AssertionError:neg.append(label)
 else:raise AssertionError('missed mutant '+label)
def find(q,k):return next(r for r in q['records'] if r['id']==k)
newid=next(iter(am));oldid=next(iter(oldm))
reject('missing_new_record',lambda q:q['records'].remove(find(q,newid)))
reject('changed_inherited_wording',lambda q:find(q,oldid).__setitem__('draft_text','changed'))
reject('changed_authored_wording',lambda q:find(q,newid).__setitem__('draft_text','changed'))
reject('invented_unknown_style',lambda q:find(q,'global_en:IDS_ACTION_TITLE').__setitem__('styles',[3]))
reject('source_offset_tamper',lambda q:find(q,newid).__setitem__('source_line_offset',0))
reject('false_build_selection',lambda q:find(q,newid).__setitem__('selected_for_development_build',True))
reject('false_glyph_verdict',lambda q:find(q,newid).__setitem__('review_historical_missing_glyph_findings_not_current_font_verdict',False))
for p,h in PINS.items():assert H((ROOT/p).read_bytes())==h,p
report={'scope':'Independent catalog append and exact in-memory byte reconstruction; not repeated semantic review or font/runtime acceptance','inputs':PINS,'records':1032,'retained_exact_records':1025,'new_exact_records':7,'unknown_new_routes_null':4,'untouched_source_records':83,'no_op_roundtrip':True,'simulation_size':len(sim),'simulation_sha256':H(sim),'simulation_saved':False,'frozen995_exact':995,'frozen_raw_source':120,'current_wordings_absent_from_frozen':37,'negative_cases_rejected':neg,'canonical_unchanged':True,'glyph_acceptance':False,'human_approval':False,'runtime_verified':False,'release_eligible':False,'limits':['Existing protected-control contracts inherited through exact1025-record preservation; the seven new source/proposal units contain no recognized raw token introducers. This is not a new complete token-decoder audit.','Catalog profiles are historical006 review observations, not current007 supply verdict.','Source INF and frozen resources were read, not changed. Full source ISO was not rehashed.']}
b=(json.dumps(report,ensure_ascii=False,indent=2)+'\n').encode('utf-8');target=OUT/'verification.json'
if target.exists():assert target.read_bytes()==b
else:target.write_bytes(b)
print('PASS',len(src),len(cm),len(neg),H(b))
