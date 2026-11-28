"""Isolated review only. --check compares reproducible results without writing."""
from pathlib import Path
import json,hashlib,re,struct,copy,sys
R=Path(__file__).resolve().parents[2]; O=Path(__file__).resolve().parent
H=lambda b:hashlib.sha256(b).hexdigest()
ENC=lambda o:(json.dumps(o,ensure_ascii=False,indent=2)+'\n').encode('utf-8')
P=json.loads((O/'pins.json').read_bytes())
def read(p):
 b=(R/p).read_bytes();assert H(b)==P[p],('pin',p);return b
def js(p):return json.loads(read(p))
def emit(n,v):
 b=ENC(v)
 if '--check' in sys.argv:assert (O/n).read_bytes()==b,n
 else:
  with (O/n).open('xb') as f:f.write(b)
for p in P:read(p)
A=js('workspace/text/translation/gigantic_unlock_alternatives_001.json')
assert P['workspace/text/translation/gigantic_unlock_alternatives_001.json']=='b4a8ae88ec54198efd4c4588846eb6629e6b6b58977a4322070953bb9b1ba574'
for x in A['inputs']:assert P[x['path']]==x['sha256']
SRC={e['id']:e for e in js('workspace/text/source/global_en_strings.json')['records']}
CAT={e['id']:e for e in js('workspace/text/reports/draft_worklist_017.json')['records']}
RAW=read('extracted/jam/global_en/strings.inf')
NAME=js('workspace/text/translation/gigantic_name_alternative_001.json')
title=NAME['entries'][0]['draft_text'];assert NAME['entries'][1]['draft_text']==title
assert NAME['entries'][2]['draft_text']=='자이갠틱 대균열 촬영' and NAME['ship_artwork_proposal']['draft_text']=='자이갠틱'
expected={'global_en:LOCK_LEVEL_4_CLOSING':'3','global_en:LOCK_COMBAT_POINTS':'4','global_en:LOCK_VARIETY_CHOP_2':'5'}
def check(a):
 assert len(a['entries'])==3 and {e['id'] for e in a['entries']}==set(expected),'scope'
 for flag in ['human_approval','selected_for_build','distribution_eligible']:assert a[flag] is False,'package state'
 for e in a['entries']:
  i=e['id'];s=SRC[i];assert e['source_record']==s,'source identity'
  raw=bytes.fromhex(s['raw_line_hex']);assert RAW[s['line_offset']:s['line_offset']+s['line_size']]==raw,'source bytes'
  assert raw.decode('utf-16le')==s['prefix']+s['raw_value']+s['suffix'],'source envelope'
  assert H(raw)==e['source_raw_line_sha256'],'raw hash'
  assert e['previous_catalog_record']==CAT[i],'catalog identity'
  assert e['previous_working_text']==CAT[i]['draft_text'],'prior wording'
  t=e['draft_text'];assert re.findall(r'\d+',t)==e['source_integer_sequence']==re.findall(r'\d+',s['raw_value'])==[expected[i]],'threshold'
  assert not re.search(r'[\\<>\r\n\x00"{}]',t),'controls'
  assert t==t.strip() and '\u00a0' not in t,'spaces'
  assert t.startswith('‘'+title+'’에서 별 '),'title referent'
  for flag in ['human_approval','selected_for_build','distribution_eligible','supersession_applied']:assert e[flag] is False,'entry state'
check(A)
route={e['id']:e for e in js('work/analysis/ui_font_requirements_017.json')['entries']}
audit=js('work/analysis/ui_font_requirements_015.json');style=audit['style_evidence']['3'];assert style['name']=='STYLE_SUBTITLE' and style['font']=='FONT_SIMPLE'
sraw=bytes.fromhex(style['raw_hex']);assert read(style['source_path'])[style['byte_offset']:style['byte_offset']+len(sraw)]==sraw and H(sraw)==style['sha256']
abcpath='work/font_delta_candidates_006/assets/simple/fe_font_simple.abc'
ap=js('work/font_delta_independent_verify_006/accepted_pins.json');ac=js('work/font_delta_independent_verify_006/acceptance.json')
assert ac['report_pins']['accepted_pins.json']==P['work/font_delta_independent_verify_006/accepted_pins.json']
b=read(abcpath);assert H(b)==ap[abcpath.replace('/','\\')]
h=struct.unpack_from('<7I',b);assert len(b)==28+24*h[6]
g={}
for n in range(h[6]):
 u,v,u1,v1,left,width,advance,cp=struct.unpack_from('<4f3hH',b,28+n*24)
 if cp in g:assert cp==127 and g[cp]==left+advance
 else:g[cp]=left+advance
f32=lambda x:struct.unpack('<f',struct.pack('<f',x))[0]
def metric(t,r):
 if r['unknown_route']:
  assert r['styles']==[]
  return dict(font=None,width=None,missing_glyphs=None,reason='No established consumer route. No surrogate font measurement.')
 assert r['styles']==[3]
 missing=''.join(sorted({c for c in t if ord(c) not in g}))
 return dict(font='FONT_SIMPLE',candidate='SIMPLE006',style_index=3,conditional=True,missing_glyphs=missing,width=None if missing else f32(sum(g[ord(c)] for c in t)*f32(style['scale'])),runtime_verified=False,layout_verified=False)
