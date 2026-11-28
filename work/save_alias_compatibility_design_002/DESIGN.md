# Saved-film alias compatibility design 002

Status: **file-only design with source evidence and synthetic host checks. Not installed, not executed, not a product candidate, and not an adopted product policy.**

## Result

A small compatibility change can preserve old saved-film identities without migration. Prefer one recognizer that compares the exact generated suffix against an immutable union of supported original-language and shipped Korean alias generations. It changes only the transient list record's stage/mode after a unique match. Preserve the metadata Name, the enumerated directory, numeric sort key, and displayed stored title.

There is a contained implementation proposal that does **not** require a code cave or a new XBE section:

- Replace the existing recognition block at VA **0x15AEAF..0x15AF72**, 195 bytes.
- The synthetic assembly fits in **182 bytes**. Seven explicit padding bytes and the six-byte ASCII lookup key `KRSC1\0` occupy the rest of that owned block.
- Keep the compatibility table in one generated `strings.inf` value, reached through the same existing string lookup already used by the old recognition code. The 42 original EN/FR/DE records require **1,096 UTF-16 units / 2,192 bytes**, excluding the loader's NUL; the complete extra INF line is 2,216 bytes.
- Add the final approved current Korean aliases and every subsequently shipped Korean alias/separator generation to that generated table. No Korean alias wording is proposed here. Artificial Hangul fixtures are testing data only.

This establishes a bounded design and size feasibility, not executable correctness. The missing gates are explicit below. In particular, modifying XBE code has a loader/signature acceptance gate that prior asset/font runtime tests do not close.

## Scope and fixed evidence

Original `extracted/disc/default.xbe` SHA-256:

`ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635`

`docs/level_save_alias_context_002.md` supplies the corrected storage/layout chain. `docs/level_save_alias_compatibility_001.md` supplies the downstream graphics/caption, replay-header, and deletion joins. Their 46 recorded code windows were independently checked against this original XBE. Context002's layout correction remains authoritative: no visible-width claim is inferred from the old rectangle constants.

All new files are inside `work/save_alias_compatibility_design_002`. No original, translation ledger, draft, build selection, font, XBE, ISO, fixed667/ISO004 asset, actual save, user-media file, application, process, window, input, or setting was changed. Nothing was uploaded. No emulator or machine-code execution was used.

Reproduce from the project root, without rewriting:

```powershell
python -B work/save_alias_compatibility_design_002/analyze.py --check
python -B work/save_alias_compatibility_design_002/additional_checks.py --check
```

The source proposal is `matcher_proposal.asm`; detailed source bytes, decoded instructions, immutable alias provenance and host results are in `evidence.json`. Header digest checks, raw-reference false-positive resolutions, source-tool hashes and versions are in `additional_checks.json`.

## Consumer boundary

The two record structures must remain distinct:

- A 0x2C-byte **list row** has its pointer to the enumerated save at +0x0C, selection/live state at +0x10/+0x1C, numeric sort key at +0x18, derived stage/mode at +0x20/+0x24, and preview resource at +0x28.
- The **enumerated save** has its actual ASCII directory at +0x140 and its original UTF-16 Name at +0x244, in a 256-byte region ending at +0x343.

The bounded operand audit covers VA 0x15ACF0..0x15CCE0. Manual joins distinguish true row stage/mode uses from unrelated menu state and timer fields with the same numeric offsets:

| Consumer | Source evidence | Effect of a recognized pair |
|---|---|---|
| Selected preview resource | 0x15AF78/+0x20 and 0x15AF7E/+0x24 | Index `3*stage+mode` into 0x35E068; resource is retained at row+0x28 |
| Row graphic | 0x15B0AA/+0x20 and 0x15B0AE/+0x24 | Index 0x35DFC8 |
| Selected stage caption | 0x15CAD7/+0x20 and 0x15CADB/+0x24 | Index 0x35DBD8, then localized style-14 text |
| Numeric ordering | 0x15AD79..0x15AD99; sort at 0x15BBE0 | First two stored Name units produce row+0x18; sorting occurs **before** recognition and compares +0x18, swapping complete 0x2C rows |
| Row title | 0x15B189..0x15B1B8 | Enumerated +0x244 is passed directly to the text constructor |
| Navigation/play eligibility | Prior compatibility windows | Uses row+0x10/+0x1C, not the derived pair in the inspected chain |
| Playback identity | 0x15C713 -> 0x19EC90 -> 0x185050 | Uses the actual enumerated directory+0x140 and appends replay.dat |
| Actual replay state | 0x1850B9..0x1850C3 | Reads 0xCC bytes into replay object+0x10, including actual game stage/mode fields; does not copy the list's guessed pair |
| Deletion | 0x15C878 -> 0x1D7929 | Passes original Name+0x244; deletion hashes that name and checks metadata |

