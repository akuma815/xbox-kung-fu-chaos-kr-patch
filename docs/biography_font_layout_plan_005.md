# Nine-profile biography font/layout plan 005

**Conditional file-only plan. No font/game candidate, approval or runtime claim.**

## Scope and discriminating result

All nine current biography drafts are pinned: Shao002, Candi002, cap002, chi002, and luc/lam/nin/cho/xui001. chi (Monkey) has 15 prose units; each of the other eight, including Shao, has 13. This is 119 semantic units, not runtime rows or additional primary strings.

Complete biography demand: 485 glyphs (462 Hangul). Current standalone SIMPLE font002 lacks 267 Hangul. All missing characters are present in the pinned Galmuri11 CMAP, produce nonempty raster ink, and fit the existing cell/sample. No fallback was used.

The existing font002 additions plus these biographies require 528 of 675 append cells, leaving 147. The existing 512 x 1024 atlas is sufficient for this measured scope; enlargement is not indicated. This is not a global-game glyph closure claim or a proven hardware texture limit.

Compared with the earlier two-profile plan002, this adds 262 demand glyphs and 170 missing glyphs. The primary244/audit008 analysis remains separate and was not read or merged.

## Font and numeric budgets

- Font source: pinned Galmuri11, size 16, draw origin (2,5), allocation cell 20 x 28, sampled rectangle 20 x 25; metric height 23. Missing-glyph conditional ABC metrics are bearing 0, quad width 18, advance 18. Existing Latin/punctuation and mapped glyph metrics are read from ABC, not replaced by a uniform estimate.
- Current font002: 485 mapped glyphs / 486 records including fallback. Potential preserved union: 752 glyphs / 753 records.
- Append capacity: floor(512/20) x floor((1024-256)/28) = 675. Current 261 + missing 267 = 528. Spare 147.
- ABC: 11692 -> 18100 bytes (+6408). BC3 atlas remains 524288 bytes under the same-height plan. No such output was built.
- Arithmetic height options are recorded in JSON only as design capacities: height512 has225 cells, height1024 has675, height2048 has1600. Only1024 is needed here. These values do not establish runtime support, residency or a maximum texture height.
- Row storage: (0x11c-0x7c)/2-1 = 79 UTF-16 payload units plus NUL. (0x2287c-0x7c)/0x114 = 512 display records per biography, including blank rows. The parser does not enforce those bounds.

## Horizontal and vertical geometry

- Measured width is scale x sum(ABC bearing + advance), with binary32 stores. Quad width and shadow extent are separate. Every proposed row checks both the measured/pen extent and every full quad plus shadow within x80..505 (425px).
- Independently rechecked 0x136400..0x13646A places the shadow at (+1.5,+1.5), using 0x30AA3C. The offset does not scale with the font.
- SIMPLE measured height is 23 x scale; SCROLLY rectangle height is 20 x scale. Therefore the overflow flag is active even when horizontal width fits. With that flag, a glyph-start pen >505 gets alpha x0; after its advance, a pen >505 gets current alpha x0.4. Equality is allowed. Both main and shadow alphas change. The renderer does not wrap or shrink.
- Body H x V geometry: nominal rectangle 425 x 20; measured height23. Main quad local y=-1.5..21.5; shadow y=0..23. Body row advance24 means a possible0.5px overlap of full neighboring quad extents, not proof of visible ink overlap.
- Title geometry: nominal rectangle 425 x about32; measured height about36.8. Main local y about-2.4..34.4; shadow about-0.9..35.9. Stored scale is float32(1.6). Its following original blank keeps that scale and advances36, not24.
- JSON records actual conditional measured width x height, nominal rectangle, main/shadow vertical bounds and the height-overflow flag for every row. It explicitly does not claim vertical-rectangle fit or pixel-exact runtime ink bounds. Historical UV sampling, filtering, readability and scrolling remain later checks.

## Reversible row proposals

Each unit is split only after an existing ASCII space or at its end, using the longest fitting exact substring. Spaces remain on their original side of the split. Empty-separator concatenation exactly reconstructs draft_prose. No punctuation, word or space is normalized. A token that cannot fit fails instead of being rewritten or silently split.

