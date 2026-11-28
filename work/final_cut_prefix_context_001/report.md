# Final Cut prefix context 001

## Result

IDS_FC_SAVE_NAME remains an unresolved source record. This investigation did not establish a default-name, editing, save, reload, or renderer consumer for that record. It does establish why the known SAVE widget does not supply the missing link, and rules out several specific hidden-key explanations. No Korean prose or product decision was made.

The original XBE is SHA-256 ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635. All work was file-only. No source modifications, builds, process inspection, GUI, foreground input, emulator, playback, or actual saves occurred. Only this previously absent directory was created.

## Exact source identity

The complete original lines, offsets, hashes, UTF-16LE value bytes and codepoints are in evidence.json/source_records. The key is global_en:IDS_FC_SAVE_NAME, at byte offset 17720 in extracted/jam/global_en/strings.inf. Its value is exactly `Final Cut `, ten UTF-16 units, ending in U+0020. Value bytes are:

    46 00 69 00 6e 00 61 00 6c 00 20 00 43 00 75 00 74 00 20 00

FR at offset 20398 is `Montage définitif`; DE at 20038 is `Endgültiger Schnitt`. Neither has a trailing space. Accents are retained, not normalized to ASCII. These language differences do not establish what the English space separates, whether anything is appended, or whether this is a live prefix at all.

## New discriminator: the actual key lookup and hash-equivalent candidates

The complete functions 0x1369E0..0x136A14 and 0x136A20..0x136AE2 are decoded without gaps and bound to exact source bytes. The first consumes every byte of its NUL-terminated key, using signed-byte addition and `h = h * 129 + byte` modulo 2^32. It does not remove IDS_, FC_, SAVE_, or any other prefix. The lookup at 0x136A2F calls it and binary-searches the dictionary's eight-byte hash/value records. The equal-hash branch 0x136ACD..0x136ADF returns the value pointer without comparing key spelling.

Consequently an alternative spelling with the same hash is a real possibility that an exact-key search alone would miss. The target hash is 0x62394DD6. This pass checks:

- All source keys in each of the EN/FR/DE strings.inf tables: the only equal-hash key is IDS_FC_SAVE_NAME itself.
- Every suffix of every printable-ASCII NUL-terminated run in the entire original XBE: 145,530 runs, 354,020 candidate suffixes, zero hash-equivalent candidates. Interior pointers into an ASCII string are included, not just starts or IDS-prefixed strings.
- Every single-line quoted ASCII attribute value in all extracted FES files: zero equal-hash values. The limits of this regex domain are explicit; this is not a complete FES parser or dynamic expansion proof.
- Exact ASCII-NUL and UTF16LE-NUL keys and exact English values in XBE: zero hits. The four-byte little-endian target hash also has zero occurrences. An immediate hash is not how the inspected normal lookup accepts its key, so this last check is only supplementary.

All 533 extracted FES/TXT/INF files are inventoried with input hashes. A complete decoded exact-key scan finds only the three source definitions. The XBE printable format-literal subset containing percent plus IDS/SAVE/FC contains only IDS_TRAIN_WOOD1_SUB%d and IDS_TRAIN_WOOD2_SUB%d; neither generates this key. This is not an exhaustive analysis of formatters using arbitrary prefixes, generic `%s` formats, byte-by-byte construction, non-ASCII hash collisions, compressed data, or dynamically loaded sources.

## New concrete SAVE object join

The complete EN/FR/DE finalcutsave.fes files and related options/list screens are preserved as raw bytes. finalcutsave.fes declares a SAVE object, followed by an invisible backbutton OPTION. It declares no text-input field or prefix/key attribute. The options screen declares audio-volume and soundtrack controls, not film-name editing.

At 0x14DA50, the factory branch compares five bytes against ASCII `SAVE\0` at 0x2EB558. On equality it allocates 0xF8 bytes and calls constructor 0x13A390 at 0x14DA79. That constructor installs vtable 0x2EEB7C. This links the source SAVE tag to the previously analyzed native class rather than assigning it by nearby function addresses.

- Vtable +4 is 0x13A550, the complete creation method now captured through its RET at 0x13AE50 (exclusive end 0x13AE51).
- Vtable +8 is draw method 0x13B000, captured through RET at 0x13B0D1.
- Vtable +0xC is attribute method 0x13A510. Factory 0x14DAFE dispatches parsed attributes to this method; it forwards them to base parser 0x139BF0 and returns its boolean result. No class-specific name/prefix attribute is introduced by this forwarding method. Full base-parser semantics and all virtual dispatch callers are not re-audited here.