The currently established failure from changing alias wording is wrong menu artwork and selected caption, while the original row text remains. Replay-load failure, wrong actual level, progression damage, and save corruption are not established. This audit is not an exhaustive global alias/indirect-dataflow proof.

## Preferred matching contract

1. Read only the existing 128-word Name buffer. Accept canonical slot prefixes `1` through `99`, without signs or leading zeros. Consume one or two ASCII decimal digits; the rest is the suffix.
2. Compare the **entire suffix**, including separator, hardcoded space, literal renderer escapes, quotes, and trailing spaces, against all supported entries. Require a NUL immediately after the matched suffix. Do not trim, fold case, normalize Unicode, unescape `\\n`, or accept a substring inside unrelated text.
3. An entry maps to exactly one of stage 0..6 and mode 0 or 2. Multiple entries mapping to the same pair are harmless duplicates. Matching entries mapping to different pairs are ambiguous.
4. Complete the scan before any row write. Only a unique pair writes row+0x20/+0x24. An ambiguous, unknown, unsupported, or malformed name keeps its original title, path, and existing pair defaults.
5. The product build must reject conflicting exact suffixes across the full current/historical population. Runtime ambiguity detection is additional protection, not a substitute for that build gate.
6. Never modify enumerated+0x244 or +0x140 to repair a visible label. No save rename, migration, or recomputed on-disk path is needed.

This supersedes the *design preference* for current-first then English-only fallback in compatibility001, without altering that preserved report. Current-first matching can silently pick a current alias that collides with historical text. Substring fallback can also recognize an incidental phrase in a foreign title. One exact union detects those conflicts instead of depending on ordering.

### Preserved limits and unsupported names

The complete generated Name remains at most 127 UTF-16 units, plus NUL. The suffix after the slot is at most 125 units under the conservative two-digit contract. With a one-unit separator and the hardcoded space, the alias is at most 123 units. This is a storage safety contract, not a rendered-fit allowance or proof of graceful game rejection.

At most two slot units plus 125 suffix units put the terminator read at word index 127. The synthetic model explicitly bounds every Name read to indices 0..127, including the maximum case. Source aliases, raw literal `\\n`, and exact trailing spaces are preserved. Supplementary characters count as two UTF-16 units. No player-entered name was found in the inspected composition chain; this is not a whole-game input assertion.

Unknown/ambiguous names still receive the source constructor's existing stage/mode 0/0 defaults. Their stored text and identity are preserved, but the default KUNGFU artwork/caption can remain misleading. Do **not** write -1 or an arbitrary sentinel into those fields: three downstream tables index them without an unknown-enum guard. Neutral artwork/caption would be a separate feature requiring changed consumers.

The exact matcher intentionally does not reclassify signed/zero-padded slots, extra prefix/suffix text, manually renamed names, changed case/normalization, or names from unregistered alias generations. Those saves remain untouched. Their playback/deletion is left on the existing paths; correct metadata recognition is not claimed for them.

## Packed data and its real loading route

The proposed `KRSC1` value is generated structural data, not a translation row:

```text
repeat:
  uint16 0x0100 + suffix_length_in_UTF16_units
  uint16 0x0100 + identity_code
  suffix_length exact UTF16 units
terminal:
  uint16 0x0100

identity_code = 2*stage + mode/2 + 1  (1..14)
```

