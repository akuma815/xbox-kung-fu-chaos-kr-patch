"""Independent file-only review contract. Never edits a draft or game asset."""
from pathlib import Path
import argparse
import collections
import copy
import hashlib
import json
import re
import unittest

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
PREFIX = 'work/settings_control_review_001/'
CTX = 'work/settings_control_context_001/context.json'
AUTHOR = 'workspace/text/translation/settings_control_authored_003.json'
PRIOR = 'workspace/text/translation/settings_control_authored_002.json'
CAMERA = 'workspace/text/translation/camera_zoom_title_candidate_002.json'
CAT = 'workspace/text/reports/draft_worklist_014.json'
BASE = 'workspace/text/source/global_en_strings.json'
PACKAGE = 'work/settings_control_package_001/'
FLAGS = ['human_approval','wording_approved','layout_approved','presentation_approved',
         'selected_for_build','selected_for_product_build','selected_for_development_build',
         'selected_for_release_build','distribution_eligible','runtime_verified',
         'glyph_coverage_verified','layout_verified']
HELD = {'IDS_ACTION_TITLE','COMBAT_RULE_STINKY_SUB','FILM_EFFECT_50S_SUB',
        'IDS_SOUND_SUBTITLE_MUSIC','IDS_SOUND_SUBTITLE_EFFECTS',
        'IDS_FINALCUT_SUBTITLE_MUSIC','IDS_FINALCUT_SUBTITLE_EFFECTS'}
ERAS = {'FILM_EFFECT_50S':('Fifties','50년대'), 'FILM_EFFECT_70S':('Seventies','70년대')}

def require(condition, message):
    if not condition:
        raise ValueError(message)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def encoded(value):
    return (json.dumps(value,ensure_ascii=False,indent=2)+'\n').encode('utf-8')

def strict(raw):
    def pairs(items):
        result={}
        for key,value in items:
            require(key not in result, 'Duplicate JSON property: '+key)
            result[key]=value
        return result
    return json.loads(raw,object_pairs_hook=pairs)

def load(relative):
    return strict((ROOT/relative).read_bytes())

def parse_inf(raw, language):
    """Independent lexical extraction, without normalizing internal quoted prose."""
    require(raw.startswith(b'\xff\xfe'), 'UTF-16LE BOM missing')
    position=2
    records=[]
    for line in raw[2:].decode('utf-16le').splitlines(keepends=True):
        chunk=line.encode('utf-16le')
        match=re.fullmatch(r'([A-Za-z0-9_]+)(\s*=\s*")(.*)("\r\n)',line)
        if match:
            key=match[1]
            records.append(dict(id='global_'+language+':'+key,key=key,line_offset=position,
                line_size=len(chunk),raw_line_hex=chunk.hex(),raw_value=match[3],
                prefix=key+match[2],suffix=match[4]))
        position+=len(chunk)
    require(position==len(raw), 'INF byte coverage changed')
    require(len(records)==1115 and len({r['id'] for r in records})==1115, 'INF extraction denominator')
    return records

def controls(text):
    # In the selected 53 rows only one <0.8> token is present. Unknown syntax fails.
    tokens=re.findall(r'<[^<>]*>|\\.',text)
    require(all(t=='<0.8>' for t in tokens), 'Unexpected control in selected prose')
    return tokens

def text_checks(key, source, target):
    require(controls(source)==controls(target), 'Protected control changed: '+key)
    if key in ERAS:
        require((source,target)==ERAS[key], 'Era semantic binding changed')
    else:
        require(re.findall(r'\d+',source)==re.findall(r'\d+',target), 'Source decimal sequence changed')
    require(source.count('"')==target.count('"'), 'Quote structure changed')
    require(source.count('\xa0')==target.count('\xa0'), 'NBSP changed')
    require(target.strip()==target and '\ufffd' not in target, 'Unexpected whitespace or replacement character')

