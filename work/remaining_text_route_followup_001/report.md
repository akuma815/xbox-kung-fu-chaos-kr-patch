# Four combat-lock subtitle routes joined

## Result first

The four held unsuffixed LOCK_COMBAT_KILLS, LOCK_COMBAT_MOJO, LOCK_COMBAT_WOODEN_MAN and LOCK_COMBAT_POINTS drafts now have conditional source-to-subtitle routes. Their consumer is STYLE_SUBTITLE (index 3), FONT_SIMPLE, template FontScale 0.8, not the toggle value's ORNATE style and not a borrowed *_S reward route.

The missing edge was the descriptor returned by selector 0x15F290 being stored into the actual TOGGLE subtitle state. This closes the previous report's specific property-lookup-versus-localized-display uncertainty for these four keys. It does not close actual menu/input-state acceptance, runtime visibility, glyph supply, or final Korean layout.

Audit018 remains unchanged at 1,010 known / 22 unknown. Independent adoption of this evidence would give 1,014 known / 18 unknown conditional draft routes. The selected product text remains 1,010, and its original 105 held rows remain unmodified. Nothing was integrated into ISO012 or the separately active ISO013 build.

## Reconstructed baseline and bounded choice

Read the current STATUS, audit018/catalog017, the 1,010-selected/105-held inventory, unresolved_label_routes_001 and unknown_font_routes_017 before choosing this group. The held population is 22 drafted unknown routes, 14 persisted stage aliases, 1 unjoined Final Cut prefix, 33 empty English rows, 1 unfinished placeholder, 10 controller escapes, 10 numeric/punctuation entries, 4 controller letters and 10 P/CPU identifiers. These are not 105 missing Korean sentences.

The previous four generic headings/training captions still lack an upstream key producer. The team-name investigation already resolved the four short team labels but not the four full names. Rather than repeating those exact-key searches, this pass followed callers of the concrete combat-lock selector preserved in unknown_font_routes_017.

Baseline: original extracted XBE SHA256 ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635. Input hashes and exact source lines are in evidence.json. The source disc was not re-extracted or fully rehashed in this pass. ISO012 identity is inherited from the assignment, not a newly verified ISO hash.

## New chain

1. The English battledetails, battledetailsinitial and champdetails FES each bind an actual TOGGLE to gameproperty="COMBAT_RULE" and provide a SUBTITLE at verticalposition 0.82. Full exact FES bytes and hashes are captured. The battle screens also have a primary LOCK_DEMO gate; championship's combat toggle has no such explicit primary lock.
2. The inherited, byte-rechecked parser 0x1546CC resolves the named game property and stores its descriptor in TOGGLE+0x80. It searches manager 0x38D8FC, then 0x38D728. Constructor 0x153BF0 installs vtable 0x2E9A18. This pass does not claim all later property overrides are absent.
3. Selector 0x15F290 compares the descriptor's name at +0x0C to literal COMBAT_RULE, then uses its enum value index via descriptor+4, value+4. Exact jump-table indices are 0 -> KILLS, 3 -> MOJO, 4 -> POINTS, 7 -> WOODEN_MAN. Other indices in 0..7 and indices above7 return null in this selector. These are code indices, not a claim about what a user can select.
4. Each branch calls property lookup 0x113BA0 on [0x38D724] with the exact unsuffixed LOCK_COMBAT_* name. That lookup compares the string at descriptor+0x0C and returns the matching descriptor itself. Therefore a successful return already guarantees the descriptor's key spelling; it is not necessary to assume that an unrelated neighboring *_S record was returned.
5. Registration slices at 0x1004C6, 0x100554, 0x1005E2 and 0x100670 independently copy those exact unsuffixed names into descriptor+0x0C and bind descriptor+4 to owning object offsets +0x40, +0x41, +0x42 and +0x43. These bounded slices establish storage/binding, not the complete owner-lifetime or flag-writer population.
6. The newly traced callers are TOGGLE vtable+0x28 at 0x155270 and +0x2C at 0x155410. At 0x1553AB / 0x15554B they invoke the selector, store its return at the same TOGGLE+0x94, and, when nonnull, copy the byte addressed by descriptor+4 into TOGGLE+0x90. On null they clear +0x90. Both complete methods are captured, including their earlier gates/loops.
7. TOGGLE vtable+0x24 is 0x1560C0. If primary lock +0x88 is set it returns primary descriptor+0x0C. Otherwise, if the newly written value-lock flag +0x90 is set, it returns [TOGGLE+0x94]+0x0C. Thus the second branch returns one of the four exact unsuffixed keys. No suffix is appended.
8. The captured screen subtitle updater 0x14F6F0 includes selected/active widget virtual+0x24 calls followed by 0x140B50. At 0x140B92 the latter passes style3 to INF text factory 0x137FD0. The inherited factory/template/style-loader ranges are byte-rechecked. Original fontstyle.txt defines STYLE_SUBTITLE as FONT_SIMPLE, FontScale0.8, centered, middle-justified, Wonk true.

