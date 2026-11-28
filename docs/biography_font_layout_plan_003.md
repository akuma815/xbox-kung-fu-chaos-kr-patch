# Biography font/layout report 003
This append-only report corrects two draft-version hash labels and the UTF-16 count wording in report002. The canonical calculation remains `work/analysis/biography_font_layout_plan_002.json`; its metrics, layout proposal and draft002 text are unchanged. Reports001/002, their generators, drafts, and all game/font files remain untouched.

**Conditional, file-only proposal for the exact two draft-002 files. Not for a product build.**

## Discriminating result

The 13 Shao and 13 Candi prose units require 223 unique glyphs (214 Hangul). Font002 SIMPLE lacks 97 Hangul. All 97 exist in the pinned Galmuri11 CMAP, rasterize nonempty, and fit the existing 16px / 20x28 cell with a 20x25 sample. No fallback is used. This supports exact **conditional** metrics (bearing 0, quad width 18, advance 18), not an assertion that font002 already supports the biographies.

Per-biography missing sets are 55 for Shao and 53 for Candi, with 11 shared. Current complete-row metrics are deliberately null where a glyph is missing. Full conditional metrics and every glyph are in the JSON.

## Numeric budgets

- SIMPLE has 486 records including fallback and 485 mapped characters. Retaining all of them and adding this demand gives 583 records / 582 mapped characters.
- Existing 512x1024 atlas append region: floor(512/20) x floor((1024-256)/28) = 675 cells. Current 261 additions +97 = 358, leaving 317. No atlas enlargement is indicated by this narrow demand.
- Potential ABC size: 11692 -> 14020 bytes (+2328); BC3 atlas size would remain 524288 bytes. These are arithmetic plans, not created assets or a residency guarantee.
- Row storage: (0x11c-0x7c)/2-1 = 79 UTF16 payload units plus NUL. (0x2287c-0x7c)/0x114 = 512 display slots, including blanks. The parser has no protecting bounds checks.

## Renderer corrections and conservative fit

- Horizontal advance is bearing + advance, scaled. Quad width is a separate field. Original punctuation/digits retain source metrics; no all-18 approximation is used.
- Independently inspected 0x136400..0x13646A positions the shadow at x+1.5 and y+1.5, using constant 0x30AA3C. This offset does not scale with the font.
- SIMPLE height23 exceeds the SCROLLY row rectangle20 at both body and title scale. Therefore the overflow flag is active even on short rows. Its horizontal test uses pen positions: starts beyond505 get alpha x0; end pens beyond505 get x0.4, for main and shadow. No word wrapping occurs.
- Proposals require both metric/pen fit and every full shadow quad to remain within x80..505. All proposed rows have zero horizontal fade events. This is more conservative than ignoring the shadow or measuring only the ink.
- Body full quads span local y=-1.5..21.5; shadows y=0..23. Row advance is24. Neighboring full extents can overlap0.5px. This is not proof of visible ink overlap. Raster ink and historical UV sampling need actual presentation/runtime verification.
- Each original blank keeps its current scale. In particular, the blank after each title advances36, not24. The three declarations do not consume display slots.

## Exact-prose layout proposal

Break only after an existing ASCII space, retaining that space on the preceding row. Choose the longest fitting substring. Concatenating row texts with an empty separator exactly reconstructs each draft prose. No word, punctuation or space is rewritten. No INF is emitted.

All target rows carry their wording ID, exact UTF16 slice, whole-run original row IDs, source style, control prefix, bounds and y position. This does not claim word-level alignment to English rows. All source blank-section boundaries are retained in order.

### Shao draft-002

Source: 45 display rows, 32 nonempty. Proposed: 35 display rows = 22 text +13 original blanks, plus3 non-display declarations. Total nominal advance 864; derived maximum scroll 384.
Maximum payload 30 UTF16 units; metric 411px; full shadow right extent 407.5px inside425, minimum clearance 17.5px.

- bio-shao-draft-002:display_name: 1 proposed row(s), 4 UTF-16 code units, unwrapped potential width 96px.
- bio-shao-draft-002:age_label: 1 proposed row(s), 3 UTF-16 code units, unwrapped potential width 43px.
- bio-shao-draft-002:age_value: 1 proposed row(s), 7 UTF-16 code units, unwrapped potential width 102px.
- bio-shao-draft-002:born_label: 1 proposed row(s), 3 UTF-16 code units, unwrapped potential width 43px.
- bio-shao-draft-002:born_value: 1 proposed row(s), 3 UTF-16 code units, unwrapped potential width 42px.
- bio-shao-draft-002:sign_label: 1 proposed row(s), 4 UTF-16 code units, unwrapped potential width 61px.
- bio-shao-draft-002:sign_value: 1 proposed row(s), 5 UTF-16 code units, unwrapped potential width 78px.
- bio-shao-draft-002:hobbies_label: 1 proposed row(s), 3 UTF-16 code units, unwrapped potential width 43px.
- bio-shao-draft-002:hobbies_value: 1 proposed row(s), 21 UTF-16 code units, unwrapped potential width 294px.
- bio-shao-draft-002:possession_label: 1 proposed row(s), 16 UTF-16 code units, unwrapped potential width 241px.
- bio-shao-draft-002:possession_value: 1 proposed row(s), 29 UTF-16 code units, unwrapped potential width 408px.
- bio-shao-draft-002:film_history_label: 1 proposed row(s), 6 UTF-16 code units, unwrapped potential width 85px.
- bio-shao-draft-002:film_history_value: 10 proposed row(s), 251 UTF-16 code units, unwrapped potential width 3614px.

