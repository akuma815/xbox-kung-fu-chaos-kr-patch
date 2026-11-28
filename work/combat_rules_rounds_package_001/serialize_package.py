"""Freeze the parent's exact 16 authored entries; never edit Korean prose.

All generated game text stays in memory. Outputs are an isolated review package.
"""
from pathlib import Path
import argparse
import copy
import hashlib
import json
import re
import sys

ROOT=Path(__file__).resolve().parents[2]
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'workspace/scripts'))
from preflight_draft_text_001 import recompose,verify_parse,scan

PINS={
    'workspace/text/translation/combat_rules_rounds_authored_001.json':'c79f7c5b4ef159f8cc2a4f37f23a9dc65c2070b819b242556e051440e0ae1c2a',
    'workspace/text/source/global_en_strings.json':'96b91e6ff7ed23badcce6ec275e83284fa0bd3517dae1e3662432cbdcc5ea149',
    'work/combat_training_context_001/combat_training_context_001.json':'ddd7b8515cd512d6b04d19e0c0c8f2c5a919cac0c3dd3b056633f6a6872686b6',
    'work/analysis/instruction_text_consumer_002.json':'2cd37f841f7199b9df85dcf823d7c109ffa49b460e24b43a8f770fb214328a4c',
    'work/analysis/level_instruction_context_001.json':'21cad12a89148a241259730ad4399a6fcd90a603770454932ac2d4997cdaf1c6',
    'workspace/scripts/preflight_draft_text_001.py':'044b12b3ad47e45b778c93e57c390d5220130875d9561e5307879d29df8685a8',
}
SELF='work/combat_rules_rounds_package_001/serialize_package.py'
TEST='work/combat_rules_rounds_package_001/test_package.py'
AUTH='workspace/text/translation/combat_rules_rounds_authored_001.json'
SOURCE='workspace/text/source/global_en_strings.json'
CONTEXT='work/combat_training_context_001/combat_training_context_001.json'
CONSUMER='work/analysis/instruction_text_consumer_002.json'
LEVEL='work/analysis/level_instruction_context_001.json'

def sha(b):return hashlib.sha256(b).hexdigest()
def encoded(d):return (json.dumps(d,ensure_ascii=False,indent=2)+'\n').encode('utf-8')
def require(condition,message):
    if not condition:raise ValueError(message)
def unique(pairs):
    d={}
    for k,v in pairs:
        require(k not in d,'Duplicate JSON property: '+k);d[k]=v
    return d
def strict(raw):return json.loads(raw,object_pairs_hook=unique)