The value has no embedded NUL or raw CR/LF. Header words cannot introduce the parser's quote or CRLF delimiters. Inner quotes in French names remain inside the value; the existing INF parser locates the opening quote and terminates at the closing quote before CRLF, as it already must for those source strings. A source-derived host line model preserves all 1,096 words. This is not execution of the game parser.

The current lookup at 0x136A20 takes the loaded string dictionary, ASCII key, and a byte result flag. It hashes the key with multiplier 129 and compares hashes; a key hash collision matters even when the key spelling differs. `KRSC1` was checked against every parsed key in all three source language INF files, with no collision. The integrated build must repeat that check against its **final** keys and verify that the decoded packed table equals the source/historical registry and emitted current translations.

On lookup success, the value points into the same loaded INF allocation from which the original code obtains its current aliases. The proposal uses it immediately during this list build and retains no pointer. It needs no new global state, runtime allocation, or extended record. The current parser scans the full loaded buffer and allocates the record array from the line count; no short per-line array was found in the inspected parser. Actual archive reload, loader bounds, extra-key acceptance, and total memory budget still require integrated proof.

On a missing key, 0x136A20 allocates an `XXX...XXX` diagnostic value and sets the result flag to zero. The proposal frees that value through 0x208331 before returning without classification; 0x208331 -> 0x208310 is the existing free alias. This prevents a per-row leak on a mismatched data/code installation. The product build must nevertheless fail atomically if the table is absent or invalid.

The runtime proposal checks each suffix length and a matched identity code. It trusts the validated loaded table's overall extent and terminal record; it does **not** have a separate whole-table byte bound. Malformed/truncated packed data must be a build failure. Resistance to arbitrary runtime table corruption is outside this minimal proposal and would need extra storage/size work.

Every selected locale that can reach this patched code needs the generated key. Supporting old FR/DE names does not mean a French/German loaded INF without this new key magically gains the feature. Current Korean aliases must be registered from the same final build values, and previously shipped values must remain immutable when current prose changes.

## Exact hook and state contract

This is a **replacement** of an owned, fully decoded block, not a detour into presumed unused bytes.

- Installation range: VA 0x15AEAF inclusive through 0x15AF72 exclusive. Exact original bytes and SHA are in `evidence.json`. The preceding instructions at 0x15AEA4..0x15AEAF, which write row+0x10, remain unchanged.
- Source block semantics replaced: initialize the stage scan, perform current-MF/current-DS substring lookups, set derived stage/mode on first hit, or keep defaults on no match.
- Entry live-ins: EDI = menu object; EBP = current 0x2C-row byte offset; `[EDI+0x7C]` = row-array pointer; row+0x0C = enumerated-record pointer. These remain valid source invariants; arbitrary null/corrupted records are not introduced as a new supported input class.
- Return/continuation: direct JMP to **0x15AF72**, with only a uniquely recognized row+0x20/+0x24 intentionally changed. The proposal is inline, not a C-callable function and has no RET.
- State: PUSHFD/PUSHAD, CLD for forward CMPSW, then POPAD/POPFD preserve all eight general registers, ESP, flags and caller DF. Segment registers and x87/SSE state are not modified by the proposal's own instructions. Helper effects, flat DS/ES equivalence and stack budget remain part of emitted-code/target verification.
- Maximum proposal-owned stack depth is 56 bytes including the lookup call's return address, excluding that helper's internal frame. No shared scratch storage is used. Both normal and failure paths balance all pushes.
- The restored values of volatile registers need not equal the old block's dead results: EAX/ECX/EDX are overwritten at 0x15AF72..0x15AF7E, ESI at 0x15AF88, and EBX at 0x15AFF9 before downstream use. The first downstream conditional jump follows a new TEST. Original stage/mode live-outs are the two row fields.
- Lookup call ABI: push flag pointer, key pointer, dictionary pointer; CALL 0x136A20; callee returns EAX=value and RET 12. EBP/EBX/ESI/EDI are preserved by its decoded source. The flag is initialized as a zero dword and read after return. The missing-key free call is caller-cleaned.
- Proposed code ends at **0x15AF65**. Explicit NOP padding would occupy 0x15AF65..0x15AF6C. The ASCII key occupies **0x15AF6C..0x15AF72**. Final placement, padding and key bytes would all need registered Expected Writes. No fallthrough reaches the key.

