"""Fixed-XBE, file-only formatted training-title consumer audit.

Creates new versioned reports only. --verify recomputes without writing.
This is analysis, not a product build or a complete-reference claim.
"""
from pathlib import Path
import argparse
import hashlib
import json
import re
import struct
import sys

import capstone

ROOT = Path(__file__).resolve().parents[2]
AUDIT = "formatted_training_title_consumers_001"
XBE_HASH = "ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635"
PINS = {
    "extracted/disc/default.xbe": XBE_HASH,
    "workspace/text/source/global_en_strings.json": "96b91e6ff7ed23badcce6ec275e83284fa0bd3517dae1e3662432cbdcc5ea149",
    "extracted/jam/global_en/strings.inf": "7032e4d29aa45bf9b6765b1b6a3d2e498a7c28b66a5d7cfcdf16afad034e7441",
    "extracted/jam/global_en/fontstyle.txt": "e61bc5710de4391078dc7ee62307175deb69b992e41d6ca9bed6f8cb586a1490",
}
RANGES = [
    ("unlock_initializer_and_index_selection", 0x1452F0, 0x14547E),
    ("unlock_exact_title_read_and_factory", 0x145B90, 0x145BE4),
    ("unlock_title_layout_and_enable", 0x145BF0, 0x145CD7),
    ("unlock_title_offset", 0x145CE0, 0x145D57),
    ("unlock_title_render_call", 0x145E07, 0x145E1B),
    ("level_list_constructor_head", 0x156110, 0x156223),
    ("level_list_source_copy_and_append", 0x156630, 0x15681F),
    ("level_list_mode_dispatch", 0x1569D0, 0x156A0F),
    ("level_selected_title_and_layout", 0x159920, 0x159A61),
    ("level_title_render_call", 0x15953A, 0x15954E),
    ("strings_loader", 0x1366A0, 0x1369E0),
    ("string_key_hash", 0x1369E0, 0x136A14),
    ("string_key_resolver", 0x136A20, 0x136AE2),
    ("key_text_factory", 0x137FD0, 0x138055),
    ("text_constructor", 0x136AF0, 0x136DE7),
    ("scale_prefix_parser", 0x136E50, 0x136EB8),
    ("newline_layout_measure", 0x137330, 0x1374D9),
    ("layout_control_skip", 0x137680, 0x1376DA),
    ("text_layout_position", 0x1376F0, 0x137ACE),
    ("text_component_render", 0x136F60, 0x137023),
    ("manager_string_loader_call", 0x137B20, 0x137B52),
    ("style14_loader", 0x137C47, 0x137C61),
    ("style39_loader", 0x137E3B, 0x137E5E),
    ("style14_name_index", 0x1382B1, 0x1382CE),
    ("style39_name_index", 0x138586, 0x1385A3),
]