roles={
 'global_en:LOCK_LEVEL_4_CLOSING':('level-unit:TITANIC_CLOSING','Three stars on the MAIN Gigantic Crack stage unlock the closing scene; this is not the closing scene scoring instruction or its five-star reward. The closing title remains Seal of Destiny.'),
 'global_en:LOCK_COMBAT_POINTS':('remaining-reward/LOCK_COMBAT_POINTS','Four stars on Gigantic Crack. Related LOCK_COMBAT_POINTS_S says Style Combat Rule in Battle Mode; POINTS is a key name, not permission to rename this to a different combat mode.'),
 'global_en:LOCK_VARIETY_CHOP_2':('miniseries:CHOP_2','Five stars on Gigantic Crack unlock Brotherly Tomb (MEDIUM). CHOP_2 is the destination, not the stage where stars are earned. Its three-minute/eight-defeats instruction is not the unlock predicate.')}
results=[]
for e in A['entries']:
 c=e['previous_catalog_record'];assert P[c['context_path']]==c['context_sha256'];assert P[c['draft_path']]==c['draft_sha256'];assert P[c['independent_review_report']]==c['independent_review_sha256']
 ctx=js(c['context_path']);ce=next(x for x in ctx['entries'] if x['id']==e['id']);assert ce['source_record']==e['source_record']
 i=e['id'];unit,note=roles[i]
 if i.endswith('CLOSING'):
  functional=next(x for x in ctx['full_functional_units'] if x['id']==unit)
  assert functional['record_ids']['lock']==i and functional['asset']=='titanic_closing_scene'
  evidence=dict(unit=unit,asset=functional['asset'],record_ids=functional['record_ids'],pointer=functional['exact_pointer_rows']['lock'])
 elif i.endswith('CHOP_2'):
  functional=next(x for x in ctx['full_functional_groups'] if x['group_id']==unit)
  assert functional['english']['lock']['id']==i and functional['english']['title']['raw_value']=='Brotherly Tomb\\n(MEDIUM)'
  evidence=dict(unit=unit,english={k:v['raw_value'] for k,v in functional['english'].items()},pointer=functional['pointer_evidence']['lock'])
 else:
  functional=ctx['exact_source_context'];assert functional['logical_units'][3]['key']=='LOCK_COMBAT_POINTS'
  related=next(x for x in ctx['entries'] if x['id']=='global_en:LOCK_COMBAT_POINTS_S')
  evidence=dict(unit=unit,source_context=functional['logical_units'][3],related_success=related['source_record'])
 results.append(dict(id=i,source=e['source_record']['raw_value'],previous=e['previous_working_text'],candidate=e['draft_text'],threshold=expected[i],controls=[],protected_identity='PASS',semantic_review=note,context_path=c['context_path'],functional_evidence=evidence,title_dependency='Exact match to the two unselected title candidates; the source spelling GIGANTIC is distinct from internal TITANIC identifiers.',wording_note='획득하면 preserves earning stars.' if not i.endswith('CHOP_2') else '받으면 is retained independently; added curly title quotes are punctuation, not source controls. No bulk phrasing rule is approved.',metrics=metric(e['draft_text'],route[i]),route_evidence=route[i],human_approval=False,selected_for_build=False,distribution_eligible=False))
mut=[]
def reject(label,modify):
 a=copy.deepcopy(A);modify(a)
 try:check(a)
 except AssertionError as exc:mut.append(dict(test=label,rejected=True,reason=str(exc)));return
 raise AssertionError('mutation not caught: '+label)
for n,e in enumerate(A['entries']):
 reject('wrong threshold '+e['id'],lambda a,n=n:a['entries'][n].__setitem__('draft_text',a['entries'][n]['draft_text'].replace(expected[e['id']],'9')))
reject('source offset drift',lambda a:a['entries'][0]['source_record'].__setitem__('line_offset',0))
reject('protected control injection',lambda a:a['entries'][1].__setitem__('draft_text',a['entries'][1]['draft_text']+'\\n'))
reject('title mismatch',lambda a:a['entries'][2].__setitem__('draft_text',a['entries'][2]['draft_text'].replace(title,'타이타닉')))
reject('silent selection',lambda a:a['entries'][0].__setitem__('selected_for_build',True))
reject('catalog rewrite',lambda a:a['entries'][1]['previous_catalog_record'].__setitem__('draft_text','different'))
reject('duplicate scope',lambda a:a['entries'].__setitem__(2,copy.deepcopy(a['entries'][0])))
report=dict(status='independent_static_review_only',entries=results,naming_tradeoffs=dict(existing='타이타닉 is a familiar film-parody cue and shorter, but removes Crack and the distinct fictional GIGANTIC name. It is an unapproved adaptation, not exact equivalence.',alternative='자이갠틱: 대균열 makes the ship identity and crack/splitting meaning explicit and aligns all three references with the two proposed titles. The English Titanic rhyme is less recognizable; transliteration, tone, and emphasis remain human judgment.',decision='No selection or recommendation that supersedes human quality choice. Treat the name, title, save suffix and ship artwork as a dependent proposal bundle; no storage/save compatibility or artwork layout claim.'),tests=mut,limits=['No prose authored, rewritten or selected. Similar phrases do not approve batch transformation.','Accepted SIMPLE006 only is applicable to the two known style3 routes. ORNATE007/SYSTEM003 are not assigned to unknown combat consumers.','Missing 갠/균 remains unresolved; null widths are not fit passes and no replacement glyph is used.','Combat consumer route remains unknown. Conditional static routes are inherited evidence, not newly established runtime paths.','Source-label numeric fidelity is verified; no new gameplay predicate execution, font routing, save, UI or runtime verification.','Human naming choice, glyph supply, consumer capacity and presentation approval remain open.','No live catalog, older report, font asset, game asset, README or STATUS modified.'],human_approval=False,selected_for_build=False,distribution_eligible=False,runtime_verified=False)
for p in P:read(p)
emit('report.json',report)
print(json.dumps(dict(entries=len(results),mutation_rejections=len(mut),metrics={e['id']:e['metrics'] for e in results}),ensure_ascii=False))
