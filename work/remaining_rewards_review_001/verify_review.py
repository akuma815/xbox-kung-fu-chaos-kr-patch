"""Independent file-only checks. No project build, UI, emulator, or prose editing.

Run from the project root. Results are written only beside this script.
This script does not import the author's or serializer's implementation.
"""
from pathlib import Path
import copy
import hashlib
import json
import re
import struct
import argparse

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
PINS = {
    "work/remaining_reward_context_001/context.json": "7447a7dd26ecaf8542e20b4b8b03e9670827e9f0a6f5000f9683a594fbca8d7b",
    "workspace/text/translation/remaining_rewards_authored_001.json": "cdb1ee1efb3af1cc5af2aa6b35f07f24e4a2811e4a3f4f383c0009091d894c49",
    "workspace/text/translation/remaining_rewards_authored_002.json": "5c65ea6a29adf7c62ac6a0dc649044334b5ddea797f9786ecf21bc12c54bafef",
    "workspace/text/reports/draft_worklist_014.json": "e359f178bbcb51344b0c1664efbd757e008999b0a78051de92cb89e410dfcce4",
    "workspace/text/translation/settings_control_authored_003.json": "78ef5a098a9efbc5417fee37bcd3c5be2b2d7f1b4f8e1317c57ce957e8fe7092",
    "workspace/text/source/global_en_strings.json": "96b91e6ff7ed23badcce6ec275e83284fa0bd3517dae1e3662432cbdcc5ea149",
    "extracted/jam/global_en/strings.inf": "7032e4d29aa45bf9b6765b1b6a3d2e498a7c28b66a5d7cfcdf16afad034e7441",
    "work/remaining_rewards_package_001/draft.json": "96d2a7440587055677d833379b7de1efebe8f1aefc26048241ecf29ed0569474",
    "work/remaining_rewards_package_001/context.json": "61b2df18ff98657cdb179899e3c2b504b53cbec33061eeb29b3e4694cbd24485",
    "work/remaining_rewards_package_001/verification.json": "c94c0abf32040c7fc71f59894f650af1b9411329458270d84fb92cc98600cf36",
    "work/remaining_rewards_package_001/frozen_code.json": "29f903d07422dfe045bce66ead2883f0a3e9d6565460f70f182e848b903050e1",
    "work/remaining_rewards_package_001/README.md": "cfafddce5eb14ff1fed731ef4c8647e6cb0c96bd7204da9be1b46a6424f34241",
    "work/remaining_rewards_package_001/serialize_package.py": "6f5ad4624c74be6de34a6ac741174f64cf964cbce85ec0560bde4ee276f9186b",
    "work/remaining_rewards_package_001/test_package.py": "2e1b1e033becf47036f162cb1addbc0b450dabd80a8f129dcaabae6fb508ef1e",
}

def digest(b):
    return hashlib.sha256(b).hexdigest()

def load(path):
    return json.loads((ROOT / path).read_bytes())

def require(condition, label):
    if not condition:
        raise AssertionError(label)

def encode(value):
    return value.encode("utf-16le", errors="strict")

def parse_inf(data):
    require(data[:2] == b"\xff\xfe", "UTF-16LE BOM")
    result = []
    offset = 2
    for line in data[2:].decode("utf-16le", errors="strict").splitlines(keepends=True):
        raw = encode(line)
        match = re.fullmatch(r'([A-Z0-9_]+)([ \t]*=[ \t]*")([^\r\n]*)("\r\n)', line)
        if match:
            key, middle, value, suffix = match.groups()
            result.append({"id": "global_en:" + key, "key": key, "prefix": key + middle,
                           "raw_value": value, "suffix": suffix, "line_offset": offset,
                           "line_size": len(raw), "raw_line_hex": raw.hex()})
        offset += len(raw)
    require(offset == len(data), "all source bytes traversed")
    require(len(result) == len({r['id'] for r in result}), "duplicate parsed IDs")
    return result

def protected(source, draft):
    require(isinstance(draft, str) and bool(draft), "nonempty draft")
    require(re.findall(r"\d+", source) == re.findall(r"\d+", draft), "digits")
    require(re.findall(r"\\.", source) == re.findall(r"\\.", draft), "slash controls")
    require(re.findall(r"<[^>]*>", source) == re.findall(r"<[^>]*>", draft), "angle tokens")
    require(source.count('"') == draft.count('"'), "ASCII literal quotes")
    require(re.match(r"\s*", source).group() == re.match(r"\s*", draft).group(), "leading whitespace")
    require(re.search(r"\s*$", source).group() == re.search(r"\s*$", draft).group(), "trailing whitespace")
    require(not any(ord(ch) < 32 for ch in draft), "no physical control insertion")
    encode(draft)

def walk(value):
    if isinstance(value, dict):
        yield value
        for child in value.values():
            yield from walk(child)
    elif isinstance(value, list):
        for child in value:
            yield from walk(child)

