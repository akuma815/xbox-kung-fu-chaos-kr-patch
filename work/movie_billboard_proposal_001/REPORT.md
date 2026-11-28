# Fictional movie billboard: bounded layout and protection assessment 001

## Result

Source identity is confirmed as sci_billboard3, asset89 ordinal12, scifi.level/scifi.txd member0. It is not the game title logo/video. All five authored strings remain exact, with their original binding IDs and punctuation in wording_bindings.json. No character was renamed and no other poster, crate or title-video asset was opened or modified.

A replacement poster PNG is deliberately NOT produced. Erasure of the complete title/tagline cannot yet pass the protected-art boundary. The sole new typography PNG, glyph_layout_study.png, is a blank-canvas geometry study, NOT a cleaned poster, proposed final artwork, comparison against an adopted clean background, or game replacement. Zero of five text blocks is complete. Human final art approval, product selection, native output, release eligibility and runtime verification remain false.

## Exact source/current014 evidence

Fresh complete ISO hashes: original 3056e92c978abe7a3473b1f4d2833f00437c689690c853487583d74f1c8680f2; current014 0be0e23a3783a11c7baa636680d16bee37fe45bca0017ab57d5f5892b18be307. The same indexed scifi.level header is present at the recorded extent in both. Original member SHA256 e6fe71856eaa82c9842684b3d4426c5e9e3a40e218a0259f3b30c7060ae0b16a. Current014 member SHA256 36c685f442bd454923b901dbef84434934f0b7ec6458e6bc6784d1f658f4b5cf is DIFFERENT. No whole-member or whole-container equivalence claim is made. Other member differences were not investigated.

Native STRUCT member offset266907, size43832, SHA256 9bc305f09b961aafea5477957e9d7dfbe570dbd3423b0bca7b609b09f2600993 is byte-identical across original/current014. It is Xbox platform5, format15, BC3/DXT5, 256x128, depth32, eight mips. The full mip chain exactly consumes the STRUCT after its 88-byte metadata and eight four-byte lengths. All decoded alpha values are255. Mip0 exactly matches the pinned previous review PNG's RGBA bytes.

source_identity.json records actual image/member/native hashes and each native/member/ISO byte extent, compression SHA256 and decoded RGBA SHA256. Nothing was repacked. Read-only hashing and native extraction do not establish a codec encode round trip.

## Actual visual review

The complete source was viewed at native256x128 and analytical nearest4x. Each of the eight original mip PNGs was separately viewed at native size, in addition to the analytical sheet. Mip1 (128x64) retains the title silhouette but small credits/tagline are weak; mip2 (64x32) cannot reliably support the small strings; mip3 and below are progressively color/shape summaries, not readable wording. No claim that Korean must or can remain fully readable at every mip. Actual runtime sampling and camera distance remain unknown.

The five source blocks are white director credit at top, yellow Lucy cast credit upper-left, yellow Chop cast credit upper-right, large angled yellow central film title, and yellow bottom tagline. Text itself includes dark edging/shadows. Protected art includes both portrait groups, clothing/props, bright silhouette contours, cloud/sky texture, full-bleed panel edges, and the red emblem near (177,95). The emblem is not transcribed or treated as replaceable prose. No independent game logo is identified here. There is no clean text layer or authentic underlying background in this flattened source.

protection_plan.json gives explicit half-open review rectangles. They are conservative quarantine regions, NOT pixel-exact text masks. protected_all_pixels.png is white everywhere and authorized_cleanup_empty.png black everywhere: zero cleanup currently authorized by this technical plan. review_quarantine_not_edit_mask.png highlights the five text-review envelopes only and must never be consumed as an erasure mask.

The central source title occupies an irregular diagonal envelope [66,8,174,113), crossing the rectangular extents of the left figure/clothing and right figure contour. A rectangle fill would erase known illustration. The bottom source tagline [42,111,215,125) directly overlays illustrated clothing and pale contours. Even color selection alone cannot separate the antialiased/compression fringe and dark title shadow from the underlying scene. At the red emblem, a title rectangle enlarged for cleanup would also destroy nontext art. The top credits do not visibly cross faces, but still sit on textured sky, not a flat replaceable color. These barriers are visual/provenance limits, not a tool access denial.

## Measured unchanged wording and layout

The verified binding prefix is graphics-env-001:. The following are measurements, not adopted design:

- billboard_director: 샤오 팅 감독 작품. One line, Jaemin4 font size7, actual ink48x8, bbox[105,1,153,9). Too small/thin for a final recommendation.
- billboard_lucy: 루시 캐논. One line, size12, ink45x11, bbox[24,13,69,24).
- billboard_chop: 촙 & 스틱스. One line, size10, ink47x11, bbox[190,13,237,24). The ampersand and surrounding spaces are retained.
- billboard_title: 제목도 / 줄거리도 / 없는 영화. Line joins with a single space reproduce the exact authored wording. Size20, three lines with2px gaps, union bbox[93,32,164,98). Complete text fits without horizontal distortion. This proves geometric feasibility only; the source title is broader, heavier, angled and irregular, whereas this font is upright and much thinner.
- billboard_tagline: 각본도 없다. 예산도 없다. 문제없다! One line, size12, ink164x12, bbox[46,113,210,125). Both periods, spaces and terminal exclamation remain exact. It fits geometrically but cannot be cleared from the source without solving illustrated-background protection.

