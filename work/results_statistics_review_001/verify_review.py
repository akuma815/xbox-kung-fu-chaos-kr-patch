"""Independent, file-only verification of the frozen results/statistics review.

No producer imports, prose rewriting, UI, candidate INF or product-build writes.
--freeze creates immutable input pins only after the package is complete.
--write exclusively creates the report files. Default reproduces and compares.
"""
from pathlib import Path
import argparse
import copy
import hashlib
import json
import re
import struct
import sys
import capstone

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
CONTEXT = 'work/results_statistics_context_001/context.json'
AUTHORED = 'workspace/text/translation/results_statistics_authored_001.json'
SOURCE = 'workspace/text/source/global_en_strings.json'
CATALOG = 'workspace/text/reports/draft_worklist_014.json'
PACKAGE = 'work/results_statistics_package_001/'
TRACE = 'work/results_statistics_context_001/value_trace/'
REVIEW = 'work/results_statistics_review_001/'
EXPECTED_CONTEXT = 'e1e30cc85b6589d46b408dd88da0f2176ff054e7da7ac9ae59d1858493c1fdd2'
EXPECTED_AUTHORED = '882a4339e800bbd7d6a8c94f80c63612a3fa892859b7ebcc20a87e7fe0c99a51'
EXPECTED_PACKAGE = {
    'draft.json': '300be9bdcafaf1a0e84a07672a84db941ea5fe86584772c0b0eafb869a085de3',
    'context.json': 'ab071fae63b581ce794cd2bbb72277f9ab25729fb312e5ae89681de9363155ff',
    'serialize_package.py': 'aaa3c63c5cef6df5d5e6ac85cc6f186f3abf044be02f110a8822a90e84eaa406',
    'test_package.py': 'c46058439a082138557d85aae6a7b150df9f097a699ef1e4decba74dfd30614c',
    'frozen_code.json': '9200394c03a6f38c236b70b008ddceb6a37973a2fc937ef54a51a3282f22af7d',
    'README.md': '4a80aa7f037076d13dd10c566ebecc740fde76eef32240a73e44a40a65245530'
}
SOURCE_ONLY = {'IDS_PERCENTAGE', 'IDS_INSTRUCT_TITLE', 'IDS_C_RESULTS_LIFE_STAR',
               'STAT_TOTAL_TIME_STINKY', 'STAT_NUM_TIMES_STINKY'}
FALSE_FLAGS = ['human_approval', 'wording_approved', 'layout_approved',
    'presentation_approved', 'independent_review_completed', 'selected_for_build',
    'selected_for_product_build', 'selected_for_development_build',
    'selected_for_release_build', 'distribution_eligible', 'runtime_verified',
    'glyph_coverage_verified', 'layout_verified']

def require(ok, message):
    if not ok:
        raise ValueError(message)

def sha(data):
    return hashlib.sha256(data).hexdigest()