The original source range lies in existing preloaded/executable `.text` (flags 0x16), VA 0x11000, size 0x2218E0, raw offset 0x1000. It is already loaded when the list runs, so the proposal requires neither a new code section nor executable heap allocation.

Within the decoded menu-method scope, all explicit branches into the replaced range originate inside that same range. The raw probe of all executable sections found three outside byte-pattern candidates; all start in an immediate/ModRM byte, not an instruction boundary. One raw absolute-pointer candidate was resolved as the rel32 operand of an unrelated CALL at 0x6AA4B to 0x1C5940. These checks strengthen the proposed boundary but do **not** establish exhaustive indirect-entry or code-wide reference completeness. The build must not adopt that stronger claim from these heuristics.

### XBE header and loader constraints

All 15 original section digests were independently verified as:

`SHA1(uint32_le(raw_section_size) + raw_section_bytes)`

The `.text` digest field is at file offset **0x390**. A future `.text` change must update that digest in the same atomic Expected Write plan and account for the signed XBE-header relationship. The source retail signature cannot simply remain valid after changing its signed header. Acceptance of a modified XBE by the intended target loader is a separate prerequisite. No security setting or loader configuration was changed or is requested here.

The existing section-header array ends at VA 0x106B4, immediately followed by referenced page reference counts, not spare descriptor capacity. Appending code to EOF, appending a new section header there, extending `.text` into the adjacent D3DX section, or treating a filled/zero header region as a cave is not an established safe alternative. The contained proposal avoids those unresolved allocation problems.

## Other feasible product options

### Preserve stored row wording (preferred minimum)

New names can use approved Korean aliases. Old EN/FR/DE and earlier Korean names remain exactly as stored in the row while matching the correct current graphic and selected stage title. This preserves historical wording and requires only the recognition feature above. No save migration is needed.

### Relocalize the row, while preserving identity

For an unambiguously recognized canonical name, build an independent temporary string using the retained numeric prefix and the approved display alias. Pass it only to the text constructor. Keep the original Name and actual directory untouched for sorting, playback and deletion. Unknown names must retain their stored text.

The bounded interception site is the five-byte CALL at **0x15B1B8**, original bytes `E8 33 B9 FD FF`, targeting 0x136AF0. At that call, EAX=style pointer, ECX=stored text pointer; the four stack arguments are object pointer, zero copy/ownership selector, 4, and zero. The constructor copies the text when that selector is zero at 0x136BBC..0x136BD8 and returns with RET 16 at 0x136DE4. That permits a wrapper-owned temporary buffer to expire only **after** construction.

A wrapper must preserve those arguments, call/return behavior, output EAX, allocation-failure behavior and style. Its independent buffer must be capacity-checked with no truncation. A 256-byte stack buffer is possible in principle but requires stack proof; a shared global buffer would add reentrancy/lifetime concerns. **No safe placement or size-proven wrapper has been established for this optional feature.** Seven bytes left in the proposed recognizer are not enough evidence to claim it can be added there. A complete allocation plan is required before implementation.

This option makes old rows Korean without altering save identity but deliberately changes which historical wording the user sees. It also adds layout/glyph coverage and another hook. That presentation choice belongs to the human; it is not needed to fix metadata recognition.

### Keep persisted aliases in the original language

Leaving the 14 SAVE values unchanged avoids new Korean persisted names. A separate display layer could make rows Korean while saving original aliases, but it still needs a display hook and existing cross-language names still require recognition compatibility. This is an explicit reduction of the persisted-localization scope, not the default shortcut.

English-only fallback is technically smaller in data but unnecessarily excludes source FR/DE names. The full original union is only about 2.2 KiB and was checked here. Save migration is higher risk and provides no necessary benefit for the established menu-recognition problem.

## Synthetic evidence and its limits