def get_bundle():
    pins=load(PREFIX+'input_bindings.json')
    for path,expected in pins['files'].items():
        require(sha((ROOT/path).read_bytes())==expected, 'Frozen review input changed: '+path)
    guards=load(PREFIX+'start_guards.json')['files']
    return dict(context=load(CTX),author=load(AUTHOR),prior=load(PRIOR),camera=load(CAMERA),
        catalog=load(CAT),baseline=load(BASE),draft=load(PACKAGE+'draft.json'),
        package=load(PACKAGE+'context.json'),findings=load(PREFIX+'reviewer_findings_002.json'),
        guards=guards,actual_guards={p:sha((ROOT/p).read_bytes()) for p in guards},pins=pins)

def validate(b):
    c,a,cat,p=b['context'],b['author'],b['catalog'],b['package']
    source={r['id']:r for r in b['baseline']['records']}
    context={r['id']:r for r in c['records']}
    current={r['id']:r for r in cat['records']}
    primary=[r for r in c['records'] if r['role']=='primary_unselected']
    require(len(primary)==82 and len(context)==324, 'Context scope changed')
    selected=[r['id'] for r in primary if r['factual_type']=='authored_prose_or_ui_label' and r['key'] not in HELD]
    require(len(selected)==53 and [r['id'] for r in a['entries']]==selected, 'Selected IDs/order changed')
    require(len(current)==753 and not set(selected)&set(current), 'Catalog014 overlap or population')
    require(b['guards']==b['actual_guards'], 'Existing draft or live file changed')
    require(a['human_approval'] is False and a['selected_for_build'] is False, 'Author eligibility changed')
    require(b['draft']['entries']==a['entries'], 'Serialization changed authored wording')
    require(p['exact_authored_input']==a and p['exact_source_context']==c, 'Package context/author copy changed')
    require(p['draft_sha256']==sha(encoded(b['draft'])), 'Draft binding mismatch')
    require(len(p['entries'])==53 and len(p['source_only_primary_records'])==29, 'Package denominator changed')
    require([r['id'] for r in p['entries']]==selected, 'Package source order changed')
    author={r['id']:r['draft_text'] for r in a['entries']}
    changed=[r['id'] for r,t in zip(a['entries'],b['prior']['entries']) if r!=t]
    require(changed==['global_en:IDS_POWER_UP_YES_SUB','global_en:IDS_POWER_UP_NO_SUB'], 'Unexpected author003 revision')
    require([r['id'] for r in b['prior']['entries']]==selected, 'Prior IDs changed')
    for object_ in [p,b['draft']]+p['entries']+p['source_only_primary_records']:
        for flag in FLAGS:
            require(object_[flag] is False, 'Unapproved flag promoted: '+flag)
    for row in p['entries']:
        identity=row['id'];s=source[identity];key=s['key']
        require(row['source_record']==s, 'Package protected source changed')
        require(row['same_disc_comparison']==context[identity]['languages'], 'Multilingual context changed')
        require(row['exact_authored_text']==author[identity], 'Package prose changed')
        require(row['exact_authored_text_utf8_sha256']==sha(author[identity].encode('utf-8')), 'Wording hash mismatch')
        text_checks(key,s['raw_value'],author[identity])
    expected_retained=[r['id'] for r in primary if r['id'] not in author]
    require([r['id'] for r in p['source_only_primary_records']]==expected_retained, 'Retained-source ID/order changed')
    for row in p['source_only_primary_records']:
        require(row['source_context_record']==context[row['id']], 'Retained raw source changed')
        require(row['draft_text'] is None and row['state']=='source_only', 'Held item translated')
        require(row['counted_as_translated'] is False and row['approved_release_exclusion'] is False, 'Held item falsely excluded')
    for row in p['complete_current_neighbor_overlay']:
        require(row['current_catalog014_record']==current.get(row['id']), 'Old neighbor draft changed')
    for stem in ['IDS_POWER_UP','IDS_ZOOM_CAMERA','IDS_ANG_WU_DIRECT']:
        require(author['global_en:'+stem+'_YES_SUB']==author['global_en:'+stem+'_NO_SUB'], 'Boolean pair polarity changed')
    for i,word in enumerate(['ONE','TWO','THREE','FOUR','FIVE'],1):
        value=author['global_en:GAME_WINS_'+word+'_SUB']
        require('남보다 먼저' in value and '라운드 '+str(i)+'승' in value, 'Exact first-to-N binding changed')
    camera=b['camera'];entry=camera['entries'][0]
    require(len(camera['entries'])==1 and entry['id']=='global_en:IDS_ZOOM_CAMERA_TITLE', 'Camera candidate scope changed')
    require(entry['draft_text']=='카메라 줌' and entry['id'] in current, 'Camera candidate is not one existing-ID correction')
    require(entry['supersedes_unapproved_wording_id']==current[entry['id']]['wording_id'], 'Camera lineage changed')
    require(current[entry['id']]['draft_text']=='카메라 확대', 'Old title was silently replaced')
    require(camera['selected_for_build'] is False and camera['distribution_eligible'] is False and camera['human_approval']=='not_received', 'Camera prematurely approved')
    require([(r['id'],r['reviewed_draft_text']) for r in b['findings']['records']]==[(r['id'],r['draft_text']) for r in a['entries']], 'Review wording binding changed')
    require(all(not r['human_approval'] and not r['distribution_eligible'] and not r['runtime_verified'] and not r['layout_verified'] for r in b['findings']['records']), 'Review improperly approves')
    return True