def encoded(value):
    return (json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode('utf-8')

def pairs_unique(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, 'Duplicate JSON key: ' + key)
        result[key] = value
    return result

def decode(raw):
    return json.loads(raw, object_pairs_hook=pairs_unique,
        parse_constant=lambda value: (_ for _ in ()).throw(ValueError('Nonfinite JSON: ' + value)))

def load(path):
    return decode((ROOT / path).read_bytes())

def parse_inf(raw):
    """Independent line scanner: first/last quote, without package regex/imports."""
    require(raw[:2] == b'\xff\xfe' and len(raw) % 2 == 0, 'UTF-16LE BOM/size')
    text = raw[2:].decode('utf-16le', errors='strict')
    offset = 2
    result = []
    seen = set()
    for line in text.splitlines(keepends=True):
        bb = line.encode('utf-16le')
        stripped = line.lstrip()
        if stripped and not stripped.startswith(('//', ';', '#')) and '=' in line:
            left, right = line.split('=', 1)
            key = left.strip()
            if re.fullmatch(r'[A-Za-z0-9_]+', key):
                first, last = line.find('"'), line.rfind('"')
                require(0 <= first < last, 'Missing quoted field: ' + key)
                require(not line[last + 1:].strip(), 'Unexpected suffix: ' + key)
                require(not line[line.index('=') + 1:first].strip(), 'Unexpected prefix: ' + key)
                require(key not in seen, 'Duplicate source key: ' + key)
                seen.add(key)
                result.append(dict(key=key, line_offset=offset, line_size=len(bb),
                    raw_line_hex=bb.hex(), raw_value=line[first + 1:last],
                    prefix=line[:first + 1], suffix=line[last:]))
        offset += len(bb)
    require(offset == len(raw), 'Source line partition does not cover all bytes')
    return result

def structural(text):
    segments = text.split('\\n')
    return dict(controls=re.findall(r'\\.|<[^>]*>', text),
        digits=[re.findall(r'\d+(?:\.\d+)?', s) for s in segments],
        empty_segments=[i for i, s in enumerate(segments) if not s],
        final_empty=segments[-1] == '', segment_count=len(segments),
        percents=[s.count('%') for s in segments],
        equal_signs=[s.count('=') for s in segments],
        columns=[re.findall(r' {2,}', s) for s in segments],
        quotes=[s.count('"') for s in segments],
        leading=[len(s) - len(s.lstrip(' ')) for s in segments],
        trailing=[len(s) - len(s.rstrip(' ')) for s in segments])

def validate_authoring(authored, source_rows, context):
    require(authored['context_sha256'] == EXPECTED_CONTEXT, 'Authored context binding')
    require(authored['human_approval'] is False and authored['selected_for_build'] is False,
            'Authored state escalation')
    require(len(authored['source_only_keys']) == 5 and set(authored['source_only_keys']) == SOURCE_ONLY,
            'Source-only identities')
    proposals = authored['entries']
    require(len(proposals) == 65, 'Authored65 denominator')
    require(all(set(r) == {'id', 'draft_text'} for r in proposals), 'Unexpected authored row fields')
    ids = [r['id'] for r in proposals]
    require(len(set(ids)) == 65, 'Duplicate authored ID')
    expected = {e['id'] for e in context['entries']} - {'global_en:' + k for k in SOURCE_ONLY}
    require(set(ids) == expected, 'Authored65 scope')
    source = {'global_en:' + r['key']: r for r in source_rows}
    for r in proposals:
        require(type(r['draft_text']) is str and bool(r['draft_text']), 'Empty/nonstring proposal')
        require(structural(source[r['id']]['raw_value']) == structural(r['draft_text']),
                'Protected controls/digits/columns differ: ' + r['id'])
    return {r['id']: r['draft_text'] for r in proposals}

def compose(raw, rows, values):
    chunks = []
    cursor = 0
    for row in rows:
        start, size = row['line_offset'], row['line_size']
        require(start >= cursor, 'Overlapping source rows')
        chunks.append(raw[cursor:start])
        identity = 'global_en:' + row['key']
        if identity in values:
            chunks.append((row['prefix'] + values[identity] + row['suffix']).encode('utf-16le'))
        else:
            chunks.append(raw[start:start + size])
        cursor = start + size
    chunks.append(raw[cursor:])
    return b''.join(chunks)

def check_candidate(raw, rows, proposals, candidate):
    new = parse_inf(candidate)
    require(len(new) == len(rows) == 1115, 'Candidate1115 denominator')
    untouched = 0
    for before, after in zip(rows, new):
        require(before['key'] == after['key'], 'Physical identity/order drift')
        require(before['prefix'] == after['prefix'] and before['suffix'] == after['suffix'],
                'Protected prefix/suffix drift')
        id_ = 'global_en:' + before['key']
        if id_ in proposals:
            require(after['raw_value'] == proposals[id_], 'Authored wording not exact')
        else:
            require(before['raw_line_hex'] == after['raw_line_hex'], 'Untouched row changed')
            untouched += 1
    require(untouched == 1050, 'Untouched1050 denominator')
    # Reconstruct source from candidate with original values, including every inter-row gap.
    inverse = {'global_en:' + r['key']: r['raw_value'] for r in rows}
    require(compose(candidate, new, inverse) == raw, 'Roundtrip lost non-record bytes or raw structure')
    return untouched

def validate_package(draft, package, authored, context, rows, catalog):
    require(draft['entries'] == authored['entries'], 'Package draft differs from exact authoring')
    require(draft['source_only_keys'] == authored['source_only_keys'], 'Package source-only drift')
    require(package['exact_authored_input'] == authored, 'Package authored baseline drift')
    require(package['exact_source_context'] == context, 'Package context is incomplete or changed')
    require(package['terminology_baseline']['records'] == catalog['records'], 'Catalog binding drift')
    expected = {r['id']: r['draft_text'] for r in authored['entries']}
    mapped = {'global_en:' + r['key']: (i, r) for i, r in enumerate(rows)}
    entries = package['entries']
    require(len(entries) == 65 and len({e['id'] for e in entries}) == 65, 'Package65 denominator')
    require({e['id'] for e in entries} == set(expected), 'Package65 identity')
    source_byid = {e['id']: e for e in context['entries']}
    for e in entries:
        index, row = mapped[e['id']]
        require(e['source_record'] == dict(id=e['id'], **row), 'Package protected source record')
        require(e['source_record_index'] == index, 'Package physical index')
        require(e['exact_authored_text'] == expected[e['id']], 'Package normalized prose')
        require(e['same_disc_comparison'] == source_byid[e['id']]['languages'], 'Package EN/FR/DE drift')
        require(e['routes'] == source_byid[e['id']]['routes'], 'Package consumer route drift')
        require(e['state'] == 'needs_independent_review', 'Package row state escalation')
        for flag in FALSE_FLAGS:
            require(e[flag] is False, 'Package row flag escalation: ' + flag)
    for obj in [draft, package, package['checks']]:
        for flag in FALSE_FLAGS:
            require(obj[flag] is False, 'Package root/check flag escalation: ' + flag)
    require(package['denominator']['approved_exclusions'] == 0, 'Unauthorized release exclusions')
    require(package['denominator']['catalog_changed'] is False, 'Unauthorized catalog selection')
    require(package['checks']['untouched_source_records'] == 1050, 'Package1050 claim drift')
    require(package['checks']['INF_emitted'] is False and package['checks']['ISO_emitted'] is False,
            'Package product output claim')
    return True

def verify_context(context, tables):
    count = 0
    for entry in context['entries'] + context['supporting_source_records']:
        for lang, record in entry['languages'].items():
            original = tables[lang][record['key']]
            for field in ['key', 'line_offset', 'line_size', 'raw_line_hex', 'raw_value', 'prefix', 'suffix']:
                require(record[field] == original[field], 'Context raw field: ' + record['id'] + ':' + field)
            require(record['id'] == 'global_' + lang + ':' + record['key'], 'Context stable ID')
            require(record['raw_line_sha256'] == sha(bytes.fromhex(original['raw_line_hex'])), 'Context row hash')
            require(record['raw_value_hex'] == original['raw_value'].encode('utf-16le').hex(), 'Context value bytes')
            count += 1
    require(len(context['entries']) == 70 and len(context['full_functional_screens']) == 141 and
            len(context['gameplay_source_context_units']) == 23, 'Context denominators')
    for screen in context['full_functional_screens']:
        raw = (ROOT / screen['path']).read_bytes()
        require(raw.hex() == screen['raw_hex'] and raw.decode('cp1252') == screen['text'], 'Complete FES raw identity')
        require(sha(raw) == screen['sha256'], 'FES hash')
        for tag in screen['tags']:
            b = bytes.fromhex(tag['raw_hex'])
            require(raw[tag['byte_offset']:tag['byte_offset'] + len(b)] == b, 'FES tag offsets')
    require(context['film_rating_mapping'] == {str(i): 'IDS_STORY_SCORE_' + name
        for i, name in enumerate(['ONE','TWO','THREE','FOUR','FIVE'], 1)}, 'Film rank mapping')
    require(context['closing_bonus_mapping'] == {str(i): 'CHAMP_CLOSE_' + name
        for i, name in enumerate(['MINUS_TWO','MINUS_TWO','MINUS_ONE','NONE','ONE','TWO'])}, 'Closing life mapping')
    require(context['forest_denominator_resolution']['field'] == 'StarFive' and
            context['forest_denominator_resolution']['field_offset'] == '0xc8' and
            context['forest_denominator_resolution']['value'] == 25, 'Ninja denominator proof')
    formats = {r['key']: r['format_type'] for r in context['value_semantics']['snapshot']['rows']}
    require(len(formats) == 46, 'Forty-six statistic format selectors')
    require(formats['STAT_WOODEN_MAN_PERCENTAGE'] == 0 and
            formats['STAT_SUICIDE_DEATHS'] == 0 and
            formats['STAT_NUM_TIMES_HAD_MOJO'] == 0 and
            formats['STAT_TOTAL_TIME_WITH_MOJO'] == 4 and
            formats['STAT_STAR_RATING'] == 5 and
            formats['STAT_CLOSING_STAR_RATING'] == 5, 'Count/time/rating formatter distinctions')
    for key in ['STAT_STUNTMEN_ACCURACY','STAT_NINJA_KNOCK_ACCURACY','STAT_GOLD_STOLEN',
                'STAT_NINJA_SAVE_ACCURACY','STAT_PIRANHA_HIT_ACCURACY','STAT_TAUNT_SUCCESS']:
        require(formats[key] == 2, 'Ratio formatter distinction: ' + key)
    for lang, styles in context['source_fontstyles'].items():
        actual = {}
        for style in styles:
            raw = (ROOT / style['source_path']).read_bytes()
            block = bytes.fromhex(style['raw_hex'])
            require(raw[style['byte_offset']:style['byte_offset'] + len(block)] == block, 'Style bytes')
            require(block.decode('cp1252') == style['text'], 'Style decoded text')
            actual[style['name']] = re.search(r'Font\s*\(\s*FONT\s+(\w+)\s*\)', style['text']).group(1)
        for name, font in [('STYLE_SINGLE_STAT_HEADER','FONT_ORNATE'),('STYLE_STAT_SINGLE_RESULT','FONT_ORNATE'),
                ('STYLE_MULTI_STAT_HEADER','FONT_SIMPLE'),('STYLE_STAT_RESULT','FONT_SIMPLE'),('STYLE_STATISTIC','FONT_NUMBER')]:
            require(actual[name] == font, 'Distinct label/value font path')
    for lang in ('en','fr','de'):
        for ending, value in [('finalresultswin','GAME_WIN'),('finalresultsfail','GAME_FAIL'),
                              ('resultswin','LEVEL_WIN'),('resultsfail','LEVEL_FAIL')]:
            text = (ROOT / f'extracted/jam/front_end_{lang}/variety{ending}.fes').read_bytes().decode('cp1252')
            require(re.search(r'<VRESULT\s+[^>]*type="' + value + '"', text), 'Original VRESULT attribute')
    return count

def verify_instruction_evidence(context):
    raw = (ROOT / 'extracted/disc/default.xbe').read_bytes()
    base = struct.unpack_from('<I', raw, 0x104)[0]
    nsections, table = struct.unpack_from('<II', raw, 0x11c)
    sections = [struct.unpack_from('<9I', raw, table - base + 56*i) for i in range(nsections)]
    def readva(va, size):
        found = [s for s in sections if s[1] <= va and va + size <= s[1] + s[4]]
        require(len(found) == 1 and size > 0, 'Unmapped XBE evidence range')
        s = found[0]
        offset = s[3] + va - s[1]
        return raw[offset:offset+size], offset
    decoder = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_32)
    count = 0
    for r in context['bounded_disassembly']:
        data = bytes.fromhex(r['raw_hex']); va = int(r['va'],16)
        actual, offset = readva(va,len(data))
        require(actual == data and offset == r['file_offset'] and sha(data) == r['sha256'], 'Context XBE bytes')
        decoded = list(decoder.disasm(data,va))
        require(sum(i.size for i in decoded) == len(data), 'Gap/split in context instruction span')
        require([dict(va=hex(i.address),raw_hex=i.bytes.hex(),mnemonic=i.mnemonic,operands=i.op_str)
                 for i in decoded] == r['instructions'], 'Context disassembly drift')
        count += 1
    for path in ['report.json', 'adjunct_001.json']:
        report = load(TRACE + path)
        for name, r in report['evidence'].items():
            data = bytes.fromhex(r['bytes']); va = int(r['start'],16)
            require(va + len(data) == int(r['end_exclusive'],16), 'Trace evidence end')
            actual, offset = readva(va,len(data)); require(actual == data, 'Trace source bytes')
            decoded = list(decoder.disasm(data,va))
            require(sum(i.size for i in decoded) == len(data), 'Gap/split in trace instruction span')
            # Frozen trace representation deliberately includes the separator after
            # zero-operand mnemonics; this compares that exact representation.
            require([dict(va=hex(i.address),bytes=i.bytes.hex(),asm=i.mnemonic + ' ' + i.op_str)
                     for i in decoded] == r['instructions'], 'Trace disassembly drift: ' + name)
            count += 1
    return count

