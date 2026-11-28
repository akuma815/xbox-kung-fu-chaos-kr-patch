# Independent movie-grade native review 001

## Verdict
PASS for the exact five provisional static development natives and bounded TXD/JAM changes. NOT runtime verification, human wording/art approval, ISO integration, or release readiness.

Candidate TXD SHA256: 529de22cfe03209067dcba5a9fb0568f838a66850d2f35e160b7ec64e3bca806
Candidate JAM SHA256: 73935c15ae94e11907b9f53beead2eb9a9d61b86da6f5ec5a689db7e09bff084

Own container parsers resolve 73 named natives and 58 JAM records. Dimensions, one-mip BC3 headers, full block partitions, all declared writers, exact differences and complete complement pass. Exactly 3,070 blocks and 42,553 bytes change. Other 68 native structures and every other JAM byte, including metadata/padding/other members, remain exact. This preserves earlier HUD, locked label, font and string edits by complete byte identity to baseline008, not by renewed runtime observation. Source native/payload/PNG identities and retained-byte no-op pass. In-memory inverse restores complete baseline TXD and JAM.

All five alpha planes exactly match selected art. Protected blocks and RGBA including hidden RGB are exact. Straight-to-video has zero protected payload blocks; its protected header was tested instead. Clean references independently reconstructed as transparent inside the masks and source-exact outside match pinned hashes. Fixed font file, cmap, literal UTF-8 identities, recipe, selected art and provenance pins pass. Only render/shift functions were extracted via AST from the pinned recipe, without top-level writes; all selected rasters reproduce exactly. A separate simple Pillow glyph raster matches each recipe fill mask after bounding crop.

Own BC3 decoder uses four colors regardless of endpoint order. It exactly matches Pillow on all five candidate payloads; a synthetic c0<c1 selector-3 test correctly yields opaque gray, not BC1 transparency. The initial independent decoder used rounded RGB565 expansion and failed exact comparison to frozen source PNGs; this was an independent verifier convention mismatch, not a candidate failure. The preserved v1 and corrected v2 show the correction to bit-replicated RGB565 expansion. V2 passed all checks. No producer validators or mutation mains were executed. This review does not independently reproduce the encoder's optimization or claim that lossy re-encoding is a no-op.

15 structural/plan negative controls and 11 additional literal/art/recipe identity controls reject mutations. These include stale source/expected bytes, overlap, invalid/out-of-mask block/offset, protected payload or header, sibling, JAM metadata and truncation. Exact input manifests cover 148 files before/after, with a final supplemental recheck. Frozen ISO008 was neither read in full nor modified; baseline group/TXD identities match supplied exact008 evidence.

## Visual review of independent decodes
Both comparison_consumer.png and comparison_consumer75.png were viewed. Columns are English source, selected art, actual decoded candidate, at actual diagnostic dimensions on dark/gray/light. Top two native 512x64 assets reduce to 256x32 and 192x24; the lower assets use native size and 75%. These are bilinear diagnostics, not GPU/gameplay captures.

All five specified phrases remain visually recognizable in these sheets. No residual English, clipping or stray alpha is visible. The font is a deliberate square pixel style, unlike the original angular brush artwork. Short phrases occupy substantially less horizontal space. Gold/green/red families remain distinct; the original top-two brush/bevel nuance is not reproduced. Compression subtly changes highlights and green edge colors; it does not alter the alpha silhouette. At 75%, sleeper's dense syllables and spacing remain the highest-priority real-game readability target, and short green text loses some highlight detail.

Visible RGB mean/max absolute channel errors: colossal 3.652/69; sleeper 4.475/69; breakeven 8.297/59; turkey 4.658/35; straight-to-video 4.355/53. These are measurements, not approved aesthetic thresholds. Per-background composite errors at native, consumer and 75% are in supplement.json. Alpha error is zero at native and in those diagnostic reductions.

Sleeper bbox [105,7,415,57] inside [104,4,416,60] retains 1px horizontal and 3px vertical native margins exactly. A native 1px margin is only half a consumer pixel, so it is not a promise of a full visible pixel of clearance after real GPU filtering/placement. No margin was artificially widened or image cleaned up.

## Limits and remaining gates
English locale loading, normal-play selection of all five grades, animation, actual GPU tint/blending/filtering, placement/clipping and readability over gameplay remain NOT RUN for this candidate. Prior English-only menu runtime is not transferred as movie-grade runtime evidence. Human wording/art/release decisions remain pending. Separate authorized integration would still be required. No ISO creation, emulator, GUI/input, running-process interaction, installation, or cloud transfer occurred.

## Evidence
- independent_verify.py: preserved first-pass verifier with rounded-expansion mismatch.
- independent_verify_v2.py: passing independent structural/decoder/diff/recipe/glyph verifier.
- verification.json: exact counts, preserved sibling hashes, 15 negatives and per-asset results.
- supplement.py and supplement.json: BC3 endpoint-order regression, 11 identity negatives and composite metrics.
- frozen_before.json and frozen_after.json: identical 148-file hashes.
- comparison_consumer.png and comparison_consumer75.png: visually inspected diagnostics.
- hud_*_decoded.png: independent candidate decode artifacts.
- evidence_hashes.json: hash index of all review files except the index itself.
