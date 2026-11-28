# Text layout1017 / accepted fonts005: findings

## Warnings first

- Credits: five newly intersecting sampled-alpha row pairs despite zero newly overlapping bounding boxes. These are diagnostic model warnings, not observed Xbox defects.
- New pairs:90→91,93→94,95→96,140→141,148→149. Largest new pair140→141:138 shared8x samples,122 above alpha8, maximum common alpha61/255; corresponding English pair has0.
- Existing zero-spacing supports: candidate107 bbox pairs versus source130. No bbox intersection height increased; six decreased. Sampled-alpha overlap exists in26 candidate pairs versus35 source pairs.
- Eleven raw biography logical units exceed425px if treated as single rows; they are not adopted serialized rows. All nine unadopted plan005 proposals have0 width overflows and0 adjacent decoded-support intersections.
- Recomputed synthetic instruction envelope568.20006 exceeds480 and rest-top threshold441.6. The maximal level/combat combination is NOT proved reachable and does not add a primary route assignment.

## Measured scope

- Primary1017:995 conditional route records,1298 freshly measured style profiles,0 missing metrics;22 unresolved records receive no font or dimensions. No individual nominal640×480 overflow. This is not widget/safe-area/composed-screen clearance.
- Primary source attributes, controls, exact coherent controller alternatives and float32 scale/spacing retained. Raster bounds decoded from accepted BC3 and actual ABC UV/quad metrics. Controller icon ink is unmeasured; its coherent widths are source-bound.
- Biographies119 logical units separate from primary1017. Their raw wording and plan005 proposed rows are reported separately. Credits80 reviewed rows are also separate; whole stream remains373 physical/366 emitted/293 source-only.
- All known current composition constituent metrics refreshed; closing branch and synthetic envelopes recomputed. Anchors are not widget rectangles. Full-screen composition, Wonk, fades, neighboring artwork, runtime combinations, arbitrary soundtrack titles and runtime remain open.

## Unadopted spacing options

| linespacing | Total height | Max scroll | px/s at185s | bbox pairs |
|---:|---:|---:|---:|---:|
|0|7324|6844|36.994595|107|
|1|7690|7210|38.972973|0|
|2|8056|7576|40.951351|0|
|4|8788|8308|44.908108|0|

The source-supported attribute is linespacing, additive logical screen pixels after20×row-scale. It must precede textfile because0x1528D1 loads/parses immediately. Field+0x2288C is added at0x152FC1. String0x2EB0B0 and code ranges are checked against original XBE. This is not the font style LineSpacing multiplier. No FES change is made.

Preferred development proposal per parent direction: +1. This is not human final adoption or game verification. +1 is the smallest tested spacing that removes all conservative support intersections, but leaves a minimum margin only about0.053px in this model. +2 provides more tolerance and increases auto-scroll speed by about10.7%; +4 about21.4%. Select only after considering readability, timing and runtime evidence. No option is adopted.

## Artifacts and reproduction

- result.json: all detailed rows, decoded support bounds, source widgets, conditional models and exact current text.
- credits_alpha_comparison.json: all237 EN/KO bbox-warning pairs sampled at8×, plus newly intersecting pairs.
- credits_comparison_STATIC_NOT_RUNTIME.png: source/candidate enlarged cropped rows51/52,98/99,140/141; green marks common alpha. Not UI captures.
- credits_spacing_options.json:0/+1/+2/+4 options, source byte verification, counts, timing and unchanged widths.
- pins.json / tests.json: fixed sources, accepted manifests and payloads, code identities, virtual byte-mutation rejection.

Commands from project root:

python -B work/text_layout_1017_005/audit.py --verify
python -B work/text_layout_1017_005/preview_credits.py --verify
python -B work/text_layout_1017_005/simulate_spacing.py --verify
python -B work/credits_package_replay_001/replay.py --verify

The Pillow bilinear8× sample grid is not D3D/Xbox filtering or pixel-center proof. Alpha layers use maximum within a row rather than GPU source-over. Shadow offset1.5, alpha170/255 and main alpha255 are modeled. Subpixel phases, true compositing, output scaling, actual background and readability remain unverified. Unknown routes and user-entered names/titles are not passed.

No source, prose, line breaks, fonts, accepted candidate assets, catalogs, ISO, FES, live documents or runtime were modified.

Exact original FES: extracted/jam/front_end_en/specialcredits.fes
SHA256: 9174025bc7a2d0526f2812b77f83c7e51e2de54a4dfe5469f66ab6151b8980b7
The original has no linespacing attribute. A future isolated test copy would insert linespacing="1" BEFORE textfile="credits.inf"; no such copy was made here.
