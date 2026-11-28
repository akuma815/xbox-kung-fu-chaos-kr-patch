# Life/bonus HUD font feasibility 001

## Result

20 primary candidates cover all 10 fixed authored phrases in Galmuri11 Bold and GamjaFlower. Six separate EXPERIMENTAL candidates cover the root-authored drafts `목숨`, `목숨 +1!`, and `체력 회복!`. All 26 fit the individually calculated source-envelope masks, with at least one pixel of effect margin. No wider mask was needed. None is selected or adopted. No native, TXD, JAM, executable, ISO, installed artwork, UI, process, live HDD or EEPROM was changed. Only this directory was written.

The exact source-authored phrases, spaces and punctuation are copied from the two pinned workspace translation files. The historical `라이프 업!` proposal is unchanged and recorded in verification.json. The experimental labels are additional proposals, not replacements in that ledger and not claims that a code split exists. The two LIFE UP alternatives only establish fitting in the existing 128x32 geometry. A branch-aware native/handle lifecycle design remains necessary before they could serve different effects.

## Visual inspection and typography

All 12 English originals were individually viewed at native size before authoring. They contain standalone lettering and its integral effects on transparency: green additions, red reductions/no-extra, gold bonus, cream last/lives and white-purple LIFE UP. New font masks provide every Korean letter; no original English letterform was reused to construct a syllable. The source's angular brush silhouette is not reproduced by these fonts.

Start with comparison_native.png, then the per-item diagnostics. The native board includes all 13 phrases. Last-life, +1, no-extra, both LIFE UP branch drafts and numeric composition boards were inspected at their diagnostic sizes. Galmuri retains more regular compact counters and punctuation. Gamja has a rounder handwritten impression, with softer small internal marks. Both are plausible review candidates, not final human art approvals. Half-size stress views are noticeably small; a source-mask fit is not a gameplay readability pass.

Galmuri uses 48px for 64px-high banners and 24px for most 32px-high assets. `체력 회복!` requires 23px with the selected 1px outline/shadow; the rejected 24px fit is retained in the report. Gamja uses 60..62px for 64px assets and 27..32px for 32px assets, with 4x rasterization, BOX reduction and 1px fill reinforcement. No horizontal condensation, added line break, rewritten phrase or visible-ink crop was used. Short labels remain short rather than being stretched to source width. Each fit trial and full effect bounding box is in verification.json.

## Actual consumer distinctions

Known banner27 descriptors for +1/+2/no-extra/-1/-2 are 256x32. Their diagnostic boards show native512x64, descriptor256x32 and half-base128x16 stress sizes. The last is not claimed to be a global visible minimum. Bonus/+3/+4/+5 have UNKNOWN consumers and only native/75%/50% native stress diagnostics; no banner size or trigger is assigned to them.

The LIFE UP descriptor is128x32. That is shown separately from an explicitly non-consumer half-native stress sample. Its final projected/animated size and positive visible minimum are not established here.

Numeric LIVES and LAST LIFE do NOT share a popup style. Source slices freshly read from the pinned original XBE establish caller B at1985BD/1985BF pushes numeric style0, while198592 pushes LAST style2. Caller A196B94/196B96 also uses numeric0; its LAST branch pushes EBX=2, and forwarder196150 reorders arguments into the same pool. Pool17E3C0 passes the style through to17D8B0, which stores it at+140. The no-LF route clears line1 and selects the full text for line2 at+0xA4. Draw17E244..17E267 passes the unmodified+15C/+160 pair for line2; only the later first-line draw multiplies by0.8. The existing action native plan pins the shared update styles against current009.

Thus numeric style0 uses unit24 and a96x24 `l` rectangle. LAST style2 has duration5 and unit S=16+32*(1-t)^2: width8 yields384x48 at t0,192x24 at t.5, and130.56x16.32 at t.9 (rounded131x16 for PNG). These samples are full-alpha typography diagnostics, not equally visible gameplay frames. Source animation also changes alpha/tint; packed tint, final sampling, projection, blend and backgrounds are not simulated. In particular LAST's source packed color is not assumed to preserve the untinted cream candidate exactly. Do not transfer style2's endpoint to numeric lives or apply ordinary-action line1 reduction.

This corrects the tempting but false assumption that both life popups must share style2. All true final-screen readability/minimum claims remain open. Source slice bytes and readable disassembly are retained in popup_source_slices.json/.txt and rechecked by verify.py.

## Experimental numeric composition

Galmuri_EXPERIMENTAL_composition.png and Gamja_EXPERIMENTAL_composition.png compare proposed `l%d` against existing `%dl` using the new `목숨` graphic plus unchanged original digit/minus textures. The exact digit ordinal paths are pinned, not selected by ambiguous suffix names. Cases2,9,10,99,100,-1,-10,9999999,-999999 at units24/32/16 produce108 tests. Unit24 is the proven numeric style0 size;32/16 are stress sizes. Each uses source width4 for l, width1 for digits/minus,0.8 advance, and reverse draw submission. No space token is inserted. Rendering uses integer-rounded positions; it is not GPU subpixel emulation.

Both label-first and suffix variants have generous transparent gaps because the short Korean ink occupies less of its width4 rectangle. This is a visible layout tradeoff, not permission to shrink the source advance. No label-to-neighbor alpha overlap occurred in the modeled cases. The only32 aggregate alpha>=1 collision pixels are faint unchanged digit-to-digit edges at16px stress; none reaches alpha32. There are zero collisions at the actual24px unit scale. This does not prove the unconstrained signed input domain is safe: the eight-sprite capacity issue and differing guarded/formatted fields remain as documented in the source plan. Extreme over-capacity cases are not rendered or declared supported. The prefix stays UNSELECTED, conditional on code/consumer design and human wording/layout selection.

## Checks and reproduction

Run `python -B work/life_hud_font_001/render.py`, `python -B work/life_hud_font_001/compose_verify.py`, then `python -B work/life_hud_font_001/verify.py` from project root. The last command rechecks original XBE slices, reruns the renderer and composition checker, and compares122 output files byte-for-byte. repeat_test.json records the complete repeat.

verification.json pins all source PNGs, authored text inputs, plans, fonts, renderer, software versions and output hashes. Both fonts' exact name/version/license metadata and character cmap entries are retained; embedded OFL notices are copied locally. Every required non-space character has a cmap entry and nonempty raster. Every full UTF-8 phrase is hashed without normalizing spaces or punctuation.

All26 glyph layers have zero alpha spill outside their proposed masks; composites preserve every outside RGBA byte, including hidden RGB. Clean reference hashes match the source preparation packet exactly. Hidden-RGB mutation controls demonstrate that the checker detects otherwise invisible outside changes. Every glyph/mask is rendered twice, and the whole run also repeats exactly. All mask bounds are inherited4x4 block-aligned proposals, not new product adoption decisions.

This packet does not BC3-encode any candidate. Retained-block source no-op evidence belongs to the pinned native plan; it is not lossy-encoding quality evidence. Human wording/art/mask selection, BC3 decoded comparison, branch-specific LIFE UP resource lifecycle, source/current runtime residency, final display and distribution eligibility remain NOT_DONE. No access denial or operational blocker occurred.
