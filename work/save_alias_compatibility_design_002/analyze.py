"""Source-only compatibility design, assembly sizing, and synthetic host tests.

No game/emulator execution, actual save, binary output, product build, or edits
outside this new isolated directory. --check reproduces without rewriting.
"""
from pathlib import Path
import hashlib
import json
import re
import struct
import sys
import capstone
import keystone

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
INPUTS = {}
SOURCE_SHA = 'ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635'
START, END, KEY_VA = 0x15aeaf, 0x15af72, 0x15af6c


def sha(b):
    return hashlib.sha256(b).hexdigest()


def read(rel):
    b = (ROOT / rel).read_bytes()
    assert INPUTS.setdefault(rel, b) == b
    return b


def words(s):
    return list(struct.unpack('<' + 'H' * (len(s.encode('utf-16le', 'surrogatepass')) // 2),
                              s.encode('utf-16le', 'surrogatepass')))


def hash_words(w):
    h = 0
    for u in w:
        if not u:
            break
        h = (h * 65536 + u) % ((1 << 48) - 59)
    return f'{h:012X}'


def key_hash(s):
    h = 0
    for c in s.encode('ascii'):
        h = (h * 129 + c) & 0xffffffff
    return h


def pair_code(pair):
    a, b = pair
    if not (0 <= a <= 6 and b in (0, 2)):
        raise ValueError('Invalid stage/mode')
    return a * 2 + b // 2 + 1


def validate_entries(entries):
    seen = {}
    for r in entries:
        suffix = tuple(words(r['suffix']))
        pair_code(r['pair'])
        if not 1 <= len(suffix) <= 125:
            raise ValueError('Suffix must have 1..125 UTF-16 units')
        if any(x in suffix for x in (0, 10, 13)):
            raise ValueError('NUL/raw CR/LF are not allowed in persisted aliases')
        if suffix in seen and seen[suffix] != tuple(r['pair']):
            raise ValueError('Ambiguous exact suffix maps to different stage/mode')
        seen[suffix] = tuple(r['pair'])
    return seen


def encode_table(entries):
    # Compact, explicit word encoding. No NUL inside an INF value.
    # length=0x100 terminates; otherwise [0x100+L, 0x100+code, L words].
    validate_entries(entries)
    w = []
    used = set()
    for r in entries:
        suffix = tuple(words(r['suffix']))
        code = pair_code(r['pair'])
        if (suffix, code) in used:
            continue
        used.add((suffix, code))
        w += [0x100 + len(suffix), 0x100 + code, *suffix]
    w += [0x100]
    return w


def decode_table(w):
    out, p = [], 0
    while p < len(w):
        length = w[p] - 0x100
        if length == 0:
            if p != len(w) - 1:
                raise ValueError('Trailing table data')
            validate_entries(out)
            return out
        if not 1 <= length <= 125 or p + 2 + length > len(w):
            raise ValueError('Invalid/truncated table length')
        code = w[p+1] - 0x100
        if not 1 <= code <= 14:
            raise ValueError('Invalid encoded stage/mode')
        data = struct.pack('<' + 'H' * length, *w[p+2:p+2+length])
        out.append({'suffix': data.decode('utf-16le', 'surrogatepass'),
                    'pair': [(code-1)//2, ((code-1)%2)*2]})
        p += 2 + length
    raise ValueError('Missing table terminator')


def host_match(record_words, entries):
    """Bounded semantic model; NOT execution or emulation of emitted x86."""
    assert len(record_words) == 128
    accesses = []

    def at(i):
        assert 0 <= i < 128, ('Out-of-bounds saved-name read', i)
        accesses.append(i)
        return record_words[i]

    first = at(0)
    if not ord('1') <= first <= ord('9'):
        return None, 'unsupported_prefix', max(accesses)
    p = 1
    if ord('0') <= at(1) <= ord('9'):
        p = 2
    found = None
    for r in entries:
        suffix = words(r['suffix'])
        if not 1 <= len(suffix) <= 125:
            return None, 'invalid_table_length', max(accesses)
        equal = True
        for j, w in enumerate(suffix):
            if at(p+j) != w:
                equal = False
                break
        if not equal or at(p+len(suffix)) != 0:
            continue
        pair = tuple(r['pair'])
        if found is not None and found != pair:
            return None, 'ambiguous', max(accesses)
        found = pair
    return found, 'recognized' if found else 'unrecognized', max(accesses)


def record_words(s):
    w = words(s)
    if len(w) > 127:
        raise ValueError('Complete name too long')
    return w + [0] * (128 - len(w))


def must_reject(fn):
    try:
        fn()
    except ValueError:
        return
    raise AssertionError('Expected rejection')


def main():
    check = '--check' in sys.argv
    dest = HERE / 'evidence.json'
    if dest.exists() and not check:
        raise FileExistsError('Prior evidence retained; use --check')
    xbe = read('extracted/disc/default.xbe')
    assert sha(xbe) == SOURCE_SHA
    context = json.loads(read('work/analysis/level_save_alias_context_002.json'))
    compat = json.loads(read('work/analysis/level_save_alias_compatibility_001.json'))
    read('docs/level_save_alias_context_002.md')
    read('docs/level_save_alias_compatibility_001.md')
    asm = read('work/save_alias_compatibility_design_002/matcher_proposal.asm')
    base = struct.unpack_from('<I', xbe, 0x104)[0]
    count, table_va = struct.unpack_from('<II', xbe, 0x11c)
    sections = []
    for j in range(count):
        fields = struct.unpack_from('<9I', xbe, table_va-base+j*56)
        flags, va, vs, off, raw, name, refs, head, tail = fields
        label = xbe[name-base:xbe.index(b'\0', name-base)].decode('ascii')
        sections.append(dict(name=label, header_va=table_va+j*56, flags=flags,
                             va=va, virtual_size=vs, file_offset=off, raw_size=raw,
                             name_va=name, references=refs, head_ref_va=head,
                             tail_ref_va=tail))

    def off(va):
        return next(s['file_offset']+va-s['va'] for s in sections
                    if s['va'] <= va < s['va']+min(s['raw_size'], s['virtual_size']))

    def decode(a, z):
        raw = xbe[off(a):off(a)+z-a]
        items = list(dis.disasm(raw, a))
        assert sum(i.size for i in items) == len(raw)
        return raw, items

    def evidence(name, a, z):
        raw, items = decode(a, z)
        return dict(id=name, start=hex(a), end_exclusive=hex(z),
                    file_offset=off(a), sha256=sha(raw), bytes_hex=raw.hex(),
                    instructions=[dict(va=hex(i.address), bytes_hex=i.bytes.hex(),
                                       mnemonic=i.mnemonic, operands=i.op_str) for i in items])

    dis = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_32)
    dis.detail = True
    for report in (context, compat):
        for item in report['evidence']:
            raw = bytes.fromhex(item['bytes_hex'])
            assert xbe[item['file_offset']:item['file_offset']+len(raw)] == raw
    ranges = [
        ('owned_recognition_block', START, END),
        ('predecessor_and_loop_entry', 0x15aea4, START),
        ('downstream_register_overwrites', END, 0x15b025),
        ('sort_compares_numeric_field_and_swaps_full_rows', 0x15bbe0, 0x15bd40),
        ('lookup_and_missing_key_allocation', 0x136a20, 0x136ae2),
        ('inf_full_file_parser', 0x136650, 0x136932),
        ('free_aliases', 0x208310, 0x208336),
        ('display_call_site', 0x15b180, 0x15b1cb),
        ('constructor_copy_branch', 0x136baa, 0x136be7),
    ]
    ev = [evidence(*r) for r in ranges]
    # Heuristic operand audit, deliberately NOT an exhaustive global CFG proof.
    scope_raw, scope_ins = decode(0x15acf0, 0x15cce0)
    field_uses = []
    branches = []
    for i in scope_ins:
        if any(o.type == capstone.x86.X86_OP_MEM and o.mem.disp in (0x20, 0x24)
               and o.mem.base != capstone.x86.X86_REG_ESP for o in i.operands):
            field_uses.append(dict(va=hex(i.address), mnemonic=i.mnemonic, operands=i.op_str))
        if i.group(capstone.CS_GRP_JUMP) or i.group(capstone.CS_GRP_CALL):
            for o in i.operands:
                if o.type == capstone.x86.X86_OP_IMM and START <= o.imm < END:
                    branches.append(dict(source=hex(i.address), target=hex(o.imm),
                                         source_inside_replaced_range=START <= i.address < END))
    assert all(b['source_inside_replaced_range'] for b in branches)
    # Raw aligned/unaligned absolute references into the owned block: hints only.
    absolute_hints = []
    for va in range(START+1, END):
        needle = struct.pack('<I', va)
        at = xbe.find(needle)
        while at >= 0:
            absolute_hints.append(dict(target=hex(va), file_offset=at))
            at = xbe.find(needle, at+1)

    source_rows = []
    hashes_checked = {}
    for language in ('en', 'fr', 'de'):
        raw = read(f'extracted/jam/global_{language}/strings.inf')
        text = raw[2:].decode('utf-16le')
        keys = re.findall(r'^([A-Za-z0-9_]+)\s*=', text, re.M)
        assert 'KRSC1' not in keys
        collisions = [k for k in keys if key_hash(k) == key_hash('KRSC1')]
        assert not collisions
        hashes_checked[language] = dict(keys=len(keys), proposed_key_hash=f'{key_hash("KRSC1"):08X}',
                                       proposed_key_collisions=collisions)
        for e in context['entries']:
            v = e['languages'][language]
            line = bytes.fromhex(v['raw_line_hex'])
            assert raw[v['line_offset']:v['line_offset']+v['line_size']] == line
            assert sha(line) == v['raw_line_sha256']
            suffix = context['separator_records'][language]['text'] + ' ' + v['text']
            source_rows.append(dict(locale=language, key=e['key'],
                                    pair=[e['table_row']['level_index'], e['table_row']['mode_index']],
                                    suffix=suffix, alias_utf16_units=v['utf16_units'],
                                    original_line_sha256=v['raw_line_sha256']))
    assert len(source_rows) == 42
    table = encode_table(source_rows)
    decoded = decode_table(table)
    assert validate_entries(source_rows) == validate_entries(decoded)
    # This generated line exists only in host memory; no strings.inf is written.
    packed_string = struct.pack('<'+'H'*len(table), *table).decode('utf-16le')
    line = 'KRSC1 = "' + packed_string + '"\r\n'
    line_model_value = line[line.index('"')+1:line.rfind('"')]
    assert words(line_model_value) == table
    assert '\r' not in packed_string and '\n' not in packed_string and '\0' not in packed_string

    # Artificial Hangul/code-unit labels only, never Korean alias prose proposals.
    synthetic = []
    for generation in (1, 2):
        for level in range(7):
            for mode in (0, 2):
                synthetic.append(dict(locale=f'synthetic_generation_{generation}',
                    pair=[level, mode], suffix='. ' + chr(0xac00 + generation) + f'_{level}_{mode}'))
    all_entries = source_rows + synthetic
    positive = []
    digest = hashlib.sha256()
    max_read = 0
    for e in all_entries:
        for slot in range(1, 100):
            name = str(slot) + e['suffix']
            raw_words = record_words(name)
            before = tuple(raw_words)
            identity = hash_words(raw_words)
            actual_path = 'U:\\SYNTHETIC\\' + identity
            sort_key = slot
            hit, status, largest = host_match(raw_words, all_entries)
            assert hit == tuple(e['pair']) and status == 'recognized'
            assert tuple(raw_words) == before and hash_words(raw_words) == identity
            # Classification has no reference to the retained path or numeric field.
            assert actual_path == 'U:\\SYNTHETIC\\' + identity and sort_key == slot
            digest.update(json.dumps([name, hit, identity], ensure_ascii=True).encode('ascii'))
            max_read = max(max_read, largest)
            positive.append((e['locale'], slot))

    negatives = []
    def negative(label, name, entries=all_entries, expected='unrecognized', raw=False):
        w = list(name) if raw else record_words(name)
        before = tuple(w)
        result, status, largest = host_match(w, entries)
        assert result is None and status == expected, (label, result, status)
        assert tuple(w) == before
        negatives.append(dict(id=label, status=status, greatest_read_index=largest,
                              name_buffer_unchanged=True))
    suffix = source_rows[0]['suffix']
    negative('empty', '', expected='unsupported_prefix')
    negative('slot_zero', '0'+suffix, expected='unsupported_prefix')
    negative('leading_zero', '01'+suffix, expected='unsupported_prefix')
    negative('signed_prefix', '+1'+suffix, expected='unsupported_prefix')
    negative('slot_100', '100'+suffix)
    negative('slot_999', '999'+suffix)
    negative('leading_text', 'X1'+suffix, expected='unsupported_prefix')
    negative('substring_inside_foreign_title', '1. note '+suffix)
    negative('trailing_foreign_text', '1'+suffix+' extra')
    negative('different_case', '1'+suffix.lower())
    negative('raw_crlf', '1. '+chr(13)+chr(10)+'foreign')
    negative('unpaired_surrogate', '1. '+chr(0xd800))
    negative('unrecognized_hangul', '1. '+chr(0xac00))
    negative('unterminated_128_units', [ord('1')] + [ord('x')]*127, raw=True)
    negative('early_nul', [ord('1'),0]+[0xcccc]*126, raw=True)
    ambiguous = [dict(suffix='. SAME',pair=[0,0]),dict(suffix='. SAME',pair=[6,2])]
    negative('cross_generation_exact_ambiguity', '99. SAME', entries=ambiguous, expected='ambiguous')
    must_reject(lambda: encode_table(ambiguous))
    # Same-identity duplicates are not ambiguous.
    dup = [dict(suffix='. SAME', pair=[1,2])]*2
    assert host_match(record_words('9. SAME'), dup)[:2] == ((1,2),'recognized')
    assert len(decode_table(encode_table(dup))) == 1
    # Nested phrases are not ambiguous under exact suffix comparison.
    nested = [dict(suffix='. A',pair=[0,0]),dict(suffix='. A B',pair=[1,2])]
    assert host_match(record_words('99. A B'), nested)[:2] == ((1,2),'recognized')
    boundary = [dict(suffix='. '+chr(0xac00)*123,pair=[6,2])]
    w = record_words('99'+boundary[0]['suffix'])
    assert len(words('99'+boundary[0]['suffix'])) == 127
    assert host_match(w,boundary) == ((6,2),'recognized',127)
    must_reject(lambda: encode_table([dict(suffix='. '+chr(0xac00)*124,pair=[6,2])]))
    must_reject(lambda: record_words('99. '+chr(0xac00)*124))
    for bad in ('\0','\r','\n'):
        must_reject(lambda bad=bad:encode_table([dict(suffix='. '+bad,pair=[0,0])]))
    for bad in ([], [0x101], [0x180,0x101,0x41], [0x101,0x10f,0x41,0x100], [0x100,0x41]):
        must_reject(lambda bad=bad:decode_table(bad))
    # Literal renderer opcode and exact source whitespace survive unchanged.
    french = next(e for e in source_rows if e['locale']=='fr')
    assert '\\n' in french['suffix']
    assert host_match(record_words('1'+french['suffix']), all_entries)[1] == 'recognized'
    negative('literal_newline_changed_to_actual_newline', '1'+french['suffix'].replace('\\n','\n'))
    trailing = [e for e in source_rows if e['suffix'].endswith(' ')]
    for e in trailing:
        negative('trimmed_source_trailing_space_'+e['locale']+'_'+e['key'], '1'+e['suffix'].rstrip())

    # Assemble only in memory for size/control-flow inspection. No executable file.
    source = '\n'.join(l for l in asm.decode('ascii').splitlines() if not l.strip().startswith(';'))
    machine, count = keystone.Ks(keystone.KS_ARCH_X86, keystone.KS_MODE_32).asm(source, addr=START)
    machine = bytes(machine)
    assert START+len(machine) <= KEY_VA
    proposed_ins = list(dis.disasm(machine, START))
    assert sum(i.size for i in proposed_ins) == len(machine)
    boundaries = {i.address for i in proposed_ins}
    control = []
    for i in proposed_ins:
        if i.group(capstone.CS_GRP_JUMP) or i.group(capstone.CS_GRP_CALL):
            for o in i.operands:
                if o.type == capstone.x86.X86_OP_IMM:
                    assert o.imm in boundaries or o.imm in (END,0x136a20,0x208331)
                    control.append(dict(source=hex(i.address), target=hex(o.imm), mnemonic=i.mnemonic))
    owner = next(s for s in sections if s['va']<=START and END<=s['va']+min(s['virtual_size'],s['raw_size']))
    assert owner['name']=='.text' and owner['flags'] & 2 and owner['flags'] & 4
    result = dict(schema_version=1, analysis_id='save_alias_compatibility_design_002',
        scope='Source inspection + synthetic host models + assemble/disassemble sizing only; no machine-code execution.',
        original_sha256=sha(xbe), code_block=dict(start=hex(START),end_exclusive=hex(END),
            capacity_bytes=END-START,file_offset=off(START),owner=owner,
            proposed_code_bytes=len(machine),proposed_code_sha256=sha(machine),
            proposed_code_end=hex(START+len(machine)),explicit_padding_bytes=KEY_VA-START-len(machine),
            proposed_key='KRSC1',key_va=hex(KEY_VA),key_bytes_including_nul=6,
            proposed_instructions=[dict(va=hex(i.address),bytes_hex=i.bytes.hex(),mnemonic=i.mnemonic,
                                       operands=i.op_str) for i in proposed_ins], control_transfers=control,
            installed=False,executed=False,isa_profile_conformance_complete=False),
        source_sections=sections,
        header_layout=dict(section_table_va=hex(table_va),section_count=len(sections),
            section_table_end_va=hex(table_va+len(sections)*56),
            next_bytes_are_referenced_page_refcounts=True,source_file_size=len(xbe),
            size_of_image=struct.unpack_from('<I',xbe,0x10c)[0],
            warning='No safe new section descriptor, free cave, or append-only executable placement established. Preferred design reuses only the replaced recognizer.'),
        source_alias_population=source_rows,
        generated_data=dict(storage='One generated value in each selected loaded strings.inf; never serialized here.',
            key='KRSC1',key_hash_checks=hashes_checked,source_rows=42,unique_rows=len(decoded),
            source_table_utf16_units=len(table),source_table_bytes_excluding_nul=len(table)*2,
            source_table_sha256=sha(struct.pack('<'+'H'*len(table),*table)),
            complete_inf_line_bytes=len(line.encode('utf-16le')),line_model_roundtrip=True,
            schema='Repeat uint16(0x100+suffix_units), uint16(0x100+code), exact UTF16 suffix; terminal uint16(0x100). code=2*stage+mode/2+1.',
            suffix='Exact separator + hardcoded space + alias, excluding one/two ASCII slot digits.',
            max_suffix_utf16_units=125,capacity_includes_nul=False,
            immutable_versions='All supported original locales and every previously shipped Korean alias/separator generation; future approved current values must be added by the product build.',
            current_korean_prose_authored=False,current_approved_aliases_tested=False),
        bounded_consumer_audit=dict(scope_start='0x15acf0',scope_end_exclusive='0x15cce0',
            byte_count=len(scope_raw),sha256=sha(scope_raw),
            non_stack_20_24_operand_candidates=field_uses,
            direct_control_transfers_into_replaced_block=branches,
            raw_absolute_interior_reference_hints=absolute_hints,
            completeness='Operand scan and bounded manual joins only. Not exhaustive indirect/global reference proof.',
            true_derived_pair_reads=['0x15af78/0x15af7e -> preview texture table 0x35e068',
                '0x15b0aa/0x15b0ae -> row graphic table 0x35dfc8',
                '0x15cad7/0x15cadb -> selected caption table 0x35dbd8'],
            unchanged_consumers=['row+0x18 sort key is constructed and sorted before recognition',
                'row+0x10/+0x1c control navigation/play eligibility',
                'enumerated+0x140 supplies playback directory',
                'enumerated+0x244 supplies row text and deletion name hash']),
        host_tests=dict(positive_cases=len(positive),positive_case_digest=digest.hexdigest(),
            source_cases=42*99,synthetic_hangul_history_cases=28*99,
            synthetic_labels_are_not_translation_proposals=True,
            ordinary_max_read_index=max_read,max_capacity_read_index=127,
            negatives=negatives,negative_cases=len(negatives),
            boundary127_accepted=True,boundary128_rejected=True,
            duplicate_same_identity_deduplicated=True,different_identity_ambiguity_rejected=True,
            nested_substring_not_false_match=True,malformed_table_negative_cases=5,
            identity_name_path_sort_unchanged=True,not_emitted_code_execution=True),
        evidence=ev,
        constraints=['No modification of persisted Name, enumerated ASCII path, save metadata or save directory.',
            'Ambiguous/unrecognized/malformed names keep stored title and existing 0/0 defaults. This does not fix misleading unknown-name artwork.',
            'No -1/unknown enum sentinel may be stored without changing downstream table indexing.',
            'No normalization, whitespace trimming, case folding, or renderer-escape transformation.',
            'Generated table must be validated and hash-collision-free in each active locale; malformed/truncated table is a build failure.',
            'Runtime loop assumes a valid bounded loaded table. It checks per-entry length and matched code, but lacks a separately stored whole-table byte bound.',
            'Existing missing-key lookup allocates a diagnostic string; proposed failure path frees it through 0x208331.',
            'No completeness or target runtime claim arises from assembly size, Capstone decoding, or host tests.'],
        source_hashes={k:sha(v) for k,v in sorted(INPUTS.items())},
        verification=dict(old_inputs_unchanged=True,source_xbe_unchanged=True,
            original_windows_revalidated=len(context['evidence'])+len(compat['evidence']),
            runtime_verified=False,product_candidate_created=False,actual_saves_read_or_written=False,
            distribution_eligible=False))
    for p,b in INPUTS.items():
        assert (ROOT/p).read_bytes()==b, 'Input changed: '+p
    payload=(json.dumps(result,ensure_ascii=False,indent=2)+'\n').encode('utf8')
    if check:
        assert dest.read_bytes()==payload,'Evidence differs'
    else:
        with dest.open('xb') as f:
            f.write(payload)
    print(json.dumps(dict(result='verified' if check else 'created',
        positive_cases=len(positive),negative_cases=len(negatives),
        synthetic_code_bytes=len(machine),block_capacity=END-START,
        report_sha256=sha(payload),source_unchanged=True)))


if __name__=='__main__':
    main()
