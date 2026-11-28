"""Create-only, source-bound serialization of exact parent-authored settings drafts.

This program never writes game assets. Its only prose operation is exact copying.
The two decade number-word conversions are ID-specific authored decisions, not
a generic numeric relaxation. Run with -B to avoid interpreter cache files.
"""
from pathlib import Path
import argparse
import collections
import copy
import hashlib
import importlib.util
import io
import json
import re
import struct
import sys
import unittest

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[2]
REL = 'work/settings_control_package_001/'
HERE = ROOT / REL
AUTH = 'workspace/text/translation/settings_control_authored_003.json'
PRIOR_AUTH = 'workspace/text/translation/settings_control_authored_002.json'
ORIGINAL_AUTH = 'workspace/text/translation/settings_control_authored_001.json'
CTX = 'work/settings_control_context_001/context.json'
CTX_VERIFY = 'work/settings_control_context_001/verification.json'
SOURCE = 'workspace/text/source/global_en_strings.json'
CAT = 'workspace/text/reports/draft_worklist_014.json'
CAT_HELPER = 'workspace/scripts/draft_checkpoint_006.py'
ERR = 'work/combat_training_context_erratum_001/erratum.json'
XBE = 'extracted/disc/default.xbe'
ISO = 'original/Kung Fu Chaos (USA, Asia) (En,Fr,De).iso'
HELPERS = ['workspace/scripts/preflight_draft_text_001.py',
           'workspace/scripts/prepare_translation_context.py']
CODE = [REL + n for n in ['serialize_package.py', 'test_package.py', 'README.md']] + HELPERS
FLAGS = dict.fromkeys(['human_approval', 'wording_approved', 'layout_approved',
    'presentation_approved', 'independent_review_completed', 'selected_for_build',
    'selected_for_product_build', 'selected_for_development_build',
    'selected_for_release_build', 'distribution_eligible', 'runtime_verified',
    'glyph_coverage_verified', 'layout_verified'], False)
PINS = {
 AUTH: '78ef5a098a9efbc5417fee37bcd3c5be2b2d7f1b4f8e1317c57ce957e8fe7092',
 PRIOR_AUTH: 'cff4ca4b905c8f55d7c5364f6a6b5904ce43e6af6f7b108daca54673508a47b5',
 ORIGINAL_AUTH: 'e803fe8cf27095492b72979da259848c888d923398a2520404b10d4941c66e9d',
 CTX: '704ac3683691987f846d68d4c3db7edc18be1ef4e2f092fba122469e47789b11',
 CTX_VERIFY: 'd5350d3d0d7f2f88dd9163dcd01384d49915c86c0d0426835a82b86f691365cc',
 SOURCE: '96b91e6ff7ed23badcce6ec275e83284fa0bd3517dae1e3662432cbdcc5ea149',
 CAT: 'e359f178bbcb51344b0c1664efbd757e008999b0a78051de92cb89e410dfcce4',
 CAT_HELPER: '77835b7106eca71a85c534089dddb176f367a9744532ba691118093a7e21eba5',
 ERR: 'c346e8fd514fd2849bcb81d319ea5bfd20935d3684f3009f394af0b59d725778',
 HELPERS[0]: '044b12b3ad47e45b778c93e57c390d5220130875d9561e5307879d29df8685a8',
 HELPERS[1]: '77d9196d0725bf2bf94d045f5b78f8dc0862c5dd443676592d64308f655b63d0',
}
HELD_PROSE = ['IDS_ACTION_TITLE', 'COMBAT_RULE_STINKY_SUB', 'FILM_EFFECT_50S_SUB',
    'IDS_SOUND_SUBTITLE_MUSIC', 'IDS_SOUND_SUBTITLE_EFFECTS',
    'IDS_FINALCUT_SUBTITLE_MUSIC', 'IDS_FINALCUT_SUBTITLE_EFFECTS']
DECADES = {
 'global_en:FILM_EFFECT_50S': ('Fifties', '50년대', '50'),
 'global_en:FILM_EFFECT_70S': ('Seventies', '70년대', '70'),
}
ICON_PAIRS = list(zip(['JUMP', 'ATTACK', 'HEAVY_ATTACK', 'FAST_ATTACK',
    'WIDE_ATTACK', 'RUNNING_ATTACK', 'TRIP', 'BLOCK', 'TAUNT', 'SPECIAL'], 'jahfsrgbtx'))