def freeze():
    require(not (HERE/'pins.json').exists(), 'Refusing to overwrite pins')
    require(sha((ROOT/CONTEXT).read_bytes()) == EXPECTED_CONTEXT, 'Context baseline drift')
    require(sha((ROOT/AUTHORED).read_bytes()) == EXPECTED_AUTHORED, 'Authored baseline drift')
    for path, expected in EXPECTED_PACKAGE.items():
        require(sha((ROOT/PACKAGE/path).read_bytes()) == expected, 'Delivered final package drift: ' + path)
    context = load(CONTEXT)
    paths = set(context['inputs'])
    paths.update([CONTEXT, AUTHORED, SOURCE, CATALOG,
        'workspace/text/translation/settings_control_authored_003.json',
        'workspace/text/translation/remaining_rewards_authored_002.json',
        REVIEW+'semantic_review.json', REVIEW+'verify_review.py'])
    paths.update(TRACE+x for x in ['report.json','report.md','adjunct_001.json','adjunct_001.md','value_context.json'])
    paths.update(PACKAGE+x for x in ['draft.json','context.json','README.md','serialize_package.py','test_package.py','frozen_code.json'])
    pins = {}
    for path in sorted(paths):
        bb = (ROOT/path).read_bytes()
        if path in context['inputs']:
            require(sha(bb) == context['inputs'][path]['sha256'], 'Context input drift: ' + path)
        pins[path] = dict(size=len(bb),sha256=sha(bb))
    preservation = {}
    paths = [ROOT/'README.md', ROOT/'docs/STATUS.md']
    paths.extend(p for p in (ROOT/'workspace/font').rglob('*') if p.is_file())
    paths.extend(p for p in (ROOT/'extracted/jam').rglob('fe_font*') if p.is_file())
    paths.extend(p for p in (ROOT/'build').rglob('*') if p.is_file() and ('font' in p.name.lower() or p.suffix.lower()=='.iso'))
    paths.extend(p for p in (ROOT/'original').rglob('*.iso') if p.is_file())
    for path in sorted(set(paths)):
        stat = path.stat()
        row = dict(size=stat.st_size,mtime_ns=stat.st_mtime_ns)
        if path.suffix.lower() != '.iso': row['sha256'] = sha(path.read_bytes())
        else: row['full_hash_checked'] = False
        preservation[path.relative_to(ROOT).as_posix()] = row
    payload = dict(schema_version=1,inputs=pins,preservation=preservation,
        iso_limit='ISO size/mtime and declared source objects slice only; whole ISO hashes are not freshly recomputed.',
        python=sys.version.split()[0],capstone=capstone.__version__)
    with (HERE/'pins.json').open('xb') as f: f.write(encoded(payload))

