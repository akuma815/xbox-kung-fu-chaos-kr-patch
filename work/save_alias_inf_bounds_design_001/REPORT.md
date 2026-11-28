# Saved-alias INF count-bounds design 001

Status: contained source-only correction proposal, **not installed, executed, or approved for a product build**. Prior loader/allocator reports remain unchanged. The design addresses the proven logical/requested-buffer overread directly; a real crash is not a prerequisite to diagnosing or correcting that unsafe read.

## Proposed correction

Own the existing complete count unit at VA 0x136722 inclusive through 0x136747 exclusive, 37 bytes (file offset 0x126722). Replace its stale whole-file length counter with a pointer starting at the actual post-header ESI. EBP already contains the address of the final logical UTF-16 word.

The proposed loop initializes dictionary count to zero, sets EAX = ESI, and enters only if EAX < EBP using an unsigned pointer comparison. It reads word[EAX]; only for CR does it read word[EAX+2]. It increments the count for CRLF, advances EAX by two, and repeats while EAX < EBP. ESI and EBP remain unchanged for the real record parser.

With aligned pointers into a non-wrapping even-byte source allocation, EAX < EBP implies EAX <= EBP-2. Thus the first word and conditional second word both lie inside the logical allocation. No allocator padding, presumed zero tail, modified record contents or fixed `[strings]` header length is needed. If ESI equals or exceeds EBP, there are no complete candidate pairs and this unit performs no read.

Source: count_bounds_proposal.asm. The candidate assembles at its real proposed VA to exactly 37 bytes, including three explicit NOPs. All instructions use ordinary x86-32 integer/branch forms; independent Capstone decoding and exact per-instruction Keystone reassembly succeeded. This is static emitted-code inspection, not machine execution or the skill's complete target ISA/ABI/runtime gate.

Original bytes:
33c93bc1894b047e1ceb038d490066833c4e0d750b66837c4e020a7503ff4304413bc87ce9

Proposed bytes (only recorded in research JSON/text, never installed):
31c9894b0489f039e8731a9090906683380d750a668378020a7503ff430483c00239e872e9

Original range SHA-256: 2ae9addc9ded15f5cb73f9ef52770808b20b3d7e47107b1a86a411877d82b0c5
Proposed range SHA-256: a531ccdadecd1555f4342a79be1fb09638accab26f673b09db5c03ceb946a963

This is the smallest established **self-contained owned source unit** in this investigation, not a proof that no smaller changed-byte encoding can exist. It changes 33 of the 37 bytes, needs no cave, relocation, allocation, new stack space, new helper or widened source ownership.

## Entry, exit and reference assessment

Entry is the existing fallthrough after EBX = [ESP+0x20] at 0x13671E. Required live state:

- ESI is the current post-header cursor within or immediately past the logical source.
- EBP is the last logical UTF-16 word address.
- EBX points to the dictionary object, count at +4.
- Source is an existing valid, even-length, non-wrapping UTF-16LE allocation with a valid first header line and valid subsequent records. This proposal does not create that upstream contract.

Writes are exactly dictionary+4 initialization and count increments. No source byte is written by the replacement. EBX, ESI, EBP, EDX, EDI and ESP remain unchanged; no stack or calls are introduced. EAX and ECX are scratch. EAX is overwritten at 0x13674A before its next use. ECX is caller-volatile for the existing allocator call and is assigned before the parser's subsequent use (0x136765 on successful allocation, or later cursor setup). The actual traced allocator overwrites ECX at 0x1DA5F9 before its first data use; its exception prologue does not consume incoming ECX. No new preserved-register obligation is introduced.

Arithmetic flags differ in general and are not deliberately preserved. They are not live across the owned range: the subsequent allocator chain performs its own comparisons, and the parser performs ADD ESP/TEST EAX before conditional use. DF is not changed. The proposal's loop condition is unsigned address ordering, avoiding subtraction-overflow/signed-count assumptions.

The complete decoded enclosing function 0x1366A0..0x136932 has no direct incoming control-flow edge to the owned interior from outside it. Its four original interior edges all originate in the replaced unit and are replaced atomically. The new loop starts at 0x136730, and all candidate branch targets land on candidate boundaries or the exact continuation 0x136747.

Raw rel32 call/jump/near-conditional discovery over file-backed executable sections found no external candidate targeting the owned range; a raw 32-bit absolute-value audit of all file-backed sections also found none. Rel8 reachability to this small range is confined to the fully decoded enclosing function. These bounded audits do not exclude computed/indirect entries, external patching, all x86 alternative encodings or code interpreted through an unreviewed entry point. Do not promote them into exhaustive global reference completeness.

## Semantic comparisons

The six baseline inputs are original EN/FR/DE strings.inf plus expanded_text_resources_005, text_ui_candidate_001 and ui667_resource_candidate_004. Each is tested both unchanged and with the same 2,596-byte KRSC1 line, giving twelve complete file forms. Each form is tested with six tail conditions: no tail, zeros, six CRLF pairs, final CR/LF, all FFFF and deterministic random words. Total: **72 complete-file comparisons**.

Every corrected case:

- Counts exactly 1,115 source rows, or 1,116 with KRSC1.
- Reads no code unit outside logical source extent in the complete valid-input host parser model, including with no accessible synthetic tail.
- Preserves every returned value byte and every source mutation offset from the original zero-tail parser baseline, not merely the 42 alias values.
- Preserves the entire 2,572-byte packed table, including U+0100, French inner quotes, literal backslash+n and trailing suffix spaces.
- Ignores all synthetic tail variations without dropping or rewriting any actual source record.

The original model retains its documented tail-sensitive counts/read extents. Removing fake zero records created from outside-source CRLF is an intentional correction, not stripping source data. No semantic equivalence to consuming neighboring heap bytes is a product goal.

A separate pointer-loop semantic model, independent of the full parser implementation, checks all starts from 0 through the source end across lengths 0..64 for all-CR, all-LF, alternating CRLF and deterministic mixed words: **8,580 cases**. Counts match an independent adjacent-pair specification, and every read stays within source words. The full parser comparison intentionally reuses the earlier source-derived pure model with only its count bound changed; it is not falsely described as a second independently implemented full parser.

These tests execute host Python only. Neither original nor proposed XBE instructions were run. All original/prior report hashes are rechecked at completion.

## Alternatives considered

1. **Pointer loop, selected for this design:** 37-byte contained replacement; straightforward proof; preserves conditional word lookahead and all source value semantics.
2. **Compute remaining count from EBP-ESI:** mathematically valid for aligned pointers if nonpositive ranges are handled. A direct setup preserving the original two-word comparison body needs 38 bytes, one beyond this 37-byte unit. It could be compacted by redesigning the body or widening ownership, but offers no advantage here and adds signed/count state reasoning. This is a feasibility estimate, not an exhaustive encoder minimality proof.
3. **Single dword CRLF comparison:** can reduce body size once the same two-word guard is established. It always reads both words rather than preserving the original conditional second read; unnecessary to achieve the owned-size fit, so not selected.
4. **Subtract a constant header length:** rejected because it binds correctness to a particular first-line width rather than actual post-header ESI. The existing parser accepts a variable first-line extent.
5. **Extra INF padding/trailer or reliance on heap slack:** rejected; increasing the logical size also moves the stale count endpoint, and allocator slack is not a content/bounds guarantee. It is not a justified correction.
6. **Global parser hardening:** potentially valuable but materially broader. It must be a separate owned design, not silently bundled into this count fix.

## Deliberately unclosed parser conditions

The phrase 'every CR lookahead stays inside' applies to **this corrected count unit** and all the complete valid-input comparisons, not every possible malformed path in the entire game parser. Other existing scans still compare a final CR with the next word under their own insufficient malformed-input guards.

A header ending in a bare CR, tested with no tail, hits the unchanged header scanner's host bounds guard before the replacement unit. Odd-byte input is outside the UTF-16 contract. A header-only file gives corrected count zero, but the real downstream sort is still called with right index -1 and has no proven empty-array guard; the value-only host parser does not execute that sort. Missing delimiters, blank/comment-only records, missing final quote/CRLF, invalid allocation pointers and allocation failure remain unsupported. No malformed-input safety or complete-loader safety pass is claimed.

The actual build must require BOM/header, even UTF-16 byte length, valid CRLF-terminated records, exact final quote placement, no comments/blank records and nonempty final dictionary, plus the existing table/hash/ownership checks. This preserves the established valid source population rather than silently normalizing or discarding it. Any intended support for other inputs needs a separate consumer contract.

## Later instrumented parser test

Use an isolated, explicitly permitted test, not real saves or a user's running game session:

- Pin the exact final XBE/table/INF hashes and final instruction placement; verify the full owned range before applying a synthetic test image.
- Execute the original and proposed parser paths with real helpers or fully declared helper contracts. Guard logical source boundaries directly, not only page boundaries or rounded allocator extents.
- Cover all twelve complete file forms; tails containing CR/LF, nonzero heap-like metadata and inaccessible guards; fresh and reused allocation states; baseline and added-row dictionary counts; sort/hash lookup; exact value pointers and bytes through the recognizer consumer.
- Observe source reads/writes, dictionary allocation sizes, complete 8-byte records, register/stack/DF behavior and continuation at 0x136747. Separate valid-input count-correction success from intentionally unsupported malformed-input failures.
- Exercise final current/historical table content, collision rejection and missing-key behavior. Existing matcher harness results do not substitute for parser execution.
- Retain independent modified-XBE loader/signature acceptance, locale/resource identity, lifetime, memory feasibility and saved-film create/reload/play/delete gates. No permission to run these is implied by this file-only design.

Adoption would require atomic ownership of this new 37-byte range in addition to the existing 195-byte matcher range, updated section digest/signed-header consequences, final-code static/ISA/reference checks and the integrated test. No product artifact was created and no original source or candidate was modified.

## Artifacts

- count_bounds_proposal.asm: proposed source only.
- proposed_disassembly.txt and source_disassembly.txt: candidate and original bounded decoding.
- evidence.json: exact bytes/hashes, branch/reference audit, all 72 comparisons, independent-count denominator and explicit malformed-input limits.
- analyze.py: reproducible static analysis and host models; writes only this new directory.

Reproduce from the project root with `python -B work/save_alias_inf_bounds_design_001/analyze.py`.
