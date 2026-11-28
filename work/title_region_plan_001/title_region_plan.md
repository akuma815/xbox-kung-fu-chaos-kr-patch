# Title-region plan 001: source-bound visual evidence

Date: 2026-11-07. **Provisional analysis only. No title or movie replacement, no design adoption, no ISO modification, no runtime test.**

## Finding

The source is not a single static title over black. It contains a blurred, cropped pull-back; an entrance fire ring; a fully lit title; a genuine skip-picture hold; progressively aged/grainy title frames; jitter; a film-edge/burn-through transition with surviving English fragments; a white flash; and a fade to black. A rectangle from the 2-second picture cannot safely describe the whole movie.

Both fiery transitions are flattened RGB composites. The decoded source supplies neither independent flames/film layers nor a clean background. The boxes in this plan are **review envelopes, never authorized pixel-write masks**. All 224 records explicitly have `approved_write_mask: null`. A rectangle or color threshold cannot establish exact preservation of the original effect while replacing the English letters beneath it.

## Immutable source and scope

- Source: `extracted/disc/video/kfc_logo_en.wmv`, 2,786,393 bytes, 640 x 480.
- SHA-256 before and after: `0063e3c1594b0770d6a33b0c16b3a9ccc3702acb5480cfa69526759caf9e1e40`.
- Baseline timing: `work/analysis/title_timing_002.json`. Its SHA-256 is also bound in `extraction_manifest.json`.
- Population in this plan: one English title movie, 300 timed source objects, 224 newly decoded pictures and 76 intentional skip pictures. Other language videos and runtime-selected variants are not analyzed here; no whole-game graphics-text population closure is claimed.
- The Korean concept was not changed, regenerated, composited, adopted or used to derive these regions. Its recorded SHA-256 remains `6376616d93397d49c25ab216ad77a3bb95c904f273912e321e0a304125bbc5d2`.

## Exact picture and time binding

The installed FFmpeg 7.1 was run once sequentially with `showinfo`, passthrough frame timing and RGB24 rawvideo output. No timestamp seeking or frame-rate resampling was used. Its 224 `(decode index, PTS, duration)` tuples match the prior independent timing audit exactly. Exactly 224 x 640 x 480 x 3 RGB bytes were returned. Each PNG has its own file hash and raw RGB hash in `extraction_manifest.json`.

Every decoded picture is joined to its original normalized source PTS, raw ASF PTS (normalized + 6486 ms), source object indices and display interval. `timed_object_schedule.csv` and `region_plan.json` retain all 300 original object times, including skips. Sequence index is not a substitute for PTS: for example, n82 is 2734 ms and n83 is 5044 ms. There is also a source step from 5077 to 5138 ms; the actual schedule, not assumed CFR, is authoritative.

- n82 / 2734 ms supplies the subsequent 69 skip objects ending at 5011 ms. Next new picture is n83 / 5044 ms.
- n223 / 9743 ms is black and supplies seven skip objects through 9974 ms. The final source object's duration/completion endpoint is not proven.
- Keep the decoded audio endpoint **10.098526077 s**. Do not trim to the final emitted video-picture endpoint and do not stretch the movie to the ASF-reported 12.970 s.
- Holding the prior picture on skip objects is the supported reconstruction model, not a claim that Xbox timing/end behavior has been tested.

## Visual phases

Intervals below use original normalized milliseconds and are half-open at the next phase, except the unresolved final endpoint. These are useful visual/editing bins, not claims of exact latent layer-onset times.

| Phase | Source PTS interval | Decoded pictures | Key evidence |
| --- | --- | --- | --- |
| Initial black | 0–33 | n0 | Uniform RGB black. |
| Blurred pull-back | 33–1001 | n1–29 | Cropped enlarged letters, soft tails, shrinking geometry. |
| Entrance fire ring | 1001–1534 | n30–45 | Central ignition, ring expansion, scale/rotation and glow over letters. |
| Settle / notice fade-in | 1534–2734 | n46–81 | Ring recedes through about n51; logo and notice brighten. |
| Skip-picture hold | 2734–5044 | n82 plus 69 skip objects | Retain n82, not 69 invented new pictures. |
| Aged title hold | 5044–7540 | n83–156 | Largely steady layout, evolving grain/texture/color. |
| Logo jitter | 7540–8341 | n157–180 | Drift/expansion and increasing vertical blur; copyrighted notice remains stable. |
| Film-edge emergence | 8341–8475 | n181–184 | Right perforation/edge and top strip visible by n181. |
| Localized film burn | 8475–8842 | n185–195 | Pale central defect, holes and bubbling over English letters. |
| Broad burn / occlusion | 8842–9376 | n196–211 | Burn texture overlaps logo and notice; English fragments remain around holes. |
| White washout | 9376–9509 | n212–215 | White holes expand; edge fragments are not cleanly separable. |
| Full white flash | 9509–9542 | n216 | Preserve whole source picture. |
| Fade to black | 9542–9743 | n217–222 | Full-field gray fade; no replacement title should remain. |
| Final black | 9743–at least last object at 9974 | n223 plus 7 skips | End behavior and audio-completion relationship require runtime evidence. |

## Draft region rules

Coordinates are source-resolution, top-left origin, `[x0,y0,x1,y1]`, with the last coordinates exclusive. See each picture's record for its exact proposal and measurements.