def check_text(source,draft):
    require(isinstance(draft,str) and bool(draft),'Expected nonempty authored string')
    require(not any(c in draft for c in ['\x00','\r','\n']),'Physical newline/NUL not allowed')
    src_controls=re.findall(r'\\.',source);dst_controls=re.findall(r'\\.',draft)
    require(src_controls==dst_controls,'Control tokens/order differ')
    require(re.findall(r'[0-9]+',source)==re.findall(r'[0-9]+',draft),'Decimal sequences differ')
    require(source.count('"')==draft.count('"'),'Internal ASCII quote count differs')
    a,b=source.split('\\n'),draft.split('\\n');require(len(a)==len(b),'Logical row count differs')
    for x,y in zip(a,b):
        require((x=='')==(y==''),'Empty logical row differs')
        require(x.count('\xa0')==y.count('\xa0'),'NBSP count differs per row')
        require(len(x)-len(x.rstrip(' '))==len(y)-len(y.rstrip(' ')),'Trailing spaces differ per row')
        require(x.count('"')==y.count('"'),'Internal quote row differs')
    require(scan(source)[0]==scan(draft)[0],'Project scanner control identity differs')
    return dict(status='PASS',literal_controls=src_controls,ascii_quotes=source.count('"'),
        decimal_sequence=re.findall(r'[0-9]+',source),logical_rows=len(a),empty_row_indices=[i for i,x in enumerate(a) if not x],
        row_trailing_spaces=[len(x)-len(x.rstrip(' ')) for x in a],nbsp_count=source.count('\xa0'),
        max_authored_row_utf16_units=max(len(x.encode('utf-16le'))//2 for x in b),
        layout_pass=False,glyph_coverage_pass=False)

def build():
    inputs={}
    def read(p,pin=None):
        raw=(ROOT/p).read_bytes();h=sha(raw);require(pin is None or h==pin,'Pinned input changed: '+p);inputs[p]=h;return raw
    def load(p):return strict(read(p,PINS.get(p)))
    for p,h in PINS.items():read(p,h)
    read(SELF);read(TEST)
    authored,source,ctx,consumer,levels=[load(p) for p in [AUTH,SOURCE,CONTEXT,CONSUMER,LEVEL]]
    require(authored['human_approval'] is False and authored['selected_for_build'] is False,'Authoring approval state changed')
    require(authored['source_baseline_sha256']==PINS[SOURCE] and authored['consumer_context_sha256']==PINS[CONSUMER],'Authored evidence binding changed')
    raw=read(source['source_path'],source['source_sha256']);rows=source['records'];require(len(rows)==1115,'Source denominator differs')
    byid={r['id']:r for r in rows};require(len(byid)==1115,'Duplicate source IDs')
    for r in rows:
        require(raw[r['line_offset']:r['line_offset']+r['line_size']].hex()==r['raw_line_hex'],'Source bytes differ')
        require((r['prefix']+r['raw_value']+r['suffix']).encode('utf-16le').hex()==r['raw_line_hex'],'Source framing differs')
    exact=copy.deepcopy(authored['entries']);require(len(exact)==16,'Exact16 scope required')
    require(all(set(e)=={'id','draft_text'} for e in exact),'Unexpected authored field')
    proposals={e['id']:e['draft_text'] for e in exact};require(len(proposals)==16,'Duplicate authored IDs')
    expected={'global_en:'+k for k in ctx['combat_unit']['round_keys']+ctx['combat_unit']['finished_rule_keys']}
    require(set(proposals)==expected,'Authored scope differs from complete rounds/rules unit')
    # Bind all context dependencies except historical canonical/catalog administration.
    administration=['workspace/text/translation/ko_strings.json','workspace/text/reports/draft_worklist_011.json',
        'workspace/text/translation/level_descriptions_authored_001.json']
    for p,h in ctx['input_sha256'].items():
        if p not in administration:read(p,h)
    context_rows={r['key']:r for r in ctx['records']}
    entries=[]
    for e in exact:
        src=byid[e['id']];key=src['key'];triple=context_rows[key]
        for lang,r in triple['languages'].items():
            langraw=read(r['source_path'],r['source_sha256'])
            require(langraw[r['line_offset']:r['line_offset']+r['line_size']].hex()==r['raw_line_hex'],'Multilingual source bytes differ')
        checks=check_text(src['raw_value'],e['draft_text'])
        entries.append(dict(id=e['id'],source_record=copy.deepcopy(src),same_disc_comparison=copy.deepcopy(triple['languages']),
            exact_authored_text=e['draft_text'],mechanical_checks=checks,
            function='round label; decimal is separate object' if key.startswith('IDS_ROUND_') else 'combat rule block composed with independently selected level instructions',
            speaker='Instructional UI voice; exact voiced speaker unproved',
            consumer=copy.deepcopy(ctx['consumer_contracts']['combat_rounds']),
            state='needs_independent_review',human_approval=False,selected_for_build=False,distribution_eligible=False))
    noop,plan=recompose(raw,rows,{})
    require(noop==raw and verify_parse(noop,rows,{},plan)==1115,'No-op exact roundtrip failed')
    simulated,plan=recompose(raw,rows,proposals)
    untouched=verify_parse(simulated,rows,proposals,plan);require(untouched==1099,'Untouched row count differs')
    checks=dict(status='PASS',record_count=16,untouched_source_records=untouched,total_source_records=1115,
        no_op_exact_roundtrip=True,memory_only_reparse=True,controls=sum(len(x['mechanical_checks']['literal_controls']) for x in entries),
        internal_ascii_quotes=sum(x['mechanical_checks']['ascii_quotes'] for x in entries),
        max_authored_row_utf16_units=max(x['mechanical_checks']['max_authored_row_utf16_units'] for x in entries),
        simulation_sha256=sha(simulated),simulation_size=len(simulated),INF_emitted=False,
        meaning_approved=False,glyph_coverage_verified=False,combined_layout_verified=False,runtime_verified=False)
    require(checks['controls']==25 and checks['internal_ascii_quotes']==20,'Protected counters changed')
    # Preserve complete adjacent level instructions: any reachable combat state
    # independently selects from this ordinary-level table. No Cartesian pair
    # is asserted reachable; source context remains complete for later review.
    for r in levels['records']:
        src=r['source_record'];require(all(src[k]==v for k,v in byid[r['id']].items()),'Adjacent source context differs')
    ledger=read('workspace/text/translation/ko_strings.json')
    draft=dict(schema_version=1,draft_id='combat-rules-rounds-draft-001',purpose='Exact parent-authored first draft serialized without prose edits',
        source_baseline=SOURCE,source_baseline_sha256=PINS[SOURCE],context_package='work/combat_rules_rounds_package_001/context.json',
        authored_path=AUTH,authored_sha256=PINS[AUTH],entries=exact,state='in_progress_unapproved',human_approval='not_received',
        independent_review='pending',selected_for_build=False,distribution_eligible=False,runtime_verified=False)
    db=encoded(draft)
    package=dict(schema_version=1,serializer=SELF,serializer_sha256=inputs[SELF],draft_path='work/combat_rules_rounds_package_001/draft.json',
        draft_sha256=sha(db),source_context=CONTEXT,source_context_sha256=PINS[CONTEXT],source_identity=ctx['source_identity'],
        exact_authored_input=dict(path=AUTH,sha256=PINS[AUTH],authored_by=authored['authored_by'],notes=authored['notes']),
        entries=entries,complete_composed_unit=ctx['combat_unit'],combat_pointer_table=ctx['pointer_tables']['combat'],
        adjacent_level_functional_units=levels['functional_units'],adjacent_level_source_records=levels['records'],
        adjacent_level_context_binding=dict(path=LEVEL,sha256=PINS[LEVEL],claim='All23 complete level units retained, including ordinary/NC distinctions. Not proof of every combat/level Cartesian combination.'),
        consumer_report_binding=dict(path=CONSUMER,sha256=PINS[CONSUMER]),consumer_styles=consumer['style_evidence'],
        consumer_mode_composition=consumer['mode_composition'],consumer_layout=consumer['layout'],
        relevant_semantic_limits=[q for q in ctx['semantic_questions'] if q['id'] in ['ninja_placeholder','remapping']],
        mechanical_checks=checks,input_sha256=inputs,historical_administrative_hashes={p:ctx['input_sha256'][p] for p in administration},
        human_approval=False,independent_review='pending',selected_for_build=False,distribution_eligible=False,runtime_verified=False,
        limits=['No authored Korean string was altered; checks reject rather than repair.',
            'No INF/JAM/XBE/ISO/font output. Only isolated review artifacts are written.',
            'All untouched source bytes and inner quotes survive the1115-record memory simulation.',
            'Per-row code-unit counts are descriptive, not pixel fit. Complete composed screens still need actual SIMPLE coverage/metrics and runtime.',
            'Human judgment remains required for film-take wording and current rule labels; existing development terminology is not human approval.',
            'No training initial/fail/win prose is drafted in this package. Existing WOOD1/2 and NC titles remain unchanged.'])
    for p,h in inputs.items():require(sha((ROOT/p).read_bytes())==h,'Input changed during serialization: '+p)
    require(sha(ledger)==sha((ROOT/'workspace/text/translation/ko_strings.json').read_bytes()),'Canonical changed')
    doc=['# Combat rules and round labels draft package 001','',
        'Exact16-entry parent-authored first draft. No wording edits, human approval, build selection or runtime verification.','',
        'Mechanical checks:25 ordered controls,20 internal ASCII quotes,1115-record exact no-op and in-memory candidate reparse,1099 untouched records. Both significant trailing spaces survive. Maximum authored row31 UTF-16 units is not width/layout proof.','',
        'Full EN/FR/DE sources and all23 adjacent level units are in context.json. Combat-rule and level choices remain independently selected; no Cartesian combination is declared reachable.','',
        'Excluded: empty STINKY, TBD Ninja Team, missing Ninja Train. Numeric combat enum names are not inferred. Independent semantic review and combined-screen coverage/layout remain pending.','',
        'Reproduce: python -B work/combat_rules_rounds_package_001/serialize_package.py --check','',
        'Tests: python -B work/combat_rules_rounds_package_001/test_package.py','',
        'Default validates in memory. --write creates only absent package files; --check requires byte equality. No INF is emitted.','']
    return {HERE/'draft.json':db,HERE/'context.json':encoded(package),HERE/'README.md':'\n'.join(doc).encode('utf-8')},checks

if __name__=='__main__':
    ap=argparse.ArgumentParser();g=ap.add_mutually_exclusive_group();g.add_argument('--write',action='store_true');g.add_argument('--check',action='store_true');a=ap.parse_args()
    result,checks=build()
    if a.write:
        require(not any(p.exists() for p in result),'Refusing existing package outputs')
        for p,b in result.items():p.write_bytes(b)
    if a.check:
        for p,b in result.items():require(p.read_bytes()==b,'Regeneration differs: '+str(p))
    print(json.dumps(dict(checks=checks,artifacts={str(p.relative_to(ROOT)):sha(b) for p,b in result.items()},verified=a.check),indent=2))
