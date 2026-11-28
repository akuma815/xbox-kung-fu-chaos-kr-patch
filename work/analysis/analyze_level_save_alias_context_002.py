"""Read-only original-revision saved-film name analysis. Creates only two new reports.

Reproduce: python work/analysis/analyze_level_save_alias_context_002.py --check
No game calls, emulation, saves, UI, translations, build or source writes.
"""
from pathlib import Path
import hashlib
import json
import re
import struct
import sys
import capstone

ROOT = Path(__file__).resolve().parents[2]
OUT_JSON = ROOT / 'work/analysis/level_save_alias_context_002.json'
OUT_MD = ROOT / 'docs/level_save_alias_context_002.md'
INPUTS = {}


def sha(b):
    return hashlib.sha256(b).hexdigest()


def read(rel):
    raw = (ROOT / rel).read_bytes()
    prior = INPUTS.setdefault(rel, raw)
    assert prior == raw, rel
    return raw


def load(rel):
    return json.loads(read(rel))


def units(s):
    return len(s.encode('utf-16le')) // 2


def main():
    check = '--check' in sys.argv
    if not check and (OUT_JSON.exists() or OUT_MD.exists()):
        raise FileExistsError('Preserve prior evidence; use --check or a new version.')
    source_rel = 'workspace/text/source/global_en_strings.json'
    source = load(source_rel)
    assert sha(INPUTS[source_rel]) == '96b91e6ff7ed23badcce6ec275e83284fa0bd3517dae1e3662432cbdcc5ea149'
    rows = {x['key']: x for x in source['records']}
    source_inf = read(source['source_path'])
    assert sha(source_inf) == source['source_sha256']
    for r in rows.values():
        raw = bytes.fromhex(r['raw_line_hex'])
        assert raw == source_inf[r['line_offset']:r['line_offset'] + r['line_size']]
        assert raw == (r['prefix'] + r['raw_value'] + r['suffix']).encode('utf-16le')
    original_context = load('work/analysis/remaining_name_context_001.json')
    selected = [r for r in original_context['records'] if r['category'] == 'level_save_alias']
    assert len(selected) == 14
    xbe = read('extracted/disc/default.xbe')
    assert sha(xbe) == 'ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635'
    base = struct.unpack_from('<I', xbe, 0x104)[0]
    count, table_va = struct.unpack_from('<II', xbe, 0x11c)
    sections = [struct.unpack_from('<5I', xbe, table_va - base + i * 56)[1:] for i in range(count)]

    def off(va):
        return next(o + va - a for a, s, o, z in sections if a <= va < a + min(s, z))

    def va(offset):
        return next(a + offset - o for a, s, o, z in sections if o <= offset < o + z)

    def cstring(address, wide=False):
        p = off(address)
        if wide:
            z = p
            while xbe[z:z+2] != b'\0\0':
                z += 2
            return xbe[p:z].decode('utf-16le')
        return xbe[p:xbe.index(b'\0', p)].decode('ascii')

    def byte_hits(needle):
        pos = 0
        hits = []
        while (pos := xbe.find(needle, pos)) >= 0:
            try:
                mapped = hex(va(pos))
            except StopIteration:
                mapped = None
            hits.append(dict(file_offset=pos, va=mapped))
            pos += 1
        return hits

    ranges = [
        ('save_slot_scan_and_name_composition', 0x13a550, 0x13a6fc),
        ('save_dispatch', 0x13a752, 0x13a797),
        ('slot_gap_and_empty_list', 0x13aa3a, 0x13aa99),
        ('immediate_title_factory_and_layout', 0x13aca7, 0x13ad95),
        ('raw_text_factory', 0x138060, 0x1380d0),
        ('style20_loader', 0x137cbf, 0x137ce2),
        ('lookup_returns_value_pointer', 0x136a20, 0x136ae2),
        ('inf_value_pointer_and_terminator', 0x136890, 0x1368ff),
        ('text_constructor_copy_and_escape_flag', 0x136af0, 0x136be7),
        ('font_tables_and_newline_branch', 0x136bf6, 0x136ca0),
        ('wide_length_concat_copy', 0x20886c, 0x2088c8),
        ('wide_bounded_copy', 0x208996, 0x2089d3),
        ('wide_substring_match', 0x208bdc, 0x208c3a),
        ('save_wrapper', 0x19ed30, 0x19edcc),
        ('save_enumeration_wrapper', 0x19edd0, 0x19ee84),
        ('hex_digit', 0x1d726f, 0x1d7283),
        ('wide_name_to_directory_hash', 0x1d7283, 0x1d7315),
        ('hash_math_helpers', 0x209340, 0x209414),
        ('save_create_and_metadata_write', 0x1d76c6, 0x1d7929),
        ('wide_format_count_units', 0x209446, 0x2094b6),
        ('metadata_name_reader', 0x1d735d, 0x1d74e8),
        ('enumerated_record_name_and_path', 0x1d74e8, 0x1d75ea),
        ('enumeration_first', 0x1d79f9, 0x1d7b00),
        ('enumeration_next', 0x1d7b00, 0x1d7b47),
        ('list_record_defaults', 0x153b80, 0x153b9c),
        ('list_enumeration_and_numeric_sort_key', 0x15acf0, 0x15adbe),
        ('list_alias_recognition', 0x15aea4, 0x15af88),
        ('list_texture_from_recognized_type', 0x15af95, 0x15afd0),
        ('list_thumbnail_from_recognized_type', 0x15b0a7, 0x15b0e7),
        ('list_persisted_title_factory', 0x15b180, 0x15b1cb),
        ('list_title_layout', 0x15b210, 0x15b2cd),
        ('playback_uses_directory_path', 0x15c6a0, 0x15c762),
        ('playback_appends_replay_filename', 0x19ec90, 0x19ed2a),
        ('deletion_uses_saved_display_name', 0x15c820, 0x15c927),
    ]
    md = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_32)
    evidence = []
    for name, start, end in ranges:
        raw = xbe[off(start):off(start) + end - start]
        decoded = list(md.disasm(raw, start))
        assert sum(i.size for i in decoded) == len(raw), name
        evidence.append(dict(id=name, start=hex(start), end_exclusive=hex(end),
                             file_offset=off(start), bytes_hex=raw.hex(), sha256=sha(raw),
                             instructions=[dict(va=hex(i.address), bytes_hex=i.bytes.hex(),
                                                mnemonic=i.mnemonic, operands=i.op_str) for i in decoded]))
    # Check previously recorded evidence independently; do not import old generators with write side effects.
    prior_reports = ['work/analysis/finalcut_consumers_001.json',
                     'work/analysis/font_asset_loading_001.json',
                     'work/analysis/ui_font_requirements_003.json',
                     'work/analysis/inf_escape_policy_001.json']
    for path in prior_reports:
        load(path)
    finalcut = json.loads(INPUTS[prior_reports[0]])
    for item in finalcut['evidence']:
        raw = bytes.fromhex(item['bytes_hex'])
        assert xbe[item['file_offset']:item['file_offset'] + len(raw)] == raw

    manifest = {m['extracted_path'].replace('\\', '/'): m['sha256']
                for c in load('work/analysis/jam_containers.json')['containers'] for m in c['members']}
    languages = {}
    for lang in ('en', 'fr', 'de'):
        path = f'extracted/jam/global_{lang}/strings.inf'
        blob = read(path)
        assert sha(blob) == manifest[path]
        assert blob[:2] == b'\xff\xfe'
        languages[lang] = {}
        offset = 2
        for line in blob[2:].decode('utf-16le').splitlines(keepends=True):
            raw = line.encode('utf-16le')
            match = re.fullmatch(r'([A-Za-z0-9_]+)\s*=\s*"(.*)"\r\n', line)
            if match:
                languages[lang][match[1]] = dict(text=match[2], line_offset=offset,
                                                line_size=len(raw), raw_line_hex=raw.hex(),
                                                raw_line_sha256=sha(raw), utf16_units=units(match[2]))
            offset += len(raw)
        assert offset == len(blob)

    keys = {r['key'] for r in selected}
    pointer_table = []
    for i in range(40):
        address = 0x35de88 + i * 4
        value = struct.unpack_from('<I', xbe, off(address))[0]
        pointer_table.append(dict(index=i, level_index=i // 3, mode_index=i % 3,
                                  va=hex(address), file_offset=off(address),
                                  bytes_hex=xbe[off(address):off(address)+4].hex(),
                                  target_va=hex(value), key=cstring(value) if value else None))
    assert {r['key'] for r in pointer_table if r['key']} == keys
    assert sum(bool(r['key']) for r in pointer_table) == 14

    direct_references = {k: [] for k in keys}
    scanned = []
    pattern = re.compile(rb'(?<![A-Za-z0-9_])(?:' + b'|'.join(k.encode() for k in sorted(keys)) + rb')(?![A-Za-z0-9_])')
    for group in ('front_end_en', 'global_en', 'global_common'):
        for path in sorted((ROOT / 'extracted/jam' / group).iterdir()):
            if path.suffix.lower() not in ('.fes', '.txt'):
                continue
            rel = path.relative_to(ROOT).as_posix()
            raw = read(rel)
            assert sha(raw) == manifest[rel]
            scanned.append(dict(path=rel, sha256=sha(raw)))
            for match in pattern.finditer(raw):
                direct_references[match[0].decode()].append(dict(path=rel, file_offset=match.start()))
    assert not any(direct_references.values())

    title_draft_rel = 'workspace/text/translation/level_titles_draft_001.json'
    title_draft = load(title_draft_rel)
    title_candidates = {r['id']: r['draft_text'] for r in title_draft['entries']}
    # The ledger and current draft are integrity witnesses, never inputs to a product build here.
    read('workspace/text/translation/ko_strings.json')

    def hash_name(s):
        # Independent host arithmetic model derived from 0x1d7283, NOT execution or a saved game.
        h = 0
        raw = s.encode('utf-16le')
        for (unit,) in struct.iter_unpack('<H', raw):
            h = (h * 0x10000 + unit) % ((1 << 48) - 59)
        return f'{h:012X}'

    entries = []
    for old in selected:
        key = old['key']
        table_row = next(x for x in pointer_table if x['key'] == key)
        key_address = int(table_row['target_va'], 16)
        occurrences = byte_hits(key.encode('ascii'))
        ptr_hits = byte_hits(struct.pack('<I', key_address))
        assert len(occurrences) == len(ptr_hits) == 1
        assert ptr_hits[0]['va'] == table_row['va']
        for lang in languages:
            assert languages[lang][key]['raw_line_hex'] == old['languages'][lang]['raw_line_hex']
        stem = key[4:].replace('_MF_SAVE', '_MAIN').replace('_DS_SAVE', '_DELETED')
        title_id = 'global_en:TIT_' + stem + '_TITLE'
        candidate = title_candidates.get(title_id)
        samples = []
        for lang in ('en', 'fr', 'de'):
            alias = languages[lang][key]['text']
            separator = languages[lang]['IDS_FINAL_CUT_SEPERATOR']['text']
            full = '99' + separator + ' ' + alias
            samples.append(dict(language=lang, slot=99, alias_utf16_units=units(alias),
                                separator_utf16_units=units(separator), complete_name=full,
                                complete_name_utf16_units=units(full),
                                complete_name_bytes_excluding_nul=len(full.encode('utf-16le')),
                                fits_127_unit_complete_name=units(full) <= 127,
                                derived_directory_component=hash_name(full),
                                model_only_not_an_actual_save=True))
        entries.append(dict(id=old['id'], key=key, source_record=rows[key],
                            source_line_sha256=sha(bytes.fromhex(rows[key]['raw_line_hex'])),
                            languages={lang: languages[lang][key] for lang in languages},
                            table_row=table_row, xbe_key_occurrences=occurrences,
                            xbe_pointer_byte_occurrences=ptr_hits,
                            direct_fes_txt_references=direct_references[key],
                            consumers=['saved_title_composition', 'SaveMeta.xbx_Name',
                                       'hashed_directory_identity', 'save_success_title_display',
                                       'loaded_title_display', 'stage_mode_substring_recognition'],
                            original_slot99_models=samples,
                            related_full_title_candidate=dict(source_path=title_draft_rel,
                                id=title_id, text=candidate, utf16_units=units(candidate) if candidate else None,
                                status='copied_existing_unapproved_context_not_a_save_alias_translation'),
                            authored_translation=None, runtime_verified=False,
                            distribution_eligible=False))

    literals = []
    for name, address, wide in [
        ('hardcoded_name_space', 0x2eed00, True),
        ('separator_key', 0x2eed04, False),
        ('replay_append_save', 0x2dbd2c, False), ('save_root', 0x2dbd38, False),
        ('replay_append_load', 0x2dbd3c, False), ('metadata_filename', 0x2d30dc, False),
        ('metadata_name_key', 0x2d3144, True), ('metadata_line_end', 0x2d3194, True),
        ('metadata_nocopy', 0x2d319c, True), ('metadata_format', 0x2d31bc, True),
        ('metadata_format_nocopy', 0x2d31dc, True), ('style20', 0x2ef60c, False)]:
        text = cstring(address, wide)
        raw = (text + '\0').encode('utf-16le' if wide else 'ascii')
        assert xbe[off(address):off(address)+len(raw)] == raw
        literals.append(dict(id=name, va=hex(address), file_offset=off(address),
                             encoding='utf-16le' if wide else 'ascii', text=text, bytes_hex=raw.hex()))

    font_rel = 'extracted/jam/global_en/fontstyle.txt'
    font_raw = read(font_rel)
    font_match = re.search(rb'CFontStyleTemplate STYLE_FINAL_CUT_TITLE\s*\{[^}]+\}', font_raw)
    assert font_match and b'FONT_SIMPLE' in font_match[0] and b'FontScale ( 0.9 )' in font_match[0]
    assert sha(font_raw) == manifest[font_rel]
    font_table = []
    for a in (0x3608c8, 0x3608d8):
        v = struct.unpack_from('<I', xbe, off(a))[0]
        font_table.append(dict(va=hex(a), file_offset=off(a), bytes_hex=xbe[off(a):off(a)+4].hex(),
                               target_va=hex(v), value=cstring(v)))
    assert {x['value'] for x in font_table} == {'fe_font_simple', 'fe_font_simple.abc'}
    floats = {}
    for a in (0x30ab90, 0x30af90, 0x30b09c, 0x30ac70, 0x30ac00, 0x30b098, 0x30ae54, 0x30b0ec):
        floats[hex(a)] = dict(value=struct.unpack_from('<f', xbe, off(a))[0],
                             file_offset=off(a), bytes_hex=xbe[off(a):off(a)+4].hex())

    result = dict(schema_version=1, analysis_id='level_save_alias_context_002',
        purpose='source_context_only_not_translation_or_build_input',
        scope='Original XBE plus unchanged EN/FR/DE strings and existing title candidates; file-only static analysis.',
        summary=dict(alias_records=14, table_nonnull_entries=14, direct_fes_txt_hits=0,
            saved_name_encoding='UTF-16LE NUL-terminated 16-bit code units',
            complete_name_safe_capacity_utf16_units=127, complete_name_buffer_bytes=256,
            alias_safe_capacity_for_two_digit_slot_and_one_unit_separator=123,
            storage_limit_is_not_a_rendering_fit_claim=True, runtime_verified=False,
            translations_authored=0, actual_saves_created=0, build_performed=False),
        entries=entries, pointer_table=pointer_table,
        table_base_byte_references={hex(a): byte_hits(struct.pack('<I', a)) for a in (0x35de88, 0x35de90)},
        separator_records={lang: languages[lang]['IDS_FINAL_CUT_SEPERATOR'] for lang in languages},
        literals=literals, evidence=evidence,
        capacity=dict(composition_buffer=dict(start='save routine stable ESP+0xc8', bytes=256,
            initialized_by='word zero + 0x3f dwords + final word at 0x13a63c..0x13a65e',
            safe_payload_units=127, terminator_units=1,
            enforcement='No bound check in wide copy/concat; 127 is an evidence-derived safety contract, not a proved graceful rejection threshold.'),
            enumeration_record=dict(bytes=0x344, name_offset=0x244, name_buffer_bytes=0x100,
                name_capacity_units_including_nul=128, reader_count=128,
                reader_behavior='0x1d7492..0x1d74b1 takes min(value length,count-1), word-copies, explicitly NUL-terminates.'),
            formula='alias_units <= 127 - decimal_slot_units - separator_units - 1 hardcoded space',
            normal_slots='1..99 supported by existing-name first-two-unit parse, 99-entry scan, max<99 increment and bounded gap scan; malformed/foreign record behavior not exhaustively audited.',
            metadata=dict(encoding='UTF-16LE with U+FEFF BOM',
                format='BOM + Name= + complete_name + CRLF + NoCopy=1 + CRLF',
                format_buffer_units=152, selected_by_save_flag=1,
                overhead_units_excluding_nul=18,
                units_at_complete_name_cap_excluding_nul=145,
                caveat='Formatter internals beyond count-unit wrapper not exhaustively audited; 127-name contract stays below this buffer.'),
            unicode='Limits count 16-bit units, not graphemes or glyphs. BMP Hangul consumes one; a supplementary scalar consumes two. No surrogate-aware display claim.'),
        dataflow=dict(composition='decimal slot + lookup IDS_FINAL_CUT_SEPERATOR + hardcoded U+0020 + localized alias; no player name, timestamp or IDS_FC_SAVE_NAME in this inspected chain.',
            persistence='0x19ed30 passes complete name to 0x1d76c6; name feeds directory hash and UTF-16 SaveMeta.xbx Name=. Returned ASCII directory path is used for replay.dat.',
            directory_hash='h=0; for each unsigned UTF-16 unit: h=(h*65536+unit) mod (2^48-59); output 12 uppercase hexadecimal ASCII digits. The file payload name is fixed replay.dat, not raw Korean prose.',
            reload='0x19edd0 enumerates records through 0x1d79f9/0x1d7b00; 0x1d74e8 reads SaveMeta.xbx Name into +0x244 and keeps ASCII directory at +0x140; list displays that stored name, not a newly translated title.',
            recognition='0x15aec0..0x15af6a looks up the 14 current localized aliases and performs case-sensitive wide substring search inside persisted Name; sets level/mode +0x20/+0x24 for texture tables.',
            no_match='0x153b80 initializes level/mode to 0/0. No-match path preserves those defaults and therefore selects table index 0 graphics; no runtime observation claimed.',
            playback='Selected-record playback passes actual enumerated directory+0x140 to 0x19ec90, which appends replay.dat. Alias mismatch is not proved to prevent replay loading.',
            compatibility='Translated or revised alias wording changes future name hashes and can stop old/other-language stored names matching current aliases. Existing name text remains stored in its original language. Full load/delete/backward-compatibility claims remain open.'),
        display=dict(immediate=dict(call='0x13aceb -> 0x138060', numeric_style=20, text='composed name buffer'),
            loaded=dict(call='0x15b1b8 -> 0x136af0', style_pointer='manager+0xbc', text='enumerated record+0x244'),
            style_name='STYLE_FINAL_CUT_TITLE', source_style=dict(path=font_rel, sha256=sha(font_raw),
                byte_offset=font_match.start(), raw_ascii=font_match[0].decode('ascii')),
            family='FONT_SIMPLE', scale=0.9, tables=font_table,
            escape_disable_initial=0,
            raw_storage_vs_display='Copy/hash/metadata preserve raw code units. Constructor enables backslash+n handling. All FR aliases contain one literal two-unit newline opcode; EN/DE aliases do not. No translation or escape normalization applied.',
            layout=dict(widget_X='widget+0x0c multiplied by 640', widget_Y='widget+0x10 multiplied by 480',
                immediate_four_fields=['X-320+75', 'Y-240+135', 'X+395', 'Y+375'],
                list_four_fields=['X-320+75', 'Y-240+120+68*row', 'X+395', 'Y+360+68*row'],
                field2_minus_field0=640, field3_minus_field1=480, row_pitch=68,
                correction='Supersedes context001: constants 75/395 and 120/360 are not the full expressions. Fsubr changes only the top x87 value; the retained X/Y feed the other fields.',
                caveat='These are four constructor/layout field values at object+0x3c/+0x4c. Their final clipping/visible area is not established; do not treat 640x480 field differences as a visible text capacity.'),
            literals_float_values=floats),
        scanned_fes_txt=scanned,
        unknowns=[
            'No actual save, reset, reload, Xbox dashboard display, rendering, glyph residency, controller operation or emulator test was performed.',
            '127 full-name code units is the safe storage contract from construction/readback buffers. No runtime graceful overlength handling or rendered maximum has been established.',
            'Korean glyph coverage and ink/metrics, clipping, line wrapping and menu row overlap need separate candidate-specific checks; source rectangle is not layout approval.',
            'Current localized substring recognition is joined to graphics selection, not every consumer of stage/mode fields. Full old-save and cross-language compatibility remains unverified.',
            'Malformed/foreign saved names, embedded raw CRLF/NUL, collisions, directory errors and all name-hash deletion paths were not exhaustively audited.',
            'The 14 exact keys and all 40 table cells were checked, but raw-pointer scans are not exhaustive indirect-writer or dynamic-reference proofs.',
            'Existing full Korean film-title candidates are copied only as context. No saved-film alias has been translated or approved, and no build selection changed.',
            'No user-entered name was found in the joined composition chain; this is not a whole-game name-entry audit.',
            'Actual enum field writers and every natural level/mode entry route are not exhaustively traced; mapping is supported by table key identities and the current-state indexing arithmetic.'
        ],
        source_hashes={p: sha(v) for p, v in sorted(INPUTS.items())},
        verification=dict(all_1115_source_records_match_original_bytes=True,
            all_14_aliases_have_one_table_pointer=True, table_row_values_validated=True,
            all_instruction_windows_decode_fully=True, prior_finalcut_bytes_revalidated=True,
            complete_name_models='42 original-language slot99 arithmetic examples only, no game execution',
            inputs_unchanged_at_finish=True))

    lines = [
        '# Saved-film level alias context 002', '',
        '## Result', '',
        'All 14 aliases are localized components of a persisted Final Cut name. They are not mere labels and are not literal filesystem filenames. The complete title feeds both UTF-16 SaveMeta.xbx metadata and the hash used for its ASCII directory name. It is displayed immediately after saving and again from metadata in the Final Cut list.', '',
        '**Conservative storage contract: complete name at most 127 UTF-16 code units (254 bytes plus 2-byte NUL). With a two-digit slot, one-unit separator and one hardcoded space, an alias has at most 123 units. This is not a rendered-width limit and is not enforced by the unbounded concatenation routine.**', '',
        'Important compatibility result: list construction searches each persisted name for the CURRENT localized aliases to recover stage/mode graphics. Renaming an alias can therefore change recognition of old saves. The loader keeps and displays the old stored title, and playback uses the enumerated directory path; this evidence does not establish that old replay files become unloadable.', '',
        'File-only analysis. No source/canonical/draft/build edits, game process, UI, emulator, actual save or ISO. Only this report, its JSON and its new generator were created.', '',
        '## Reproduction and source identity', '',
        '`python work/analysis/analyze_level_save_alias_context_002.py --check` recomputes both reports and requires byte equality without rewriting them. Omit --check only for first creation; existing outputs cause refusal.', '',
        f"- Original XBE SHA-256: {sha(xbe)}.",
        f"- Source JSON SHA-256: {sha(INPUTS[source_rel])}.",
        '- JSON: work/analysis/level_save_alias_context_002.json. It contains all 14 unchanged source records, EN/FR/DE line bytes/hashes, 40 pointer-table cells, raw pointer hits, 34 bounded disassembly windows with exact bytes, literals, candidate-title links and explicit unknowns.', '',
        '## Actual construction and table population', '',
        'At 0x13a6b2..0x13a6e6, table index = 3 * current-state field +0x3c + field +0x40. Table base is 0x35de88. Its seven populated groups each contain MF, null, DS. All 14 keys have exactly one ASCII occurrence and one raw pointer occurrence, in this table. There were no exact key references in the bounded EN frontend/global/shared FES/TXT domain; this does not prove absence of every indirect consumer.', '',
        '| Key | Table cell | Level/mode | EN original | Related existing full Korean title (context only) |',
        '|---|---|---|---|---|',
    ]
    for r in entries:
        t = r['table_row']
        lines.append(f"| {r['key']} | {t['va']} | {t['level_index']}/{t['mode_index']} | {r['source_record']['raw_value']} | {r['related_full_title_candidate']['text'] or 'not present'} |")
    lines += [
        '', 'The seven level indices are KUNGFU, FOREST, ADVENTURE, TITANIC, DINOSAUR, SCIFI, WAREHOUSE. MF uses mode 0 and DS mode 2. Remaining table cells through index 39 are zero. This maps the actual original keys; it does not infer semantics from the suffix alone.', '',
        'Construction at 0x13a638..0x13a6f4 is:',
        '1. Decimal selected slot via 0x208a37, copied as words via 0x2088ac.',
        '2. Localized IDS_FINAL_CUT_SEPERATOR, then hardcoded U+0020.',
        '3. Localized table-selected alias, appended by 0x208882.',
        'No player name or timestamp enters this joined chain. IDS_FC_SAVE_NAME is not used here. The normal slot logic scans up to 99 names, reads their first two code units as an integer, and chooses 1..99 using increment or gap logic (0x13a5d5..0x13a628; 0x13aa3a..0x13aa94). Malformed/foreign save behavior is not closed.', '',
        '## Storage, path identity and limits', '',
        '- The stack title buffer at stable ESP+0xc8 is initialized as 256 bytes: one word + 63 dwords + final word. Wide copy/concat operate on 16-bit words through NUL and do not accept a capacity argument. Do not treat longer input as safely truncated.',
        '- Save wrapper 0x19ed30 calls 0x1d76c6 with U:\\, the complete name, creation mode 4, flag 1, a 0x104-byte output path buffer, and capacity 0x104. The resulting directory is then combined with fixed \\replay.dat. Alias prose is not placed directly in an ASCII path.',
        '- Directory helper 0x1d7283 consumes each unsigned UTF-16 unit: h=(h*65536+unit) mod (2^48-59). It writes 12 uppercase hex digits and NUL. Changed title/slot/separator generally changes directory identity, subject to hash collisions. JSON examples are host arithmetic models only, not created saves.',
        '- Metadata writer emits UTF-16LE BOM + Name= + complete_name + CRLF + NoCopy=1 + CRLF into SaveMeta.xbx. Flag 1 selects the NoCopy line. Its formatter count is 0x98 code units (0x209446 doubles it to bytes). At a 127-unit name, metadata has 145 units before NUL, within that buffer.',
        '- Enumeration allocates/copies 0x344-byte records. Name occupies +0x244..+0x343, 256 bytes. 0x1d75b9 passes count 0x80 to the reader. 0x1d7492..0x1d74b1 copies min(value_length, count-1) and explicitly writes a word NUL. This independently establishes 127-unit persisted-name readback.',
        '- Maximum alias formula: 127 - decimal_slot_units - separator_units - 1. All three source separators and exact code-unit counts are recorded in JSON. 123 is the conservative two-digit/one-unit-separator value, not a universal byte cap.',
        '- BMP Hangul takes one 16-bit unit; supplementary characters take two. There is no grapheme-based or surrogate-aware display claim. Raw CRLF/NUL would interfere with this metadata protocol; literal backslash+n remains two ordinary stored units.', '',
        '## Redisplay, fonts and compatibility', '',
        'Immediate saved-title display at 0x13aceb passes the composed buffer to raw-text factory 0x138060 with style 20. The loaded-list title at 0x15b180..0x15b1b8 passes record+0x244 directly to 0x136af0 using manager+0xbc. Loader 0x137cc1..0x137cdc binds that slot to STYLE_FINAL_CUT_TITLE: FONT_SIMPLE, scale 0.9. Font-table cells 0x3608c8/0x3608d8 resolve fe_font_simple and fe_font_simple.abc. The existing font asset audit supplies the conditional language/TXD binding, not actual residency.', '',
        'Both constructors initially enable escapes (disable flag zero). The INF parser and save routines do not unescape or remove characters. All French aliases include one literal backslash+n opcode, stored verbatim and interpreted only by the renderer; the first JSON/Python escape layer must not be mistaken for additional slashes. Inner quotes and the SCIFI MF trailing space are preserved exactly in the source context.', '',
        'Layout correction to context001: follow the retained x87 X/Y values, not just the final constants. With X=640*widget[+0x0c], Y=480*widget[+0x10], the immediate four fields are (X-320+75, Y-240+135, X+395, Y+375). List fields are (X-320+75, Y-240+120+68*row, X+395, Y+360+68*row). Their differences are 640 and 480, not 320 and 240. These values are written to text-object +0x3c/+0x4c; final clipping/visible region and field semantics are not fully audited. Neither those differences nor source constants establish visible text capacity. context001 remains preserved as superseded evidence for this numeric-layout claim.', '',
        'Reload chain: 0x19edd0 -> 0x1d79f9/0x1d7b00 -> 0x1d74e8 reads Name from SaveMeta.xbx into +0x244 while retaining the actual ASCII directory at +0x140. The list sorts by the first two title code units parsed as a number, then displays the stored title itself. It does not replace that title with the current translation.', '',
        'At 0x15aec0..0x15af6a, the list looks up each current MF/DS alias and calls case-sensitive wide substring search 0x208bdc against the stored Name. A match supplies stage/mode for graphic-name tables at 0x35e068 and 0x35dfc8. Record defaults at 0x153b80 are stage/mode 0/0; the no-match branch leaves them unchanged. Thus an old-language or differently worded title can receive default graphics. This is a static consequence, not a tested runtime symptom.', '',
        'Playback 0x15c713 uses the enumerated +0x140 path, and 0x19ec90 appends replay.dat. Do not exaggerate the recognition issue into proven replay-load failure. The deletion caller uses stored +0x244 name; comprehensive hash/delete compatibility, collision and foreign-save cases still need audit. Renaming saved aliases also creates a persistent text population whose old wording must remain supported or be deliberately scoped out by a future human decision.', '',
        '## Open gates', '',
    ]
    lines += ['- ' + x for x in result['unknowns']]
    lines += ['', 'Existing Korean full-title candidates remain unapproved context, not proposed SAVE translations. No automatic abbreviation, title substitution, migration, or prose edits were made.', '']
    json_bytes = (json.dumps(result, ensure_ascii=False, indent=2) + '\n').encode('utf-8')
    md_bytes = ('\n'.join(lines)).encode('utf-8')
    for rel, raw in INPUTS.items():
        assert (ROOT / rel).read_bytes() == raw, 'Input changed: ' + rel
    for path, raw in ((OUT_JSON, json_bytes), (OUT_MD, md_bytes)):
        if check:
            assert path.read_bytes() == raw, 'Report differs: ' + str(path)
        else:
            with path.open('xb') as f:
                f.write(raw)
            assert path.read_bytes() == raw
    print(json.dumps(dict(result='verified' if check else 'created', aliases=14,
        bounded_code_ranges=len(evidence), input_files=len(INPUTS),
        json_sha256=sha(json_bytes), md_sha256=sha(md_bytes)), ensure_ascii=False))


if __name__ == '__main__':
    main()