### Candi draft-002

Source: 46 display rows, 33 nonempty. Proposed: 36 display rows = 23 text +13 original blanks, plus3 non-display declarations. Total nominal advance 888; derived maximum scroll 408.
Maximum payload 29 UTF16 units; metric 420px; full shadow right extent 416.5px inside425, minimum clearance 8.5px.

- bio-candi-draft-002:display_name: 1 proposed row(s), 4 UTF-16 code units, unwrapped potential width 96px.
- bio-candi-draft-002:age_label: 1 proposed row(s), 3 UTF-16 code units, unwrapped potential width 43px.
- bio-candi-draft-002:age_value: 1 proposed row(s), 4 UTF-16 code units, unwrapped potential width 48px.
- bio-candi-draft-002:born_label: 1 proposed row(s), 3 UTF-16 code units, unwrapped potential width 43px.
- bio-candi-draft-002:born_value: 1 proposed row(s), 4 UTF-16 code units, unwrapped potential width 60px.
- bio-candi-draft-002:sign_label: 1 proposed row(s), 4 UTF-16 code units, unwrapped potential width 61px.
- bio-candi-draft-002:sign_value: 1 proposed row(s), 5 UTF-16 code units, unwrapped potential width 78px.
- bio-candi-draft-002:hobbies_label: 1 proposed row(s), 3 UTF-16 code units, unwrapped potential width 43px.
- bio-candi-draft-002:hobbies_value: 1 proposed row(s), 26 UTF-16 code units, unwrapped potential width 372px.
- bio-candi-draft-002:possession_label: 1 proposed row(s), 16 UTF-16 code units, unwrapped potential width 241px.
- bio-candi-draft-002:possession_value: 1 proposed row(s), 21 UTF-16 code units, unwrapped potential width 294px.
- bio-candi-draft-002:film_history_label: 1 proposed row(s), 6 UTF-16 code units, unwrapped potential width 85px.
- bio-candi-draft-002:film_history_value: 11 proposed row(s), 299 UTF-16 code units, unwrapped potential width 4339px.

## Changes from plan001

Demand additions: 경둔맡큰. Demand removals: ·게닌크.
Missing-glyph additions: 큰. Missing-glyph removals: 크.
The total counts stay223 and97, but membership and Candi wrapping change. Prior001 output remains unchanged.

## Missing union

검겪관교국규극근께꼬끼날녀년놀데디또띠락럽령료룸릇링망머먹메며몰문묻물및받발밝백법병복봉분불살색샤선설섯셔션쇠않았액었엎역오와왕요웍율입절줄쥐첩축출츠친캔케콩쿵큰클탄태토티팅팡폭푸품피항혀홍흥힘

The complete 223-glyph repertoire, 97 missing codepoints, per-unit membership, exact metrics and raster evidence are in `work/analysis/biography_font_layout_plan_002.json`.

## Baseline and reassessment

- Shao002 SHA256: f8689cd5d9f81ee95789a842c285c03ec67ea58993f6c59a28a35cb065913b9a
- Candi002 SHA256: d3f9150043139fd919aa5b09de4353643b2b5306767d38f0dc9d3c8dab297ae3
- Galmuri11 SHA256: 2c709890595668f7bdb6df408420fda957dde0288e95b31a1cc17a2ab98b4b4f
- SIMPLE font002 ABC SHA256: c6ad5b5450f1b49aba73ec159a6abec37ba672dd16cac69382f16deda97af590

This report is strictly pinned to the revised draft002. The unchanged count223 / missing97 hides changed glyph membership versus001. Recompute after any later wording, font source, transform, punctuation policy, style, geometry or control change.

## Next file-only work and limits

- This is an engineering proposal for exact draft-002 bytes, not an adopted layout or reinsertion input.
- The current serialized font002 SIMPLE is missing 97 required Hangul. Do not render missing glyphs with record-zero fallback.
- Potential missing-glyph metrics are exact under the pinned existing Galmuri11 transform, but no expanded font or texture was built.
- Raster boxes are source/diagnostic sample bounds, not a pixel-exact prediction of GPU filtering or runtime screen ink.
- No UI, emulator, window, input, process inspection/control, font candidate build, game INF, JAM, ISO or source reflow was performed.
- The three original declarations, 13 ordered style restores and all 13 blank spacers per biography remain mapped to original row IDs; the title-following blank keeps scale 1.6.
- Semantic, wording, presentation and runtime approvals are independent and remain absent. These 26 prose units do not increase the primary-string denominator or any approval count.
- This plan is pinned to revised draft-002. Any later prose/label revision requires new demand, metric and affected-row checks; equal repertoire counts do not prove equal membership.
- The full quad/shadow geometry can exceed the nominal vertical row rectangle; source raster ink, filtering, scrolling and end reachability still need future runtime/presentation evidence.

Before any later font candidate, bind the selected wording and combined demand, rerun missing/CMAP/ink/metric checks, derive the deterministic placement from that demand, preserve source glyphs, and validate exact new ABC/texture records independently. Loading, residency, scrolling and presentation require separately authorized later evidence.

Reproduce read-only: `python -B workspace/scripts/plan_biography_font_layout_002.py --verify`.
The generator is create-only by default and refuses any existing output. No prose/draft/source/game file is modified.

Reproduce this corrected report: `python -B workspace/scripts/report_biography_font_layout_003.py --verify`.
