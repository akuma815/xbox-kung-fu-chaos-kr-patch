# EXIT sign bounded proposal 001

## Result and decision

**BLOCKED for native candidate.** One layout study fits the parent-selected development wording 출구 inside the existing plaque: Galmuri7.ttf, native 8 px em, two complete 7×7 glyphs with 1 px separation, 15×7 ink at (24,29), advance 16. No squeezing, omitted strokes, outline, alternate style search, or plaque expansion. Human artwork approval = false. Runtime = NOT_RUN.

The uncompressed proposal has both complete glyphs. The strictly protected fixed-palette BC3 simulation does NOT: part of 구 disappears in a block with no suitable light palette entry. This is a new defect, not a normal lower-mip collapse, and is not accepted. Do not package the simulated pixels or treat the proposed PNG as BC3 feasibility proof.

Before a native candidate, a human must decide whether the explicitly shown texture loss in the synthetic clean reference is acceptable. The technical next step would then be a bounded endpoint-fitting experiment constrained to exact protected decoded pixels, retaining this single layout. No evidence currently proves that experiment can succeed. If it cannot, seek a specific decision on a visibly reviewed block-expanded editable mask or commission a clean plaque/reference; do not silently relax protection. The plate itself must not expand. This report offers those decisions, not approval for them.

## Source identity and boundaries

Two independent native identities: sci_exit in scifi.level/scifi.txd (asset 89, ordinal 42), and scics_exit in scifi_closing_scene.level/scifi_closing_scene.txd (asset 90, ordinal 1). Original and current011 native bytes were freshly read at pinned offsets and verified identical for each asset. Both seven-mip pixel chains are identical; each source PNG was hash verified against assets.json and direct native BC3 decode. Whole-ISO hashes are inherited, not freshly rehashed. See source_identity.json and per_mip_plan.json for complete offsets/hashes. No partial012 was read.

sci_exit has five previously verified material references, not runtime observation. scics_exit consumer remains unconfirmed; pixel identity does not prove visibility or shared consumption. Neither is declared excluded.

## Mip0 plaque measurement and uncertainty

Coordinates are zero-based, half-open. The conservative visible plate/frame envelope is [16,27,50,40); proposed protected inner-frame boundary is [17,28,49,39). Top bright edge y=27, left edge x=16, right shadow/frame x=49, lower dark edge y=39 remain source-exact. The surrounding weathered metal, handle, door frame, seams, lighting, and alpha remain source-exact. These are measured raster boundaries, not a claim to recover original vector art: compressed transition pixels and shadow do not have a unique semantic separation.

Visible EXIT ink and compression fringe fall within [18,29,45,38). Exact historical letter-versus-background ownership inside it is UNDERDETERMINED: the source contains mottling, shadows and BC3-shared colors, not a separable alpha text layer. No text-free source exists in this bounded evidence. Consequently no exact original glyph-only mask or authentic clean background is asserted. Every pixel is still protected for actual game changes.

The diagnostic clean reference deliberately replaces ONLY [18,29,45,38) with the source pixel at x=47 on the same row. This reproducible donor is within the dark blank right end of the plate, not a decorative donor elsewhere. It removes source mottling/background along with old lettering in that rectangle. That visible loss is shown and is UNAPPROVED, not restoration. The new glyph color is RGBA (123,133,130,255). No complete historical background is invented as fact. Clean-reference PNGs and hashes are frozen in per_mip_plan.json; the reconstruction code is build_proposal.py. Alpha is unchanged.

regions_and_bc3_grid.png: cyan conservative frame envelope, yellow interior, red proposed removal rectangle, magenta new ink bounding box, blue 4×4 BC3 grid. Mip0 edited pixels touch block columns 4 through 11 and rows 7 through 9; those blocks also contain protected pixels. A block rectangle alone is NOT permission to alter its entire area.

## Per-mip diagnostic plan

All seven original levels were directly inspected, separately for both assets, with exit_mips_contact.png plus original/proposed/simulation sheets. Source EXIT is still suggested at mip1 (32×64) but already poorly resolved; mip2 (16×32) and smaller cannot carry full readable lettering. No 1 px readability claim is made.

For this diagnostic ONLY, each lower-mip proposed clean reference and lettering is derived by BOX filtering the signed mip0 change and adding it to that level's own immutable source pixels. The whole door is never regenerated. This preserves every pixel outside the resulting nonzero rounded-delta mask, but the affected lower-mip texels mix sign and neighboring material. Their semantic ownership is not independently recoverable; these frozen lower-mip masks also need review, not implicit adoption. Each PNG mask (white edit, black protect) and original/proposed/decoded/clean-reference hash is in per_mip_plan.json.

