# Menu resource candidate 001

This is a local, non-distributable, unapproved engineering resource candidate. It is not a working game patch, release candidate, or replacement runtime baseline. No ISO was generated or modified. No emulator, window, focus, input, or UI operation was used. The existing one-glyph PoC remains fixed.

## Inputs and bounded policy

The builder selects exactly 21 title/menu, 14 battle-flow, and 28 settings draft entries under an explicit development-only policy. Draft files and ledger selection/approval flags are never written. Human approval is not received. The six storage warning drafts, separate system-font candidate, dynamic values, and other translation populations are excluded.

Pinned source image: 3,478,323,200 bytes, SHA-256 3056e92c978abe7a3473b1f4d2833f00437c689690c853487583d74f1c8680f2.

Pinned original global_en.group: 2,115,584 bytes, SHA-256 eb012dd456b59bb37d6e07f39bd2ca8dbba59cbbf62dc65ab42909adc850d9f8.

The complete image hash, direct ISO group bytes, and all 58 direct ISO member reads are compared with immutable extracted inputs. Font demand, all three drafts, baseline, consumer/context provenance, native textures, ABCs and font-candidate outputs are hash-bound. The title/menu review package is additionally pinned in the builder to SHA-256 8ef7fe126fce12ba0ded269ba8f270222ee266e79e3c69513587827788fc931f; it is context evidence, not human approval. The draft review fields still say pending/not_received.

## Structural evidence and write contract

Actual source bytes establish JAM1 magic, 4096-byte payload start, little-endian payload length at +8, 58 records at 0x22c with 28-byte stride, record-relative name offsets, sector offsets at record+8, and byte sizes at record+12. Source payload start plus payload length equals complete file length. All directory targets are bounded and nonoverlapping. Source sectors and complete file length use 2048-byte units. Unknown fields remain byte-identical. This establishes a static container model, not loader acceptance of appended resources.

The builder preserves every byte of original member storage as historical copies. It does not reclaim source slots. The only overwritten original ranges are +8 (4 bytes) and four directory sector/size pairs (8 bytes each). The exact before/after bytes, append contents, hashes, alignment pads, INF splice coverage, and TXD child hashes are in work/menu_resource_candidate_001/verification.json. Every byte of the output is covered by preserved source, an expected write, or an expected append; overlap, bounds, changed before bytes, unknown tails, and mismatches fail the build.

Append order and positions:

- fe_font_ornate.abc: offset 2,115,584, size 7,756, followed by 436 zero alignment bytes.
- fe_font_simple.abc: offset 2,123,776, size 8,884, followed by 1,356 zero alignment bytes.
- global_en.txd: offset 2,134,016, size 2,165,928, followed by 856 zero alignment bytes.
- strings.inf: offset 4,300,800, size 165,584, followed by 304 zero alignment bytes.

TXD parsing accounts for the complete outer payload and every native texture child. Exactly the existing fe_font_ornate and fe_font_simple native chunks are replaced. The dictionary root length is recomputed. Candidate native/struct lengths come from the pinned font artifacts and are checked by full chunk parsing. All 71 other native chunks, dictionary metadata, extensions, and ordering remain byte-identical. A separate existing TXD parser also accepts the result.

## Result

Output: work/menu_resource_candidate_001/global_en.group.

- Size: 4,466,688 bytes; growth: 2,351,104 bytes.
- SHA-256: e31b4df94f76a67ce9a8171af00573086124dca92cbc613537316fb4bfc7d681.
- Members: 58; four replaced; 54 original member hashes preserved, including system/numbers ABCs.
- Strings: 63 identity-bound selections; all other 1,052 entries and framing preserved. Complete variable-length splice inverse reconstructs source bytes. Independent semantic line parsing checks all 1,115 records.
- Textures: 73; exactly two replaced; all others byte-preserved, including system/numbers textures.
- ORNATE: 322 ABC records, 97 additions, exact 99-codepoint demand.
- SIMPLE: 369 ABC records, 144 additions, exact 153-codepoint demand.
- No missing or extra added codepoints are accepted. Full font asset hashes also bind the earlier nonempty-glyph/crop checks.

All output members are independently re-extracted by a separate raw-offset walk and compared with pinned replacement bytes or original members. Complete output readback is byte-equal. Rebuilding in memory reproduces both the resource and verification report exactly. Existing output directories are refused, including identical prior artifacts.

## Checks and commands

Run: python -m unittest discover -s workspace/tests -p test_menu_resource_candidate.py -v

Result: 12 tests passed. Coverage includes reproducibility, output collision, protected-byte mutation, append mutation and tail, overlapping writes, overlapping/out-of-bounds JAM members, incorrect payload length, TXD truncation, historical payload equality, and selected-wording contract tampering.

Build to a new directory only: python workspace/scripts/build_menu_resource_candidate.py --output-dir work/menu_resource_candidate_new

## Unresolved gates

This is structural verification only. Real JAM loader relocation behavior, allocation capacity, lookup/residency, TXD upload, texture-size acceptance, font rendering, filtering, baseline, line wrapping, clipping, state transitions and gameplay are not verified. Conditional SIMPLE lock-key binding remains unresolved. Unknown JAM semantics are preserved, not guessed; the current evidence does not prove no loader limitation exists. Korean wording and font design need human review. No final image packing, release patch, distribution, or runtime-success claim is authorized by these tests.
