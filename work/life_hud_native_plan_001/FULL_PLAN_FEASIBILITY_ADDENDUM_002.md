# Full native preparation and feasibility addendum 002

This adds to, and does not rewrite, REPORT.md or plan.json. Earlier statements that masks/no-op were not prepared describe the earlier packet. The following source preparation is now complete. No Korean artwork, clean-reference PNG, native texture, TXD, JAM, XBE or ISO has been written. Only analysis files in this directory were created.

## Native/source result
All12 English originals were individually opened and viewed at native size. They contain standalone angular lettering with integral highlights, dark shading and outlines on transparency, no observed independent ornament/background/icon. +1..+5 are green; no-extra and losses red; BONUS gold; LIVES/LAST LIFE cream; LIFE UP white with purple shading. Dark text pixels are not disposable background. Preserve quantity, sign and all source punctuation until an approved wording/layout decision replaces the whole text unit.

verify_native_addendum.py independently reparses original JAM names/member boundaries, TXD native names/headers, source ISO extents and extracted files. All36 same-name English/German/French source natives pass native -> TXD -> JAM retained-block no-op with zero changed bytes; all12 English current009 natives pass equivalent current native/TXD/JAM no-ops. Independent BC3 decoding equals Pillow and the existing PNGs exactly, maximum RGBA delta0. Twenty-four non-English variants were decoded and byte-verified, not individually visually reviewed. Original and current009 file extents differ; current native offsets come from parsing, not reusing original offsets.

This proves an unchanged retained-encoded-block repacking path, not that arbitrary lossy BC3 re-encoding reproduces source bytes. BC3 is4x4 row-major16-byte blocks, payload offset92; width*height bytes, one mip, no shared indexed palette. Preserve native header/name/metadata and outside-mask blocks including hidden transparent RGB. The already completed direct ISO008/009 group checks and59 source/current009 code pins remain in plan.json.

## Proposed masks and deterministic clean references
mask_clean_reference_addendum.json has exact alpha row runs, per-image source identity,24 alternative masks with explicit editable/protected native block indices and clean RGBA hashes. Bounds are half-open. Source envelope rounds the nonzero-alpha bounding box outward to4x4 blocks. Wider canvas is its union with[4,0,width-4,height], offering Korean room without changing native allocation or UVs. Neither alternative is adopted. Both erase all source ink in the in-memory clean reference; all outside RGBA remains exact. No new pixel asset was written. The reference is reproducible by zeroing RGBA inside the mask and retaining independently decoded source RGBA outside. This is justified by the individually observed text-only originals, not by an assumption that black equals empty.

Source-envelope rectangles:
- hud_1extra_life [64,0,460,64]
- hud_lifeup [8,0,124,32]
- hud_bonus [56,0,204,32]
- hud_2_extra_lives [32,0,480,64]
- hud_3_extra_lives, hud_4_extra_lives, hud_5_extra_lives: exact bounds in the additive JSON, independently calculated from each original, not inherited from +2.
- hud_lastlife [40,0,216,32]
- hud_2_less_lives [52,0,464,64]
- hud_no_extra_lives [0,0,508,64]
- hud_lives [24,0,112,32]
- hud_1_less_lives [72,0,444,64]

Wider standalone banner/feedback masks are storage-feasible without header/size changes but need typography and display checks. LIVES is compositional: advancing at0.8 of sprite width can overlap digit rectangles. Wider ink or order changes therefore need neighbor-aware layout rather than treating128x32 as isolated display capacity. Original ink width is not an automatic Korean limit. Original source rows reaching native top/bottom are exact decoded extents, not an ideal font cap height.

Unknown bonus/+3/+4/+5 consumers do not block their physical format, no-op or source-mask proof. They DO block claims of actual screen reachability and final presentation quality.

## LIFE UP branch-separated Korean labels: finite feasibility options
The user said observed displays mean 목숨. The retained authored 라이프 업! is a historical proposal, NOT an adopted response to that preference. No phrase has been silently selected. One shared hud_lifeup native currently serves two source effects:198AD0..198BE5 binds/activates the same feedback graphic BEFORE198B62 reads UseLongEnergyBar. Zero increments lives; nonzero restores normalized energy. Thus merely replacing hud_lifeup pixels cannot show different wording on those branches.