- **6,930** positive canonical names: every slot 1..99 across 42 source locale aliases and 28 artificial Hangul fixtures representing two earlier/current generations. Each recovered its pair and left the synthetic Name, identity hash, path and sort value unchanged.
- **18** named negative checks cover empty/zero/leading-zero/signed/three-digit slots, arbitrary leading/trailing text, different case, raw CRLF, unpaired surrogate, unknown Hangul, unterminated 128-word buffers, early NUL, conflicting identities, newline-opcode replacement and source trailing-space loss.
- A same-identity duplicate is deduplicated; conflicting identity duplicates fail the table builder and return ambiguity in the runtime semantic model. Nested phrases are not false matches because full suffix equality is required.
- The complete 127-unit name is accepted with the highest read at index 127; 128 units and a 126-unit suffix fail construction. NUL/raw CR/LF table inputs and five malformed/truncated table forms are rejected.
- Current table line/header code-unit round trips passed. Source key hashes were checked in all three language INF files. All 15 original XBE section digests matched.
- Keystone 0.9.2 assembled the proposal **in host memory only**; Capstone 5.0.7 decoded every emitted byte, and every explicit branch/call target was checked against an instruction boundary or the three declared external destinations. No assembled binary file, XBE, or ISO was written.

Host models, independent size/disassembly checks, and counts are not execution of generated instructions, exhaustive ISA-profile conformance, game-parser execution, a loader test, or a save/reload test. They establish no Korean rendered-fit, glyph-residency, dashboard, controller, or actual persistence result.

## Minimum proof before implementation/adoption

1. Bind the feature to this exact source revision and the eventual chosen product scope. Define the complete supported locale/history registry, final Korean aliases/separators, and what the user should see for old/unknown rows.
2. Close the owned-range entry-point/reference audit under the declared x86-32 analysis scope. Use the skill-required assembler/disassembler ISA-profile verification; the current Keystone/Capstone sizing check is not that proof.
3. Execute the **emitted, finally placed code**, under a permitted later test environment, with guard regions and instruction/state observations. Cover all mapping classes, 1/9/10/99 slots, 127-unit boundaries, no-NUL input, ambiguous/unknown names, missing table, matched/unmatched invalid headers, original DF states, helper return conventions, stack balance, allowed writes and register/flag preservation. Do not substitute this host model for that step. Whole-table corruption defense would require an expanded design.
4. Verify the real INF parser and existing archive loader consume the extra generated key/table, and that every selectable active locale has it. Validate final key-hash uniqueness, exact source/current/history registry equivalence, parser tokens, capacity and memory/lifetime. Build the extra line through the existing primary string/JAM writer, not a second untracked mutation path.
5. Construct one atomic Expected Write plan from immutable source: the entire 195-byte recognition range, generated INF/JAM change, XBE section digest, necessary packaging metadata, and final sizes. Enforce no unexpected diff, overlap, key/table mismatch, missing history, unknown enum, or unsupported glyph/prose input.
6. Verify modified-XBE loader acceptance for the target without inferring it from an unchanged-XBE font/asset test. Do not alter security/system settings merely to obtain this evidence.
7. When runtime work is later allowed, bind it to the exact integrated artifact. Use controlled copies of representative legacy EN/FR/DE and historical Korean saves, new Korean creation, natural list navigation/selection, correct row/preview/caption, playback through the retained actual directory, and deletion using the unchanged Name. Test native reset and fresh-session reload separately. Preserve user saves; do not use real saves as destructive fixtures.
8. Complete the separate Korean glyph/metrics/layout and human wording/visual review. Neither 123 units nor constructor field differences approve line fit.

Only material product decisions need the human: preserve old stored row wording versus relocalize it; whether to fund neutral unknown-name artwork; or deliberately narrow language/history/persistence scope. Alias prose and abbreviations remain with the parent. Routine implementation preserving the chosen contract does not need a new wording or migration decision.

## Files and remaining uncertainty

The design is technically promising and avoids the unresolved new-section/code-cave allocation path. It is not ready to merge into a product build. The most consequential open gates are emitted-code execution, global/indirect entry audit, real extra-key loading, modified-XBE acceptance, and target persistence regressions. No product candidate or release claim was created.