def verify_pins(pins, preservation=False):
    for path, expected in pins['inputs'].items():
        bb = (ROOT/path).read_bytes()
        require(len(bb) == expected['size'] and sha(bb) == expected['sha256'], 'Immutable input drift: ' + path)
    if preservation:
        for path, expected in pins['preservation'].items():
            p = ROOT/path; st=p.stat()
            require(st.st_size == expected['size'] and st.st_mtime_ns == expected['mtime_ns'], 'Preservation metadata drift: '+path)
            if 'sha256' in expected: require(sha(p.read_bytes()) == expected['sha256'], 'Preservation content drift: '+path)

def main(write=False):
    pins = load(REVIEW+'pins.json'); verify_pins(pins,True)
    context=load(CONTEXT); authored=load(AUTHORED); baseline=load(SOURCE); catalog=load(CATALOG)
    tables = {}; counts = {}
    for lang in ['en','fr','de']:
        rows = parse_inf((ROOT/f'extracted/jam/global_{lang}/strings.inf').read_bytes())
        counts[lang] = len(rows); tables[lang] = {r['key']:r for r in rows}
        require(len(rows) == 1115, 'Complete language source denominator')
    rows=list(tables['en'].values())
    require([dict(id='global_en:'+r['key'],**r) for r in rows] == baseline['records'], 'All1115 protected source rows')
    proposals=validate_authoring(authored,rows,context)
    for path,expected in [(CATALOG,753),('workspace/text/translation/settings_control_authored_003.json',53),
                          ('workspace/text/translation/remaining_rewards_authored_002.json',93)]:
        other=load(path); items=other.get('records',other.get('entries'))
        ids={r['id'] for r in items}
        require(len(items)==len(ids)==expected and not ids.intersection(proposals), 'Disjoint source populations')
    raw=(ROOT/'extracted/jam/global_en/strings.inf').read_bytes()
    require(compose(raw,rows,{})==raw,'All1115 no-op byte identity')
    candidate=compose(raw,rows,proposals)
    untouched=check_candidate(raw,rows,proposals,candidate)
    contextual=verify_context(context,tables)
    instruction_ranges=verify_instruction_evidence(context)
    for disc in context['source_disc_slices']:
        path=ROOT/disc['path']; require(path.stat().st_size==disc['file_size'],'Disc size')
        with path.open('rb') as f: f.seek(disc['offset']); bb=f.read(disc['size'])
        require(sha(bb)==disc['sha256'],'Source objects disc slice')
        block=context['forest_denominator_resolution']['source_configuration'];expected=bytes.fromhex(block['raw_hex'])
        require(bb[block['byte_offset']:block['byte_offset']+len(expected)]==expected,'Hard template source block')
    draft=load(PACKAGE+'draft.json'); package=load(PACKAGE+'context.json')
    validate_package(draft,package,authored,context,rows,catalog)
    require(package['checks']['simulation_sha256']==sha(candidate) and
            package['checks']['simulation_size']==len(candidate),'Independent candidate differs from package')
    review=load(REVIEW+'semantic_review.json')
    require(len(review['entries'])==65 and {r['id'] for r in review['entries']}==set(proposals),'Review65 identity')
    for r in review['entries']:
        require(r['draft_text']==proposals[r['id']] and r['draft_text_utf8_sha256']==sha(r['draft_text'].encode()),'Reviewed wording drift')
        require(r['source_text']==tables['en'][r['id'].split(':',1)[1]]['raw_value'],'Reviewed source drift')
    tests=[]
    def reject(name, operation):
        try: operation()
        except (ValueError,KeyError,UnicodeError): tests.append(dict(name=name,result='REJECTED_AS_EXPECTED'))
        else: raise ValueError('Invalid fixture accepted: '+name)
    def mutate_author(name, change):
        obj=copy.deepcopy(authored);change(obj)
        reject(name,lambda:validate_authoring(obj,rows,context))
    mutate_author('missing_authored_row',lambda x:x['entries'].pop())
    mutate_author('duplicate_authored_id',lambda x:x['entries'][0].update(id=x['entries'][1]['id']))
    mutate_author('source_only_selected',lambda x:x['entries'][0].update(id='global_en:IDS_PERCENTAGE'))
    mutate_author('unauthorized_author_approval',lambda x:x.update(human_approval=True))
    mutate_author('unknown_author_field',lambda x:x['entries'][0].update(translation='x'))
    def edit(key,old,new):
        return lambda x:next(r for r in x['entries'] if r['id']=='global_en:'+key).update(draft_text=
            next(r for r in x['entries'] if r['id']=='global_en:'+key)['draft_text'].replace(old,new,1))
    for name,key,old,new in [
        ('championship_rank_digit','IDS_CHAMP_INTRO','1위 = 5점','1위 = 4점'),
        ('championship_column_spaces','IDS_CHAMP_INTRO','       ','      '),
        ('championship_equals_sign','IDS_CHAMP_INTRO',' = ',' : '),
        ('championship_blank_row','IDS_CHAMP_INTRO','\\n\\n','\\n'),
        ('missing_literal_percent','STAT_NINJA_KNOCK_ACCURACY','%',''),
        ('star_denominator_changed','IDS_STARS_OUT_OF','5.0','5.1')]:
        mutate_author(name,edit(key,old,new))
    def drop_terminal(x):
        r=next(r for r in x['entries'] if r['id']=='global_en:NC_TRAINING_FAILURE');r['draft_text']=r['draft_text'][:-2]
    mutate_author('fallback_terminal_blank_removed',drop_terminal)
    duplicate=raw+bytes.fromhex(rows[0]['raw_line_hex'])
    reject('duplicate_source_key',lambda:parse_inf(duplicate))
    corrupted=bytearray(candidate); unselected=next(r for r in parse_inf(candidate) if 'global_en:'+r['key'] not in proposals)
    start=unselected['line_offset']+len(unselected['prefix'].encode('utf-16le'));corrupted[start]^=1
    reject('untouched_raw_row_changed',lambda:check_candidate(raw,rows,proposals,bytes(corrupted)))
    def mutate_package(name,change):
        obj=copy.deepcopy(package);change(obj)
        reject(name,lambda:validate_package(draft,obj,authored,context,rows,catalog))
    mutate_package('protected_source_offset_changed',lambda x:x['entries'][0]['source_record'].update(line_offset=0))
    mutate_package('package_prose_normalized',lambda x:x['entries'][0].update(exact_authored_text='x'))
    mutate_package('package_context_removed',lambda x:x['exact_source_context']['full_functional_screens'].pop())
    mutate_package('package_runtime_overclaim',lambda x:x.update(runtime_verified=True))
    mutate_package('source_only_release_exclusion',lambda x:x['denominator'].update(approved_exclusions=5))
    def mutate_context(name,change):
        obj=copy.deepcopy(context);change(obj)
        reject(name,lambda:verify_context(obj,tables))
    mutate_context('source_offset_drift',lambda x:x['entries'][0]['languages']['en'].update(line_offset=0))
    mutate_context('closing_zero_stars_wrong_label',lambda x:x['closing_bonus_mapping'].update({'0':'CHAMP_CLOSE_NONE'}))
    mutate_context('invented_ninja_attempt_denominator',lambda x:x['forest_denominator_resolution'].update(field='Attempts'))
    mutate_context('wooden_men_wrong_ratio_type',lambda x:next(r for r in x['value_semantics']['snapshot']['rows']
        if r['key']=='STAT_WOODEN_MAN_PERCENTAGE').update(format_type=2))
    badpins=copy.deepcopy(pins);badpins['inputs']['extracted/jam/global_en/strings.inf']['sha256']='0'*64
    reject('immutable_source_hash_drift',lambda:verify_pins(badpins))
    reject('duplicate_json_key',lambda:decode(b'{"x":1,"x":2}'))
    reject('nonfinite_json',lambda:decode(b'{"x":NaN}'))
    verify_pins(pins,True)
    result=dict(schema_version=1,status='PASS_STATIC_REVIEW_NOT_APPROVAL',
        source_row_counts=counts,source_protected_rows_checked=1115,
        context_target_records=70,individually_reviewed_authored_records=65,source_only_records=5,
        context_multilingual_record_instances_checked=contextual,complete_FES_raw_files_checked=141,
        source_gameplay_units=23,independently_redecoded_bounded_instruction_ranges=instruction_ranges,
        exact_noop_roundtrip=True,untouched_source_rows=untouched,
        candidate_memory_only=True,candidate_size=len(candidate),candidate_sha256=sha(candidate),
        controls=sum(len(structural(t)['controls']) for t in proposals.values()),
        literal_percent_glyphs=sum(t.count('%') for t in proposals.values()),
        champion_structure=structural(proposals['global_en:IDS_CHAMP_INTRO']),
        fallback_structure=structural(proposals['global_en:NC_TRAINING_FAILURE']),
        rating_composition_example='3.0 '+proposals['global_en:IDS_STARS_OUT_OF'],
        negative_checks=tests,negative_check_count=len(tests),mutations_in_memory_only=True,
        confirmed_semantic_errors=review['confirmed_semantic_errors'],human_decisions=len(review['human_decisions']),
        pins_sha256=sha((HERE/'pins.json').read_bytes()),
        package_draft_sha256=sha((ROOT/PACKAGE/'draft.json').read_bytes()),
        package_context_sha256=sha((ROOT/PACKAGE/'context.json').read_bytes()),
        semantic_review_sha256=sha((HERE/'semantic_review.json').read_bytes()),
        verifier_sha256=sha(Path(__file__).read_bytes()),producer_imported=False,
        source_canonical_catalog_fonts_preserved=True,live_README_STATUS_preserved=True,
        ISO_preservation='No writes; size/mtime and declared source objects slice checked. Full ISO hashing not repeated.',
        wording_changed=False,human_approved=False,distribution_eligible=False,selected_for_build=False,
        glyph_coverage_verified=False,layout_verified=False,runtime_verified=False,
        limitation='Static source/package checks and independent semantic review do not establish human approval, actual Korean display, gameplay execution, or full-playthrough readiness.')
    lines=['# Results/statistics independent review 001','',
        '65 exact authored proposals reviewed. No confirmed semantic mistranslation was identified; 10 human decision groups remain open. Review is not wording, layout or release approval.','',
        '## Static verification','',
        '- Reparsed all 1,115 EN, 1,115 FR and 1,115 DE records independently. All 1,115 English protected records match the extraction baseline.',
        '- Exact 1,115-row no-op roundtrip. Memory-only proposed text reparses to 1,115 rows with exactly 1,050 untouched raw lines and all non-record bytes preserved.',
        '- 70 target records, 65 proposals, 5 source-only rows. New proposals are disjoint from catalog014 753, pending settings 53 and pending rewards 93. No catalog was changed.',
        f'- Verified {contextual} multilingual context-record instances, complete raw identity of 141 FES files and {instruction_ranges} bounded XBE instruction ranges. The source context contains 23 gameplay units.',
        f'- {len(tests)} in-memory negative checks reject source/protected structure, scope, formula, terminal-blank, approval, release-exclusion and package drift.',
        '- Championship keeps 4 actors/6 sets, 11 logical segments, exact 5/3/1 and 3/1 point columns with seven-space separators, and the second-scene solo winner gaining lives for the third scene.',
        '- NC fallback retains four text segments and its terminal blank segment. Six literal percentage label glyphs remain; IDS_PERCENTAGE stays source-only and separate from generic stat formatting.',
        '- SINGLESTAT label28/value30 are separate ORNATE objects. MULTISTAT label29/value27 are separate SIMPLE objects. Neither numeric route is inferred to be FONT_NUMBER.',
        '- Wooden Men remains an integer label; Nasty Deaths is not intentional suicide; Life Up retains current terminology; closing negative/zero/positive life labels and appended 5.0 rating phrase retain their distinctions.',
        '- Original final VRESULT GAME_* versus LEVEL_* mismatch remains unmodified and unresolved. No runtime path is claimed.',
        '- Source, canonical translations, catalog, fonts, ISO and live README/STATUS received no writes. ISO checks are size/mtime plus the declared source objects slice, not fresh whole-disc hashing.','',
        '## Human decisions','']
    for h in review['human_decisions']:
        lines += ['### '+h['id']+' '+h['topic'],'',h['evidence'],'']
        lines += ['- '+x for x in h['options']]+['']
    lines += ['## Individual review records','']
    for r in review['entries']:
        lines += ['### '+r['id'],'','Source: '+r['source_text'],'','Draft (unchanged): '+r['draft_text'],'',r['semantic_review'],'']
    lines += ['## Reproduce','',
        'From the project root: python -B work/results_statistics_review_001/verify_review.py',
        'The verifier reads immutable pins, never imports the serializer, and compares both report outputs byte-for-byte. --write creates absent reports exclusively. --freeze creates pins only once after package outputs exist.',
        'semantic_review.json contains authored reviewer judgments. Replay verifies their evidence/wording binding and report reproduction; it does not mechanically re-decide semantic fitness.',
        'Capstone '+pins['capstone']+'; Python '+pins['python']+'. No UI, emulator, input, focus, app/process management, settings or save operations.','']
    outputs={'verification.json':encoded(result),'review_report.md':'\n'.join(lines).encode('utf-8')}
    for name, data in outputs.items():
        if write:
            require(not (HERE/name).exists(),'Refusing report overwrite: '+name)
        else: require((HERE/name).read_bytes()==data,'Reproduction mismatch: '+name)
    if write:
        for name,data in outputs.items():
            with (HERE/name).open('xb') as f:f.write(data)
            require((HERE/name).read_bytes()==data,'Final report readback')
    print(json.dumps({k:result[k] for k in ['status','individually_reviewed_authored_records','untouched_source_rows',
        'negative_check_count','candidate_sha256','package_draft_sha256','package_context_sha256','confirmed_semantic_errors']},indent=2))

if __name__=='__main__':
    ap=argparse.ArgumentParser();g=ap.add_mutually_exclusive_group();g.add_argument('--freeze',action='store_true');g.add_argument('--write',action='store_true');args=ap.parse_args()
    if args.freeze:freeze();print('Immutable review input pins created.')
    else:main(args.write)