Option1: one label retaining a shared award-name meaning across both effects. Lowest implementation cost, no executable selection change, but requires explicit wording decision consistent with the user's intended 목숨 meaning. The existing proposal must not be treated as automatic approval.

Option2: separate life-gain and energy-recovery labels. This is technically plausible as a narrowly scoped branch-aware selection change because the precise discriminator and common producer are established in current009. Preserve effect mutations, statistic event, active flag, age and1-second duration; select the appropriate graphic using the same UseLongEnergyBar condition. Keep enum3 semantics if possible so priority logic is not altered. A second native with a unique verified name plus a distinct loaded texture/material pair is required; branch-aware selection alone cannot create pixels.

The smallest patch is NOT yet proved. Existing feedback object has7 texture handles at+14..+2C and7 material handles at+30..+48. Blindly adding enum7 would collide with adjacent fields/arrays and require changing allocation, loops and destruction. Avoid claiming an8th table entry is a harmless append. Possible designs are an independently managed extra handle pair, a proved object extension, or resolving the extra named native via an established loader/lifetime path. Each needs engineering evidence before choosing. Existing cached pair at+20/+3C is enum3; its normal binding must stay valid for the unchanged branch.

Missing proof for option2: complete reference impact of enum3/shared native, a safe hook site and relocation/ABI/register/stack/flags preservation, exact added-native lookup and name collision check, dictionary mounting/residency, extra handle allocation and release lifetime across level/locale transitions, failure handling when an asset is absent, exact immutable-source write boundaries/nonoverlap, source/energy branch regression and final display. The current code pins prove a usable discriminator, not available code space or a completed patch. Do not assume a spare enum, overwrite an unrelated native, or treat current009's unmodified producer as hook permission. No hook, executable or new native was built.

Finite next step if selected: design one enum3-preserving extra-native handle lifecycle and trace its load/release sites; reject it if lifetime/storage cannot be established. Then a scoped implementation can be assessed. No broader engine rewrite is established as necessary, and no claim that only one-native wording is possible is justified.

## LIVES reorder: original versus incremental risk
Both %dl NUL and l%d NUL are4 bytes. For any signed-int32 formatted value, they emit exactly the same byte/token count, preserve decimal digits/sign, and have the same total glyph width and centered extent. Neither adds a format argument, length, token type, required buffer size or capacity overflow threshold. The source's eight-sprite overflow risk for long values already exists; the reorder does not cause a longer output. The previous finite2..99 result remains valid as a conditional model, with no universal99 cap inferred.

Do not convert that equal-length fact into unrestricted memory-safety approval. Caller A has no100 cap; caller B guards actor+158C but formats the distinct shared field. The stack extents16/128 and13-byte worst output have been established for those source slices, while sprite capacity is8 and pre-write checking absent. For already-overflowing inputs, moving l changes which glyph descriptor is used at each slot, including out-of-bounds slots, so equivalent overflow count is not a proof of equivalent corruption effects.

Incremental risks specific to reorder/localization are: overlap/draw-order differences, Korean suffix/prefix grammar and sign placement, transparent margins and actual digit-label spacing, both callers and LAST LIFE transitions, and bounded-reference completeness. No automatic space is added. Both formats preserve token order within the digits. Global equal-behavior and buffer safety remain unproven until actual formatted-domain relations or a supported scope restriction are established. The prefix candidate remains unselected; preserving suffix order is also a wording/layout decision, not a demonstrated Korean solution.

## Verification and next action
Run python -B work/life_hud_native_plan_001/verify_native_addendum.py and verify_masks_addendum.py. Existing outputs are compared for exact reproducibility; no external source/native writes occur. Current stage is source/native plan PASS, masks proposed, wording/layout selection and runtime NOT_DONE. Parent can now choose wording/composition and an option for the shared LIFE UP constraint. Consumer tracing for the four unknown bonus assets can proceed independently of completed source preparation. No tool blocker or access denial occurred.
