"""Correct one source citation without changing frozen context or authored prose.

Downstream users must bind erratum.json beside context001 and use apply_erratum
or load_corrected_context. The uncorrected question is explicitly rejected.
"""
from pathlib import Path
import argparse
import copy
import hashlib
import importlib.util
import json

ROOT=Path(__file__).resolve().parents[2]
HERE=Path(__file__).resolve().parent
CTX='work/combat_training_context_001/combat_training_context_001.json'
CTX_SHA='ddd7b8515cd512d6b04d19e0c0c8f2c5a919cac0c3dd3b056633f6a6872686b6'
SRC='workspace/text/source/global_en_strings.json'
SRC_SHA='96b91e6ff7ed23badcce6ec275e83284fa0bd3517dae1e3662432cbdcc5ea149'
OLD_KEY='IDS_INSTRUCT_VAR_LAM_3'
RIGHT_KEY='IDS_INSTRUCT_VAR_NINJA_3'
ERRATUM='work/combat_training_context_erratum_001/erratum.json'
PINS={CTX:CTX_SHA,SRC:SRC_SHA,
    'work/combat_training_context_001/combat_training_context_001.md':'b44361aacbc28dc0d7bb2a00ded1e8799c37adb455f572b698f3faafc7d8819a',
    'work/combat_rules_rounds_package_001/draft.json':'f642f73d4c6ebeacfbd6ce723c68215663e91be377712e83ac19aa86cd1a8706',
    'work/combat_rules_rounds_package_001/context.json':'68ef5af14b8625578ba7cbe58efaa16729946220bf714b1a05a4c066dc3bc1ae'}

def sha(raw):return hashlib.sha256(raw).hexdigest()
def jb(d):return (json.dumps(d,ensure_ascii=False,indent=2)+'\n').encode('utf-8')
def require(ok,msg):
    if not ok:raise ValueError(msg)

def parse_records(raw,lang):
    import re
    require(raw[:2]==b'\xff\xfe','Expected UTF16LE BOM')
    result={};at=2
    for line in raw[2:].decode('utf-16le').splitlines(keepends=True):
        encoded=line.encode('utf-16le')
        m=re.fullmatch(r'(?P<prefix>(?P<key>\w+)\s*=\s*")(?P<value>.*)(?P<suffix>"\s*)',line,re.S)
        if m:
            require(m['key'] not in result,'Duplicate source key')
            result[m['key']]=dict(id=f'global_{lang}:'+m['key'],key=m['key'],line_offset=at,line_size=len(encoded),
                raw_line_hex=encoded.hex(),raw_value=m['value'],prefix=m['prefix'],suffix=m['suffix'])
        at+=len(encoded)
    require(at==len(raw) and len(result)==1115,'Source denominator or byte coverage differs')
    return result

def extended(r,lang,raw,actionmap):
    import re
    r=copy.deepcopy(r);t=r['raw_value'];path=f'extracted/jam/global_{lang}/strings.inf'
    r.update(source_path=path,source_sha256=sha(raw),raw_line_sha256=sha(bytes.fromhex(r['raw_line_hex'])),
        raw_value_utf16le_hex=t.encode('utf-16le').hex(),presence='present_empty' if not t else 'present_nonempty',
        explicit_segments=t.split('\\n'),nbsp_offsets=[i for i,c in enumerate(t) if c=='\xa0'],
        internal_quote_offsets=[i for i,c in enumerate(t) if c=='"'],trailing_space_count=len(t)-len(t.rstrip(' ')),
        ordered_controls=[dict(offset=m.start(),token=m[0],raw_hex=m[0].encode('utf-16le').hex(),
            action_index=actionmap.get(m[0][1:]),kind='line_break' if m[0]=='\\n' else 'scale_prefix' if m[0].startswith('<') else 'action' if m[0][1:] in actionmap else 'unresolved')
            for m in re.finditer(r'\\.|^<0\.[0-9]+>',t)])
    return r

def validate_corrected_context(context):
    q=next(x for x in context['semantic_questions'] if x['id']=='taunt_threshold')
    require(RIGHT_KEY in q['evidence_keys'],'Correct five-taunt key absent')
    require(OLD_KEY not in q['evidence_keys'],'Old erroneous five-taunt citation is rejected')
    require('Miniseries NINJA_3 explicitly requires FIVE.' in q['finding'],'Corrected finding absent')
    require('Miniseries LAM_3 explicitly requires FIVE.' not in q['finding'],'Old finding is rejected')
    rows={r['key']:r for r in context['records']}
    ninja=rows[RIGHT_KEY]['languages']['en']['raw_value'];lam=rows[OLD_KEY]['languages']['en']['raw_value']
    require('You need FIVE Taunts for a Super Attack!' in ninja,'Five-taunt exact source does not match')
    require('You have 10 lives each!' in lam and 'Every KO is supercharged!!' in lam,'LAM contrast source does not match')
    require('FIVE Taunts' not in lam,'LAM source cannot support five-taunt claim')
    require(context['correction_notice']['erratum_path']==ERRATUM,'Prominent correction binding absent')

