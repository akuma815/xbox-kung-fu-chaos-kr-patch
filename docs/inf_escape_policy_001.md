# INF storage, escaping and preservation policy 001

## Result and scope

Static file-only analysis. No UI, game, emulator, focus, window or input operations. No source text, translation, build or existing script was modified. New evidence generator: `workspace/scripts/audit_inf_escape_policy.py`. Full instruction bytes, addresses, token offsets, warning inventory and 11 passing checks: `work/analysis/inf_escape_policy_001.json`.

**There is no double-backslash INF representation and no unescape step in the inspected load/lookup/constructor chain.** The warning `IDS_WARNING_OPTION_SPACE` has U+005C U+006E, exactly two code units, stored as `5c 00 6e 00`. Python `repr`, JSON serialization and nested tool-result serialization can display additional backslashes. They are not extra stored characters. Explicit `ord` gives `[92, 110]` both from JSON-loaded `raw_value` and the original INF. The initial two-literal-backslash hypothesis is rejected. All 1,115 records pass actual source slice = `raw_line_hex` = UTF-16LE(prefix + raw_value + suffix), and independently recovered loader-style value = `raw_value`.

Identities:
- Original strings.inf SHA-256: `7032e4d29aa45bf9b6765b1b6a3d2e498a7c28b66a5d7cfcdf16afad034e7441`.
- Original XBE SHA-256: `ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635`.
- Protected source JSON SHA-256: `96b91e6ff7ed23badcce6ec275e83284fa0bd3517dae1e3662432cbdcc5ea149`.

## Storage and ingestion, from instructions

1. Loader `0x1366A0` opens strings.inf via `0x194A60`. At `0x1366B5` it obtains buffer pointer `[eax+0x10]`, and at `0x1366BF` byte length `[eax+0x0C]`. It divides length by two and at `0x1366CB` advances the pointer by two bytes. The input BOM is `FF FE`; this code skips one unit rather than validating it.
2. `0x1366E0..0x13671C` finds the header's CRLF, trims trailing tab/space and NUL-terminates the header. Subsequent loops count CRLF and construct hash/pointer entries. Leading tab, space and CRLF are skipped (`0x136796..0x1367BC`). Key scan seeks `=` (`0x1367D0`), trims key-end whitespace, takes low bytes and hashes with multiplier 0x81. This is not a generic Windows INF parser.
3. `0x136890` scans to the first double quote. `0x1368A6` computes the address immediately after it; `0x1368AC` stores that pointer in the table. There is no copy, escape conversion or quote-pair search in the value interior.
4. `0x1368C0..0x1368D5` scans to CRLF; `0x1368E0..0x1368F3` trims trailing tab/space. `0x1368F5` writes a UTF-16 NUL over the **last non-space/tab unit before CRLF**, assuming it is the closing quote without comparing it to `0x22`. Thus inner quotes are retained as ordinary units. The verified source does have the required final quote. Do not infer C-style `\"` escaping: that would retain a backslash in the runtime value.
5. Lookup `0x136A20` hashes and binary-searches the key. On success `0x136AD8` returns the pointer stored in the table. The missing-key branch creates `XXX` + key + `XXX`; that fallback is not success and must not hide missing IDs.
6. Text constructor `0x136AF0` either keeps the incoming UTF-16 pointer (`0x136BDD`) or copies it (`0x136BBC..0x136BD8`). The copy is proven unit-for-unit: `0x2088B4` loads a word, `0x2088B7` stores it, then advances both pointers two bytes until NUL. Length helper `0x20886C..0x208881` also counts words to NUL. Neither interprets escapes.
7. Constructor `0x136BB0` stores a caller-provided byte in object `+0x3A`; it then calls prefix handling at `0x136BE2`. The exact warning screen's flag remains a per-ID applicability gate. This report establishes the shared ingestion/consumer mechanism, not every screen's complete call chain.

No code-unit transformation is needed to turn INF `5c006e00` into renderer input `5c006e00`. `extract_strings.py` directly assigns regex value to `raw_value` and uses ordinary JSON encoding. Read JSON once with `json.loads`; write once with `json.dumps`. Never use `unicode_escape`, `eval`, generic backslash replacement or manual slash doubling.

## Consumer token boundaries