In the complete 0x13A550 method, the only direct 0x136A20 lookups are at 0x13A68D and 0x13A6E6: the separator and stage-alias sources, respectively. The name buffer is initialized, composed, passed to save wrapper 0x19ED30 at 0x13A75F, and later passed to raw-text factory 0x138060 at 0x13ACEB. There is no intervening name-entry UI or user-string argument in this joined construction chain. The method contains other calls, so this is not a global assertion about all callee side effects or all game editing functionality.

## Established adjacent path, explicitly not a prefix path

The source-bound prior finalcut_consumers_001 and level_save_alias_context_002 evidence regions are rechecked byte-for-byte against this XBE and embedded with their original identities. They establish:

1. The SAVE widget enumerates existing records, selects a numeric slot, then composes decimal slot + localized IDS_FINAL_CUT_SEPERATOR + hardcoded U+0020 + the selected one of 14 stage aliases. The 40 table cells at 0x35DE88 are retained exactly. The space at 0x2EED00 is independent data, not the final space of IDS_FC_SAVE_NAME.
2. The complete resulting name is consumed by 0x19ED30 and 0x1D76C6. SaveMeta.xbx writes Name as UTF-16; the complete name also feeds the directory hash. The fixed construction/readback representation supports at most 127 UTF-16 units plus NUL. This is an inherited storage bound for that joined path, not a new capacity claim about the unresolved prefix.
3. Immediate title construction at 0x13ACEB uses raw text style 20; the persisted list constructor at 0x15B1B8 consumes record+0x244. Existing style-loader evidence binds that route to STYLE_FINAL_CUT_TITLE / SIMPLE 0.9. These renderer facts belong to the constructed and persisted names, not automatically to IDS_FC_SAVE_NAME.
4. Reload reads Name while preserving the enumerated actual path. The known current-alias recognizer and its 195-byte replacement proposal address classification of those persisted names. They do not supply, consume, or localize the unresolved prefix.

No edit/composition/persistence contract for IDS_FC_SAVE_NAME can be imported from this adjacent path. No default-name or rename support, numeric separator interpretation, prefix glyph coverage, rendered fit, or runtime appearance is claimed.

## Exact next boundary

The unresolved question is a producer reaching dictionary lookup 0x136A20 with this key or any dynamically produced hash-equivalent key, or a separate consumer directly acquiring its loaded dictionary value. At the inspected lookup, entry stack arguments are dictionary at ESP+4, ASCII key pointer at ESP+8, and result-flag pointer at ESP+0xC. After the call at 0x136A2F, EAX is the computed hash; 0x136A3A transfers it to EDI. Equality reaches 0x136ACD, with 0x136AD8 returning the value pointer.

A further static investigation must identify dynamic key producers/alternate dictionary consumers beyond the SAVE class. The current corpus and static ASCII suffix audit do not provide a specific such producer. Repeating the same literal search cannot close that boundary. If separately permitted later, a conditional observation at the actual lookup hash boundary for 0x62394DD6 would discriminate live production and supply the concrete caller/key bytes; a bounded run with no hit would still not prove global nonuse. No runtime observation is authorized or started by this report.

Until a producer is joined, preserve the source exactly and hold consumer, editing, persistence and renderer claims. Absence in this bounded domain is not a finding that the record is unused, a scope exclusion, or permission to reuse its bytes.

## Reproduction

Run from project root:

    python -B work/final_cut_prefix_context_001/check.py

The default checker is read-only. It recomputes evidence, verifies original XBE SHA-256, rechecks inherited code slices against original bytes, asserts gap-free decoding of seven new bounded code regions, reconstructs source offsets and raw lines, hashes every read input, and requires exact evidence.json byte equality. `--write` only creates evidence.json if absent and refuses overwrite. No game code is executed; Capstone disassembles source bytes only. Capstone 5.0.7 was used.

Initial and repeated checks passed: 540 input files, 533 text scan files, seven new code regions. evidence.json SHA-256 is 7efa5abefe67065aab8c0e5376412c4db38f1a87a010e2f28d3b2b7152820c65. Input hashes are frozen in the evidence; source changes make the comparison fail. Prior reports are unchanged and remain explicitly bounded, not promoted to whole-program proof.