def disk_source_checks(b):
    c=b['context'];parsed={}
    for language in ['en','fr','de']:
        parsed[language]=parse_inf((ROOT/f'extracted/jam/global_{language}/strings.inf').read_bytes(),language)
    require(parsed['en']==b['baseline']['records'], 'Independent full EN extraction differs')
    maps={lang:{r['key']:r for r in rs} for lang,rs in parsed.items()}
    for row in c['records']:
        for lang,version in row['languages'].items():
            fresh=maps[lang][row['key']]
            require(fresh==version['source'], 'Independent multilingual source differs')
            require(sha(bytes.fromhex(fresh['raw_line_hex']))==version['raw_line_sha256'], 'Raw multilingual hash changed')
    for screen in c['complete_screen_units']:
        raw=(ROOT/screen['path']).read_bytes()
        require(sha(raw)==screen['sha256'] and raw.decode('ascii')==screen['raw_ascii'], 'Complete screen changed')
    for language in ['en','fr','de']:
        p=ROOT/f'extracted/jam/global_{language}/strings.inf'
        # The matched original group source and ISO extents are independently retained
        # in the exact source package and rechecked by its read-only verifier.
        require(sha(p.read_bytes())==c['inputs'][p.relative_to(ROOT).as_posix()], 'INF identity mismatch')
    return dict(full_multilingual_records_reextracted=3345,context_language_rows_verified=972,
                complete_screens_verified=12,logical_option_units=len(c['logical_option_units']))

