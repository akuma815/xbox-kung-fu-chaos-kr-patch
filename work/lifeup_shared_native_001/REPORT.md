# Shared LIFE UP development candidate 001

Exact selected wording: **생명 증가**, with four Hangul syllables, one space, and no added punctuation. This broader common label is the user's intentional conditional fallback for the original stock+1 and energy/clamp contexts. It does not claim that all awards increase stock. Source gameplay, descriptors, UVs and executable bytes are unchanged.

## Artifact and scope

Only this directory was written. No ISO was built or modified. Current011 remains selected. Prior two-cell 128x64 atlas and code candidates were neither used nor modified. Native original header is byte-identical, original dimensions remain 128x32, BC3 payload 4096 bytes, native 4188 bytes. TXD 3607720 bytes and JAM 3934208 bytes retain current011 lengths. All other 72 natives and all other 57 JAM members remain byte-identical to current011; every JAM member offset and size remains unchanged from current011. Source-first cumulative assembly intentionally retains previously selected development changes, including their pre-existing source-relative size changes.

## Presentation and checks

Galmuri11-Bold.ttf SHA256 5265b2f437fe81f0c8095b44c0173dd9a276b58a42552bf983f21c0e69e6e8af, with SIL OFL1.1 embedded license and verified cmap for each character. The pinned existing renderer supplies the white/purple gradient, 1px outline and 1px shadow. Font size is exactly 24px; the build rejects any fallback font size. Ink/effects bbox [12,3,119,28] fits the adopted source text envelope [8,0,124,32] with margins [4,3,5,4]. No glyph clipping or automatic prose rewriting occurs.

The source-envelope edit mask is adopted for this development candidate. Text-free reference clears only this block-aligned rectangle and preserves all RGBA channels outside it. Original protected 24 BC3 blocks are copied verbatim, covering 384 RGBA pixels including hidden RGB. A hidden-RGB mutation with alpha zero is rejected. A bounded constrained-alpha endpoint search preserves all color blocks from the initial compressor and all exact zero/255 alpha constraints. Final alpha support and all alpha values match the authored art exactly (max error 0); Pillow and independent reference BC3 decoders match every channel exactly. Compression RGB is lossy; no lossless RGB claim is made.

Actual native-size and 2x render viewed: quality_review.png, with original, authored art and actual BC3 decode across dark, gray and light backgrounds. Four complete syllables and spacing are visible. This is a local technical visual inspection, not human artwork approval or runtime evidence.

## Reproduction and integrity

Run python -B work/lifeup_shared_native_001/build.py --verify from the project root. A clean output rebuild can use --output with a new directory. The build reconstructs the cumulative TXD from original-source native chunks plus pinned selected inputs and JAM from original source plus exact cumulative member replacements. It checks current011 frozen package hashes, the exact authoritative wording record, the original native identity, font hash/cmap/license, geometry, protected pixels, complete payloads and container identities. input_pins.json binds all consumed input files and fails on input drift in subsequent builds.

source_first_txd_plan.json and source_first_plan.json cover expected writes. No-op preservation is exact byte transport, not a lossy decode/re-encode claim. Exact source and current JAM inverses and current TXD inverse pass. Fresh TXD/JAM parse, 12 negative container/native mutations, and one hidden-RGB mutation pass. Verification replay and clean-directory rebuild reproduce 20 output files byte-for-byte (see repeat_test.json for authoritative count).

integration_extents.json derives source/current archive coordinates from frozen011 expected_writes.json and verifies both archive slices directly against the source/current ISOs. Current011 whole-image SHA is inherited from its frozen manifest, not freshly recomputed in this task. This task makes no new whole-ISO claim.

## Gates and next step

PASS_STATIC_DEVELOPMENT_ONLY. Runtime NOT_RUN. Human artwork/quality approval false. No current selection or documentation was changed. Next: independent artifact review and parent integration decision, followed by source-first ISO build only if assigned. Human in-game presentation review remains required before any release claim. No emulator, UI focus/input, live HDD, EEPROM, title screen, upload or source-image mutation was performed.
