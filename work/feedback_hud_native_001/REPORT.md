# Four feedback HUD native development candidates 001

DEVELOPMENT ONLY. Four fixed Galmuri11 Bold24px, single-line, one-pixel black outline, no shadow candidates: hud_good 멋진 킬! (gold), hud_amazing 환상적인 킬!!! (green), hud_so_boring 너무 지루해! (red), hud_you_cool 멋진데!! (green). Parent selected the technical proposal; human artwork approval is false. No new prose, font substitution or unrelated family merge.

## Frozen outputs

candidate_001/global_en.txd SHA256 19dd43e876402f2a4e14b138e604ad9869ea8ecd6fd784828a976034a6fc10da
candidate_001/global_en.group SHA256 28543fec27b7f8277343eca5bc9081a81fb340e64b070f02ee42f775fa87a0a5

Four *.native files are full 8,284-byte native structs (92-byte header plus 8,192-byte BC3 payload). Corresponding candidate_001/*.bc3 files contain payloads only. All four remain256x32, one mip, Xbox format15 BC3. Native/header structure and full write identities are retained in adopted_spec.json, selection.json and candidate_001/write_plan.json. final_hashes.json freezes every file except itself. No ISO created or modified.

## Verification

Original source ISO group extents and source members were freshly read by the pinned plan verifier (source_recheck.txt); all12 same-name locale natives passed source retained-block no-op checks. Current009 actual named ISO group and German/French source siblings are freshly read by the pipeline through its filesystem parser. This is bounded extent verification, not a fresh whole-ISO hash. Four original English natives equal current009 exactly. Source/current TXD and JAM no-op files are byte-identical, with zero changed bytes. Source identification uses pinned input hashes, native header/geometry and immutable expected block bytes.

Modified writer validates all block allowlists and preimages before any application, rejects overlaps and protected writes, and preserves complete lengths/offsets. 1,576 changed blocks /21,064 changed bytes are fully explained. Inverse restoration recovers complete current009 TXD and JAM exactly. All73 native entries and58 JAM members preserve metadata and padding; all69 non-target native structs, including DONKEY, LIVES, LIFEUP and KO, are byte-identical. Three targets protect128 blocks each. AMAZING uses a full-canvas edit mask and has zero protected pixels; that pixel check is explicitly vacuous, while header/container safety still applies.

The corrected constrained alpha endpoint search from outcome003/combo-six is used, not the rejected outcome001/002 behavior. Build preparation enforces exact nonzero-alpha support, exact opaque pixels and protected decoded RGBA including invisible RGB. Actual four targets have zero alpha error. Separate BC3 reference decoding and Pillow decoding agree within1 channel value. Visible premultiplied RGB MAE is1.30/2.08/1.60/1.61 for GOOD/AMAZING/BORING/COOL, with visible maximum RGB errors14/15/12/14. These are measured compression errors, not human quality approval.

Pinned font cmap/literals/recipes and full PNG identities pass. supplement.py reconstructs the selected artwork from the pinned raster function without executing input-writing code; all four reconstructed layers match exactly. Persisted output readback equals planned application. repeat_001 reproduces every candidate_001 file byte-for-byte. verify.py rejects89 finite corruption fixtures, including all69 sibling natives, each target header, protected block attempts, stale source/expected bytes, overlap, wrong writer, altered literal/art/font recipe, JAM metadata, truncation and source-as-candidate. extra_checks.json adds4 negatives: alpha spill, transparent input hidden RGB, wrong canvas, and forced encoder alpha loss rejected during preparation before any output. These are finite tested cases, not proof of all malformed inputs.

## Visual specimens and limits

comparison_native.png, comparison_descriptor.png, comparison_half_fade.png and comparison_stress75.png show source/art/decoded BC3 over dark,gray,light. Per-target exact-size PNG specimens also exist for every mode. Native and descriptor both use256x32 intentionally; descriptor dimensions do not establish screen pixels or actual GPU projection. Half fade applies128/255 alpha only; stress75 is192x24 and not a measured game size. The native, half-fade and stress boards were opened and inspected. All selected Korean syllables, spaces and1/3/1/2 exclamations remain visible, with no old English residue, clipping or alpha spill. Native/descriptor image specimens are equal by dimensions; board labels differ.

Render timing, producer durations/triggers, runtime reachability, residency, sampling, actual projection and gameplay readability remain unverified. Runtime NOT_RUN. Human artwork approval PENDING. Independent final worker review PENDING. Distribution ineligible. No UI, input, xemu, live HDD, EEPROM, paused title, upload or existing010 output touched. No action denied.

## Reproduction

Read-only checks: python -B work/feedback_hud_native_001/verify.py and supplement.py. For another create-only development build: python -B work/feedback_hud_native_001/pipeline.py --selection work/feedback_hud_native_001/selection.json --output new_unique_child_name. Existing output directories are rejected. The source recheck uses work/feedback_hud_native_plan_001/verify_plan.py, which asserts equality to its existing frozen plan. The development build is not an immutable-original integrated product rebuild and is not an ISO release candidate.