def apply_erratum(context,erratum):
    require(sha(jb(context))==CTX_SHA,'Erratum applies only to frozen context001 bytes')
    require(erratum['supersedes']['context_sha256']==CTX_SHA,'Erratum context binding differs')
    result=copy.deepcopy(context)
    index=next(i for i,x in enumerate(result['semantic_questions']) if x['id']=='taunt_threshold')
    require(result['semantic_questions'][index]==erratum['old_question'],'Original erroneous question changed')
    result['semantic_questions'][index]=copy.deepcopy(erratum['replacement_question'])
    require(RIGHT_KEY not in {r['key'] for r in result['records']},'Supplement source is unexpectedly already present')
    result['records'].append(copy.deepcopy(erratum['supplemental_context_record']))
    result['records'].sort(key=lambda r:r['languages']['en'].get('line_offset',10**30))
    result['summary']['context_keys']=len(result['records'])
    result['correction_notice']=dict(erratum_path=ERRATUM,erratum_id=erratum['erratum_id'],
        requirement='This corrected view replaces only the taunt-threshold citation and adds its exact source. Never cite uncorrected001 for the five-taunt miniseries.',
        corrected_key=RIGHT_KEY,previous_incorrect_key=OLD_KEY,translation_changed=False)
    validate_corrected_context(result)
    return result

def build():
    inputs={}
    def read(path,pin=None):
        raw=(ROOT/path).read_bytes();h=sha(raw);require(pin is None or h==pin,'Pinned input changed: '+path);inputs[path]=h;return raw
    for path,h in PINS.items():read(path,h)
    context=json.loads(read(CTX,CTX_SHA));source=json.loads(read(SRC,SRC_SHA))
    actionpath='work/analysis/inf_escape_policy_001.json';actions=json.loads(read(actionpath))['action_index_map']
    old=next(x for x in context['semantic_questions'] if x['id']=='taunt_threshold')
    require(old['evidence_keys'][-1]==OLD_KEY,'Expected erroneous source key not found')
    require('Miniseries LAM_3 explicitly requires FIVE.' in old['finding'],'Expected erroneous statement not found')
    corrected=copy.deepcopy(old)
    corrected['evidence_keys']=[RIGHT_KEY if k==OLD_KEY else k for k in old['evidence_keys']]
    corrected['finding']=old['finding'].replace('Miniseries LAM_3 explicitly requires FIVE.','Miniseries NINJA_3 explicitly requires FIVE.')
    relevant=['IDS_INSTRUCT_COMBAT_TAUNT_TRAIN','IDS_FAIL_COMBAT_TAUNT_TRAIN','IDS_TRAIN_TAUNT_SUB','IDS_TRAIN_TAUNT_SIG_SUB',RIGHT_KEY,OLD_KEY]
    language_rows={};source_records=[]
    for lang in ['en','fr','de']:
        path=f'extracted/jam/global_{lang}/strings.inf';raw=read(path,context['input_sha256'][path]);rows=parse_records(raw,lang)
        if lang=='en':require(list(rows.values())==source['records'],'Canonical extraction differs from current exact source')
        language_rows[lang]={k:extended(rows[k],lang,raw,actions) for k in relevant}
    for k in relevant:source_records.append(dict(key=k,languages={lang:language_rows[lang][k] for lang in language_rows}))
    ninja=language_rows['en'][RIGHT_KEY];lam=language_rows['en'][OLD_KEY]
    require(ninja['raw_line_sha256']=='ec6b1b61b12cb79608ef2b0575ba0e0b9f264adf593312b89f7004928188c3cd','Ninja source row pin differs')
    require(lam['raw_line_sha256']=='e65cc56851ea0bd3aa3b6b4343fb9c754d0822f1d84bf48af0b0ceb2720a66be','Lam source row pin differs')
    erratum=dict(schema_version=1,erratum_id='combat-training-context-taunt-citation-erratum-001',
        prominent_notice='REQUIRED CORRECTION: context001 wrongly cited LAM_3 for FIVE taunts. The correct source is IDS_INSTRUCT_VAR_NINJA_3. Apply this erratum before using that context for training review or packaging.',
        scope='Source citation correction only. No training58 or combat16 authored prose is changed.',
        supersedes=dict(context_path=CTX,context_sha256=CTX_SHA,field='semantic_questions[id=taunt_threshold]',
            documentation_path='work/combat_training_context_001/combat_training_context_001.md',documentation_sha256=PINS['work/combat_training_context_001/combat_training_context_001.md']),
        old_question=old,replacement_question=corrected,supplemental_context_record=next(r for r in source_records if r['key']==RIGHT_KEY),
        exact_source_evidence=source_records,
        meaning=dict(training='Three successful taunts, as already recorded.',miniseries='NINJA_3: FIVE taunts for a Super Attack; first Super Attack kill wins.',
            contrast='LAM_3: mountain duel, ten lives each and supercharged KOs; not the five-taunt source.'),
        downstream_requirements=['Bind this erratum path and SHA beside frozen context001 in new training packages and reviews.',
            'Use apply_erratum/load_corrected_context; validate_corrected_context explicitly rejects the old citation.',
            'Retain LAM_3 source only as contrast, not as evidence for five taunts.',
            'Do not rewrite correct three-vs-five translated prose merely because this citation was wrong.',
            'Frozen context001, its MD/reproducer and combat16 package are historical and unchanged. The16 package did not copy the erroneous taunt question into its relevant semantic limits, but its source-context link must be read with this erratum for training claims.'],
        no_translation_changes=True,no_canonical_or_iso_changes=True,runtime_operations=False,
        source_bound_checks=dict(source_rows_each=1115,three_languages=True,source_row_byte_identity=True,old_context_hash=True,old_artifacts_preserved=True),
        input_sha256=inputs)
    fixed=apply_erratum(context,erratum)
    erratum['corrected_view_summary']=dict(context_keys=len(fixed['records']),requested_source_keys=fixed['summary']['requested_source_keys'],
        new_authoring_nonempty_candidates=fixed['summary']['new_authoring_nonempty_candidates'],
        affected_question_count=1,supplemental_source_records=1,corrected_question_sha256=sha(jb(corrected)))
    for path,h in inputs.items():require(sha((ROOT/path).read_bytes())==h,'Input changed during audit: '+path)
    return erratum