def require(ok, message):
    if not ok:
        raise ValueError(message)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def encoded(obj):
    return (json.dumps(obj, ensure_ascii=False, indent=2) + '\n').encode('utf-8')

def unique(pairs):
    out = {}
    for key, value in pairs:
        require(key not in out, 'Duplicate JSON property: ' + key)
        out[key] = value
    return out

def strict(raw):
    return json.loads(raw, object_pairs_hook=unique)

def pinned(raw, expected, name):
    require(sha(raw) == expected, 'Frozen input changed: ' + name)
    return raw

def source_record(raw, row):
    chunk = raw[row['line_offset']:row['line_offset'] + row['line_size']]
    require(chunk.hex() == row['raw_line_hex'], 'Source span bytes differ')
    require((row['prefix'] + row['raw_value'] + row['suffix']).encode('utf-16le') == chunk,
            'Source lexical framing differs')
    require(row['id'].split(':', 1)[1] == row['key'], 'Stable ID/key mismatch')

def parse_inf(raw, lang):
    require(raw[:2] == b'\xff\xfe', 'INF BOM differs')
    lines = raw[2:].decode('utf-16le').splitlines(keepends=True)
    require(lines[0].strip() == '[strings]' and len(lines) == 1116, 'INF header/population differs')
    rows = []
    position = 2 + len(lines[0].encode('utf-16le'))
    for line in lines[1:]:
        match = re.fullmatch(r'(?P<prefix>(?P<key>[A-Za-z0-9_]+)\s*=\s*")(?P<value>.*)(?P<suffix>"\s*)', line, re.S)
        require(match is not None, 'Unparsed source record')
        data = line.encode('utf-16le')
        rows.append(dict(id='global_' + lang + ':' + match['key'], key=match['key'],
            line_offset=position, line_size=len(data), raw_line_hex=data.hex(),
            raw_value=match['value'], prefix=match['prefix'], suffix=match['suffix']))
        position += len(data)
    require(position == len(raw) and len({r['id'] for r in rows}) == 1115, 'Duplicate/partial INF')
    return rows

def expected_scope(context):
    primary = [r for r in context['records'] if r['role'] == 'primary_unselected']
    require(len(primary) == 82 and len({r['id'] for r in primary}) == 82, 'Primary82 scope differs')
    require([r['key'] for r in primary] == context['scope']['primary_keys_in_source_order'], 'Primary source order differs')
    types = collections.Counter(r['factual_type'] for r in primary)
    require(types == dict(authored_prose_or_ui_label=60, protected_action_icon_only=10,
        numeric_display_label=5, configuration_identifier_label=4, built_in_music_title_label=3), '82-row factual population differs')
    selected = [r['id'] for r in primary if r['factual_type'] == 'authored_prose_or_ui_label' and r['key'] not in HELD_PROSE]
    require(len(selected) == 53, 'Expected authored53 population differs')
    return selected

def validate_author(auth, scope):
    require(auth['context'] == CTX and auth['context_sha256'] == PINS[CTX], 'Author context binding differs')
    require(auth['human_approval'] is False and auth['selected_for_build'] is False, 'Author approval/selection changed')
    require(auth['supersedes_authored_file'] == PRIOR_AUTH and auth['supersedes_authored_sha256'] == PINS[PRIOR_AUTH], 'Authored lineage differs')
    entries = auth['entries']
    require(len(entries) == 53 and all(set(e) == {'id', 'draft_text'} for e in entries), 'Exact53 author schema differs')
    require([e['id'] for e in entries] == scope and len(set(scope)) == 53, 'Duplicate/partial/extra/reordered author scope')
    require(all(isinstance(e['draft_text'], str) and e['draft_text'] for e in entries), 'Empty authored wording')
    require(len(auth['notes']) == 12, 'Complete author notes absent')
    return {e['id']: e['draft_text'] for e in entries}