Every proposed row links its wording ID, exact UTF-16 span, original source row IDs, source style, prefix control and numeric geometry. Original-row mapping is to the whole semantic run, not invented word alignment. All three declarations per profile and every style-restore order remain preserved.

Source blank counts are chi15, xui14 and13 for each other profile. Their original section boundaries, order, IDs and inherited styles are retained; they are not regenerated from a constant.

| Profile / draft | Prose units | Source text + blanks | Proposed text + blanks | Max UTF-16 | Max width / shadow-right px | Total row advance / scroll max |
|---|---:|---:|---:|---:|---:|---:|
| bio-shao-draft-002 | 13 | 32 + 13 | 22 + 13 | 30 | 411 / 407.5 | 864 / 384 |
| bio-candi-draft-002 | 13 | 33 + 13 | 23 + 13 | 29 | 420 / 416.5 | 888 / 408 |
| bio-luc-draft-001 | 13 | 31 + 13 | 23 + 13 | 32 | 423 / 419.5 | 888 / 408 |
| bio-cap-draft-002 | 13 | 31 + 13 | 23 + 13 | 29 | 421 / 419.5 | 888 / 408 |
| bio-lam-draft-001 | 13 | 31 + 13 | 23 + 13 | 31 | 420 / 416.5 | 888 / 408 |
| bio-nin-draft-001 | 13 | 31 + 13 | 22 + 13 | 28 | 402 / 398.5 | 864 / 384 |
| bio-cho-draft-001 | 13 | 28 + 13 | 21 + 13 | 30 | 420 / 416.5 | 840 / 360 |
| bio-chi-draft-002 | 15 | 38 + 15 | 29 + 15 | 29 | 417 / 413.5 | 1080 / 600 |
| bio-xui-draft-001 | 13 | 32 + 14 | 25 + 14 | 29 | 420 / 416.5 | 960 / 480 |

All 119 prose joins are exact. Source coverage is 434 physical rows: 27 non-display declaration rows, 287 nonempty display rows and 120 blanks. Proposed display rows total 331 across the nine independent biographies; the 512 limit applies to each profile, not this sum. Horizontal fade events: 0.

## Complete demand and missing set

The JSON contains all485 demand characters/codepoints, all267 missing characters/codepoints, per-profile and per-unit membership, exact current/conditional metrics, CMAP names and raster ink-box/alpha hashes. Complete current-font metrics are null for units with any missing glyph rather than using fallback widths.

Missing union:

각객검것겠겪결곳관교구국굴규극근글깊깜꺾께꼬끈끼날났넉넌넘넣녀년논놀눈님달닭당덩덮데델돈둘둥등디따딴떼또뚝뚫뜯뜻띠락랑래램랫럼럽레련령례론롭료룡룩룸름릇링말망매머먹메며몰몸못문묻물뭐뭔및밑받발밝밟밤백뱀범법베병볕복봉분불뷔브블빡뿐삔산살삶새색샤석선설섯셔션손쇠쇼숭쉬슈슬슴심십쌌쌍씩안않알았앞애액앤양얼엄었엎엔엠역염였예옛오옥온올옴와왔왕요울웅웍율응읽입잔쟁절존좁죄죽줄줌쥐짓징쪼쭐차착찰참챙천첩청체촙총축춘출츠친침칭카캐캔캡커케켜코콘콩쿵크큰클탁탄탈태택텐토톤투티틱틴틸팅팔팝팡팬펀페평폭푸풀품프피항햇험혀혈호혼홍회횡후훔흘흙흥희힘

## Pinned draft files