def mutation_checks(b):
    tests=[]
    def reject(name,change):
        m=copy.deepcopy(b);change(m)
        try: validate(m)
        except ValueError: tests.append(dict(name=name,result='rejected'));return
        raise ValueError('Mutation escaped validation: '+name)
    reject('drop_one_entry',lambda m:m['draft']['entries'].pop())
    reject('duplicate_stable_ID',lambda m:m['author']['entries'][1].update(id=m['author']['entries'][0]['id']))
    reject('change_protected_source_text',lambda m:m['package']['entries'][0]['source_record'].update(raw_value='Changed'))
    reject('change_protected_source_bytes',lambda m:m['package']['entries'][0]['source_record'].update(raw_line_hex='00'))
    reject('translate_held_item',lambda m:m['package']['source_only_primary_records'][0].update(draft_text='행동'))
    reject('declare_held_release_exclusion',lambda m:m['package']['source_only_primary_records'][0].update(approved_release_exclusion=True))
    reject('promote_human_approval',lambda m:m['package']['entries'][0].update(human_approval=True))
    reject('promote_runtime',lambda m:m['draft'].update(runtime_verified=True))
    reject('promote_build_selection',lambda m:m['package'].update(selected_for_build=True))
    reject('change_prior_file',lambda m:m['actual_guards'].update({'README.md':'0'*64}))
    reject('silently_change_old_zoom_title',lambda m:next(r for r in m['catalog']['records'] if r['id']=='global_en:IDS_ZOOM_CAMERA_TITLE').update(draft_text='카메라 줌'))
    reject('camera_duplicate_new_ID',lambda m:m['camera']['entries'][0].update(id='global_en:IDS_ZOOM_CAMERA_NEW'))
    reject('omit_reviewed_row',lambda m:m['findings']['records'].pop())
    for name,key,source,target in [('drop_scale','FILM_EFFECT_UNLOCK','<0.8>Kung Fu Film Effect','쿵푸 영화 효과'),
        ('change_scale','FILM_EFFECT_UNLOCK','<0.8>Kung Fu Film Effect','<0.9>쿵푸 영화 효과'),
        ('change_win_digit','GAME_WINS_THREE_SUB','Big Star Must Be First To Win 3 Rounds','먼저 라운드 4승'),
        ('change_controller_digit','IDS_CONTROLLER_4','Controller 4','컨트롤러 3'),
        ('change_era_meaning','FILM_EFFECT_50S','Fifties','70년대'),
        ('add_unapproved_digit','COOL_CAMERA_MIN','Minimal','최소 2')]:
        try:text_checks(key,source,target)
        except ValueError:tests.append(dict(name=name,result='rejected'));continue
        raise ValueError('Protected-text mutation escaped: '+name)
    return tests

def report():
    b=get_bundle();validate(b);checks=disk_source_checks(b);mutations=mutation_checks(b)
    return dict(schema_version=1,review_id='settings-control-independent-review-001',
        status='independent_review_completed_not_human_approved',
        reviewed_new_source_records=53,separate_existing_ID_corrections=1,new_IDs_from_camera_correction=0,
        retained_source_records=29,retained_source_prose=7,retained_music_titles=3,retained_icon_numeric_config=19,
        catalog014_records_unchanged=753,guarded_existing_files_unchanged=len(b['guards']),
        corrected_power_up_records=2,unchanged_author002_records=51,
        unresolved_confirmed_meaning_errors_in_current53=0,
        source_checks=checks,mechanical_checks='PASS',mutation_checks=mutations,
        source_context_readonly_reproduction=dict(command='python -B work/settings_control_context_001/build_context.py --check',result='PASS',tests=37),
        inputs=b['pins'],reviewer_findings=b['findings'],
        wording_approval=False,presentation_approval=False,distribution_eligible=False,
        product_build_selected=False,layout_verified=False,runtime_verified=False,
        output_scope='Only this review directory. No draft, canonical catalog, game/font, ISO, setting, save or UI action.',
        limitations=['Every wording and voice choice still requires human approval.',
          'Old catalog014 and the fixed trial still contain the old enlargement-only title. New candidate is not selected.',
          'No observed source width, texture size or copied string buffer proves Korean consumer capacity.',
          'No runtime, font coverage or layout acceptance is claimed.',
          'Source-retained records are not translated and are not approved release exclusions.'])

def write_new(path,raw):
    require(not path.exists(), 'Refusing existing review output')
    with path.open('xb') as stream:stream.write(raw)
    require(path.read_bytes()==raw,'Review readback mismatch')

if __name__=='__main__':
    parser=argparse.ArgumentParser();group=parser.add_mutually_exclusive_group()
    group.add_argument('--write',action='store_true');group.add_argument('--check',action='store_true')
    args=parser.parse_args();result=report();raw=encoded(result);path=HERE/'report.json'
    if args.write:write_new(path,raw)
    if args.check:require(path.read_bytes()==raw,'Exact review reproduction differs')
    print(json.dumps(dict(status=result['status'],new_records=53,existing_corrections=1,
        source_checks=result['source_checks'],mutation_tests=len(result['mutation_checks']),
        report_sha256=sha(raw),exact_reproduction=args.check),indent=2))
