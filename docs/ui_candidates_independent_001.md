# Independent UI candidate verification 001

Status: **Static bytes pass with verification limitations.** Runtime **NOT_RUN**. Wording unapproved; non-distribution tooling candidates only. No emulator, application UI, input injection, container rebuild or source modification was performed.

## Findings first

1. **Metadata identity weakness found, then fixed and reverified.** An in-memory copy of the segment plan with a fabricated `draft_line.id` passes `verify_candidate` unchanged. That routine checks byte coverage and reversibility, not the segment-to-draft identity. Current main-builder input pinning mitigates this, and the independent physical-line checks confirm the existing written candidate is correct. The parent subsequently strengthened the verifier to bind each segment to externally pinned records and draft entries. The existing candidate passes the hardened verifier, an independent rerun of the forged-ID probe now rejects, and an in-memory rebuild remains byte-identical. The original finding is retained here as pre-fix evidence.
2. **Protection claims exceed measured protection.** The font builder rechecks three declared inputs plus the TTF, not the production ledger, original ISO or existing PoC. Its statement that those other artifacts were unchanged is not established by those checks. The text builder snapshots the ledger and rechecks it before writing, but does not repeat the full ISO digest afterward. This review found no changed protected asset: source ISO and PoC independently match their supplied expected hashes. The ledger digest is a present snapshot only.
3. **Component coverage is not menu coverage.** This is a system-font candidate. Actual style/font selection, texture residency, GPU filtering, line layout, container integration and runtime are outside this pass. ABC growth to 8,260 bytes exceeds the recorded original 6,144-byte allocation. Neither a release nor a playable menu patch is proved.

## Verified written artifacts

- Reparsed source and output physical UTF-16LE lines without using the builder's splice implementation: all 21 selected lines exactly match pinned draft text; all 1,094 unselected record lines are byte-identical, with complete record order and all nonrecord framing preserved. Replacing only the selected output lines with originals exactly reconstructs source bytes.
- Exact baseline, draft, source INF, ABC, TXD and Galmuri11 font hashes checked. All declared font output sizes and hashes match written files. The original strings.inf, ABC and TXD extracts also match their exact source-ISO member bytes.
- Source ISO: 3,478,323,200 bytes; SHA-256 `3056e92c978abe7a3473b1f4d2833f00437c689690c853487583d74f1c8680f2`.
- Existing PoC: 3,478,323,200 bytes; SHA-256 `193f7f926634850d9e846fde109d1dffbda670af15caf44bef114b5f4dc290cd`.
- ABC: 343 records, sorted unique lookup population excluding fallback; all 126 required selected-text codepoints present. Independent lower-bound lookup comparison covers all 65,536 uint16 values. All 118 added codepoints are in the pinned source font CMAP.
- All original 225 records retain U coordinates, metrics and character codes; transformed V coordinates select identical pixel rectangles and decoded pixel crops. Original 131,072 BC3 bytes are preserved exactly. All glyph rectangles are in bounds and all 118 added compressed glyphs have nonempty alpha.
- Standalone native chunk: 262,272 bytes; outer and struct lengths, dimensions, data length, exact atlas payload, original extension and every protected header byte match the declared transformation. Atlas is 262,144 bytes at 512×512. Preview matches decoded written atlas.

## Tests

Both discovery roots were explicitly executed with `python -B -m unittest discover -s <root> -v`:

- Initial snapshot: workspace/tests 64 + tests/ 11 = 75 passed.
- Final snapshot after one consumer-routing test and two metadata regressions were added: workspace/tests 67 + tests/ 11 = **78/78 passed**, no failures or skips reported.
- Every discovered test file SHA-256 and modification time is recorded in the UTF-8 log and JSON; files remained unchanged throughout the final run.

Full UTF-8 transcript: `qa/logs/ui_candidates_tests_001.txt`.
Machine-readable checks, hashes and findings: `qa/logs/ui_candidates_independent_001.json`.

## Method limits and next decisions

Independent checks read final written files and compare them against pinned source/draft identities, rather than trusting report assertions. Existing tests additionally rebuild font data in memory. Pillow BC3 decoding is shared with the builder: crop equivalence is a static byte/pixel check, not an independently implemented BC3 decoder or real GPU sampling validation. Historical no-write provenance cannot be inferred from present snapshots.

The parent applied the segment-to-source/draft binding fix, and this worker independently reverified it. Protection claims should still either measure every claimed file or narrow their wording. This verification worker edited only its three assigned QA/report files; the parent changed the verifier and its tests, without replacing candidate outputs. Integration planning must use actual consumer routing before any menu coverage claim. Human review and runtime verification remain pending.