Existing local Hangeuljaemin4-Regular.ttf SHA256 fed2b6070bf62daa9303dba313d9a257d367bd1b27311db15323b2d46b294fe6, Version4.000/Build20230525, was used at natural proportions with no shearing/stretching/outline/letterform invention. Every required character exists in cmap; complete strings rasterized nonempty and unclipped. Rights for static raster use are inherited from the pinned brush_font_options_001 official-source investigation, not newly fetched. That evidence specifically does not grant font-file redistribution or game font embedding. No font file is included. Bold RiaSans and Rix metadata were inspected locally but neither exposes an embedded license; they were not rendered or adopted in this task. Lack of embedded terms is not a declaration that those fonts are unusable.

## Finite next plan, ordered by impact

1. Prioritize ONLY the central title first. Keep the reviewed wording unchanged. Obtain/author an explicit pixel-level old-letter-and-halo segmentation from the exact mip0, excluding every visible portrait/contour/emblem pixel. This is a manual art-quality gate, not a yellow-threshold shortcut. If dark fringe and illustration cannot be separated reliably, stop and present that specific mask boundary.
2. A designer may propose a synthetic local cloud/dark title-bed reconstruction exclusively within that reviewed segmentation. Label unknown pixels as synthetic, never recovered. Freeze the exact cleanup PNG and mask as independent review inputs. Compare the complete image, not just the central text crop. An opaque rectangular plaque, moved portraits, or recreated missing body/clothing would change nontext art and requires an explicit human redesign decision, not routine cleanup.
3. Compare a heavier licensed local typeface or intentional font-derived title treatment against the measured three-line layout. The current thin Jaemin sample is insufficiently film-poster-like. No new fonts/services are required for the current report; license confirmation for another already-local family is the next font gate if chosen. No wording shortening is needed based on the present geometric measurement.
4. Only after title masking/cleanup is accepted, make one full native256x128 local proposal and source comparison. This is still not a product input. Seek exact human art approval, binding source, cleanup, font, wording and output hashes. Top credits can be a later separate synthetic-sky cleanup pass. Bottom tagline remains blocked until the clothing/contour question is resolved. Do not claim central-only progress as five-block completion.

## Exact per-mip and BC3 next gates

Mip levels0..7 have dimensions256x128,128x64,64x32,32x16,16x8,8x4,4x2,2x1 and byte lengths32768,8192,2048,512,128,32,16,16. All lengths are ceil(width/4)*ceil(height/4)*16, including the tiny mips. Native data offsets are92,32864,41060,43112,43628,43760,43796,43816, with final end43832. See source_identity.json for every exact hash/offset.

Before any native work, establish an unchanged exact-byte splice roundtrip for this native input and independently decode it. For an edited proof, keep every untouched BC3 block byte-identical, not merely visually similar. Project the accepted text/cleanup mask separately to each mip using a declared downsample filter/support. Expand write ownership to whole4x4 blocks; any such block that also contains protected art is a quality/protection gate, not permission to overwrite. Recompression changes can leak across a block even where the glyph mask is zero. Require decoded protected pixels to remain exact or stop for an explicit, tightly bounded human quality decision; a global lossy error threshold cannot silently waive this.

Author/downsample all eight intended mips under fixed color/alpha/filter rules, independently decode and inspect each. Keep alpha255, native metadata/name/format/dimensions/mip count/lengths and container/member geometry invariant unless a separately approved design proves otherwise. At tiny mips almost the whole texture may share blocks with protected art, so preserving exact pixels and changing text may be incompatible. This is unresolved and may require a deliberate scope/quality choice rather than automatic full-chain recompression. Do not reuse original English lower mips without clearly declaring that they can reappear through LOD.

Only after these static gates would later authorization permit a native candidate, product identity, source/cache/residency proof, and normal-play camera/LOD verification. Prior selected standard references (four in three scifi DFF members) remain inherited evidence. custom_material_refs_001 found zero additional custom slots for this name; this is not a negative reachability claim or a new whole-game material proof. No runtime test, cache change or UI/input activity occurred.

## Reproduce and boundaries

Run python work/movie_billboard_proposal_001/analyze_billboard.py from any directory, then finalize_report.py for quarantine masks and manifest. The analyzer writes only this folder, validates relevant pinned review/source files, reads the two frozen ISOs, asserts the exact target native bytes and outputs the analytical PNGs and metrics. Original and current member hashes intentionally remain distinct. Its first local execution failed because its initial filename inspect.py shadowed Python's standard module; it was renamed before successful execution. A subsequent assertion exposed the whole-member difference; native comparison then established the actual narrower equality. No protected file was written during these failed attempts.

input_pins_before/after are equal for the applicable authored/review evidence, population006 coverage/report and custom-material derived catalog/report. Separate excluded images in the old review pin list were not opened merely to rehash them. There was no title-video investigation, separate atlas editing, source/container/ISO write, product selection, installation/download/upload, xemu, foreground UI, live HDD or EEPROM access. No claim of authentic background recovery, finalized art, all-five completion or runtime visibility is made.