def main():
    for path, sha in PINS.items():
        require(digest((ROOT / path).read_bytes()) == sha, "immutable input " + path)
    context = load("work/remaining_reward_context_001/context.json")
    original_authored = load("workspace/text/translation/remaining_rewards_authored_001.json")
    authored = load("workspace/text/translation/remaining_rewards_authored_002.json")
    revised = [(a,b) for a,b in zip(original_authored['entries'],authored['entries']) if a != b]
    require(len(revised) == 1 and revised[0][0]['id'] == revised[0][1]['id'] == 'global_en:LOCK_LEVEL_5_DELETED_S', 'one-row revision lineage')
    catalog = load("workspace/text/reports/draft_worklist_014.json")
    settings = load("workspace/text/translation/settings_control_authored_003.json")
    source_ledger = load("workspace/text/source/global_en_strings.json")
    source = (ROOT / "extracted/jam/global_en/strings.inf").read_bytes()
    parsed = parse_inf(source)
    require(len(parsed) == 1115, "source denominator 1115")
    require(parsed == source_ledger["records"], "independent parser equals immutable source ledger")
    source_by_id = {r['id']: r for r in parsed}
    entries = authored['entries']
    ids = [e['id'] for e in entries]
    require(len(ids) == len(set(ids)) == 93, "93 unique authored IDs")
    require(set(ids) == {'global_en:' + r['key'] for r in context['records']}, "exact context scope")
    require(len(catalog['records']) == 753, "catalog014 denominator")
    require(not set(ids) & {r['id'] for r in catalog['records']}, "disjoint catalog014")
    require(len(settings['entries']) == 53, "settings denominator")
    require(not set(ids) & {r['id'] for r in settings['entries']}, "disjoint settings53")
    require(authored['human_approval'] is False, "author human approval absent")
    require(authored['selected_for_build'] is False, "author not selected")
    require(len(context['level_context']['functional_units']) == 23, "whole23 level units")
    require(len(context['miniseries_context']['functional_groups']) == 27, "whole27 miniseries units")
    file_bytes = {}
    for path, pin in context['input_files'].items():
        b = (ROOT / path).read_bytes()
        require(len(b) == pin['size'] and digest(b) == pin['sha256'], 'context input ' + path)
        file_bytes[path] = b
    region_pins = []
    for r in context['input_regions']:
        p = ROOT / r['path']
        require(p.stat().st_size == r['file_size'], "ISO size")
        with p.open('rb') as stream:
            stream.seek(r['offset'])
            b = stream.read(r['size'])
        require(digest(b) == r['sha256'], "pinned ISO source region")
        region_pins.append({k: r[k] for k in ['path', 'offset', 'size', 'sha256']})
    xbe = file_bytes['extracted/disc/default.xbe']
    text_seen, xbe_seen, file_seen = set(), set(), set()
    for r in walk(context):
        if all(k in r for k in ['source_path', 'line_offset', 'line_size', 'raw_line_hex']):
            p, offset, size = r['source_path'], r['line_offset'], r['line_size']
            b = file_bytes.get(p)
            if b is None:
                b = (ROOT / p).read_bytes()
            raw = bytes.fromhex(r['raw_line_hex'])
            require(b[offset:offset+size] == raw, 'context raw source ' + p + ':' + str(offset))
            if all(k in r for k in ['prefix','raw_value','suffix']):
                require(encode(r['prefix']+r['raw_value']+r['suffix']) == raw, "source row representation")
            text_seen.add((p, offset, size))
        if all(k in r for k in ['file_offset','raw_hex']) and ('va' in r or r.get('source') == 'extracted/disc/default.xbe'):
            b = bytes.fromhex(r['raw_hex'])
            offset = r['file_offset']
            require(xbe[offset:offset+len(b)] == b, 'XBE region ' + str(offset))
            if 'sha256' in r:
                require(digest(b) == r['sha256'], 'XBE region digest')
            xbe_seen.add((offset, len(b)))
        if all(k in r for k in ['source','byte_offset','raw_hex']):
            p, offset = r['source'], r['byte_offset']
            if p in file_bytes:
                b = bytes.fromhex(r['raw_hex'])
                require(file_bytes[p][offset:offset+len(b)] == b, 'context file region ' + p)
                file_seen.add((p, offset, len(b)))
    require(len(context['all_reward_records']) == 126, 'reward table denominator')
    for index, row in enumerate(context['all_reward_records']):
        require(row['index'] == index, 'reward table order')
        require(struct.unpack_from('<I', xbe, row['file_offset'])[0] == row['kind'], 'reward kind')
        for name, field in row['fields'].items():
            pointer = struct.unpack_from('<I', xbe, field['file_offset'])[0]
            target = field['target']
            if target is None:
                require(pointer == 0, 'null reward pointer ' + name)
                continue
            require(pointer == int(target['va'], 16), 'reward pointer ' + name)
            raw = bytes.fromhex(target['raw_hex'])
            require(raw[-1:] == b'\0' and raw[:-1].decode('ascii') == target['text'], 'reward target string')
    by_id = {r['id']: r['draft_text'] for r in entries}
    for entry in entries:
        protected(source_by_id[entry['id']]['raw_value'], entry['draft_text'])
    mutations = [('digit', 'Get 4 Stars', '별 5개'), ('control', 'Hello', r'안녕\n'),
                 ('quote', 'Hello', '"안녕"'), ('leading', 'Hello', ' 안녕'),
                 ('trailing', 'Hello', '안녕 '), ('newline', 'Hello', '안\n녕')]
    rejected = []
    for name, src, draft in mutations:
        try:
            protected(src, draft)
        except AssertionError:
            rejected.append(name)
    require(len(rejected) == len(mutations), 'mutation tests reject all malformed samples')
    chunks, cursor = [], 0
    for row in parsed:
        offset = row['line_offset']
        chunks.append(source[cursor:offset])
        if row['id'] in by_id:
            chunks.append(encode(row['prefix'] + by_id[row['id']] + row['suffix']))
        else:
            chunks.append(source[offset:offset+row['line_size']])
        cursor = offset + row['line_size']
    chunks.append(source[cursor:])
    rebuilt = b''.join(chunks)
    reparsed = parse_inf(rebuilt)
    require(len(reparsed) == 1115, 'reparse denominator1115')
    untouched, changed = 0, 0
    for old, new in zip(parsed, reparsed):
        require(old['id'] == new['id'] and old['prefix'] == new['prefix'] and old['suffix'] == new['suffix'], 'identity/order/quote boundaries')
        if old['id'] in by_id:
            require(new['raw_value'] == by_id[old['id']], 'exact authored value')
            require(new['raw_value'] != old['raw_value'], 'actual changed value')
            changed += 1
        else:
            require(old['raw_line_hex'] == new['raw_line_hex'], 'unselected raw bytes unchanged')
            untouched += 1
    require(changed == 93 and untouched == 1022, '93 changed, 1022 exact untouched')
    package = load('work/remaining_rewards_package_001/context.json')
    packaged_draft = load('work/remaining_rewards_package_001/draft.json')
    require(packaged_draft['entries'] == authored['entries'], 'package exact authored entries and order')
    require(package['exact_authored_input'] == authored, 'package exact full author input')
    require(package['exact_source_context'] == context, 'package exact full source context')
    require(package['checks']['simulation_sha256'] == digest(rebuilt), 'independent reparse matches package')
    require(len(package['entries']) == len(package['logical_units']) == 93, 'package unit/entry denominator')
    source_context_by_key = {r['key']:r for r in context['records']}
    false_flags = ['human_approval','human_approved','wording_approved','layout_approved',
                   'presentation_approved','selected_for_build','selected_for_product_build',
                   'selected_for_development_build','selected_for_release_build','distribution_eligible',
                   'runtime_verified','glyph_coverage_verified','layout_verified']
    for item in [package, packaged_draft] + package['entries'] + package['logical_units']:
        for flag in false_flags:
            require(item[flag] is False, 'package false flag ' + flag)
    for i, item in enumerate(package['entries']):
        require(item['id'] == ids[i] and item['exact_authored_text'] == by_id[ids[i]], 'package exact per-entry wording')
        require(item['source_record'] == source_by_id[item['id']], 'package source record independent equality')
        require(parsed[item['source_record_index']]['id'] == item['id'], 'package source index')
        require(item['same_disc_comparison'] == source_context_by_key[item['source_record']['key']]['languages'], 'package full EN/FR/DE')
    for path, sha in package['inputs'].items():
        require(digest((ROOT / path).read_bytes()) == sha, 'package protected input ' + path)
    for path, sha in PINS.items():
        require(digest((ROOT / path).read_bytes()) == sha, "end guard " + path)
    return {'status':'PASS', 'scope':'independent mechanical review; not semantic or human approval',
            'pins':PINS, 'context_input_files_verified':len(file_bytes), 'ISO_regions_verified':region_pins,
            'unique_context_text_regions_verified':len(text_seen), 'unique_context_xbe_regions_verified':len(xbe_seen),
            'unique_context_file_regions_verified':len(file_seen), 'reward_records_verified':126,
            'source_records':1115, 'draft_ids':93, 'unchanged_source_records':1022,
            'frozen_package_inputs_verified':len(package['inputs']),
            'frozen_package_exact_authored_context_source_and_flags':True,
            'reparse_sha256':digest(rebuilt), 'reparse_bytes':len(rebuilt),
            'reparse_written_to_game_or_package':False, 'negative_tests_rejected':rejected,
            'selected_for_build':False, 'human_approval':'not_received', 'distribution_eligible':False,
            'runtime':'NOT_RUN', 'layout':'unverified', 'font_coverage':'not_tested',
            'script_sha256':digest(Path(__file__).read_bytes())}

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument('--write', action='store_true')
    modes.add_argument('--check', action='store_true')
    args = parser.parse_args()
    result = main()
    raw = (json.dumps(result, ensure_ascii=False, indent=2)+'\n').encode('utf-8')
    path = OUT / 'verification.json'
    if args.write:
        with path.open('xb') as stream:
            stream.write(raw)
    if args.check:
        require(path.read_bytes() == raw, 'independent verification exact reproduction')
    print(json.dumps(result, ensure_ascii=False, indent=2))
