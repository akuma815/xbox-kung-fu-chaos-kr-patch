# LOCKED alpha-aware native conversion tooling 001

Status: isolated development codec tests PASS. No artwork selected, modified game asset saved, ISO built, software installed, transfer performed, or GUI/emulator interaction. All new files are confined to this folder. Original ISO and builds005/006 were not written. Wording stays 잠김.

## Contract and implementation

alpha_bc3.py accepts explicit straight RGBA bytes only. It rejects premultiplied input declarations, other formats, incorrect native dimensions, source hash mismatch and any pixel change outside [12,4,116,28). The editable 156 BC3 blocks are fixed; the other 100 blocks remain byte-identical and independently decoded RGBA-identical. This envelope is an isolated development constraint, not human art approval. No 0.65 multiplier is baked into data.

Alpha endpoint search considers all 65,536 ordered pairs with deterministic lexicographic ties, both six- and eight-entry modes, floor integer interpolation, and hard preservation of source 0 and 255 samples. RGB fitting adapts the previous deterministic least-squares fitter with alpha-squared weights. Hidden RGB cannot influence fitting; hidden RGB itself is not guaranteed after lossy encoding inside edited blocks. New color endpoints are strictly c0 > c1, including formerly equal endpoints, avoiding texture2ddecoder 1.0.6's BC1-order bug. The independent standards-correct decoder remains authoritative, with Pillow cross-checks allowing at most one channel unit for interpolation rounding.

A source-identical block is always retained, never recompressed. Identical source PNG input yields the original payload and TXD exactly, with zero Expected Writes. Changed input generates registered non-overlapping 16-byte block writes, checked against actual final bytes and protected decoded pixels. The functions return in-memory bytes only and have no asset-writing CLI.

locate_native parses RenderWare chunks and resolves unique fe_locked by name and native metadata. It never uses the original absolute offset to place into another dictionary. splice_txd preserves every byte before and after the located payload. The actual expanded_font_dictionary_007_three_font/assets/global_en.txd also passes unchanged native lookup/no-op; this particular fe_locked payload remains at 884240 despite dictionary growth elsewhere. A synthetic valid extension inserted earlier shifts the target to 884268 and the same lookup/no-op still passes. Do not generalize this one unchanged offset to other textures/dictionaries.

## Resize and transparency

resize_native permits only positive straight RGBA canvases with a 4:1 aspect ratio, resizing to 128x32 with float-channel LANCZOS. It premultiplies only the resampling intermediate, filters RGB and alpha together, clamps alpha, then unpremultiplies once and rounds/clamps to bytes. Native-size input is a byte-exact copy. Hidden transparent RGB changes do not alter the resized output; a white antialiased edge remains white. This is a technical resize only. No cropping, relayout, expansion, creative repainting, tint or runtime dimming is performed. A mismatched aspect ratio or premultiplied input requires a new explicit input decision rather than silent repair. prepare_payload then rejects any resize spill outside the fixed envelope.

Straight alpha is this codec's input contract, not proof of the source producer convention or actual game's blend state. Those require separate consumer evidence. Do not infer them solely from BC3 storage.

## Validation and reproducibility

Run from any working directory:

    python work/locked_label_native_codec_001/test_codec.py

Use --write-report only to refresh this folder's report.json. The test loads source assets read-only, executes all modified fixtures only in memory and never saves a modified PNG, payload, TXD, JAM or ISO. The report pins Python, NumPy, Pillow, texture2ddecoder, new implementation SHA-256 values and original fitter/reference/source-plan hashes. color_fit.py is the local adapted fitter; bc3_reference.py is an exact local copy of the independently authored reference decoder, with original provenance pinned. No import modifies the older project tools.

Passed: 15 raw decoder vectors spanning alpha greater/less/equal, RGB greater/less/equal and all indices; seven synthetic transparent/opaque/ramp/edge/mixed-color fixtures; exact alpha 0/255; both emitted alpha modes; hidden RGB independence; black/white composite metrics; row/block order; repeated byte determinism; original PNG equality and native-retention no-op; actual expanded and synthetic-shifted dictionary no-ops; 256-block full-source lossy recompression control, twice; protected pixels/blocks; 17 negative controls including dimensions, source identity/size, format, alpha interpretation, protected changes, undocumented writes and duplicate writers.