When object `+0x3A == 0`, the newline branch compares current word to `0x5C` and next word to `0x6E` (`0x1373C2..0x1373CD`). It updates line width/height and advances two UTF-16 units, not one LF. A literal LF takes a distinct branch (`0x1373A3`); therefore do not replace the token with U+000A. Consecutive newline tokens remain distinct. Update path `0x137680..0x1376D8` independently skips two units for newline/actions.

Action predicate `0x1374E0` recognizes exactly one backslash plus one lower-case letter, subject to the flag. Mapper `0x137540` returns:
- h: 0, f: 1, a: 2, r: 3, s: 4.
- j: 5, t: 6, g: 7, b: 8, x: 9.

These are action indexes, not fixed controller buttons. Configuration-dependent record mapping remains as documented in `text_token_audit_001.md`. Preserve exact action syntax, not a supposed physical-button equivalent.

Prefix handler `0x136E50` recognizes a five-unit leading pattern with `<` at 0, `.` at 2 and `>` at 4, reads unit 3 minus `0x30`, applies digit × 0.1 when in range and advances five units. The observed source forms are `<0.7>`, `<0.8>`, `<0.9>`. The code does not validate unit 1 as zero; this is **not** permission to author other forms. Preserve original `<0.8>` exactly at the beginning when present. Never generalize to arbitrary numeric tags or add a scale tag to fix layout.

Unknown letters and malformed prefix patterns are not supported controls in this contract. A double-backslash sequence is not an INF-escaped single backslash; it would deliver both words to the renderer. Its first backslash may be processed as a glyph before the second starts a token. No authoring rule relies on that incidental behavior.

## Malformed-input handling

The game parser is permissive/unsafe, not a schema validator. It can seek quotes/equals across lines, assumes rather than verifies a final quote, and relies on CRLF and source formatting. Missing quotes may leave null pointers, truncate a real value character, or consume another record. Do not promise one stable malformed-file result. Reject missing or altered framing, embedded NUL, raw CR/LF/C0 controls, unpaired surrogates, unknown backslashes and unrecognized tag syntax before build. Preserve BOM, keys, quote framing and CRLF from the immutable source. This is a deliberately stricter authoring contract than the original loader, not an assertion that the game itself rejects these inputs.

## Conservative next-warning contract

The inventory identifies 7 `IDS_WARNING_` records, with per-record newline counts and narrow-contract admissibility in JSON. This is a technical inventory, not automatic selection or approval to translate.

- Compare current source hashes and raw record bytes before merge/reinsertion. Do not overwrite protected source fields.
- Assign `preserve` to recognized newline tokens: exact raw two-unit opcode, multiplicity and consumption order. No substitution with LF, spaces, doubled backslashes or literal `n`; no insertion/deletion.
- Split at original logical newline tokens into ordered prose segments. Translate each segment in place, preserve empty segments and consecutive breaks. Semantic content must not migrate across these segment boundaries without a separately reviewed layout change. Byte positions necessarily change with translated text; do not pin tokens to original byte offsets.
- Mechanical checks compare token lists AND blank-segment shape. Segment correspondence needs linguistic review: equal token counts alone cannot prove meaning stayed on the same line.
- Keep action and scale tokens exact where encountered, but the narrow warning validator deliberately admits only newline tokens. Action-bearing training strings need their own context/consumer review before selection. Unknown syntax has no adopted policy and blocks the entry.
- Narrow helper rejects quotes and percent signs pending a wider case-specific contract. Source internal quotes are known to survive the loader, but are not needed to widen this warning batch.
- `validate_preservation(source, target)` provides mechanical rejection, not translation approval, capacity proof or runtime verification. Existing token-free builder is unchanged; it must continue rejecting token-rich entries until explicitly integrated and tested.

Tests: unchanged and corresponding translated segments accepted; dropped newline, LF substitution, doubled slash, case change, removed/filled blank line, action-to-label substitution, unknown escape and malformed prefix rejected (11/11). The generator also checks all 1,115 source records and stores every recognized token's raw bytes and source offset.

## Remaining blockers and limits

There is **no remaining ambiguity about one versus two backslashes or an INF unescape layer** for this source. Drafting can use literal single-backslash tokens and the original segment structure. Product input remains gated on explicit contract integration, per-ID consumer/flag applicability, glyph/length/layout checks and independent semantic review. Runtime verification stays open because UI/emulator operations are prohibited here. No release/distribution eligibility is established.
