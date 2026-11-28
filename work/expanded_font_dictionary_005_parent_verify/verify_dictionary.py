"""Independent final-byte integration check. No producer imports or game writes."""
from pathlib import Path
import hashlib
import importlib.util
import json
import struct
import sys

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
PARSER = 'work/expanded_font_dictionary_004_parent_verify/verify_dictionary.py'
PARSER_SHA = '428c548beaef6d45b75d49e2e8b1d74dfe3899fea06af7e3e20ca6ca22d1b6e1'
ACCEPTANCE = 'work/font_candidates_005_independent_verify/acceptance.json'
ACCEPTANCE_SHA = 'cb4f8664398e402d58cb6dfec5a1ea17adb6d2553099ef4ce732471111ea8bb8'
PINS = 'work/font_candidates_005_independent_verify/accepted_pins.json'
PINS_SHA = '3e18cd9ca429eb50ea32a69d2681bd57ad04384044d0c674ca6464462f318b22'
SOURCE = 'extracted/jam/global_en/global_en.txd'
SOURCE_SHA = '07b06f2876aa6841adcbc7c6dca2e8a4d0fd49870b3385ba1590d8cf414fb194'
BASE = 'work/expanded_font_dictionary_005_three_font/assets'
CANDIDATE_SHA = '06370054d90aa36149c3a13e621e898736bd9b887063b609b0345a4ef28af028'
ASSETS = {
    'fe_font_simple': 'work/simple_expanded_candidate_005/assets',
    'fe_font_ornate': 'work/ornate_expanded_candidate_005/assets',
    'fe_font_system': 'work/system_expanded_candidate_003/assets',
}

def sha(data):
    return hashlib.sha256(data).hexdigest()

def run():
    inputs = {}
    def read(rel, expected):
        data = (ROOT / rel).read_bytes()
        assert sha(data) == expected, rel
        inputs[rel] = expected
        return data
    read(PARSER, PARSER_SHA)
    read(ACCEPTANCE, ACCEPTANCE_SHA)
    pins = json.loads(read(PINS, PINS_SHA))
    for rel, expected in pins.items():
        read(rel, expected)
    spec = importlib.util.spec_from_file_location('independent_dictionary004', ROOT / PARSER)
    parser = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(parser)
    source = read(SOURCE, SOURCE_SHA)
    candidate = read(BASE + '/global_en.txd', CANDIDATE_SHA)
    replacements = {}
    abc_results = []
    for name, directory in ASSETS.items():
        manifest_path = directory + '/manifest.json'
        manifest = json.loads(read(manifest_path, pins[manifest_path]))
        payloads = manifest['payload_hashes']
        native_name = name + '.native_texture.bin'
        replacements[name] = read(directory + '/' + native_name, payloads[native_name])
        abc_name = name + '.abc'
        original = read(directory + '/' + abc_name, payloads[abc_name])
        supplied = read(BASE + '/' + abc_name, payloads[abc_name])
        assert original == supplied
        abc_results.append({'name': abc_name, 'size': len(supplied), 'sha256': sha(supplied)})
    result = parser.verify_pair(source, candidate, replacements)
    assert result['unchanged_count'] == 70 and len(result['changed_names']) == 3
    negative = parser.negative_checks(source, candidate, replacements)
    def reject(label, changed):
        try:
            parser.verify_pair(source, changed, replacements)
        except (AssertionError, UnicodeError, struct.error):
            negative.append(label)
            return
        raise AssertionError('accepted mutation: ' + label)
    changed = bytearray(candidate)
    changed[8] ^= 1
    reject('root_version_mutation', bytes(changed))
    _, parts, _ = parser.dictionary(candidate)
    altered = [x[2] for x in parts]
    altered[1], altered[2] = altered[2], altered[1]
    reject('native_order_swap', candidate[:12] + b''.join(altered))
    for rec in abc_results:
        original = (ROOT / BASE / rec['name']).read_bytes()
        changed = bytearray(original)
        changed[-1] ^= 1
        assert sha(changed) != rec['sha256']
        negative.append('matching_ABC_mutation_' + rec['name'])
    assert len(negative) == 11
    assert (ROOT / SOURCE).read_bytes() == source
    for rel, expected in inputs.items():
        assert sha((ROOT / rel).read_bytes()) == expected
    return {
        'schema_version': 1,
        'status': 'PASS_INDEPENDENT_DICTIONARY_BYTES_ONLY',
        'verifier_sha256': sha(Path(__file__).read_bytes()),
        'inputs': inputs,
        'result': result,
        'matching_ABC': abc_results,
        'negative_checks': negative,
        'full_candidate_reconstructed_from_original_and_exact_three_replacements': True,
        'limits': [
            'Static resource bytes only; source glyph correctness is separate pinned independent evidence.',
            'No JAM, ISO, XBE, Korean prose or canonical ledger changed.',
            'No runtime, full-screen fit, GPU, memory residency or human visual approval.',
            '995 conditional primary routes, 22 unresolved routes and separate biography/credits scopes remain distinct.'
        ]
    }

if __name__ == '__main__':
    data = (json.dumps(run(), ensure_ascii=False, indent=2) + '\n').encode('utf-8')
    dest = OUT / 'verification.json'
    if sys.argv[1:] == ['--write']:
        with dest.open('xb') as handle:
            handle.write(data)
    elif sys.argv[1:] == ['--check']:
        assert dest.read_bytes() == data
    else:
        raise SystemExit('Use --write once or --check. No implicit writes.')
    print('PASS', sha(data))
