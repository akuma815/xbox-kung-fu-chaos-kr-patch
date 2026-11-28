"""Versioned read-only source/context inventory; no translation or product writes."""
from pathlib import Path
import collections
import hashlib
import json
import re
import struct
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'workspace/scripts'))
from prepare_translation_context import parse_fes, validate_baseline

OUTPUTS = ['work/analysis/remaining_name_context_001.json',
           'docs/remaining_name_context_001.md']
INPUTS = {}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def read(rel):
    raw = (ROOT / rel).read_bytes()
    old = INPUTS.setdefault(rel, raw)
    if old != raw:
        raise ValueError('Input changed during analysis: ' + rel)
    return raw


def load(rel):
    return json.loads(read(rel))


def main():
    if any((ROOT / p).exists() for p in OUTPUTS):
        raise FileExistsError('Preserve prior evidence; choose a new version')
    source = load('workspace/text/source/global_en_strings.json')
    records = validate_baseline(source, read(source['source_path']))
    by_key = {r['key']: r for r in records}
    worklist = load('workspace/text/reports/draft_worklist_005.json')
    draft_ids = {r['id'] for r in worklist['records']}
    baseline_sha = sha(read('workspace/text/source/global_en_strings.json'))
    assert worklist['source_baseline_sha256'] == baseline_sha
    assert len(draft_ids) == 170
    ledger_raw = read('workspace/text/translation/ko_strings.json')
    assert sha(ledger_raw) == worklist['production_ledger_sha256']
    for batch in worklist['batches']:
        assert sha(read(batch['draft'])) == batch['draft_sha256']
    profile = load('workspace/config/source_profile.json')
    context = load('workspace/text/reports/translation_context_001/context_index.json')
    direct = load('workspace/text/reports/xbe_string_keys_001.json')
    assert context['source_baseline_sha256'] == baseline_sha == direct['source_baseline_sha256']
    assert sha(read('workspace/text/reports/translation_context_001/context_index.json')) == direct['context_index_sha256']
    xbe = read('extracted/disc/default.xbe')
    assert sha(xbe) == direct['xbe_sha256'] == profile['observed_metadata']['main_xbe_sha256']
    direct_by_key = {r['key']: r for r in direct['records']}
    manifest = {m['extracted_path'].replace('\\', '/'): m['sha256']
                for c in load('work/analysis/jam_containers.json')['containers'] for m in c['members']}
    cast_old = load('work/analysis/character_name_evidence_001.json')
    read('docs/character_name_evidence_001.md')

    def asset(rel):
        raw = read(rel)
        assert sha(raw) == manifest[rel], rel
        return raw

    language_rows, language_files = {}, {}
    for lang in ('en', 'fr', 'de'):
        rel = f'extracted/jam/global_{lang}/strings.inf'
        raw = asset(rel)
        assert raw[:2] == b'\xff\xfe'
        offset = 2
        language_rows[lang] = {}
        for line in raw[2:].decode('utf-16le').splitlines(keepends=True):
            blob = line.encode('utf-16le')
            assert raw[offset:offset + len(blob)] == blob
            match = re.fullmatch(r'([A-Za-z0-9_]+)\s*=\s*"(.*)"\r\n', line)
            if match:
                key = match.group(1)
                assert key not in language_rows[lang]
                language_rows[lang][key] = dict(text=match.group(2), line_offset=offset,
                                               line_size=len(blob), raw_line_hex=blob.hex(),
                                               raw_line_sha256=sha(blob))
            offset += len(blob)
        assert offset == len(raw)
        language_files[lang] = dict(path=rel, sha256=sha(raw), records=len(language_rows[lang]))
    assert len(language_rows['en']) == len(records) == 1115
    for r in records:
        assert language_rows['en'][r['key']]['raw_line_hex'] == r['raw_line_hex']

    char_keys = [q[mode]['key'] for q in cast_old['cast'] for mode in ('full', 'short')]
    pair_keys = [r['key'] for r in records if r['key'].startswith('TIT_')]
    level_keys = [key for t in pair_keys for key in ('IDS_' + t[4:], t)]
    variety_keys = [r['key'] for r in records if re.fullmatch(r'IDS_VARIETY_[A-Z]+_TITLE_[123]', r['key'])]
    save_keys = [r['key'] for r in records if re.fullmatch(r'IDS_[A-Z]+_(?:MF|DS)_SAVE', r['key'])]
    assert (len(char_keys), len(level_keys), len(variety_keys), len(save_keys)) == (18, 54, 27, 14)
    name_keys = char_keys + level_keys + variety_keys + save_keys
    assert len(set(name_keys)) == 113
    assert not ({by_key[k]['id'] for k in name_keys} & draft_ids)
    compact_keys = ['IDS_BUTTON_START', 'IDS_BUTTON_PLAY', 'IDS_BUTTON_PLAY_FILM',
                    'IDS_CHAR_TITLE_SINGLE', 'IDS_CHAR_TITLE_CPU', 'IDS_BOOL_TRUE', 'IDS_BOOL_FALSE']
    compact_keys += [r['key'] for r in records if
                     (r['key'].startswith(('IDS_LOADING', 'PLAYER_DIFFICULTY_', 'GAME_SPEED_', 'COMBAT_RULE_'))
                      and not r['key'].endswith(('_SUB', '_TITLE')))]
    compact_keys += ['IDS_LOADING_TITLE']
    compact_keys = list(dict.fromkeys(compact_keys))
    assert not ({by_key[k]['id'] for k in compact_keys} & draft_ids)
    selected = name_keys + compact_keys

    # Add complete original context strings, never authored replacements.
    support_keys = set()
    for r in records:
        k = r['key']
        if k.startswith(('LOCK_LEVEL_', 'LOCK_NC_', 'LOCK_CHARACTER_', 'LOCK_BIO_', 'LOCK_PAYOFF_',
                         'LOCK_VARIETY_', 'IDS_INSTRUCT_NC_', 'IDS_VARIETY_')) or k in (
                            'LOCK_GAME_CHAMPIONSHIP', 'LOCK_GAME_VARIETY'):
            support_keys.add(k)
        if re.fullmatch(r'IDS_(?:TITANIC|DINOSAUR|SCIFI|ADVENTURE|FOREST|KUNGFU|WAREHOUSE)_(?:MF|CS|DS)_DESC', k):
            support_keys.add(k)
        if re.fullmatch(r'IDS_NC_(?:SURVIVAL|TRAINING)_[1-4]_DESC', k):
            support_keys.add(k)
    support_keys -= set(selected)
    all_keys = set(selected) | support_keys
    exact_re = re.compile(rb'(?<![A-Za-z0-9_])(?:' + b'|'.join(
        re.escape(k.encode('ascii')) for k in sorted(all_keys, key=lambda s: (-len(s), s))) + rb')(?![A-Za-z0-9_])')
    fes_refs, txt_refs = collections.defaultdict(list), collections.defaultdict(list)
    tags_by_file, files = {}, []
    display_attrs = {'title', 'text', 'cursortext', 'subtitle', 'positivebuttontext', 'negativebuttontext', 'lock'}
    for group in ('front_end_en', 'global_en'):
        for path in sorted((ROOT / 'extracted/jam' / group).glob('*.fes')):
            rel = path.relative_to(ROOT).as_posix()
            raw = asset(rel)
            tags = parse_fes(raw)
            tags_by_file[rel] = tags
            files.append(dict(path=rel, sha256=sha(raw), kind='FES', tags=len(tags)))
            for t in tags:
                for attr, val in t['attributes'].items():
                    if val in all_keys:
                        fes_refs[val].append(dict(path=rel, sha256=sha(raw), **t, attribute=attr,
                            evidence_kind='exact_FES_attribute_reference',
                            role='display_text_attribute' if attr in display_attrs else
                                 ('enum_or_state_selector_not_text_lookup_proof' if attr in ('gamevalue', 'gamevalue2')
                                  else 'other_attribute_requires_consumer_check')))
    for group in ('global_common', 'global_en'):
        for path in sorted((ROOT / 'extracted/jam' / group).glob('*.txt')):
            rel = path.relative_to(ROOT).as_posix()
            raw = asset(rel)
            files.append(dict(path=rel, sha256=sha(raw), kind='TXT'))
            for m in exact_re.finditer(raw):
                start = raw.rfind(b'\n', 0, m.start()) + 1
                end = raw.find(b'\n', m.end())
                if end < 0:
                    end = len(raw)
                txt_refs[m.group().decode()].append(dict(path=rel, sha256=sha(raw), byte_offset=m.start(),
                    line=raw.count(b'\n', 0, m.start()) + 1, line_ascii=raw[start:end].decode('ascii'),
                    evidence_kind='exact_lexical_occurrence_comments_included_not_text_lookup_proof'))

    def direct_evidence(k):
        row = direct_by_key[k]
        for hit in row['xbe_occurrences']:
            enc = 'ascii' if hit['encoding'] == 'ascii' else 'utf-16le'
            blob = k.encode(enc)
            off = hit['file_offset']
            assert xbe[off:off + len(blob)] == blob
            va = hit['mapping']['virtual_address']
            for candidate in hit['absolute_pointer_byte_candidates']:
                off = candidate['file_offset']
                assert xbe[off:off + 4] == struct.pack('<I', va)
        return row['xbe_occurrences']

    def entry(k, category):
        return dict(id=by_key[k]['id'], key=k, category=category,
                    source_record=by_key[k], source_line_sha256=sha(bytes.fromhex(by_key[k]['raw_line_hex'])),
                    languages={lang: language_rows[lang].get(k) for lang in ('en', 'fr', 'de')},
                    present_in_worklist_005=by_key[k]['id'] in draft_ids,
                    token_candidates=re.findall(r'\\.|<[^<>\r\n]*>', by_key[k]['raw_value']),
                    fes_references=fes_refs[k], txt_occurrences=txt_refs[k], xbe_exact_key_occurrences=direct_evidence(k),
                    runtime_verified=False, font_or_layout_capacity='UNRESOLVED',
                    authored_translation=None, wording_approval='NONE', distribution_eligible=False)

    entries = [entry(k, cat) for keys, cat in ((char_keys, 'character_name'), (level_keys, 'paired_level_title'),
               (variety_keys, 'miniseries_title'), (save_keys, 'level_save_alias'),
               (compact_keys, 'compact_UI_triage')) for k in keys]

    # Byte-backed parallel pointer rows are observations, not a proved runtime index model.
    def pointer_at(off):
        va = struct.unpack_from('<I', xbe, off)[0]
        result = dict(pointer_file_offset=off, raw_hex=xbe[off:off + 4].hex(), pointer_virtual_address=va)
        if va == 0:
            return dict(result, text=None)
        for section in direct['sections']:
            if section['virtual_address'] <= va < section['virtual_address'] + section['raw_size']:
                source_off = section['file_offset'] + va - section['virtual_address']
                end = xbe.find(b'\0', source_off, source_off + 256)
                assert end >= source_off
                blob = xbe[source_off:end]
                assert all(32 <= b < 127 for b in blob)
                return dict(result, string_file_offset=source_off, text=blob.decode('ascii'),
                            string_raw_hex=xbe[source_off:end + 1].hex())
        raise ValueError('Unmapped pointer')

    tables = []
    for index in range(40):
        values = {name: pointer_at(base + index * 4) for name, base in
                  [('level_asset', 0x34f978), ('IDS_title', 0x34fa18), ('TIT_title', 0x34fab8)]}
        tables.append(dict(index=index, **values))
    assert all(tables[39][k]['text'] is None for k in ('level_asset', 'IDS_title', 'TIT_title'))
    missing_keys = sorted({r[k]['text'] for r in tables for k in ('IDS_title', 'TIT_title')
                           if r[k]['text'] and r[k]['text'] not in by_key})
    assert missing_keys == ['IDS_DOJO_DELETED_TITLE', 'TIT_DOJO_DELETED_TITLE']
    declared_levels = []
    level_raw = asset('extracted/jam/global_common/levels.txt')
    for m in re.finditer(rb'(?m)^\s*Level\s*\(\s*([a-z0-9_]+)\s*\)', level_raw):
        declared_levels.append(dict(asset_name=m.group(1).decode('ascii'), byte_offset=m.start(1),
                                    line=level_raw.count(b'\n', 0, m.start(1)) + 1))
    level_by_name = {r['asset_name']: r for r in declared_levels}
    for r in tables:
        asset_name = r['level_asset']['text']
        r['levels_txt_declaration'] = level_by_name.get(asset_name)

    pairs = []
    for key in pair_keys:
        other = 'IDS_' + key[4:]
        normalized = re.sub(r'<[0-9.]+>', '', by_key[other]['raw_value']).replace('\\n', ' ')
        save = None
        m = re.fullmatch(r'TIT_([A-Z]+)_(MAIN|DELETED)_TITLE', key)
        if m:
            candidate = 'IDS_' + m.group(1) + ('_MF_SAVE' if m.group(2) == 'MAIN' else '_DS_SAVE')
            if candidate in save_keys:
                save = by_key[candidate]['id']
        slots = [r['index'] for r in tables if r['TIT_title']['text'] == key]
        pairs.append(dict(id='level-title:' + key[4:-6], formatted_id=by_key[other]['id'],
                          plain_id=by_key[key]['id'], save_alias_id=save,
                          English_equal_after_scale_and_newline_removal=normalized == by_key[key]['raw_value'],
                          parallel_table_slots=slots,
                          inference_limit='Same suffix and matching English words; table alignment is static evidence, not executed consumer proof'))
    assert all(p['English_equal_after_scale_and_newline_removal'] for p in pairs)

    cast = []
    variety_aliases = {'XUITAN': 'XUI', 'ANG_WU': 'SHAO'}
    for old in cast_old['cast']:
        token = old['internal_key_token']
        full = old['full']['key']
        bio_rel = 'extracted/jam/front_end_en/' + old['bio_asset']
        bio = asset(bio_rel)
        assert sha(bio) == old['bio_sha256']
        header = old['bio_header']['source_text'].encode('utf-16le')
        off = old['bio_header']['offset']
        assert bio[off:off + len(header)] == header
        title_refs = [r for r in fes_refs[full] if r['attribute'] == 'title']
        bio_links = [dict(path=r['path'], title_reference=r, scroll_tags=[t for t in tags_by_file[r['path']]
                     if t['attributes'].get('textfile') == old['bio_asset']]) for r in title_refs]
        assert title_refs and all(r['scroll_tags'] for r in bio_links)
        alias = variety_aliases.get(token, token)
        cast.append(dict(internal_token=token, full_id=old['full']['id'], short_id=old['short']['id'],
                         bio=old['bio_header'], bio_path=bio_rel, bio_sha256=sha(bio), bio_links=bio_links,
                         miniseries_key_token=alias,
                         miniseries_ids=[by_key[k]['id'] for k in variety_keys if k.startswith('IDS_VARIETY_' + alias + '_')],
                         alias_status='Source-key family association; runtime miniseries selection not verified',
                         approved_korean_name=None))

    # The 60-byte title/description/lock neighborhoods establish SHA0/WU and XUI/XUITAN lexical ties.
    variety_neighborhoods = []
    for k in variety_keys:
        candidates = [c for h in direct_by_key[k]['xbe_occurrences'] for c in h['absolute_pointer_byte_candidates']
                      if 0x351368 <= c['file_offset'] <= 0x351980
                      and (c['file_offset'] - 0x351368) % 60 == 0]
        assert len(candidates) == 1
        off = candidates[0]['file_offset']
        neighbor = dict(title=pointer_at(off), description=pointer_at(off + 36), lock=pointer_at(off + 40),
                        inference_limit='Adjacent pointer fields verified; no structure-layout or executed dispatch claim')
        assert neighbor['title']['text'] == k
        assert neighbor['description']['text'] == k.replace('_TITLE_', '_DESC_')
        variety_neighborhoods.append(neighbor)

    screens = [dict(path=rel, screen=next((t for t in tags if t['tag'] == 'SCREEN'), None),
                    level_select=[t for t in tags if t['tag'] == 'LEVELSELECT'])
               for rel, tags in tags_by_file.items() if any(t['tag'] == 'LEVELSELECT' for t in tags)]
    recommended = char_keys + [k for k in level_keys if k.startswith(('IDS_NC_TRAIN_', 'TIT_NC_TRAIN_'))]
    assert len(recommended) == 26
    summary = dict(canonical_records=1115, previously_authored_worklist_005=170,
                   character_name_records=18, character_entities=9, paired_level_title_records=54,
                   paired_level_entities=27, miniseries_title_records=27, save_alias_records=14,
                   total_name_records=113, name_records_already_authored=0,
                   compact_UI_triage_records=len(compact_keys), recommended_next_batch_records=26,
                   table_key_candidates_absent_from_canonical=missing_keys,
                   runtime_performed=False, translations_authored=0)
    limits = [
        'This is a versioned research inventory, not a translation draft or a product-build input.',
        '113 names are a declared source-table subset, not the entire game, all levels, or a completion percentage.',
        'FES gamevalue references select enums/state; only text-facing attributes are classified as display references.',
        'Exact XBE keys and matching pointer bytes do not prove executed localization lookups. Aligned arrays remain static observations.',
        'TXT scans retain comments and enum uses; lexical hits cannot prove screen display.',
        'French and German can adapt jokes differently; they are comparison evidence and cannot override English automatically.',
        'All Korean wording, pronunciation choices, token policy applicability, font coverage and rendered layout still require their own review.',
        'Source ISO hash is recorded from source_profile, not rehashed in this task. Extracted INF/FES/TXT hashes and XBE bytes were revalidated.',
        'No UI, input, emulator, translation draft, source asset, font, ISO or previous report was changed.',
    ]
    result = dict(schema_version=1, inventory_id='remaining-name-context-001', date='2026-11-07',
                  purpose='read_only_source_context_inventory_not_build_input', source_profile=profile,
                  summary=summary, language_sources=language_files, scanned_assets=files,
                  inputs={k: sha(v) for k, v in INPUTS.items()}, records=entries,
                  character_entities=cast, level_title_pairs=pairs,
                  parallel_level_pointer_rows=tables, missing_table_source_keys=missing_keys,
                  miniseries_pointer_neighborhoods=variety_neighborhoods,
                  level_select_screens=screens,
                  supporting_original_records=[entry(k, 'context_only_not_batch') for k in sorted(support_keys)],
                  recommended_next_batch=dict(scope='9 full/short character pairs plus 4 formatted/plain training-title pairs',
                       ids=[by_key[k]['id'] for k in recommended],
                       original_strings=[dict(id=by_key[k]['id'], text=by_key[k]['raw_value']) for k in recommended],
                       reason='Explicit FES character/bio links; training pairs have clear complete source and existing basic/advanced combo terminology context.',
                       human_decisions=['Full and short Korean character names; Xui pronunciation remains unresolved.',
                                        'Captain Won Ton transliteration and name-joke treatment remain unresolved.',
                                        'Way/terrible/swift phrasing and relationship of Swift Strike to counter-attacks.'],
                       authoring_started=False, approval='NONE'), limits=limits)

    # Human-readable report contains every complete EN/FR/DE name, plus the bounded next batch.
    md = ['# Remaining character and level-name context 001', '',
          '## Result', '',
          '113 unhandled source-table name records: 18 character labels, 54 paired level titles, 27 miniseries titles and 14 save aliases. All are absent from draft_worklist_005 (170 authored records). No translation was written.', '',
          'The strongest next bounded package is 26 records: nine full/short character-name pairs and four formatted/plain training-title pairs. This is a proposal, not wording approval or permission to merge.', '',
          'The JSON companion preserves all raw source lines, exact IDs, language offsets/hashes, FES tags, TXT contexts and rechecked XBE key/pointer byte coordinates. Complete strings below keep literal \\n and scale tokens.', '',
          '## Findings and uncertainties', '',
          '- All nine full names and all short labels retain the same spelling in EN/FR/DE. FES biography titles explicitly reference PLAYER_* names; selection cursortext references IDS_PLAYER_*_SHORT. Do not count gamevalue enum selectors as proof of text display.',
          '- Internal LAM/SPANKY/CHIKI/ANG_WU are not alternate on-screen names. The source names are Master Sho-Yu/Candi Roll/Monkey/Shao Ting. XUITAN player keys use XUI miniseries keys; ANG_WU player keys use SHAO miniseries keys and WU locks. Their pointer neighborhoods are recorded, but the dispatch has not been executed.',
          '- Xui is spelled Xui, not Xiu. Source text does not settle Korean pronunciation. Captain Won Ton is spaced exactly this way; pronunciation/loanword choice and the food-name joke are human decisions. Chop & Styx is the paired full name, with only Chop in the short field. The earlier character-name report documents bio/role distinctions and the limited Korean press evidence for Shao Ting.',
          '- All 27 IDS_/TIT_ pairs match after removing only scale tokens and replacing literal newline escapes with spaces. This proves a textual pairing, not a shared layout or a license to copy scale/newlines between consumers.',
          '- The XBE has parallel 40-slot observations at file offsets 0x34F978 (asset strings), 0x34FA18 (IDS titles), 0x34FAB8 (TIT titles), with a null sentinel at slot39. Slot18 pairs dojo_deleted_scene with WAREHOUSE_MAIN. Slot20 pairs warehouse with WAREHOUSE_DELETED. Do not derive display names from asset folders.',
          '- Slot23 points to IDS_DOJO_DELETED_TITLE and TIT_DOJO_DELETED_TITLE with mystic. Neither key exists in the canonical English table. They remain unresolved, not dead, excluded, or new authored translation rows. The 27 title pairs are not an all-level denominator.',
          '- Seal of Destiny is animal-related in the same-disc FR Phoque du destin / DE Robbe des Schicksals comparison. The English closing-scene description says Rescue The Drowning Actors! This supports the animal sense over a stamp/seal, but does not settle Korean title/joke wording.',
          '- Close Encounter of the Worst Kind is singular in the title pair, while LOCK_GAME_CHAMPIONSHIP says Close Encounters Of The Worst Kind. Keep the original discrepancy visible when coordinating an adopted title; do not edit protected source strings.',
          '- The film-title spoofs (Fry Hard, Enter the Dino, Tomb Robber and others) need consistent title adaptation decisions. FR/DE demonstrate different adaptations, not an authorized Korean film-title mapping.',
          '- The Way of the Swift Strike has description Learn To "Counter" Attacks With Quickness! Do not equate it automatically to the generic fast-attack action. Basic/Advanced Combo title pairs should align with existing training draft terminology.',
          '- Miniseries titles encode difficulty in parentheses and literal newline tokens. IDS_VARIETY_SHAO_TITLE_2 contains (HARD ) with a trailing space inside the parentheses. Preserve that source evidence and separately review target layout.',
          '- The compact UI appendix covers 28 common remaining candidates. Start/Play Reel/Select a Character have direct text-facing FES links; Play, game-speed and difficulty labels lack exact XBE/FES keys in the scanned catalog. They remain candidates requiring dynamic consumer tracing, not unused strings.', '',
          '## Recommended next package: 26 exact originals', '']
    for k in recommended:
        md.append('- `' + by_key[k]['id'] + '` = `' + by_key[k]['raw_value'] + '`')
    for keys, title in ((char_keys, 'All character labels'), (level_keys, 'All formatted/plain level titles'),
                        (variety_keys, 'All miniseries titles'), (save_keys, 'All save aliases'),
                        (compact_keys, 'Compact UI triage candidates')):
        md += ['', '## ' + title, '']
        for k in keys:
            r = next(e for e in entries if e['key'] == k)
            md += ['### ' + r['id'], '', '- EN: `' + r['languages']['en']['text'] + '`',
                   '- FR: `' + r['languages']['fr']['text'] + '`' if r['languages']['fr'] else '- FR: missing',
                   '- DE: `' + r['languages']['de']['text'] + '`' if r['languages']['de'] else '- DE: missing']
            display = [f for f in r['fes_references'] if f['role'] == 'display_text_attribute']
            other = [f for f in r['fes_references'] if f['role'] != 'display_text_attribute']
            examples = [f"{q['path']}:{q['line']} {q['tag']}.{q['attribute']}" for q in display[:2]]
            md += [f"- Evidence: display FES {len(display)}, enum/other FES {len(other)}, TXT lexical {len(r['txt_occurrences'])}, XBE exact-key occurrences {len(r['xbe_exact_key_occurrences'])}." + (' Examples: ' + '; '.join(examples) if examples else ''), '']
    md += ['## Scope and verification limits', ''] + ['- ' + v for v in limits]
    md += ['', 'Reproduce with `python -B work/analysis/build_remaining_name_context_001.py` only in a clean versioned destination. Existing outputs intentionally stop the script before writes.',
           'No source or prior evidence files were changed. Product-build selection and worklist_005 stay unchanged.', '']
    blobs = [(json.dumps(result, ensure_ascii=False, indent=2) + '\n').encode('utf-8'), '\n'.join(md).encode('utf-8')]
    for rel, before in INPUTS.items():
        assert (ROOT / rel).read_bytes() == before, rel
    for rel, blob in zip(OUTPUTS, blobs):
        with (ROOT / rel).open('xb') as f:
            f.write(blob)
        assert (ROOT / rel).read_bytes() == blob
    assert json.loads((ROOT / OUTPUTS[0]).read_bytes()) == result
    print(json.dumps(dict(summary=summary, outputs={p: sha((ROOT / p).read_bytes()) for p in OUTPUTS},
                          protected_input_files_checked=len(INPUTS)), ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