1. **Pull-back:** n1–25 conservatively use full-frame uncertainty, because letters are cropped and blur tails approach the frame edge. n26–29 get frame-specific signal bounds (max RGB > 3, expanded by 12 px), expressly not an alpha matte or proof of background separation.
2. **Entrance ring:** n30–38 retain full-frame uncertainty. Later manually reviewed broad title envelopes shrink to the settled geometry. Fire/glow still overlaps title/background, so the entire effect remains unresolved even where a title envelope is drawn.
3. **Settled/aged title:** n52–180 use separate per-frame top-390-pixel signal bounds (max RGB > 40, expanded by 8 px). For n82 / 2734 ms the envelope is `[46,42,593,358]`. Dark outlines, blur, interior black holes and grain are not solved by this threshold. Frame-specific measurements are retained so future decisions need not reuse n82's bounds blindly.
4. **Jitter/film edge:** envelope expansion follows the actual source picture measurements or reviewed motion envelopes. Top `[0,0,640,50]` and right `[584,0,640,480]` film guards begin at n181; these are broad guards and can overlap letters. They are not independently recovered layers.
5. **Burn/washout:** broad envelopes deliberately grow and eventually become full-frame uncertainty. Some intersect the protected notice. This intersection is a stop condition for automatic edits, not permission to overwrite the notice. Partial English letters survive around/under the growing holes.
6. **Background:** pixels outside each candidate envelope are explicitly listed as no-write rectangles. Background holes inside a candidate remain protected too, but are not segmented. No adopted text-free comparison reference exists. A global black fill is not a valid substitute for source grain, glows or film damage.
7. **Initial black, full white flash, fade and final black:** whole frame protected; no new title pixels proposed.

### Copyright and trademark preservation

The two source notice lines identify Microsoft Corporation and Just Add Monsters Ltd., the year 2003, and reserved rights. Preserve the source symbols and wording as pixels, not OCR/redrawn text. These are protected source pixels, not translation targets.

- Reserve copyright guard `[120,392,520,440]` from n44 / 1468 ms through n215 / 9476 ms. This starts conservatively before the first positively identified notice at n46 / 1534 ms. The exact first nonzero copyright pixel is not established; the entrance glow obscures that question.
- `copyright_onset_diagnostic.png` shows n42–49 lower bands, with original crops on the left and explicitly labeled 6x-brightness diagnostic crops on the right. This is evidence, not a replacement asset.
- Keep the **same source frame's** copyright crop and its original fade, grain, damage and occlusion. Do not freeze a clean notice across the burn, and do not redraw it on top after it disappears.
- The lower vertical burn defect approaches the notice before the broad burn. An uncertainty flag covers n185–215; n195 / 8808 ms through n204 / 9109 ms are explicit inspected evidence of material overlap. No assertion that overlap ceases after n204 is made.
- TM receives `[514,212,560,248]` during n44–156 and a larger motion/uncertainty guard `[508,190,580,276]` during n157–215. These conservative guards include some neighboring pixels; TM is not segmented or reauthored.

## Review images and data

- `contact_01.jpg` through `contact_07.jpg`: every one of the 224 source pictures, with exact decode index and PTS.
- `frames/`: all source-decoded, unannotated PNGs.
- `annotated/`: 26 full-size selected frames. Cyan is a candidate envelope, pink a protected guard, yellow a film-edge guard. Each carries a no-approved-mask warning.
- `annotated_contact_01.jpg` through `annotated_contact_04.jpg`: selected annotated evidence.
- `detail_onset.jpg`, `detail_jitter.jpg`, `detail_burn.jpg`: larger source-only comparisons.
- `region_plan.json`: 224 per-picture proposals, 300 timed-object bindings, 14 visual-phase records, protected regions, overlap flags, measurements, limitations.
- `timed_object_schedule.csv`: readily inspectable 300-object mapping.
- `extraction_manifest.json`, `decode_showinfo.log`: exact extraction evidence.

## What this does and does not settle

The source phase population and actual picture/time schedule are now mapped. It is feasible to prepare a later animated Korean title design against that schedule. This does **not** prove that a source-equivalent Korean animated title can be obtained by pasting the concept into rectangles.

Before a replacement can be adopted, the designer must resolve source-text/background/effect separation or explicitly choose an authored reconstruction and its visual tradeoffs. Potential directions include reconstructing the animated effects around Korean letterforms, or deliberately preserving selected original transition frames with brief English exposure. Neither direction is adopted here; original-transition exposure is a product/design choice, not a technical loophole. A static logo that flattens the motion is also not adopted.

Unresolved gates remain: human approval of logo design and animation treatment; adopted clean comparison reference and exact editable/protected masks; unchanged codec round trip; protected-pixel checks; reproducible replacement build; WMV2/WMAv2/ASF compatibility; actual game consumer path; uninterrupted playback, attract repeats, START at multiple phases, audio tail and menu transition. No emulator or UI was used, so none of these runtime claims are made.

## Reproduction

All writes stay in this diagnostic directory. From its directory, choose a fresh subdirectory:

`python extract_source.py recheck_001`

`python build_region_plan.py recheck_001`

The extraction script verifies the original hash before and after decoding, compares every emitted PTS tuple with the timing audit, verifies the raw pixel byte count, and hashes every output. The planning script rebinds all 300 objects, validates the 224/76 split, writes and re-reads JSON, and produces the annotated diagnostics. Both refuse to replace their completed manifest/plan; use a new subdirectory. They do not encode a replacement movie. The exact FFmpeg binary and command are saved in the manifest. Annotation fonts use the installed Consolas font, so cosmetic annotation-file hashes are environment-bound; source RGB hashes and PTS evidence are the substance.

## Reproduction result

A fresh `recheck_001` run completed successfully. All 224 PNG/raw RGB hashes, all per-picture region records and all 300 timed-object bindings are identical to the baseline output. `verification.json` records the result and the unchanged source/concept hashes. `integrity_manifest.json` hashes the baseline deliverables. Reproduction is a diagnostic check, not a codec replacement round trip or runtime validation.
