# Independent EXIT door verification 001

## Verdict
PASS for static development-component eligibility only. No integration selection, native modification, ISO production, runtime test or human artwork approval. Distribution/release eligibility remains false.

The verifier was written separately in this directory. It imports neither the producer verifier/builder nor the palette fitter. It independently parses the original and current012 XDVDFS directory trees, JAM member tables, RenderWare TXDs/native structures, and all seven mip extents. A separately implemented pure Python BC3 decoder covers both alpha interpolation modes and four-color BC3 semantics even when color0 <= color1; three hand-constructed vectors agree with Pillow. All 14 real decoded mips agree exactly with Pillow and persisted PNGs.

## Independently measured results
- sci_exit: scifi.level 11,991,040 bytes; 236 members; scifi.txd 2,577,839 bytes; 90 natives; native offset 1,110,337 and size 11,060 bytes.
- scics_exit: scifi_closing_scene.level 4,835,328 bytes; 17 members; scifi_closing_scene.txd 3,414,968 bytes; 40 natives; native offset 174,996 and size 11,060 bytes.
- Both assets: 43 changed BC3 blocks and exactly 334 changed container bytes, no growth or relocation.
- Mips: 64x128, 32x64, 16x32, 8x16, 4x8, 2x4, 1x2. Encoded lengths: 8192, 2048, 512, 128, 32, 16, 16 bytes. Relative native offsets: 92, 8288, 10340, 10856, 10988, 11024, 11044.
- Both complete source/current012 containers and their independently parsed exact directory entries are identical. The whole original ISO hash is 3056e92c978abe7a3473b1f4d2833f00437c689690c853487583d74f1c8680f2; current012 is dd057f72c341a6f55a7c6aaffb0d0164eb2789caf004d1a165ddcff167b6d4d4.
- Source-first plan application reproduces the entire candidate container exactly. Independent inverse application reproduces source exactly. No-op and every persisted inverse/no-op TXD/container equal source. Writes reject overlaps, wrong preimages and protected/alpha changes.
- Complete container differences are confined to the intended native. Every sibling member/native, directory/table/header, offset, size, native header and mip length word remains exact. Every untouched BC3 block, encoded alpha half-block, decoded alpha and outside-mask RGBA pixel remains exact.
- All producer manifest files, selected reference/mask/font/method pins, manifest and report hashes are freshly verified before and after. pins_before.json and pins_after.json match, including whole source/current012 ISO hashes.

## Font and visual review
The actual pinned Galmuri7 font is hashed and its cmap independently checked for U+CD9C and U+AD6C. Fresh 8-pixel, mode-1 rasterization yields the exact 43-pixel 출구 topology in the 15x7 ink extent at (24,29). The proposed target and independently decoded native recover every one of these pixels with no extra or missing stroke under the documented threshold.

Opened and visually inspected both independent complete-door sheets at native and enlarged size, compared with original EXIT and provisional clean plaque; also inspected all 14 independent mip images. 출구 retains complete strokes. The frame, door rust, handle and other exterior pixels are unchanged. The plaque is visibly smoother and letters have minor BC3 quantization variation. This is technical visual inspection, not human final artwork approval or historical authenticity approval.

Maximum RGB target errors by mip are 16, 48, 26, 15, 5, 1, 1 for each asset. Lower mip syllable legibility is not claimed. Mips 4-6 are decoded-pixel-identical to source, while each has one changed encoded block with equivalent color endpoints/indices. Changed block counts by mip are 24, 8, 4, 4, 1, 1, 1. Runtime distance rendering, transitions and temporal behavior remain NOT_RUN.

One reference nuance was independently detected: the provisional clean-reference mip5 differs from source at one outside-mask pixel, (x=0,y=0), due to the downsampled reference. An overbroad initial reference-preservation assertion rejected it. This pixel is NOT applied: the actual mip5 is decoded-RGBA-identical to source (its BC3 endpoint/index encoding changes equivalently), original alpha/outside-mask checks pass, and the target error stays within the pinned one-level bound. The clean reference is a provisional fitting reference, not itself an asset approved for wholesale insertion. No artifact was changed to resolve this assertion. The exact RGBA values for both assets at mip5 (0,0) are source [49,40,41,255], raw clean reference [48,39,40,255], proposed target [49,40,41,255], and decoded candidate [49,40,41,255]. The mask value is zero. Each source-first plan changes one mip5 BC3 block from feff099000099000494a4531f9f3f9f9 to feff0990000990004531494aaca6acac, a color-endpoint/index permutation with identical full decoded RGBA. Thus the effective comparison reference outside the mask is the source, never the unused raw clean-reference pixel. This is a reference-scope clarification, not normalization of frozen inputs. See reference_scope_clarification.json.

## Negative controls
34 independently executed in-memory controls (17 per asset) were rejected: wrong source hash, overlap, protected header write, wrong preimage, alpha write, mip-length corruption, container-header corruption, sibling corruption, outside-mask RGB corruption, decoded-alpha corruption, missing glyph mask pixel, missing stroke, original EXIT substitution, native-header corruption, last-mip corruption, untouched-block corruption and expanded mask. Invalid game artifacts were not persisted.

## Boundaries and next gate
Only work/exit_door_independent_verify_001 was written. No source/producer/candidate modification, ISO build, title, code/game executable, other asset, UI/focus/input, xemu, live HDD/EEPROM, install or upload operation occurred. The only code written is this task-local verification script.

sci_exit's five material references remain prior static evidence, not runtime proof. scics_exit's actual consumer remains unresolved. Both remain runtime NOT_RUN and human_approved false. The exact original-mask coupled-palette development choice is the only reviewed selection; failed index-only and expanded-mask variants remain unselected.

Next gate: explicit parent-controlled cumulative-development selection, source-first conflict checking against all selected writers, and independent re-extraction from the eventual persisted integrated artifact. This report itself does not authorize integration. Consumer/runtime evidence and human quality approval are still required before any release claim.

## Evidence
- verify.py: standalone independent checks; run with existing Python/Pillow/NumPy/fontTools, no installation needed.
- results.json: exact directory identities, per-asset/per-mip measurements and negative-control outcomes.
- pins_before.json / pins_after.json: complete frozen source/producer/reference identity evidence.
- sci_exit_complete_door_review.png / scics_exit_complete_door_review.png: independent complete-door source/clean/candidate comparisons.
- all_14_independent_mips.png and *_independent.png: fresh decoded persisted candidate mip evidence.
