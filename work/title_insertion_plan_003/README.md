# Korean title insertion plan 003

2026-11-08. Analysis only on DESKTOP-43R97KL. No image edits, resized/composited artwork, encoded movie, installation, upload, application UI, emulator, or input events. This isolated directory is not a product-build input. All old artifacts and source files remain unchanged.

## Decision-relevant result

The cheapest useful next experiment is a **single settled-frame clean-background and exact-mask proof**, using source n82 / 2734 ms, before spending effort on animation or encoding. This would establish only whether a Korean hold frame can be authored reproducibly while protecting its notice/TM. It cannot establish a complete Korean title movie. It has not been performed because this assignment permits analysis only.

A black fill or temporal minimum is not a recovered clean plate. Across all 105 settled/aged pictures n52–156, 42,543 pixels in the [46,42,593,358) review box remain brighter than maxRGB 40 in every picture. Simple temporal-minimum removal therefore leaves substantial persistent foreground. At n82, even the near-black top strip contains 1,505 nonzero pixels out of 20,480, and the 400x32 gap above copyright contains 431 nonzero pixels. These low values may include codec residue, but treating them as dispensable background is a human-approved equivalence/tolerance choice, not pixel identity. The source has no alpha, clean plate, or independent flame layer.

## Fixed evidence and independent checks

- Source English WMV SHA-256: 0063e3c1594b0770d6a33b0c16b3a9ccc3702acb5480cfa69526759caf9e1e40.
- Existing Korean layer SHA-256: d16d8dd8786f72230dd4d19068195a6a672bcd77fc4ff63d0ff7a6dba38fda1f.
- All 224 existing unannotated PNG file hashes AND decoded RGB hashes match their extraction manifest. All 300 source timings remain bound by region_plan.json and title_timing_002.json. No new decode was necessary.
- measurements.json records before/after hashes for the movie variants, logo, timing audit, region manifests and six English/French/German title-screen FES consumers. It also records every checked frame, numeric samples, tool binary hash and exact query commands.
- Visual inspection covered the actual Korean RGBA asset, all entrance-ring pictures n32–63 in the source contact sheet, and detailed burn pictures n184–215. The existing phase map supplies the remaining chronology. No new claim of independent full-frame semantic segmentation is made.

## Regions and timing constraints

Coordinates are source 640x480, top-left, exclusive right/bottom. Existing boxes remain review envelopes, not approved write masks.

- n1–29, 33–1001 ms: cropped, blurred pull-back. Do not use the settled logo box for these moving letters.
- n30–51, 1001–1735 ms: entrance fire and settling. Fire/glow intersects English strokes; copy-over/cutout cannot prove original effect preservation.
- n52–156, 1735–7540 ms: lowest-cost design-test interval, but includes evolving brightness, grain and ageing. n82's 2734–5044 ms interval is a genuine same-picture hold, with 69 later skip objects. Do not regenerate noise or animate the held picture unintentionally.
- n82 review box [46,42,593,358) includes the settled TM guard [514,212,560,248). Merely excluding that guard from a rectangular erase can leave neighboring English pixels; including it damages TM. A proper source-text/background/TM boundary is still required.
- Copyright guard [120,392,520,440) applies n44–215. Preserve that same frame's original fade, damage and occlusion. Never paste a pristine notice over a later burn.
- n157–180, 7540–8341 ms: jitter/blur changes geometry; moving TM guard expands to [508,190,580,276).
- n181 onward, 8341 ms: protected film top strip [0,0,640,50) and right strip [584,0,640,480) can intersect the moving title.
- n185–215, 8475–9509 ms: burn/washout overlaps letters and later notice; clear copyright overlap is visible at least n195–204 (8808–9109 ms). No clean foreground/effect separation exists. White holes do not cover every English fragment.
- n0 and n216–223 are whole-frame protected: initial black, white flash, fade and final black. Last new black picture is 9743 ms; seven skip objects continue through 9974 ms.

The Korean layer is 1536x1024 RGBA, nonzero-alpha bbox [66,101,1492,1000), alpha 0–254, with correct visible spelling 쿵푸 / 카오스. It is one compositable raster, not editable letters/effect layers. The earlier proposal uniformly scales its footprint to about 475.86x300 and places it at [32.07,50,507.93,350). This clears the settled guards at the bounding-box level only. It is neither adopted nor applied and does not remove English letters underneath. Preserve the existing alpha until an explicit opacity/design decision.

## Codec and consumer constraints established locally