The source recompression control is not a native no-op and is not selected for insertion. Ramp fixture alpha error reaches 17/255; arbitrary mixed-color composite error reaches 57/255. These expose BC3 loss and are not hidden by the PASS label. Actual artwork must undergo its own native-decode, composite, small-size readability and halo review. White-edge and exact palette synthetic fixtures are exact; this is not a universal lossless claim.

## Remaining gates

1. Receive actual artwork, inspect dimensions/alpha interpretation and freeze its identity. Review transparent reference and fixed mask identity; no art input has been consumed here.
2. Apply only technical native resize if contract permits, reject protected pixel changes, encode in memory and inspect independent native decode on black/white and actual backgrounds. Compare original/generated/native at actual size. Human visual review remains separate.
3. Before any saved native/container artifact, add final whole-JAM verification with parsed member placement, immutable baseline hashes, registered writes and non-target member/padding checks. Current code intentionally stops at in-memory TXD.
4. Resolve producer alpha convention, actual sprite tint/blend, concrete lock states and source→load→residency→GPU consumer path. Static codec tests do not prove runtime.
5. Only after explicit artifact scope, construct a new isolated game build through the primary reproducible product path and perform non-interfering runtime observation when permitted. No release eligibility is claimed.

## Primary specification

Microsoft Learn, retrieved 2026-11-08:
- https://learn.microsoft.com/en-us/windows/win32/direct3d9/textures-with-alpha-channels
- https://learn.microsoft.com/en-us/windows/win32/direct3d10/d3d10-graphics-programming-guide-resources-block-compression

The D3D9 reference demonstrates nearest-rounded interpolation; the local decoder uses floor interpolation as in the existing tested source/Pillow path. Tests allow one unit for that rounding distinction, never indexing/layout differences. The DXT5 convention does not settle game blend semantics.

## Current-baseline container and contain-policy continuation

prepare_current_candidate.py now pins dictionary007 (3607720 bytes, 14ed8c9c515d9e63c990d1ea88ec9266b444908838779143b3326aed46986602) and resource006 (3934208 bytes, b943db648f3e8a22a138d6b8b2c427b1320eb0db63addd0a3f9516270cbda430). It parses the current named JAM member and texture. Before constructing output buffers it saves the complete source-bound write plan; output directories and artifacts are create-only. Persisted final bytes are read back and verified. Full TXD and JAM diffs must equal registered block-byte differences, with every other texture/member/header/padding byte exact.

current_baseline_noop_001 contains the initial exact current-baseline TXD/JAM no-op, its plan, verification and frozen script snapshot. current_baseline_noop_002 repeats it under the new explicit layout-policy/code-identity contract. Both have zero changed blocks/bytes. Nine container negative controls reject native header, sibling texture, protected block, JAM header, other member, last padding, length, plan source identity and protected-write violations. No actual artwork has been consumed; no ISO is created. The initial report's future whole-JAM tooling gate is now implemented/tested, while actual candidate verification remains pending.

resize_policy.py adds OPTIONAL contain_3_to_1_center_96x32_v1: exact 3:1 full RGBA canvas uniformly becomes 96x32 and is placed at (16,0) on 128x32 with transparent 16-pixel side margins. The default strict_4_to_1_v1 remains unchanged. No cropping, stretching, alpha-thresholding, painting or isolated alpha-bounds crop occurs. Resampling uses the documented premultiplied float intermediate and returns straight RGBA. Tests prove native-size preservation, padding, 24x24→12x12 square proportions, centering, hidden-color invariance and white edges.

prepare_artwork_canvas checks alpha of EVERY transformed pixel outside [12,4,116,28) BEFORE restoring any source protected pixels. Even alpha=1 outside rejects. Only after a zero-spill result are exact protected source RGBA pixels restored. It records the policy, source/converted dimensions, hash of all transformed 128x32 pixels, composed native RGBA hash and zero-spill count. The candidate write plan binds this record and the reviewed source image path/file/RGBA hashes. A visible spill cannot be silently hidden by source restoration. Actual artwork file identity, dimensions and alpha interpretation remain pending parent review.

Run test_resize_policy.py for synthetic layout tests; prepare_current_candidate.py without arguments reruns read-only current-baseline container tests. --create-noop is intentionally create-only and will reject the already-existing output directory rather than overwrite it.
