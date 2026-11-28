"""Serialize individually authored complete profiles, never runtime/reflow text."""
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASE = 'workspace/text/source/frontend_en_longtext_001.json'
CONTEXT = 'work/analysis/character_bio_context_002.json'
NAMES = 'workspace/text/translation/character_names_draft_002.json'
PINS = {
    BASE: 'd69e1fe98619208069358ccc2ac28f4526df8332c21780d7bade09e70d77478f',
    CONTEXT: '645c035605f17126ba6ae0b4b4fffae8f1638724db33b84b94c353d6d267f06f',
    NAMES: '086a0d2027358fb0ff2b1b69e1fdb5f47db2e73059d01a4375574352f0489764',
}

def sha(data):
    return hashlib.sha256(data).hexdigest()

def prepare(authored_path):
    authored_raw = Path(authored_path).read_bytes()
    authored = json.loads(authored_raw)
    inputs = {p: (ROOT / p).read_bytes() for p in PINS}
    if any(sha(b) != PINS[p] for p, b in inputs.items()):
        raise ValueError('Pinned source/context/name changed')
    base, ctx, names = (json.loads(inputs[p]) for p in (BASE, CONTEXT, NAMES))
    profiles = {p['code']: p for p in ctx['profiles']}
    assets = {a['name']: a for a in base['assets']}
    name_map = {e['id']: e['draft_text'] for e in names['entries']}
    planned = []
    summary = []
    for code, wording in authored['profiles'].items():
        profile = profiles[code]
        asset = assets[profile['source_asset']]
        source = (ROOT / 'extracted/jam/front_end_en' / asset['name']).read_bytes()
        if sha(source) != asset['sha256']:
            raise ValueError('Original asset changed')
        units = profile['logical_units']
        if set(wording['prose']) != {u['context_unit_id'].split('/')[-1] for u in units}:
            raise ValueError('Complete profile scope mismatch')
        byrow = {r['id']: r for r in asset['rows']}
        seen = set()
        entries = []
        for unit in units:
            key = unit['context_unit_id'].split('/')[-1]
            text = wording['prose'][key]
            if not text or any(ord(c) < 32 or c in '{}\\<>' for c in text):
                raise ValueError('Prose must not author physical rows or controls')
            text.encode('utf-16le')
            raw = b''.join(bytes.fromhex(byrow[i]['raw_hex']) for i in unit['original_row_ids'])
            if raw.hex() != unit['raw_hex'] or sha(raw) != unit['raw_sha256']:
                raise ValueError('Protected source group mismatch')
            if raw != source[unit['source_offset']:unit['source_offset'] + unit['source_size']]:
                raise ValueError('Source range mismatch')
            if seen.intersection(unit['original_row_ids']):
                raise ValueError('Overlapping context unit')
            seen.update(unit['original_row_ids'])
            entries.append(dict(context_unit_id=unit['context_unit_id'],
                wording_id=f'bio-{code}-draft-001:{key}', original_row_ids=unit['original_row_ids'],
                source_raw_sha256=unit['raw_sha256'], draft_prose=text,
                questions=wording.get('questions', {}).get(key, []),
                target_physical_rows=None, layout_state='NOT_AUTHORED_OR_APPROVED'))
        if wording['prose']['display_name'] != name_map[profile['actor_name_reference']['source_id']]:
            raise ValueError('Current manual-backed name differs')
        draft = dict(schema_version=1, draft_id=f'bio-{code}-draft-001',
            purpose='complete_profile_prose_proposals_with_original_physical_row_links_not_reinsertion_input',
            source_baseline=BASE, source_baseline_sha256=PINS[BASE],
            source_asset=asset['name'], source_asset_sha256=asset['sha256'],
            source_context=CONTEXT, source_context_sha256=PINS[CONTEXT],
            name_draft=NAMES, name_draft_sha256=PINS[NAMES],
            authored_input=str(Path(authored_path).resolve().relative_to(ROOT)).replace('\\', '/'),
            authored_input_sha256=sha(authored_raw), entries=entries, logical_units=len(entries),
            source_physical_rows=len(asset['rows']), physical_rows_selected_for_product_build=0,
            source_reflow_performed=False, source_controls_preserved_in_context=True,
            prose_contains_runtime_controls=False,
            consumer_followup='work/analysis/character_bio_consumer_001.json',
            independent_review='pending', human_approval=False, distribution_eligible=False,
            runtime_verified=False, selected_for_build=False,
            known_gates=['Original bytes, source row IDs, control declarations, blank rows and CRLF remain untouched.',
                'Logical prose is not a runtime row or insertion input; explicit renderer-aware layout is separate.',
                'Names of roles and fictional films, wordplay, cultural adaptation and narrator register are unapproved.',
                'No canonical translation, INF, JAM, font or ISO is changed.'])
        dp = f'workspace/text/translation/bio_{code}_draft_001.json'
        data = (json.dumps(draft, ensure_ascii=False, indent=2) + '\n').encode('utf-8')
        md = [f'# {wording["prose"]["display_name"]} 소개문 초안001', '',
            f'전체 소개문 {len(entries)}개 의미 단위의 개발용 산문 초안입니다. 원본 행과 제어문자는 별도 문맥에서 그대로 보존했습니다. 게임 삽입·줄 배치·사람 승인·실행 검증은 하지 않았습니다.', '']
        for e in entries:
            md += ['## ' + e['context_unit_id'].split('/')[-1], '', e['draft_prose'], '']
            md += ['- 검토: ' + q for q in e['questions']]
            md += ['']
        md += ['의미 단위 수는 주 문자열 표의 항목 수에 합산하지 않습니다. 기존 초안과 원본, 시험 ISO003은 변경하지 않았습니다.', '']
        planned += [(dp, data), (f'docs/bio_{code}_draft_001.md', '\n'.join(md).encode('utf-8'))]
        summary.append(dict(code=code, logical_units=len(entries), source_rows=len(asset['rows']), sha256=sha(data)))
    if any((ROOT / p).exists() for p, _ in planned):
        raise FileExistsError('Versioned output already exists')
    for p, data in planned:
        with (ROOT / p).open('xb') as f:
            f.write(data)
        if (ROOT / p).read_bytes() != data:
            raise ValueError('Final readback mismatch')
    if any((ROOT / p).read_bytes() != b for p, b in inputs.items()):
        raise ValueError('Input changed concurrently')
    print(json.dumps(summary, ensure_ascii=False, indent=2))

if __name__ == '__main__':
    prepare(sys.argv[1])
