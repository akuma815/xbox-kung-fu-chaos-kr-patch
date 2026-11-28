"""Additive read-only compatibility follow-up. No hooks, prose edits or actual saves."""
from pathlib import Path
import hashlib
import json
import struct
import sys
import capstone

ROOT = Path(__file__).resolve().parents[2]
OUTPUTS = ['work/analysis/level_save_alias_compatibility_001.json',
           'docs/level_save_alias_compatibility_001.md']
INPUTS = {}


def sha(b):
    return hashlib.sha256(b).hexdigest()


def read(rel):
    raw = (ROOT / rel).read_bytes()
    assert INPUTS.setdefault(rel, raw) == raw
    return raw


def main():
    check = '--check' in sys.argv
    if not check and any((ROOT / x).exists() for x in OUTPUTS):
        raise FileExistsError('Existing reports preserved. Use --check or a new version.')
    context = json.loads(read('work/analysis/level_save_alias_context_001.json'))
    read('docs/level_save_alias_context_001.md')
    xbe = read('extracted/disc/default.xbe')
    assert sha(xbe) == 'ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635'
    base = struct.unpack_from('<I', xbe, 0x104)[0]
    count, table_va = struct.unpack_from('<II', xbe, 0x11c)
    sections = [struct.unpack_from('<5I', xbe, table_va - base + i * 56)[1:] for i in range(count)]

    def off(va):
        return next(o + va - a for a, s, o, z in sections if a <= va < a + min(s, z))

    def cstr(va):
        p = off(va)
        return xbe[p:xbe.index(b'\0', p)].decode('ascii')

    for item in context['evidence']:
        raw = bytes.fromhex(item['bytes_hex'])
        assert xbe[item['file_offset']:item['file_offset'] + len(raw)] == raw

    ranges = [
        ('default_record_type', 0x153b80, 0x153b9c),
        ('recognition_and_no_match_branch', 0x15aea4, 0x15af88),
        ('selected_preview_and_title', 0x15ca62, 0x15cb06),
        ('selection_up', 0x15c530, 0x15c5c8),
        ('selection_down', 0x15c5d0, 0x15c670),
        ('playback_selection', 0x15c6a0, 0x15c762),
        ('playback_path', 0x19ec90, 0x19ed2a),
        ('replay_file_header_load', 0x185050, 0x185102),
        ('authenticated_read_helper', 0x19ee90, 0x19ef5b),
        ('delete_original_name', 0x15c830, 0x15c889),
        ('delete_recomputes_directory_hash', 0x1d7929, 0x1d79f9),
        ('metadata_name_compare', 0x1d75ea, 0x1d766a),
    ]
    m = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_32)
    evidence = []
    for name, a, z in ranges:
        blob = xbe[off(a):off(a) + z - a]
        ins = list(m.disasm(blob, a))
        assert sum(i.size for i in ins) == len(blob), name
        evidence.append(dict(id=name, start=hex(a), end_exclusive=hex(z),
            file_offset=off(a), bytes_hex=blob.hex(), sha256=sha(blob),
            instructions=[dict(va=hex(i.address), bytes_hex=i.bytes.hex(),
                mnemonic=i.mnemonic, operands=i.op_str) for i in ins]))
    pointer_rows = []
    for table_name, address in [('selected_level_title', 0x35dbd8),
                                ('row_thumbnail', 0x35dfc8), ('selected_preview', 0x35e068)]:
        for i in range(21):
            cell = address + 4 * i
            value = struct.unpack_from('<I', xbe, off(cell))[0]
            pointer_rows.append(dict(table=table_name, index=i, level_index=i//3, mode_index=i%3,
                va=hex(cell), file_offset=off(cell), bytes_hex=xbe[off(cell):off(cell)+4].hex(),
                target_va=hex(value), value=cstr(value) if value else None))
    default_rows = [r for r in pointer_rows if r['index'] == 0]
    assert {r['value'] for r in default_rows} == {
        'IDS_KUNGFU_MAIN_TITLE', 'fe_level_kungfu_mf', 'fe_level_kungfu_mf_icon'}

    source = json.loads(read('workspace/text/source/global_en_strings.json'))
    source_rows = {r['id']: r for r in source['records']}
    original_inf = read(source['source_path'])
    assert sha(original_inf) == source['source_sha256']
    ledger = json.loads(read('workspace/text/translation/ko_strings.json'))
    ledger_rows = {r['id']: r for r in ledger['entries']}
    aliases = []
    for r in sorted(context['entries'], key=lambda r:r['table_row']['index']):
        source_row = source_rows[r['id']]
        assert source_row == r['source_record']
        assert ledger_rows[r['id']]['translation'] == ''
        assert ledger_rows[r['id']]['review_state'] == 'untranslated'
        aliases.append(dict(id=r['id'], key=r['key'],
            level_index=r['table_row']['level_index'], mode_index=r['table_row']['mode_index'],
            original_english_alias=source_row['raw_value'],
            original_line_hex=source_row['raw_line_hex'],
            original_line_sha256=sha(bytes.fromhex(source_row['raw_line_hex'])),
            ledger_translation='', ledger_review_state='untranslated',
            fallback_proposal_only=True))
    # Pure host-string models, using immutable existing English values only.
    # This neither executes generated code nor writes a saved-game record.
    samples = []
    for r in aliases:
        for slot in (1, 9, 10, 99):
            name = f"{slot}. {r['original_english_alias']}"
            hits = [x for x in aliases if x['original_english_alias'] in name]
            assert len(hits) == 1 and hits[0]['id'] == r['id']
            samples.append(dict(id=r['id'], slot=slot, stored_name_model=name,
                matching_source_alias_ids=[x['id'] for x in hits],
                recovered_level=r['level_index'], recovered_mode=r['mode_index']))

    report = dict(schema_version=1, analysis_id='level_save_alias_compatibility_001',
        scope='Bounded original-revision no-match consequence and nonimplemented additive options.',
        corrects_or_extends='level_save_alias_context_001: consequence includes selected stage title, not only graphics.',
        outcome=dict(no_match_defaults=dict(level=0, mode=0, evidence='0x153b92/0x153b95; 0x15af4a -> 0x15af72'),
            no_match_visible_consequence=default_rows,
            selected_title=dict(read='0x15cad7/0x15cadb', table='0x35dbd8',
                keyed_factory_call='0x15caf1', style=14, key_on_no_match='IDS_KUNGFU_MAIN_TITLE'),
            selection='Up/down handlers modify record+0x10; live record status is +0x1c. No dependence on recovered +0x20/+0x24 in the inspected navigation/play eligibility chain.',
            playback='0x15c713 passes stored directory +0x140 to 0x19ec90. That appends replay.dat and calls 0x185050, which opens that path.',
            actual_replay_state='0x1850b9..0x1850c3 passes replay-object+0x10 and size 0xcc to 0x19ee90. The reader calls file-read routine 0x1d68ab with that destination/size and verifies read count plus digest. This reload range includes game-state fields +0x3c/+0x40; it does not copy guessed list-record stage/mode.',
            limit='No runtime or exhaustive object-alias audit. Wrong displayed stage/graphics is established statically; replay-load failure, wrong loaded level, progression changes and corruption are NOT established.'),
        source_alias_fallback_population=aliases,
        additive_options=[
            dict(id='A_current_alias_plus_immutable_english_fallback', status='design_only_not_implemented_or_selected',
                purpose='Keep current localized recognition for newly saved Korean names while recovering type for immutable original English saved names.',
                design=['Leave current 14 aliases as the first lookup population.',
                    'Only if no current alias matches, scan a separate immutable UTF-16 original-English alias population and return its same level/mode pair.',
                    'Do not obtain fallback values through the patched IDS_*_SAVE lookup, since that would return Korean again.',
                    'Keep metadata Name, directory +0x140, and stored-name +0x244 untouched. Preserve the current parser/copy protocol.',
                    'No-match beyond the recognized populations remains a separate policy decision. Current fallback behavior must not silently be advertised as correct.',
                    'Existing English saved title remains English in the row; new Korean names and separately keyed selected stage titles can display Korean.'],
                safety_boundary='No save migration or path rename required. Hook placement, ownership/lifetime, machine-code preservation and runtime regression proof remain engineering work.',
                remaining_product_choice='Does supporting old saves mean recognizable/playable with original stored title, or relocalized row text too?'),
            dict(id='B_separate_transient_display_string', status='optional_design_only_not_implemented_or_selected',
                purpose='Also display old recognized English recordings with Korean row text without changing on-disk identity.',
                design=['After reliable recognition, build a separate temporary display-only UTF-16 name using preserved slot prefix and the adopted Korean alias.',
                    'Pass the display string only into text construction, which copies the input on the inspected path.',
                    'Keep original record+0x244 unchanged. Deletion 0x1d7991 hashes that exact stored name and 0x1d79c8 checks metadata against it.',
                    'Unrecognized saved names must remain visibly unchanged rather than be falsely relabeled as KUNGFU_MAIN.',
                    'The visual relocalization policy, separator/prefix parsing and any versioned Korean alias fallback population need explicit review.'],
                safety_boundary='This is an extra rendering feature, not automatic authorization to reinterpret user-created/foreign names or rewrite saves.'),
            dict(id='C_extend_fallback_to_original_fr_de', status='future_scope_option_only',
                purpose='Source includes French/German saves; English fallback alone does not establish cross-language compatibility.',
                design=['Use the exact immutable FR/DE populations already recorded, with raw newline tokens, inner quotes and trailing spaces intact.',
                    'Check ambiguities/order across every adopted alias generation and locale before implementing.'],
                safety_boundary='No claim that EN-only fallback covers all existing-region saved games.')],
        mechanical_model=dict(scope='56 existing-English title examples: all14 aliases x slots 1,9,10,99.',
            result='Each original alias uniquely identifies its own stage/mode within the immutable English population.',
            samples=samples, not_generated_code_execution=True, not_an_actual_saved_game=True,
            exclusions=['No Korean alias authored.', 'No tests with a final Korean alias generation exist.',
                'No substring-order, Unicode normalization or foreign-name behavior is claimed beyond these exact source examples.']),
        pointer_table_rows=pointer_rows, evidence=evidence,
        source_hashes={k:sha(v) for k,v in sorted(INPUTS.items())},
        verification=dict(all14_aliases_still_untranslated=True, no_selection_written=True,
            reports_and_original_bytes_revalidated=True, inputs_unchanged_at_finish=True,
            new_code_ranges_decode_fully=True, actual_saves_created=0, hook_implemented=False,
            runtime_verified=False, distribution_eligible=False),
        remaining_unknowns=['Full enumeration/render/selection/play/delete behavior has not run on the target.',
            'No exhaustive code-wide alias/dataflow proof excludes every extra consumer of list+0x20/+0x24.',
            'The playback header load is joined, but complete replay content interpretation and gameplay progression are outside this bounded audit.',
            'A compatibility feature needs emitted-code tests, all14 mapping tests, legacy/current language cases, memory/lifetime checks and permitted runtime tests.',
            'Alias translations remain unapproved and unselected; preserving source fallback is a design option, not implemented compatibility.'])
    lines = [
        '# Saved-film alias compatibility 001', '',
        '## Exact consequence', '',
        '**An unrecognized old saved name is assigned stage/mode 0/0. The resulting display uses KUNGFU_MAIN thumbnails, preview and selected stage title. The persisted row title remains its original text.** This extends the earlier context report, which established graphics selection but did not yet join the selected title.', '',
        '- Constructor 0x153b92/0x153b95 initializes list-record +0x20/+0x24 to zero. The failed recognition path at 0x15af4a goes directly to 0x15af72 without changing them.',
        '- Table index 0 at 0x35dfc8 is fe_level_kungfu_mf; at 0x35e068 it is fe_level_kungfu_mf_icon.',
        '- Selection update 0x15cad7..0x15caf1 also indexes 0x35dbd8 with those fields and creates style-14 text. Entry 0 is IDS_KUNGFU_MAIN_TITLE. Thus the selected stage caption can also be wrong.', '',
        '## What does not depend on that guessed type in the inspected chain', '',
        '- Navigation changes record+0x10, and playback eligibility tests selected/live fields +0x10/+0x1c. These checks do not consult recovered stage/mode.',
        '- Playback 0x15c713 passes the enumerated ASCII directory+0x140. 0x19ec90 appends replay.dat and calls 0x185050, which opens that actual path.',
        '- 0x1850b9..0x1850c3 reads 0xcc bytes from replay.dat into game/replay object+0x10 via 0x19ee90. This range includes +0x3c/+0x40. The reader checks byte count and digest; it does not take the guessed list-record stage/mode as file identity.',
        '- Therefore wrong menu graphics/caption is established statically. Replay-load failure, wrong actual replay level, progression effects or corruption are not established. There was no runtime test or complete global alias analysis.', '',
        '## Additive compatibility option A: preserve recognition', '',
        'Keep the current localized aliases as the primary recognition population, then add a separate immutable-English fallback only when no primary alias matches. The fallback must contain the original English VALUE strings, not the same IDs passed back through the translated lookup. Each entry returns the original table level/mode pair.', '',
        'This supports recognition of old English recordings while new Korean saved names use the current Korean aliases. It needs no migration, save rewrite or directory rename. Old row titles still appear in their stored English form; the selected stage caption comes from its separately localized title key. English-only fallback does not cover legacy French/German names.', '',
        'All 14 exact original-English values and source-line hashes are retained in the JSON. A host-only model checked 14 x 4 slot examples (1, 9, 10, 99): every name uniquely matches its own original English alias within this population. This is neither a hook nor execution of generated code, and proves nothing about future Korean wording.', '',
        '## Optional option B: Korean display for old names too', '',
        'If old saved-film rows must also be relocalized, first recognize their identity reliably, then create a separate transient display string from the preserved slot prefix and adopted Korean alias. Pass that string only to the text constructor. Preserve the original Name field and actual directory completely.', '',
        '**Never replace enumerated record+0x244 in place just to change its visible title.** Delete caller 0x15c878 passes that field to 0x1d7929; 0x1d7991 hashes the stored name to locate its directory and 0x1d79c8 checks its metadata. A display edit to the identity field would change the deletion target calculation. The inspected text constructor already copies the string, allowing an independent display value in principle; actual lifetime/hook design remains open.', '',
        'Unrecognized/foreign saved names should remain unchanged rather than acquire a fabricated localized title. The choice between original stored row text and relocalized row text is a product decision. No option was implemented or selected.', '',
        '## Scope and verification', '',
        'No UI, emulator, process/focus/input operation, actual save, hook, translation, build or original-file edit. All 14 canonical alias rows still have empty translation and untranslated state. All existing reports were preserved. This addendum adds only its generator, JSON and Markdown.', '',
        'Reproduce without rewriting: `python work/analysis/analyze_level_save_alias_compatibility_001.py --check`.', '',
        f"Original XBE SHA-256: {sha(xbe)}.", '',
        'JSON contains 12 fully decoded byte windows, 63 downstream table cells, immutable English fallback population, source/ledger hashes, and all 56 host-model examples. Existing 34 context-report byte windows are independently revalidated.', '',
    ]
    lines += ['- ' + x for x in report['remaining_unknowns']]
    lines.append('')
    outputs = [(json.dumps(report, ensure_ascii=False, indent=2) + '\n').encode('utf-8'),
               '\n'.join(lines).encode('utf-8')]
    for path, raw in INPUTS.items():
        assert (ROOT / path).read_bytes() == raw, path
    for rel, raw in zip(OUTPUTS, outputs):
        path = ROOT / rel
        if check:
            assert path.read_bytes() == raw, rel
        else:
            with path.open('xb') as f:
                f.write(raw)
            assert path.read_bytes() == raw
    print(json.dumps(dict(result='verified' if check else 'created', aliases=14,
        ranges=len(evidence), model_examples=len(samples),
        outputs={p:sha(raw) for p,raw in zip(OUTPUTS,outputs)})))


if __name__ == '__main__':
    main()