Installed FFmpeg 7.1 advertises a WMV2 encoder, accepting yuv420p, and WMAv2. ASF muxer exists and exposes packet_size 100–65536, default 3200. Original packets are 20480 bytes. ASF's default video encoder is msmpeg4v3, so a later candidate must explicitly select WMV2; choosing only a .wmv extension is insufficient. Tool availability is not Xbox compatibility. No encoder or muxer test was run. source.txt's return code 1 is expected from a read-only input-info query without an output.

Source is 640x480 yuv420p WMV2, nominal 30000/1001 fps with millisecond timestamps, and 44.1 kHz stereo 64 kb/s WMAv2. Retain the 300-object PTS/hold schedule, not 224 consecutive CFR pictures. Preserve original audio compressed payloads and normalized timestamps where practical; compare their hashes after any remux. Do not use shortest-stream truncation. The decoded audio endpoint is 10.098526077 s; 12.970 s container duration is not permission to extend the logo. A later mux may alter preroll, buffering, packet size, header duration and stream numbering even when audio is copied. Parse and compare these deliberately rather than assuming flags preserve them.

Lossy WMV2 re-encoding generally changes pixels beyond a compositing mask. Require exact protected-pixel identity in the pre-encode image pipeline, then a separately adopted decoded-codec equivalence criterion and unchanged round-trip baseline. Do not promise bit-identical protected pixels after whole-video re-encoding. Direct packet surgery also faces predictive reference dependencies; replacing one picture and copying dependent P-pictures is not a safe shortcut.

Both English title FES files explicitly request video\\kfc_logo at 640x480 centered 0.5/0.5, with separate IDS_ATTRACT_BUTTON at horizontal 0.5, vertical 0.8, entrance delay 1.2 and entrance total time 1.3. The nominal prompt center is y384, but glyph extent/alignment requires the real renderer. Leave it as a separate UI consumer, never bake it into the movie. Both nextscreen values are mainmenu.fes; countdown targets differ: attractdemo.fes versus attractmovie.fes. These are static declarations, not proof of decoder completion, language-suffix selection or runtime transitions. The en/fr/de movies have distinct hashes, so other variants cannot be treated as byte-identical without further analysis.

## Feasible options, without adopting a quality/scope decision

1. **Hold-only Korean substitution, source motion unchanged:** lowest authoring cost. First prove n82's mask/plate and layout, then phase boundaries. English remains in pull-back, ring, jitter/burn unless those are also reconstructed. Requires explicit acceptance of mixed-language motion; not full title localization.
2. **Authored Korean animation reconstruction:** preserves intended phase timing while creating new motion/effects around the existing Korean raster. More work; potentially full Korean coverage. Exact original flames/burn beneath old letters cannot be recovered from flattened pixels alone. Human approval must define acceptable effect differences, protected source notices, and adopted clean references.
3. **Simplified Korean static/fade title:** lowest animation cost but removes original motion/fire character. Requires explicit quality/scope approval; no claim of effect preservation.
4. **Preservation-first original movie for now:** no new title-video risk, but Korean title remains unfinished. Continue other localization while design scope is decided.

## Next discriminating test and build gates

Proposed next, not executed: freeze n82 and produce a reviewable source-text/TM/background segmentation, an adopted text-free reference, and a single Korean placement proof. First show whether the exact copyright/TM and all protected pixels can remain unchanged, whether English remnants survive, and whether the Korean raster reads at native 640x480 with prompt clearance. If clean separation cannot be demonstrated, stop claiming source-preserving replacement and present reconstruction/scope alternatives. Do not begin all-frame effect work on that assumption.

Before encoding, choose the animation scope and protected-pixel/codec equivalence criteria. Then an unchanged full-movie round trip (isolated, no game install) should discriminate codec/container viability: exact source schedule and audio payload/timing comparisons; retained black/fade behavior; pixel-error measurements on protected masks; codec private data, packet-size/buffering and source language selection review. An encoding success is still not runtime proof.

Later runtime evidence, only when it can respect the user's no-disturbance restriction or they authorize otherwise, must connect storage → lookup → load/decode → presentation. Check both title routes, first entry, complete playback, attract repeats, START during motion/hold/tail, audio tail and menu transition against the original. No runtime approval or design adoption is inferred from resuming work.

## Reproduction

analyze.py performs file-only checks and capability queries using CREATE_NO_WINDOW. It refuses to overwrite measurements.json. For a fresh run, copy the script into a fresh sibling analysis directory under work and run it there; its root calculation remains valid. Numeric source checks do not depend on diagnostic contact-sheet rendering. Source hashes and all frame checks must match; capability logs may contain process-address variation. No original or previous analysis file is rewritten.