## Encoding and layout contract

The descriptor's +0x0C / 31-byte copy limit is for an ASCII resource key, not translated Korean display text. INF values remain UTF-16LE source text, resolved by the established text factory and interpreted by its existing code-to-glyph/control contract. This result does not authorize UTF-8 insertion, a new Hangul mapping, or applying the descriptor-name length as a Korean value limit.

The subtitle factory stores its created text at subtitle+0x24, supplies a layout rectangle with horizontal bounds 0..640 to 0x1375E0, and derives vertical bounds from subtitle geometry. The FES subtitle's verticalposition is0.82. These are consumer/geometry facts, not a claim that every draft fits one line or that 640 is a safe visual ink budget. The final position, Wonk/shadow extents, line breaks, Korean glyph allocation/residency and actual image clipping need the existing metric/build and runtime checks. No width was fabricated.

## Exact conditional limits

- The primary TOGGLE lock +0x88 must be false for the value-lock key to win; +0x90 must be nonzero.
- The two value-change methods also require +0x106 and include session virtual+0x44 eligibility logic. This pass captures those predicates but does not establish every initial/default state, interaction sequence or reachable enum value. The selected-widget subtitle path must actually run after the update.
- Exact property lookup is enough to establish the returned key identity; it does not prove current lock flags, all override behavior, session creation, font residency or normal-play visibility.
- Existing *_S reward routes remain distinct. Their font, reward-screen geometry and visibility cannot be copied to these unsuffixed messages.
- No other held key is newly resolved or declared unused, obsolete, non-text or out of scope.

## Verification and reproduction

From the project root:

    python -B work/remaining_text_route_followup_001/analyze.py --check
    python -B work/remaining_text_route_followup_001/verify.py

Both pass. The analyzer reproduces exact evidence.json, checks all13 input hashes unchanged, verifies source-line bytes, 12 new gap-free bounded instruction ranges, 10 inherited ranges, exact jump table and three vtable slots. The separately implemented byte verifier checks the receiver/descriptor/style handoff and rejects four changed-route fixtures (wrong receiver field, getter field, vtable target or style). This is not an independent agent/human review or runtime test.

Only work/remaining_text_route_followup_001 was written. No Korean prose, source, frozen evidence, audit/catalog, build manifest, font, game XBE, ISO, GUI/input, emulator, HDD, EEPROM, title video or external upload was changed. explore.py is an exploratory helper, not an evidence authority; analyze.py/evidence.json are the reproducible evidence.

## Smallest safe next step

Have an independent reviewer check the two TOGGLE methods, key-identity lookup, vtable dispatch and style3 connection. If accepted, add a new audit revision giving only these four entries conditional SIMPLE/STYLE_SUBTITLE routes. Then measure their unchanged drafts against that exact subtitle model and current font supply before selecting them in a later development build. Do not modify the currently frozen 1,010-text inputs or retrofit ISO012/013 claims. A later user-permitted runtime check should cover locked versus unlocked combat choices and primary LOCK_DEMO precedence in the exact subsequent artifact; no such check was started here.