def load_corrected_context():
    raw=(ROOT/CTX).read_bytes();require(sha(raw)==CTX_SHA,'Frozen context changed')
    stored=json.loads((ROOT/ERRATUM).read_bytes());require(stored==build(),'Stored erratum does not reproduce')
    return apply_erratum(json.loads(raw),stored)

def outputs(d):
    doc='''# Required correction to combat/training context001

**The five-taunt miniseries source is IDS_INSTRUCT_VAR_NINJA_3, not IDS_INSTRUCT_VAR_LAM_3.**

The frozen context001 semantic question `taunt_threshold` and its MD contain the wrong citation. Bind this erratum JSON and hash prominently beside context001 in every new training review/package. The exact replacement question and full EN/FR/DE evidence are in erratum.json.

- NINJA_3: “You need FIVE Taunts for a Super Attack!” The first Super Attack kill wins.
- LAM_3: “You have 10 lives each!” and “Every KO is supercharged!!” It is the mountain duel, not the five-taunt source.
- Training still explicitly requires three successful taunts. Training58 wording needs no rewrite.

No authored Korean prose was changed. Frozen context001, its documents/scripts and the existing combat16 package remain unchanged. The16 package did not copy the incorrect taunt semantic question, but any later use of its context001 link for training must include this correction.

Downstream code can import build_erratum.py and call load_corrected_context(). This applies exactly one question replacement, adds the missing NINJA_3 source record in source order, and rejects the old citation. LAM_3 remains as a negative contrast. The corrected view has200 context keys; requested scope138 and next-candidate count58 are unchanged.

Reproduce: python -B work/combat_training_context_erratum_001/build_erratum.py --check

Tests: python -B work/combat_training_context_erratum_001/test_erratum.py

Default reads and validates only. --write creates absent outputs; --check requires exact bytes. No UI, process, emulator, input, canonical, font or ISO changes.
'''
    return {HERE/'erratum.json':jb(d),HERE/'README.md':doc.encode('utf-8')}

if __name__=='__main__':
    p=argparse.ArgumentParser();g=p.add_mutually_exclusive_group();g.add_argument('--write',action='store_true');g.add_argument('--check',action='store_true');a=p.parse_args()
    d=build();out=outputs(d)
    if a.write:
        require(not any(f.exists() for f in out),'Refusing existing outputs')
        for f,raw in out.items():f.write_bytes(raw)
    if a.check:
        for f,raw in out.items():require(f.read_bytes()==raw,'Reproduction differs: '+str(f))
    print(json.dumps(dict(corrected_key=RIGHT_KEY,previous_wrong_key=OLD_KEY,summary=d['corrected_view_summary'],
        outputs={str(f.relative_to(ROOT)):sha(raw) for f,raw in out.items()},verified=a.check),indent=2))