def check_text(identity, source, target, scan):
    require(scan(source) == scan(target), 'Protected controls/order/blank segments differ: ' + identity)
    old_digits, new_digits = re.findall(r'\d+', source), re.findall(r'\d+', target)
    numeric_decision = None
    if identity in DECADES:
        s, t, n = DECADES[identity]
        require((source, target) == (s, t) and old_digits == [] and new_digits == [n], 'Exact individually authored decade decision differs')
        numeric_decision = dict(kind='authored_number_word_equivalence', source_word=s,
            target_digits=n, source_control_or_game_value_changed=False, human_approved=False)
    else:
        require(old_digits == new_digits, 'Protected decimal sequence differs: ' + identity)
    for a, b in zip(source.split(r'\n'), target.split(r'\n')):
        require(a.count('"') == b.count('"'), 'Literal quote count differs')
        require(a.count('\xa0') == b.count('\xa0'), 'NBSP count differs')
        require(len(a)-len(a.rstrip(' ')) == len(b)-len(b.rstrip(' ')), 'Trailing blanks differ')
        require(len(a)-len(a.lstrip(' ')) == len(b)-len(b.lstrip(' ')), 'Leading blanks differ')
    if identity.startswith('global_en:GAME_WINS_') and identity.endswith('_SUB'):
        require(len(old_digits) == 1 and ('라운드 ' + old_digits[0] + '승') in target, 'Authored first-to-win wording binding differs')
    return dict(controls=scan(source)[0], blank_segments=scan(source)[1],
        source_digits=old_digits, target_digits=new_digits, numeric_word_decision=numeric_decision,
        no_physical_controls=True, exact_quote_nbsp_segment_space_counts=True)

def recompose(raw, rows, proposals, scan):
    require(not set(proposals) - {r['id'] for r in rows}, 'Unknown proposal ID')
    out, plan, position = bytearray(), [], 0
    for row in rows:
        start, end = row['line_offset'], row['line_offset'] + row['line_size']
        require(start >= position, 'Overlapping source spans')
        source_record(raw, row)
        out.extend(raw[position:start])
        new_start = len(out)
        if row['id'] in proposals:
            target = proposals[row['id']]
            check_text(row['id'], row['raw_value'], target, scan)
            data = (row['prefix'] + target + row['suffix']).encode('utf-16le')
        else:
            data = raw[start:end]
        out.extend(data)
        plan.append((row, new_start, len(data)))
        position = end
    out.extend(raw[position:])
    return bytes(out), plan

def disjoint(proposals, catalog):
    ids = [r['id'] for r in catalog['records']]
    require(len(ids) == len(set(ids)) == 753, 'Catalog014 denominator differs')
    require(not set(proposals) & set(ids), 'Catalog014 overlap')

class Xbe:
    def __init__(self, raw):
        require(raw[:4] == b'XBEH', 'XBE signature differs')
        self.raw = raw
        base = struct.unpack_from('<I', raw, 0x104)[0]
        count, ptr = struct.unpack_from('<II', raw, 0x11c)
        self.sections = [struct.unpack_from('<5I', raw, ptr-base+i*56) for i in range(count)]
    def offset(self, va, size):
        hits = [off+va-start for _, start, _, off, length in self.sections if start <= va and va+size <= start+length]
        require(len(hits) == 1, 'Ambiguous/unbacked XBE VA')
        return hits[0]
    def at(self, va, size):
        off = self.offset(va, size)
        return self.raw[off:off+size]
    def bind(self, va, offset, raw):
        require(self.offset(va, len(raw)) == offset and self.at(va, len(raw)) == raw, 'XBE source span differs')