| Mip | Dimensions | Proposed edit bounds | Proposed changed pixels | BC3 block coordinates | Simulated changed pixels |
|---|---|---|---|---|---|
| 0 | [64, 128] | [18, 29, 45, 38] | 236 | [[4, 7], [5, 7], [6, 7], [7, 7], [8, 7], [9, 7], [10, 7], [11, 7], [4, 8], [5, 8], [6, 8], [7, 8], [8, 8], [9, 8], [10, 8], [11, 8], [4, 9], [5, 9], [6, 9], [7, 9], [8, 9], [9, 9], [10, 9], [11, 9]] | 133 |
| 1 | [32, 64] | [9, 14, 23, 19] | 70 | [[2, 3], [3, 3], [4, 3], [5, 3], [2, 4], [3, 4], [4, 4], [5, 4]] | 41 |
| 2 | [16, 32] | [4, 7, 12, 10] | 24 | [[1, 1], [2, 1], [1, 2], [2, 2]] | 11 |
| 3 | [8, 16] | [2, 3, 6, 5] | 8 | [[0, 0], [1, 0], [0, 1], [1, 1]] | 4 |
| 4 | [4, 8] | [1, 1, 3, 3] | 4 | [[0, 0]] | 0 |
| 5 | [2, 4] | [0, 0, 2, 2] | 3 | [[0, 0]] | 0 |
| 6 | [1, 2] | [0, 0, 1, 1] | 1 | [[0, 0]] | 0 |

Both assets use the same pixel plan but remain separately tracked. At levels 4–6 the fixed-palette simulation resolves to the original bytes/pixels, not a claim that Korean is readable or that new lettering survived. Candidate lower-mip policy is NOT adopted. Preserve native header/name/filter/address fields, all sizes, native extent, mip count and length-prefix words. For any eventual encoder, require encoded identity outside touched blocks and decoded identity outside the approved per-pixel mask, including shared blocks; fail rather than silently permitting error.

## Compression diagnostic and unchanged round trip

Direct native BC3 decode equals every source PNG byte-for-byte in RGBA. The unchanged path retains raw bytes, avoiding lossy re-encoding. The diagnostic modifies only 2-bit color indices for masked pixels; alpha endpoints/indices and RGB565 endpoints stay exact. All source blocks outside the touched set are byte-identical, every outside-mask decoded pixel is identical, and alpha is exact at all seven levels. The code asserts those invariants. No raw BC3 result, native, TXD, JAM, ISO or game output is written.

That strict preservation comes at a visible cost: mip0 maximum target-to-decoded channel error is 114. The right glyph loses a necessary horizontal stroke. The fixed palette is technically inadequate for the selected layout. Mip1 maximum error 48 and mip2 26 accompany normal scale loss; they are diagnostic differences, not accepted visual QA. No alternative font/size/style was cycled to disguise this defect.

## Font/license evidence

Selected G:\Downloads\Korean Traslate Project\Font\Galmuri7.ttf SHA256 3882bd35066c26b0392cd4963ff9b3c151041dec34adc9d5633d137d1d9b9855. cmap U+CD9C → uniCD9C and U+AD6C → uniAD6C, each outline 0..700 in both axes at 800 units/em, advance 800. Rendering at 8 px gives the intended full 7 px ink rather than fractional scaling at 7 px. It is the smallest nominal Galmuri family available here (7 versus 9/11/14); the complete outlines fit. No assertion that tiny glyphs are readable in runtime is made.

Embedded name ID 13 states SIL Open Font License 1.1, name ID 14 links https://openfontlicense.org. This font is used locally, not copied/redistributed or installed. font_inventory.json pins all available Galmuri TTF files and both requested cmap entries. Bitmap-converted and Galmuri8x8 variants lacking embedded license strings are not selected; family naming alone was not treated as their license verification. font_pin.json freezes selected font, render version and parameters. Before redistributing any font file, include its applicable complete license/copyright material.

## Deliverables and limits

- plaque_review.png: original, visibly synthetic clean reference, single layout, failed exact-protection BC3 simulation.
- sci_exit_all_mips_review.png and scics_exit_all_mips_review.png: separately tracked original/proposed/decoded simulation at all levels.
- Individual native-resolution original, proposed clean reference, proposed lettering, decoded simulation, and edit-mask PNGs for both assets and each mip.
- source_identity.json, font_pin.json, font_inventory.json, per_mip_plan.json, regions_and_bc3_grid.png, build_proposal.py and output_hashes.json.

Only work/exit_sign_proposal_001 was created/written. Original/current011, prior reports, native containers and all runtime files remain unchanged. No UI, input, emulator, upload, installation, title/signature work, or live state was used. The diagnostic uses code-driven exact pixels because this is a reproducible encoding/mask study, not generative artwork. Final art approval false; runtime NOT_RUN; native candidate blocked on clean-reference approval and unresolved compression feasibility.
