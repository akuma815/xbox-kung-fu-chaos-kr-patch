# Rank and penalty native candidate 001

Development-only isolated candidate. No ISO was made or modified. ISO007 remains the runtime-test baseline. No GUI, focus, input, emulator, installation, cloud transfer, original/frozen modification or film candidate chaining occurred. All writes are confined to work/rank_penalty_native_001.

## Exact source and artwork

Baseline: locked_label_native_codec_001/font_candidate_001/global_en.txd SHA256 d854a6f6fc4a1ab5ec442953b0fd30111208756aa98421d3dac4ff203f827ec9; global_en.group SHA256 785fc82e09aa330107a692b35b8a5e2e66be9e67319d54f95683cd7b59f6afd8. Group contains 58 members; TXD contains 73 natives.
Selection: rank_penalty_font_001/development_selection_001.json SHA256 6ae63f77af88a847654c221bac3f324c017630e79d2f7713984800f392873001; evidence.json SHA256 afcb27d27889f214ccd03b944f661630e7c72656c90fe3da3ceecdc5edf2feec.
Exactly six bold_native straight-RGBA inputs were consumed without resize, crop, stretch, repaint or text change: 1위, 2위, 3위, 4위, 벌칙 +3초, 벌칙 +6초. Gold ranks; red 벌칙 above pale +3초/+6초. Full-text masks are adopted for this development candidate only. Original number artwork is replaced inside the envelopes, not preserved. Native sizes 64x64 ranks and 128x64 penalties.

## Candidate identity

- candidate_001/global_en.txd: ac2c015acfb4b143f1c0a42b06ebdaf041c5c6a742ad714838d43a9d727a9f75
- candidate_001/global_en.group: 52b2a684501ce06333e11a382b6c47677e4d2ec23ce3db046fd4e90114f6b280
- 1227 disjoint 16-byte registered block writes; 16679 actual changed bytes in each container.

write_plan.json registers writer, purpose, TXD and JAM coordinates, exact old/new bytes and hashes before application. Every write is validated against immutable source; no output is incrementally used as source. Whole-container verification accounts for every changed byte and enforces unchanged lengths. Font resources, 잠김, all sibling textures, native headers, mips, dictionary metadata and all other JAM members/padding remain byte-exact. Protected BC3 blocks, including hidden RGB, and their decoded RGBA are exact. Inputs have canonical transparent RGB and zero alpha spill before restoration. Clean references are transparent RGBA zero inside each mask and original decoded pixels outside.

## Verification

- Retained-block no-op: TXD and JAM byte-identical to pinned baseline, zero differences. This is not a lossy recompression no-op.
- Repeat encoding: plans and all six payloads identical on two full encodes.
- Standards-correct independent reference BC3 decode checked against Pillow BCN decode across each full image.
- Inverse: every registered write restored exact source TXD and JAM.
- 30 negative controls rejected wrong dimensions/mode, alpha spill for each asset, duplicate writer overlap, protected block, stale source, malformed short write, truncated native/JAM, foreign sibling mutation, JAM padding mutation, existing output reuse, append/truncation and noncanonical transparent RGB.
- Actual encoded dark/light source/art/native composites and actual encoded 38/40/48 nearest/bilinear rank diagnostics inspected. Diagnostic resampling applies only to review sheets, never build inputs.

## Lossy metrics

Full exact numerical values are in verification.json and foreground_metrics.json; errors use 0..255 channel units. Foreground denominators count selected-art alpha > 0, not empty canvas.
- hud_1st: 98 blocks; 692 foreground pixels; foreground alpha max/mean 0.0/0.0; foreground premultiplied RGB mean/max 1.953757225433526/18.0; Pillow maximum channel delta 0; full-canvas dark/light mean errors 0.330078125/0.330078125.
- hud_2nd: 155 blocks; 869 foreground pixels; foreground alpha max/mean 0.0/0.0; foreground premultiplied RGB mean/max 3.2431914077483697/18.0; Pillow maximum channel delta 0; full-canvas dark/light mean errors 0.6880696614583334/0.6880696614583334.
- hud_3rd: 153 blocks; 852 foreground pixels; foreground alpha max/mean 0.0/0.0; foreground premultiplied RGB mean/max 3.1619718309859155/18.0; Pillow maximum channel delta 0; full-canvas dark/light mean errors 0.65771484375/0.65771484375.
- hud_4th: 134 blocks; 819 foreground pixels; foreground alpha max/mean 0.0/0.0; foreground premultiplied RGB mean/max 3.2775742775742778/18.0; Pillow maximum channel delta 0; full-canvas dark/light mean errors 0.6553548177083334/0.6553548177083334.
- hud_time_penalty: 344 blocks; 1916 foreground pixels; foreground alpha max/mean 11.0/0.11064718162839249; foreground premultiplied RGB mean/max 3.5585779196856193/38.0; Pillow maximum channel delta 0; full-canvas dark/light mean errors 0.8319061478758171/0.8487694035947713.
- hud_double_penalty: 343 blocks; 1941 foreground pixels; foreground alpha max/mean 11.0/0.10973724884080371; foreground premultiplied RGB mean/max 3.520882369777724/38.0; Pillow maximum channel delta 0; full-canvas dark/light mean errors 0.8338460286458332/0.8508198657066993.

All ranks retain exact alpha. Penalties have alpha maximum error 11. No nonzero selected-art pixel became zero-alpha; no zero-alpha input pixel became nonzero. No numeric threshold is an art approval.

## Visual findings and remaining gates

Native labels retain visible 1/2/3/4 distinctions, 위, 벌칙 and +3/+6초. The selected squared pixel typography is a clear style change from the source bevelled/brush lettering. It is more compact, with considerably more transparent margin; original numeral silhouettes are not retained. Native dark and light comparisons show small BC3 color quantization changes, most visibly at red/white penalty edges; no missing glyph stroke was observed.
At 38/40/48 diagnostic sizes all four ranks remain distinguishable in the inspected sheets. Nearest filtering produces visibly uneven stroke widths and merged-looking 위 segments at some scales; bilinear softens edges and is visually more regular. This is a diagnostic observation, not proof of the game sampler or actual readability in gameplay.
Human art approval remains pending. Runtime not run. Exact sampler, blend/tint, penalty screen size, English load/residency, live/result state selection, ties/hidden ranks, transitions and real gameplay backgrounds remain unverified. No release, runtime success or whole-product completion is claimed. ISO007 remains fixed; this candidate is not selected as a new ISO baseline. Independent review remains separate.

## Reproduction and review files

Run python -B pipeline.py --output a_new_noop_child; python -B build_selected.py creates the named candidate only in a fresh isolated workspace, and deliberately rejects existing outputs. verify_preparation.py runs boundary controls; review_candidate.py performs inverse and diagnostics. All dependencies and producer hashes are bound in write_plan.json.
- candidate_001/all_native_comparisons.png: native-size source / selected art / actual BC3, dark and light.
- candidate_001/rank_native_38_40_48.png and _zoom2.png: selected art / actual BC3, nearest and bilinear.
- Per-asset *_native.png, *_clean_reference.png, *_source_art_native_dark.png and *_light.png, and .bc3 payloads.
- negative_tests.json, normalized_selection.json, candidate_001/write_plan.json, verification.json, foreground_metrics.json, inverse_verification.json.