def check_consumers(context, xbe):
    import capstone
    require(capstone.__version__ == '5.0.7', 'Decoder version differs')
    md = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_32)
    def decode(entry, dynamic=False):
        addr = int(entry['start_va' if dynamic else 'va_start'], 16)
        raw = bytes.fromhex(entry['raw_hex' if dynamic else 'bytes_hex'])
        xbe.bind(addr, entry['file_offset'], raw)
        instructions = list(md.disasm(raw, addr))
        require(sum(i.size for i in instructions) == len(raw), 'Partial consumer decode')
        if dynamic:
            actual = [dict(va=hex(i.address), file_offset=xbe.offset(i.address,i.size), bytes=i.bytes.hex(), instruction=i.mnemonic+' '+i.op_str) for i in instructions]
        else:
            actual = [dict(va=hex(i.address), bytes_hex=i.bytes.hex(), mnemonic=i.mnemonic, operands=i.op_str) for i in instructions]
            require(sha(raw) == entry['sha256'], 'Instruction range hash differs')
        require(actual == entry['instructions'], 'Consumer instruction decode differs')
    for e in context['bounded_instruction_evidence']:
        decode(e)
    for e in context['dynamic_routes']['report']['ranges']:
        decode(e, True)
    for e in context['inherited_instruction_rechecks']:
        require(sha(xbe.at(int(e['va_start'],16), e['size_bytes'])) == e['sha256'], 'Inherited consumer span differs')
    for table in context['pointer_tables']:
        raw = bytes.fromhex(table['bytes_hex'])
        xbe.bind(int(table['va'],16), table['file_offset'], raw)
        require([hex(v) for v in struct.unpack('<'+'I'*(len(raw)//4),raw)] == table['targets'], 'Pointer targets differ')
    for table in context['dynamic_routes']['report']['tables']:
        xbe.bind(int(table['va'],16),table['file_offset'],bytes.fromhex(table['raw_hex']))
    for record in context['records']:
        for occurrence in record['exact_XBE_key_occurrences']:
            raw = bytes.fromhex(occurrence['raw_hex'])
            xbe.bind(int(occurrence['va'],16),occurrence['file_offset'],raw)
            require(raw == record['key'].encode('ascii')+b'\0' and sha(raw) == occurrence['sha256'], 'XBE key differs')
            for pointer in occurrence['pointer_occurrences']:
                value = bytes.fromhex(pointer['bytes_hex'])
                xbe.bind(int(pointer['va'],16),pointer['file_offset'],value)
                require(struct.unpack('<I',value)[0] == int(occurrence['va'],16), 'Key pointer differs')
    return dict(new_ranges_decoded=len(context['bounded_instruction_evidence']),
        dynamic_ranges_decoded=len(context['dynamic_routes']['report']['ranges']),
        inherited_ranges_rechecked=len(context['inherited_instruction_rechecks']), decoder='capstone5.0.7')

def check_context(context, inputs, parsed):
    require(len(context['records']) == 324 and len({r['id'] for r in context['records']}) == 324, 'Complete324 context absent')
    require(len(context['complete_screen_units']) == 12 and len(context['logical_option_units']) == 64, 'Complete12screens/64units absent')
    indices = [r['source_record_index'] for r in context['records']]
    require(indices == sorted(set(indices)), 'Context source order differs')
    by_key = {r['key']: r for r in context['records']}
    multilingual = 0
    for record in context['records']:
        require(set(record['languages']) == {'en','fr','de'}, 'Missing language context')
        for lang, value in record['languages'].items():
            row = value['source']
            require(parsed[lang][record['source_record_index']] == row, 'Multilingual source index/identity differs')
            source_record(inputs['extracted/jam/global_'+lang+'/strings.inf'],row)
            require(sha(bytes.fromhex(row['raw_line_hex'])) == value['raw_line_sha256'], 'Raw line hash differs')
            multilingual += 1
    screens = {}
    for screen in context['complete_screen_units']:
        raw = inputs[screen['path']]
        require(raw == screen['raw_ascii'].encode('ascii') and sha(raw) == screen['sha256'], 'Complete screen bytes differ')
        tags = []
        for match in re.finditer(rb'<([A-Z][A-Z0-9_]*)\b([^<>]*)>',raw):
            tags.append((match[1].decode(),dict((a.decode(),v.decode()) for a,v in re.findall(rb'([a-z][a-z0-9]*)="([^"]*)"',match[2])),match.start(),match[0]))
        require(len(tags) == len(screen['tags']), 'Incomplete FES tag set')
        for index,(tag,attrs,offset,data) in enumerate(tags):
            row = screen['tags'][index]
            require(row['tag'] == tag and row['attributes'] == attrs and row['source_tag_index'] == index, 'FES tag join differs')
            require(row['source']['byte_offset'] == offset and row['source']['bytes_hex'] == data.hex() and row['source']['sha256'] == sha(data), 'FES tag raw span differs')
        screens[screen['path']] = screen
    for unit in context['logical_option_units']:
        tag = screens[unit['path']]['tags'][unit['source_tag_index']]
        require(unit['tag'] == tag['tag'] and unit['attributes'] == tag['attributes'], 'Logical consumer/FES join differs')
    pairs = context['dynamic_logical_units']['action_panel']['pairs']
    require(len(pairs) == 10, 'Incomplete action/icon pairs')
    for pair,(name,token) in zip(pairs,ICON_PAIRS):
        require(pair['label_key'] == 'IDS_ACTION_'+name and pair['icon_key'] == 'IDS_ACTION_BUTT_'+name and pair['source_action_token'] == '\\'+token, 'Action/icon pair identity differs')
        for lang in ['en','fr','de']:
            require(by_key[pair['icon_key']]['languages'][lang]['source']['raw_value'] == '\\'+token, 'Protected action icon differs')
    question = next(q for q in context['corrected_full_training_context']['semantic_questions'] if q['id'] == 'taunt_threshold')
    require('IDS_INSTRUCT_VAR_NINJA_3' in question['evidence_keys'] and 'IDS_INSTRUCT_VAR_LAM_3' not in question['evidence_keys'], 'Mandatory NINJA_3 erratum absent')
    require(context['corrected_full_training_context']['mandatory_erratum_path'] == ERR, 'Erratum path differs')
    require(not context['runtime_verified'] and not context['translation_authored'], 'Source context improperly promoted')
    return multilingual

def pin_manifest():
    pins = copy.deepcopy(PINS)
    context = strict(pinned((ROOT/CTX).read_bytes(),PINS[CTX],CTX))
    def add(path,h):
        require(path not in pins or pins[path] == h, 'Conflicting input pin: '+path)
        pins[path] = h
    for path,h in context['inputs'].items():
        add(path,h)
    # Historical source context is kept verbatim. Catalog014 supplies a separate,
    # current overlay, including newly published epilogue/menu neighboring units.
    current = strict(pinned((ROOT/CAT).read_bytes(),PINS[CAT],CAT))
    support = {r['id'] for r in context['records']}
    for record in current['records']:
        if record['id'] in support:
            add(record['draft_path'],record['draft_sha256'])
            if 'context_path' in record:
                add(record['context_path'],record['context_sha256'])
            if record.get('independent_review_report'):
                add(record['independent_review_report'],record['independent_review_sha256'])
    for path in CODE:
        add(path,sha((ROOT/path).read_bytes()))
    require(not any(p in pins for p in ['README.md','docs/STATUS.md']), 'Mutable live progress dependency forbidden')
    for path,h in pins.items():
        pinned((ROOT/path).read_bytes(),h,path)
    import capstone
    package = Path(capstone.__file__).parent
    external = {str(p.resolve()):sha(p.read_bytes()) for p in sorted(package.glob('*.py'))}
    dll = package/'lib/capstone.dll'
    external[str(dll.resolve())] = sha(dll.read_bytes())
    return dict(schema_version=1,purpose='Code and immutable input pins frozen before review output',
        inputs=pins,code_files=CODE,external_decoder_code=external,
        external_documentary_inputs=context['external_read_only_inputs'],decoder_version=capstone.__version__,**FLAGS)

def freeze(write=True):
    require(not any((HERE/p).exists() for p in ['frozen_code.json','draft.json','context.json','verification.json']), 'Existing freeze or package output')
    raw = encoded(pin_manifest())
    if write:
        with (HERE/'frozen_code.json').open('xb') as f:
            f.write(raw)
        require((HERE/'frozen_code.json').read_bytes() == raw, 'Freeze readback differs')
    return raw

def current_references(context,catalog,inputs,by_id):
    current = {r['id']:r for r in catalog['records']}
    result = []
    for historical in context['records']:
        identity = historical['id']
        record = current.get(identity)
        if record:
            source = by_id[identity]
            require(record['source_text'] == source['raw_value'] and record['source_line_sha256'] == sha(bytes.fromhex(source['raw_line_hex'])), 'Current catalog source differs')
            draft = strict(inputs[record['draft_path']])
            hits = [e for e in draft['entries'] if e['id'] == identity]
            require(len(hits) == 1 and hits[0]['draft_text'] == record['draft_text'], 'Current neighboring draft differs')
            require(record['wording_id'] == draft['draft_id']+':'+identity, 'Current wording identity differs')
            require(record['draft_text_utf8_sha256'] == sha(record['draft_text'].encode('utf8')), 'Current wording hash differs')
        result.append(dict(id=identity,source_record_index=historical['source_record_index'],
            current_catalog014_record=copy.deepcopy(record),purpose='unchanged_neighbor_context_only'))
    return result

def build(root=ROOT,frozen_raw=None):
    if frozen_raw is None:
        frozen_raw=(root/REL/'frozen_code.json').read_bytes()
    frozen = strict(frozen_raw)
    require(frozen['code_files'] == CODE, 'Frozen code scope differs')
    for path,h in PINS.items():
        require(frozen['inputs'].get(path) == h, 'Mandatory input pin differs')
    require(set(CODE) <= set(frozen['inputs']), 'Executable dependency not frozen')
    require(not any(p in frozen['inputs'] for p in ['README.md','docs/STATUS.md']), 'Mutable progress document pin forbidden')
    inputs = {p:pinned((root/p).read_bytes(),h,p) for p,h in frozen['inputs'].items()}
    for p,h in {**frozen['external_decoder_code'],**frozen['external_documentary_inputs']}.items():
        pinned(Path(p).read_bytes(),h,p)
    load = lambda p: strict(inputs[p])
    context,auth,catalog,baseline = load(CTX),load(AUTH),load(CAT),load(SOURCE)
    require(all(frozen['inputs'].get(p) == h for p,h in context['inputs'].items()), 'Source context dependency not bound')
    require(load(CTX_VERIFY)['checks'] == 'PASS', 'Source context verification absent')
    parsed = {lang:parse_inf(inputs['extracted/jam/global_'+lang+'/strings.inf'],lang) for lang in ['en','fr','de']}
    require(parsed['en'] == baseline['records'] and baseline['record_count'] == 1115, 'Independent source re-extraction differs')
    require(all([r['key'] for r in parsed[l]] == [r['key'] for r in parsed['en']] for l in ['fr','de']), 'Language key order differs')
    multilingual = check_context(context,inputs,parsed)
    scope=expected_scope(context)
    proposals=validate_author(auth,scope)
    disjoint(proposals,catalog)
    require(not {r['id'] for r in context['records'] if r['role']=='primary_unselected'} & {r['id'] for r in catalog['records']}, 'Source-only primary/current catalog overlap')
    require(not set(scope) & {r['id'] for r in context['records'] if r['key'] in HELD_PROSE}, 'Held prose selected')
    rows=parsed['en'];by_id={r['id']:r for r in rows};by_key={r['key']:r for r in context['records']}
    consumers=check_consumers(context,Xbe(inputs[XBE]))
    # Bind disc member extents to the original image, without full-image hashing.
    for extent in context['source_identity']['original_member_slices']:
        with (root/ISO).open('rb') as f:
            f.seek(extent['offset']);raw=f.read(extent['size_bytes'])
        require(len(raw) == extent['size_bytes'] and sha(raw) == extent['sha256'], 'Original ISO member differs')
    for path,join in context['source_identity']['group_member_joins'].items():
        raw=inputs[path];group=inputs['extracted/disc/'+join['group']]
        require(group[join['member_offset']:join['member_offset']+join['size_bytes']] == raw and sha(raw) == join['sha256'], 'Original group/INF join differs')
    for screen in context['complete_screen_units']:
        group='global_en.group' if '/global_en/' in screen['path'] else 'front_end_en.group'
        raw=inputs[screen['path']];start=screen['original_group_offset']
        require(inputs['extracted/disc/'+group][start:start+len(raw)] == raw, 'Original group/FES join differs')
    sys.path.insert(0,str(root/'workspace/scripts'))
    from preflight_draft_text_001 import scan, verify_parse
    entries=[]
    for index,row in enumerate(rows):
        if row['id'] not in proposals:
            continue
        target=proposals[row['id']]
        protected=check_text(row['id'],row['raw_value'],target,scan)
        entries.append(dict(id=row['id'],wording_id='settings-control-draft-001:'+row['id'],
            source_record_index=index,source_record=copy.deepcopy(row),
            same_disc_comparison=copy.deepcopy(by_key[row['key']]['languages']),
            exact_authored_text=target,exact_authored_text_utf8_sha256=sha(target.encode('utf8')),
            protected_checks=protected,state='needs_independent_review',**FLAGS))
    require([e['id'] for e in entries] == scope, 'Physical source order differs')
    require([e['id'] for e in entries if e['protected_checks']['controls']] == ['global_en:FILM_EFFECT_UNLOCK'], 'Unexpected source scale/control membership')
    raw=inputs[baseline['source_path']]
    no_op,plan=recompose(raw,rows,{},scan)
    require(no_op == raw and verify_parse(no_op,rows,{},plan) == 1115, 'No-op source roundtrip failed')
    simulated,plan=recompose(raw,rows,proposals,scan)
    untouched=verify_parse(simulated,rows,proposals,plan)
    require(untouched == 1062 and len(parse_inf(simulated,'en')) == 1115, '1115/1062 simulated denominator differs')
    references=current_references(context,catalog,inputs,by_id)
    held=[]
    for record in context['records']:
        if record['role']=='primary_unselected' and record['id'] not in proposals:
            held.append(dict(id=record['id'],source_record_index=record['source_record_index'],
                factual_type=record['factual_type'],source_context_record=copy.deepcopy(record),
                draft_text=None,state='source_only',counted_as_translated=False,
                approved_release_exclusion=False,**FLAGS))
    require(len(held) == 29 and sum(h['factual_type']=='authored_prose_or_ui_label' for h in held)==7,
        'Unselected29 source-only denominator differs')
    checks=dict(status='PASS',authored_records=53,source_records=1115,unchanged_records=untouched,
        primary_source_rows=82,source_only_primary_rows=29,source_only_prose_rows=7,
        source_only_music_labels=3,source_only_icon_numeric_config_rows=19,
        unchanged_action_icon_records=10,complete_screens=12,complete_logical_option_units=64,
        complete_context_records=324,multilingual_context_rows_verified=multilingual,
        full_multilingual_source_rows_reparsed=3345,
        frozen_current_catalog_records=753,overlap_with_catalog014=0,
        current_neighbor_drafts_verified=sum(r['current_catalog014_record'] is not None for r in references),
        protected_scale_controls=1,individually_authored_number_word_equivalences=2,
        preserved_win_goal_digits=5,preserved_controller_label_digits=4,
        no_op_byte_exact=True,memory_only_parser_roundtrip=True,
        in_memory_serialized_size=len(simulated),in_memory_serialized_sha256=sha(simulated),
        mandatory_NINJA_3_erratum_retained=True,original_ISO_member_extents_checked=7,
        full_ISO_rehashed=False,consumer_rechecks=consumers,prose_rewritten=False,
        INF_written=False,JAM_written=False,XBE_written=False,ISO_written=False,
        fonts_written=False,canonical_catalog_changed=False,render_performed=False,
        width_measurement=None)
    draft=dict(schema_version=1,draft_id='settings-control-draft-001',
        purpose='Exact parent-authored53 settings/control proposals, review-only',
        source_baseline=SOURCE,source_baseline_sha256=PINS[SOURCE],authored_path=AUTH,authored_sha256=PINS[AUTH],
        context_package=REL+'context.json',entries=copy.deepcopy(auth['entries']),
        state='needs_independent_review',**FLAGS)
    draft_raw=encoded(draft)
    package=dict(schema_version=1,package_id='settings-control-package-001',
        draft_path=REL+'draft.json',draft_sha256=sha(draft_raw),
        frozen_code_path=REL+'frozen_code.json',frozen_code_sha256=sha(frozen_raw),
        serializer=REL+'serialize_package.py',serializer_sha256=frozen['inputs'][REL+'serialize_package.py'],
        exact_authored_input=auth,prior_authored_input_bindings=[dict(path=p,sha256=PINS[p],preserved=True) for p in [ORIGINAL_AUTH,PRIOR_AUTH]],
        source_context_binding=dict(path=CTX,sha256=PINS[CTX],verification_path=CTX_VERIFY,verification_sha256=PINS[CTX_VERIFY]),
        exact_source_context=context,source_identity=context['source_identity'],
        mandatory_erratum=dict(path=ERR,sha256=PINS[ERR],exact_record=load(ERR),applied_in_source_context=True),
        catalog_binding=dict(path=CAT,sha256=PINS[CAT],records=753,helper=CAT_HELPER,helper_sha256=PINS[CAT_HELPER]),
        complete_current_neighbor_overlay=references,source_only_primary_records=held,
        numeric_policy=dict(policy_id='settings-control-exact-decade-equivalence-001',
            default='Exact source/target decimal sequence equality, including control arguments.',
            exact_exceptions=[dict(id=identity,source_text=source,exact_authored_text=target,
                authored_path=AUTH,authored_sha256=PINS[AUTH],source_digits=[],target_digits=[digits],
                decision='individually_authored_number_word_equivalence',human_approved=False)
                for identity,(source,target,digits) in DECADES.items()],
            applicability='Only these exact stable IDs AND complete source AND complete authored target strings.',
            generic_validator_unchanged=dict(path=HELPERS[0],sha256=PINS[HELPERS[0]],
                still_rejects_both_exceptions=True),
            generic_numeric_relaxation=False,prose_transformation_rule=False,
            changed_control_arguments=False,changed_source_game_values=False),
        entries=entries,authored_order=scope,physical_INF_order=[e['id'] for e in entries],
        immutable_input_sha256=frozen['inputs'],mechanical_checks=checks,
        state='needs_independent_review',**FLAGS,
        limits=[
            'Exact authored003 wording and all twelve author notes are retained without normalization, truncation or mechanical prose transformation. Historical001/002 are preserved.',
            'Fifties/Seventies to50/70 are two exact individually authored semantic equivalences. They do not authorize generic numeric additions, altered controls or game values.',
            'All29 other primary rows remain source-only: seven prose, three music titles, ten icons, five numeric labels and four configuration identifiers. None is counted as translated or approved for release exclusion.',
            'All ten action-label/icon pairs retain remappable source icons. No fixed physical controller button is inserted.',
            'Five win goals retain source1..5 and authored first-to-win wording. Four controller slot numbers remain separate from the three declared configuration presets.',
            'The historical source context is embedded unchanged, including its catalog013/pending references. The separate catalog014 overlay is authoritative for current neighboring drafts; it does not rewrite historical evidence.',
            'The NINJA_3 FIVE-taunt erratum is mandatory. Training THREE and miniseries FIVE are separate; LAM_3 is not the FIVE-taunt citation.',
            'Twelve complete screens,64 logical option units,324 multilingual contextual records and all dynamic units remain intact. Conditional static consumer links do not prove runtime reachability, visibility or temporal ordering.',
            'No glyph coverage, width, geometry, rendering, runtime, save completion, user media or title-art claim is made. Observed source boxes are not confirmed Hangul capacities.',
            'No original image, extracted source, old package, live README/STATUS, canonical catalog, production text, fonts or ISO is modified.',
            'Independent semantic review and human wording/presentation decisions remain outstanding. No entry is selected for any build or distribution eligible.'
        ])
    for path,data in inputs.items():
        require((root/path).read_bytes()==data,'Input changed during serialization: '+path)
    return {'draft.json':draft_raw,'context.json':encoded(package)},checks

def write_new(outputs,destination=HERE):
    require(set(outputs)=={'draft.json','context.json'},'Only exact review JSON outputs allowed')
    destination=Path(destination)
    require(destination.is_dir(),'Destination absent')
    require(not any((destination/name).exists() for name in outputs),'Refusing existing package output')
    for name,raw in outputs.items():
        with (destination/name).open('xb') as f:
            f.write(raw)
        require((destination/name).read_bytes()==raw,'Output readback differs')

def check_existing(outputs,destination=HERE):
    for name,raw in outputs.items():
        require((Path(destination)/name).read_bytes()==raw,'Exact reproduction differs: '+name)

def verify(write=False):
    outputs,checks=build()
    check_existing(outputs)
    spec=importlib.util.spec_from_file_location('settings_control_tests',HERE/'test_package.py')
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    suite=unittest.defaultTestLoader.loadTestsFromModule(module)
    stream=io.StringIO()
    result=unittest.TextTestRunner(stream=stream,verbosity=2).run(suite)
    require(result.wasSuccessful(),'Package contract tests failed:\n'+stream.getvalue())
    files={REL+n:sha((HERE/n).read_bytes()) for n in ['serialize_package.py','test_package.py','README.md','frozen_code.json','draft.json','context.json']}
    report=dict(schema_version=1,package='settings-control-package-001',checks=checks,
        tests_passed=result.testsRun,failures=len(result.failures),errors=len(result.errors),
        test_names=sorted(n for n in dir(module.PackageTests) if n.startswith('test_')),
        exact_report_reproduction=True,create_only_refusal_verified=True,files=files,
        state='needs_independent_review',**FLAGS)
    raw=encoded(report)
    if write:
        with (HERE/'verification.json').open('xb') as f:
            f.write(raw)
        require((HERE/'verification.json').read_bytes()==raw,'Verification readback differs')
    elif (HERE/'verification.json').exists():
        require((HERE/'verification.json').read_bytes()==raw,'Verification reproduction differs')
    return report

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    group=parser.add_mutually_exclusive_group()
    for mode in ['freeze','write','check','verify','check-verification']:
        group.add_argument('--'+mode,action='store_true')
    args=parser.parse_args()
    if args.freeze:
        print(json.dumps(dict(frozen_code_sha256=sha(freeze()))))
    elif args.verify or args.check_verification:
        print(json.dumps(verify(write=args.verify),indent=2))
    else:
        outputs,checks=build()
        if args.write:
            write_new(outputs)
        if args.check:
            check_existing(outputs)
        print(json.dumps(dict(checks=checks,outputs={REL+n:sha(raw) for n,raw in outputs.items()},byte_exact_reproduction_verified=args.check),indent=2))