def sha(data):
    return hashlib.sha256(data).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    snapshots = {p: (ROOT / p).read_bytes() for p in PINS}
    for path, expected in PINS.items():
        assert sha(snapshots[path]) == expected, (path, "identity mismatch")
    for path in [
        "work/analysis/ui_font_requirements_007.json",
        "work/analysis/remaining_name_context_001.json",
        "work/analysis/text_token_audit_001.json",
        "workspace/config/source_profile.json",
        "workspace/text/translation/character_training_names_draft_001.json",
        "workspace/scripts/analyze_formatted_training_title_consumers_001.py",
    ]:
        snapshots[path] = (ROOT / path).read_bytes()
    b = snapshots["extracted/disc/default.xbe"]
    u32 = lambda at: struct.unpack_from("<I", b, at)[0]
    base = u32(0x104)
    sections = [struct.unpack_from("<9I", b, u32(0x120) - base + n * 56)
                for n in range(u32(0x11C))]

    def off(va, length=1):
        matches = [s for s in sections if s[1] <= va and va + length <= s[1] + s[4]]
        assert len(matches) == 1, (hex(va), length, "unique file-backed mapping required")
        return matches[0][3] + va - matches[0][1]

    def blob(va, length):
        at = off(va, length)
        return b[at:at + length]

    def dword(va):
        return struct.unpack("<I", blob(va, 4))[0]

    def cstring(va):
        at = off(va)
        z = b.index(b"\0", at)
        raw = b[at:z + 1]
        assert off(va, len(raw)) == at
        return dict(va=hex(va), file_offset=at, bytes_hex=raw.hex(), text=raw[:-1].decode("ascii"))

    def data_range(name, va, length):
        raw = blob(va, length)
        return dict(id=name, va_start=hex(va), va_end_exclusive=hex(va + length),
                    file_offset=off(va), size_bytes=length, bytes_hex=raw.hex(), sha256=sha(raw))

    md = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_32)
    md.detail = True
    evidence = []
    instructions = {}
    for name, a, z in RANGES:
        raw = blob(a, z - a)
        decoded = list(md.disasm(raw, a))
        cursor = a
        for ins in decoded:
            assert ins.address == cursor
            cursor += ins.size
            instructions[ins.address] = ins
        assert cursor == z, (name, hex(cursor), hex(z), "truncated or undecoded bytes")
        evidence.append(dict(id=name, va_start=hex(a), va_end_exclusive=hex(z),
                             file_offset=off(a), size_bytes=z-a, bytes_hex=raw.hex(), sha256=sha(raw),
                             instructions=[dict(va=hex(i.address), bytes_hex=i.bytes.hex(),
                                                mnemonic=i.mnemonic, operands=i.op_str) for i in decoded]))

    anchors = {
        0x145BCC: "8b0c8d30e23500", 0x145BD3: "6a04", 0x145BD5: "6a27",
        0x145BD7: "e8f423ffff", 0x156636: "c744240cc8ee3500",
        0x156672: "b90f000000", 0x156679: "f3a5", 0x15667B: "8a4534",
        0x156680: "7424", 0x1566A1: "e99f000000", 0x1566EB: "894d08",
        0x1567BB: "895d1c", 0x1567E1: "896808", 0x1567FC: "83c03c",
        0x156800: "3d1cf53500", 0x159997: "8b4808", 0x15999A: "6a04",
        0x15999C: "6a0e", 0x15999E: "e82de6fdff", 0x137FFE: "6a00",
        0x138008: "e8e3eaffff", 0x136BB0: "884d3a", 0x136BE2: "e869020000",
        0x136E51: "8a423a", 0x136E56: "755e", 0x136EB0: "83c10a",
        0x136C64: "8a453a", 0x136C6B: "66833e5c", 0x136C71: "66837e026e",
        0x1373BB: "8a513a", 0x1373C2: "663d5c00", 0x1373C8: "66837e026e",
        0x137C49: "6888f62e00", 0x137C5B: "8987a4000000",
        0x137E3D: "6844f42e00", 0x137E58: "898708010000",
        0x1382C5: "b80e000000", 0x13859A: "b827000000",
    }
    for va, expected in anchors.items():
        assert va in instructions and instructions[va].bytes.hex() == expected, hex(va)
    for call, target in [(0x145BD7, 0x137FD0), (0x15999E, 0x137FD0),
                         (0x137FDD, 0x136A20), (0x138008, 0x136AF0),
                         (0x136BE2, 0x136E50), (0x145CC4, 0x1376F0),
                         (0x159A50, 0x1376F0), (0x145E16, 0x136F60),
                         (0x159549, 0x136F60)]:
        ins = instructions[call]
        assert ins.mnemonic == "call" and ins.operands[0].imm == target

    source = json.loads(snapshots["workspace/text/source/global_en_strings.json"])
    by_id = {r["id"]: r for r in source["records"]}
    inf = snapshots["extracted/jam/global_en/strings.inf"]
    before = json.loads(snapshots["work/analysis/ui_font_requirements_007.json"])
    before_by_id = {r["id"]: r for r in before["entries"]}
    prior_context = json.loads(snapshots["work/analysis/remaining_name_context_001.json"])
    token_prior = json.loads(snapshots["work/analysis/text_token_audit_001.json"])
    checked_prior = []
    for r in token_prior["xbe_evidence"]:
        if r["id"] in {"five_unit_prefix_scale", "newline_layout_consumer",
                       "prefix_call_before_glyph_creation", "value_opening_quote_and_line_terminator"}:
            raw = bytes.fromhex(r["bytes_hex"])
            assert blob(int(r["va_start"], 16), len(raw)) == raw
            checked_prior.append(r["id"])
    definitions = {}
    styles_raw = snapshots["extracted/jam/global_en/fontstyle.txt"]
    for style_name, index, style_va in [("STYLE_UNLOCK_LARGE", 39, 0x2EF444),
                                        ("STYLE_LEVEL_NAME", 14, 0x2EF688)]:
        match = re.search(rb"CFontStyleTemplate " + style_name.encode() + rb"\s*\{[^}]*\}", styles_raw)
        assert match and cstring(style_va)["text"] == style_name
        block = match[0]
        assert re.search(rb"Font\s*\(\s*FONT\s+FONT_ORNATE\s*\)", block)
        scale = float(re.search(rb"FontScale\s*\(\s*([.\d]+)\s*\)", block)[1])
        definitions[style_name] = dict(index=index, manager_offset=hex(0x6C+4*index),
                                       font="FONT_ORNATE", font_scale=scale,
                                       prefix_scale_0_9_ideal_product=round(scale*0.9, 6),
                                       source_byte_offset=match.start(), block_bytes_hex=block.hex(),
                                       block_ascii=block.decode("ascii"), xbe_name=cstring(style_va))

    fields = [(1, 0x35E960, 0x35EF0C, 92, 1, 1),
              (2, 0x35E99C, 0x35EFFC, 95, 5, 2),
              (3, 0x35E988, 0x35F0EC, 94, 9, 7),
              (4, 0x35E974, 0x35F218, 93, 14, 10)]
    records = []
    for n, unlock_field, level_field, unlock_index, level_index, state_id in fields:
        key = f"IDS_NC_TRAIN_{n}_TITLE"
        item_id = "global_en:" + key
        assert unlock_field == 0x35E230 + 20*unlock_index
        assert level_field == 0x35EEC8 + 60*level_index + 8
        key_va = dword(unlock_field)
        assert dword(level_field) == key_va and cstring(key_va)["text"] == key
        level_base = level_field - 8
        assert blob(level_base+0x34, 1) == b"\x01"
        assert dword(level_base+0x38) == state_id
        assert dword(unlock_field-8) == 0
        source_record = by_id[item_id]
        raw_line = bytes.fromhex(source_record["raw_line_hex"])
        assert inf[source_record["line_offset"]:source_record["line_offset"]+source_record["line_size"]] == raw_line
        source_value = source_record["raw_value"]
        assert source_value.startswith("<0.9>") and source_value.count("\\n") == 2 and "\n" not in source_value
        initial_requirement = before_by_id[item_id]
        assert initial_requirement["required_font_families"] == ["UNRESOLVED"]
        h = 0
        for byte in key.encode("ascii"):
            h = (h*129+byte) & 0xFFFFFFFF
        records.append(dict(
            id=item_id, key=key, key_hash_u32=hex(h), key_string=cstring(key_va),
            source_record=source_record, source_line_sha256=sha(raw_line),
            requirement_before_audit_007=["UNRESOLVED"], required_font_families=["FONT_ORNATE"],
            font_demand_scope="two_exact_conditional_static_consumer_routes",
            controls_interpreted_on_both_routes=True, initial_control_disable_flag=0,
            preserved_controls=["<0.9>", "\\n", "\\n"],
            source_literal_newline_token_utf16le_hex="5c006e00",
            draft_wording_id=initial_requirement["wording_id"],
            draft_text_sha256=initial_requirement["text_sha256"],
            rendered_glyph_repertoire=initial_requirement["rendered_glyph_repertoire"],
            human_approved=False, runtime_verified=False,
            routes=[
                dict(kind="unlock_record", source_table_base="0x35e228", record_stride_bytes=20,
                     record_index=unlock_index, title_field_offset=8,
                     pointer_field=data_range(key+"_unlock_pointer", unlock_field, 4),
                     record=data_range(key+"_unlock_record", unlock_field-8, 20),
                     index_source="unlock object +0x7C, initialized from queued item in [0x38D6EC] at 0x1452FD..0x14533C",
                     key_read_instruction="0x145bcc", key_factory_call="0x145bd7", style_index=39,
                     style_name="STYLE_UNLOCK_LARGE", font="FONT_ORNATE", context=4,
                     text_object_field="unlock object +0xA4", layout_call="0x145cc4", render_call="0x145e16"),
                dict(kind="level_list_record", source_table_base="0x35eec8", record_stride_bytes=60,
                     record_index=level_index, title_field_offset=8,
                     pointer_field=data_range(key+"_level_pointer", level_field, 4),
                     record=data_range(key+"_level_record", level_base, 60),
                     special_record_flag_offset="0x34", special_record_flag=1, special_state_id=state_id,
                     copy_instruction="0x156679", copy_dwords=15,
                     key_preservation_branch="0x156680 not taken, then 0x1566A1 jumps to 0x156745; bypasses +8 overwrite at 0x1566EB",
                     list_node_payload_offset=8, list_head="owner +0x120", list_tail_pointer="owner +0x124",
                     selection_predicate="copied record +0x1C == 0 at 0x15993B..0x159940",
                     key_read_instruction="0x159997", key_factory_call="0x15999e", style_index=14,
                     style_name="STYLE_LEVEL_NAME", font="FONT_ORNATE", context=4,
                     text_object_field="level-list owner +0x1C8", layout_call="0x159a50", render_call="0x159549"),
            ]))

    findings = [
        "All four formatted IDS_NC_TRAIN title keys have two exact conditional static routes. Neither route is inferred from the plain TIT title table.",
        "Unlock route: 0x145BCC reads [0x35E230 + 20*object(+0x7C)]. TRAIN_1/2/3/4 are indices 92/95/94/93. At 0x145BD3/BD5, push 4 then push 39 makes style 39 the first stack argument. 0x145BD7 calls 0x137FD0 and saves the result at owner +0xA4.",
        "Unlock index prerequisite: initializer 0x1452F0 takes the first queued payload integer from [0x38D6EC]+0x1C/+8 when count +0x24 is nonzero, stores it at owner +0x7C, and calls 0x145B90. Empty queue selects sentinel 126, not a training ID. Training records' category field is zero, so the separate category-label factory is skipped; the formatted title factory still executes.",
        "Level-list route: mode field owner +0x134 == 0 calls 0x156630, which copies 15 dwords from each 60-byte record in [0x35EEC8,0x35F51C). TRAIN_1/2/3/4 are record indices 1/5/9/14. Their byte +0x34 is 1, so the original title pointer at copied +8 survives. The non-special branch would overwrite +8 from another table and is not applicable to these records.",
        "The copied record is appended as list node payload +8 to the same owner list (+0x120 sentinel, +0x124 tail), and selection offset +0x1C is initialized to zero. 0x159920 traverses this list and selects the first record whose +0x1C equals zero. 0x159997 reads its +8 title pointer, then 0x15999E calls 0x137FD0 with style 14 and context 4. Its result is owner +0x1C8.",
        "Style 39 is STYLE_UNLOCK_LARGE: manager +0x108, exact name loaded at 0x137E3D and returned template stored at 0x137E58. Style 14 is STYLE_LEVEL_NAME: manager +0xA4, name loaded at 0x137C49 and stored at 0x137C5B. Independent name-to-index branches return 39 and 14. Both exact source declarations use FONT_ORNATE, with source scales 0.9 and 0.7 respectively.",
        "Factory 0x137FD0 passes the ASCII key to 0x136A20 using string map manager +0x68. That resolver hashes the key with multiplier 129 and binary-searches hash/value pairs. On a hit it returns the UTF-16 value pointer; on a miss it constructs a visible XXXkeyXXX fallback. Manager initialization constructs this map through the strings.inf loader. Actual English map residency and a successful lookup remain runtime prerequisites.",
        "The factory pushes initial control-disable flag 0 at 0x137FFE. Constructor stores it at text +0x3A at 0x136BB0, then calls prefix parser 0x136E50 before glyph creation. With flag zero, the exact source <0.9> prefix is consumed as five UTF-16 units and multiplies style scale by 9*float32(0.1), nominally yielding 0.81 for style 39 and 0.63 for style 14. This describes a product with the style scale, not an absolute 0.9 font size.",
        "Source strings contain two literal backslash-n pairs, not U+000A. With flag zero, constructor 0x136C64..0x136D8F excludes these pairs from glyph creation. Layout measurement 0x1373BB..0x13741D recognizes them, resets line width, and accumulates line height. Both title layout paths call 0x1376F0 and set text +0x38=1. No rendered glyph demand is assigned to <0.9> or backslash-n on these routes.",
        "Both text-object fields have direct render calls at scale 1.0 into 0x136F60, which gates on text +0x38 and dispatches main/shadow glyph components. This is a static display path, not evidence that a screen was entered or that Korean layout fits.",
    ]
    limits = [
        "File-only analysis. No UI, emulator, window, input, process inspection, source asset, existing report, translation, font, ISO, or product build changes.",
        "The source profile remains survey_only; region/revision support and product eligibility are not promoted. ISO identity is copied from source_profile and was not rehashed in this audit; the actual XBE and source text/style bytes were rehashed.",
        "Claim denominator is these four IDs and their two inspected stored-pointer routes, not every incoming reference, call, alias, record writer, screen, or executable byte in the game. Bounded disassemblies are gap-free; arbitrary range endpoints are not asserted to be whole-function boundaries or complete control-flow graphs.",
        "Unlock event generation/queue insertion and all user transitions to a desired selected level are outside this trace. The report states the exact required queue index, load mode, special-record flag, and selection predicate instead of claiming unconditional visibility.",
        "Text manager, style templates, localized strings map, resource records, font enum bindings and glyph textures must be successfully loaded. This audit does not prove active English resource residency, all map mutations, font texture residency, or Korean code-to-glyph coverage.",
        "Initial flag +0x3A=0 is proven on both creation paths. All later aliases/writes are not exhaustively excluded. Prefix parser validity beyond these exact well-formed source prefixes is not generalized; malformed-token behavior is not a contract.",
        "FONT_ORNATE is an exact source-family requirement, not a layout pass or glyph-capacity approval. Korean metrics, line fit, clipping, safe area, transitions, timing and full runtime behavior remain unverified.",
        "No wording approval, token-movement permission, translation adoption, font acceptance or release eligibility is implied. Existing ui_font_requirements_007.json is deliberately left unchanged; a later version may integrate this scoped evidence.",
    ]
    profile = json.loads(snapshots["workspace/config/source_profile.json"])
    out = dict(
        schema_version=1, audit_id=AUDIT, purpose="Resolve the four formatted training-title font/control consumers",
        source_identity=dict(profile_id=profile["profile_id"], profile_status=profile["status"],
                             xbe_path="extracted/disc/default.xbe", xbe_size_bytes=len(b), xbe_sha256=sha(b),
                             xbe_title_id=profile["observed_metadata"]["title_id"],
                             iso_sha256_recorded_not_rehashed=profile["source"]["sha256"]),
        decoder=dict(implementation="capstone", version=capstone.__version__, architecture="IA-32",
                     mode_bits=32, endianness="little", address_basis="XBE virtual addresses mapped using file-backed section headers",
                     evidence_scope="Selected fixed byte ranges; no code generation, relocation, all-reference or whole-CFG completeness claim",
                     skipdata=False, contiguous_decode_asserted=True),
        section_mapping=[dict(index=n, flags=s[0], virtual_address=hex(s[1]), virtual_size=s[2],
                              file_offset=s[3], file_size=s[4]) for n,s in enumerate(sections)],
        summary=dict(ids=4, inspected_pointer_fields=8, resolved_conditional_routes=8,
                     unresolved_font_family_ids_within_scope=0, styles=[14,39], fonts=["FONT_ORNATE"],
                     initial_control_disable_flag=0, prefix_and_literal_newline_supported=True,
                     evidence_ranges=len(evidence), runtime_verified=False, font_changed=False, iso_changed=False,
                     wording_approved=False, product_build_run=False),
        records=records, style_definitions=definitions, findings=findings, limits=limits,
        prior_token_evidence_revalidated=checked_prior,
        numeric_constants=[dict(va=hex(a), file_offset=off(a), bytes_hex=blob(a,4).hex(),
                                float32=struct.unpack("<f",blob(a,4))[0]) for a in [0x30A9C0,0x30AA2C,0x30A9F0]],
        instruction_anchors=[dict(va=hex(v), bytes_hex=h) for v,h in anchors.items()],
        evidence=evidence, input_hashes={p:sha(raw) for p,raw in snapshots.items()},
        preservation={"tracked_input_files_rechecked_byte_identical":True},
    )
    jbytes = (json.dumps(out, ensure_ascii=False, indent=2)+"\n").encode("utf-8")
    lines = ["# Formatted training-title consumers 001", "", "Static, file-only evidence for four IDs. No product changes.", "",
             "## Result", "", "All four IDS_NC_TRAIN_1_TITLE through IDS_NC_TRAIN_4_TITLE require FONT_ORNATE on both inspected routes. Their five-unit <0.9> prefixes and two literal backslash-n tokens are interpreted with initial control-disable flag zero. This closes the prior font/initial-control gap for these exact routes, not runtime or layout verification.", "",
             "| ID suffix | Unlock pointer / record index | Level-list pointer / record index | Styles |", "|---|---|---|---|"]
    for n, a, bfield, ai, bi, _ in fields:
        lines.append(f"| TRAIN_{n} | 0x{a:X} / {ai} | 0x{bfield:X} / {bi} | 39 and 14 |")
    lines += ["", "## Exact consumer chains", ""] + [f"{n}. {s}" for n,s in enumerate(findings,1)]
    lines += ["", "## Evidence and reproduction", "",
              f"XBE SHA-256: {XBE_HASH}", "",
              f"The companion work/analysis/{AUDIT}.json contains per-ID source lines and bytes, eight full source records, exact title pointers, two style blocks, 25 bounded gap-free disassemblies, instruction anchors, file offsets, range SHA-256 values, and all input identities.", "",
              "Run python workspace/scripts/analyze_formatted_training_title_consumers_001.py --verify to recompute and compare both report bytes without writing. Default mode refuses existing output paths. This analysis does not edit or supersede ui_font_requirements_007.json.", "",
              "## Limits", ""] + ["- "+s for s in limits]
    mbytes = ("\n".join(lines)+"\n").encode("utf-8")
    outputs = [(ROOT/"work/analysis"/(AUDIT+".json"), jbytes), (ROOT/"docs"/(AUDIT+".md"), mbytes)]
    for path, raw in snapshots.items():
        assert (ROOT/path).read_bytes() == raw, (path,"input changed during analysis")
    if args.verify:
        for path, content in outputs:
            assert path.read_bytes() == content, (str(path), "report mismatch")
    else:
        assert all(not path.exists() for path,_ in outputs), "Refusing to overwrite existing versioned reports"
        for path, content in outputs:
            with path.open("xb") as f:
                f.write(content)
            assert path.read_bytes() == content
    print(json.dumps(dict(audit=AUDIT, mode="verify" if args.verify else "create", ids=4,
                          conditional_routes=8, font="FONT_ORNATE", evidence_ranges=len(evidence),
                          outputs=[dict(path=str(path.relative_to(ROOT)),sha256=sha(content),bytes=len(content)) for path,content in outputs])))


if __name__ == "__main__":
    main()