- workspace/text/translation/bio_shao_draft_002.json: f8689cd5d9f81ee95789a842c285c03ec67ea58993f6c59a28a35cb065913b9a
- workspace/text/translation/bio_candi_draft_002.json: d3f9150043139fd919aa5b09de4353643b2b5306767d38f0dc9d3c8dab297ae3
- workspace/text/translation/bio_luc_draft_001.json: 456344b35bfe44c3b31e3d6dadcd6f2259bca0e4c29121360626a8773bca5d2c
- workspace/text/translation/bio_cap_draft_002.json: d567b0eefc94d578ec0f12262a99777c083ce2c819fc1e6668f5978c26b5d9d5
- workspace/text/translation/bio_lam_draft_001.json: 2f009b595d65afa7ca77f0d021f070d4f8dc1c5219fc54d39680435e28fd7a8b
- workspace/text/translation/bio_nin_draft_001.json: c96e55b1b9cb5b81d9f9146b7ee6f0fef5e3dca46dc877934b06ef9e6a7de2d5
- workspace/text/translation/bio_cho_draft_001.json: d25dc45432cfda073e717f8024b40503ab1e9551878de2f55b364c56fa95270d
- workspace/text/translation/bio_chi_draft_002.json: db38f16ecef1f017bf883e171252e94ad8a0920634afca50118c83b73cafbd7b
- workspace/text/translation/bio_xui_draft_001.json: 2d0d4dcfee47a463f9b3db0f1f6b3600531160ce109e7b8a9099dcc368dc2876

## Changes from published plan004

cap002 and chi002 replace cap001 and chi001 for the current demand only. Both001 files remain hash-pinned historical inputs and are not combined into the current repertoire.
Exactly two prose units changed: cap film_history_value and chi life_history_value. Source row IDs and raw provenance did not change.
Demand removed: 건숙. Missing repertoire removed: 숙. No new glyph demand was introduced.
Thus plan004 demand487 / missing268 / append529 becomes plan005 demand485 / missing267 / append528, leaving147 of675 cells. These are measured consequences of the supplied revisions, not font-driven wording changes.


Font SHA256: 2c709890595668f7bdb6df408420fda957dde0288e95b31a1cc17a2ab98b4b4f

SIMPLE font002 ABC SHA256: c6ad5b5450f1b49aba73ec159a6abec37ba672dd16cac69382f16deda97af590

All input hashes are checked before analysis and again before output. A changed draft stops generation; reviews may continue independently, but any revised wording needs a new pinned demand/layout run. Previously written plans001/002/004 and corrected report003 remain unchanged.

## Limits and next work

- This is a conditional engineering proposal for nine exact pinned draft files, not an adopted layout or reinsertion input.
- Current serialized font002 SIMPLE lacks 267 required Hangul. Missing characters never use fallback metrics or record zero.
- Potential missing-glyph metrics are exact under the pinned existing Galmuri11 transform, but no expanded font/texture was built.
- All nine profiles are covered: chi has 15 prose units; each of the other eight, including shao, has 13. Total 119.
- Source blank counts are chi=15, xui=14, others=13, total120. They remain in their original order, style and section positions.
- Raster boxes are source/diagnostic sample bounds, not pixel-exact GPU filtering or actual runtime screen-ink bounds.
- No UI, emulator, window, input, process inspection/control, font candidate, game INF, JAM, ISO or source reflow was performed.
- Wording, semantic, presentation, build-input eligibility and runtime decisions remain separate; no approval is granted.
- This demand concerns nine biographies plus preserved font002 supply only. The separately handled primary244/audit008 corpus is neither read nor merged here. No global primary-string denominator or approval count is changed.
- Any later independent-review change to a draft, font source/transform, source control, consumer or geometry requires affected demand and layout to be recomputed in a new version. Current input drift stops the script.
- Full quad/shadow vertical extents exceed the nominal row rectangle. Ink overlap, filtering, scrolling and final-row reachability need future runtime/presentation evidence.
- Existing atlas capacity is an arithmetic design budget, not a proven target maximum texture height, loading or residency limit.

Before any later font build, fix the selected wording and combined selected demand, derive deterministic glyph placement, preserve original character supply, validate the new ABC/texture independently and reassess affected UV/pixels. Separate runtime evidence must establish loading, residency, filtering, scrolling and last-row reachability.

Reproduce read-only: `python -B workspace/scripts/plan_biography_font_layout_005.py --verify`.
Independent check: `python -B tests/verify_biography_font_layout_plan_005.py`.
