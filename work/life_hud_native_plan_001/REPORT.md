# Life HUD native preparation plan 001

## Result
All 12 life/bonus native graphics remain byte-identical to original in both ISO008 and ISO009. Fresh direct reads verified both appended global groups, their TXDs, all12 native structs, and 59 source-code/descriptor records against the current009 embedded XBE. This is physical and static evidence, not runtime display verification. Current009 XBE SHA256: 1cea620c68836001d3d193f41085fc6ba8186cd2cd7852a9ccf585b11442f4ce. Full ISO hashing was not repeated.

User explicitly confirmed that the observed LIVES/LIFE UP displays mean lives (목숨). Do not reinterpret those observations as health. Separately, the original shared LIFE UP implementation demonstrably replenishes energy under UseLongEnergyBar. Preserve that distinction rather than changing either the user report or the source behavior.

Exact assets, ordinals, original/008/009 native offsets and hashes, geometry, source PNGs, consumer descriptors, and fixed authored Korean phrases are in plan.json. Proposals were copied verbatim from independent reviews, not rewritten or selected. No matching lives_label_order file exists in the searched project; the applicable exact packet is work/lives_prefix_composition_001.

## Full12 denominator and native geometry
- 128x32: hud_lives; hud_lifeup.
- 256x32: hud_lastlife; hud_bonus.
- 512x64: hud_1extra_life; hud_2_extra_lives; hud_3_extra_lives; hud_4_extra_lives; hud_5_extra_lives; hud_no_extra_lives; hud_1_less_lives; hud_2_less_lives.
All have platform5, xbox_format15 BC3/DXT5, alpha, one mip, 92-byte native prefix. Preserve names, dimensions, UV geometry, order, alignment, metadata and native struct lengths. hud_fail_lives is a separate failure banner, outside this requested full12 subset, not claimed translated or irrelevant.

## Source consumers and semantic boundaries
1. LIVES: graphic alphabet row15 token l, width4 height1; LAST LIFE row16 token L, width8 height1. Numeric format at VA2DCA78/file2CDDF8 is 25 64 6C 00 (%dl NUL). The sibling L string is at2DCA74; next string begins2DCA7C. No padding expansion is justified.
2. Caller A196B20..196BB1 decrements actor+158C and shared life record actor+1534, then uses unsigned shared-value >1 for formatting and ==1 for L. There is no100 cap. Forwarder196150 suppresses mode4.
3. Caller B198500..198846 has game/actor/mode exclusions; actor+158C signed2..99 gates numeric popup, but actual %d argument is the shared record actor+1534. Equality/bounds are unproven. Do not revive the old global99 cap claim.
4. Formatter208428 /20B08B emits signed int32 decimal. Worst-case output including l and NUL is13 bytes. Source stack extents128 and16 and split temporary16 cover that byte length. Graphic strings, however, allocate only8 sprites.16FBD0 has no pre-write capacity guard; >8 tokens overrun. The finite2..99 model is conditional, not a proof of legitimate field bounds.
5. Popup17E3C0 uses four slots;17D8B0 splits LF into two lines. Numeric lives has no LF, so its full composition is line2.16FBD0 binds first matching alphabet record;16FCA0 advances at0.8*scale*width and centers alignment1. Reverse draw submission plus overlapping sprite rectangles makes order a visual concern, even at equal total width.
6. LIFE UP feedback enum3 descriptor2D8344 (128x32).198AD0..198BE5 checks game virtual+108 and actor+158A, binds cached enum3 handles and activates duration1.0. At198B62, UseLongEnergyBar==0 increments actor/shared lives and statistic0x29; nonzero replenishes actor+11E0 with a clamp1.0. This is not an interchangeable lives/health noun across every use. The authored LIFE UP proposal remains untouched.
7. Extra-life outcome banners use table2D8030, loader16C700, event16CB70, geometry16D050 and animation16D1D0. Mode3 guarded grade4 -> enum23 (+1); grade5 ->22 (+2); grade3 ->24 (no bonus); grade2 ->25 (-1); grade0/1 ->26 (-2). Banner selection alone does not prove mutation. No-extra is not zero remaining lives.
8. hud_bonus and +3/+4/+5 retain source-expression proposals only. Their exact NUL names are absent in bounded original-XBE probes; dynamic/resource lookup is not excluded. Consumer/trigger/recipient remain unresolved. Do not borrow +1/+2 banner membership.
9. DONKEY shares198500 but is not a LAST LIFE synonym. Its sibling investigation owns recipient/trigger closure.

## Native preparation gates
No per-asset edit mask or adopted text-free clean reference exists in this plan. All source pixels are protected until those are explicitly prepared and reviewed. Source native identity in source/008/009 is verified; that is not a decode/re-encode no-op proof.

Before replacement, define each text/outline/shadow mask and freeze a reproducible clean reference. BC3 shares4x4 blocks: protect untouched blocks byte-for-byte, and establish decoded protected-pixel equivalence for touched blocks or obtain an explicit reviewed block policy. Do not silently enlarge the editable area to make compression pass. Require immutable-source no-op repacking and exact container invariants before any Korean insertion. Independently decode final native bytes and compare source/clean/reference/mask. Native dimensions alone are not evidence that Korean fits.

Storage -> lookup -> residency -> output is not complete: name lookup19E820 and sprite binding38950/387C0 are known, but chosen global-language mounting to resident dictionary remains open. Static current009 equality does not close it. Later representative runtime evidence must cover distinct alphabet, feedback and banner paths, source-language selection/cache lifetime, backgrounds, animation, one/two-digit boundary and last-life transition. Four unresolved bonus assets cannot be declared reachable by a representative banner sample.

## Unselected options and finite next step
A. Keep %dl and native geometry unchanged, and have the wording owner decide a natural Korean number-first suffix/composition. No such final phrase is selected here. This avoids an executable-order change but still requires typography/semantics review and retains pre-existing numeric-domain risk.
B. A label-first l%d composition changes exactly four bytes including unchanged NUL and preserves token count/width. It remains UNSELECTED and blocked for a global safety claim until both legitimate shared-field domains are established or a supported human scope decision is made. Do not patch it merely because2..99 modeled successfully.
C. A wider hook or additional token changes are not authorized or designed here and would require separate bounds/consumer/ABI design.

Next finite action: parent obtains the LIVES grammar/composition choice and reconciles the shared LIFE UP wording without overwriting existing proposals; prepare source-only mask/clean-reference/no-op specifications for the eight known consumer assets, while holding bonus/+3/+4/+5 for consumer tracing. No artwork, native texture, executable, ISO, cheat, emulator, process, input, live HDD or EEPROM writes were made. Only this directory was written. No access denial occurred.

Reproduce this packet: python -B work/life_hud_native_plan_001/build_plan.py. The script reads source/build files and rewrites only plan.json here.
