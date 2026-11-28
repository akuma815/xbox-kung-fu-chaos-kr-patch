# Independent combat-lock route and unchanged-draft review

## Decision
Accept the four joins as conditional static SIMPLE/STYLE_SUBTITLE routes. The additive proposed_audit_delta.json records 1,014 known / 18 unknown; it is not an overwrite of audit018 or a development selection. Actual selected text stays 1,010, held text stays 105. Runtime NOT_RUN. Human wording/layout approval not received. No release claim.

## Independent work and exact route
The reviewer read the proposed analysis but did not execute or import its analyzer/verifier. review.py independently maps XBE sections, decodes 12 bounded ranges directly from the immutable source with Capstone, checks the decoded receiver/key/style operands, and checks every range against the XBE read directly from persisted ISO013. Ten inherited parser/factory/style ranges are freshly decoded and byte-compared against both XBEs. Actual XDVDFS directory records verify the persisted XBE/global slice locations; a separate parser reads the persisted JAM table and ABC metrics. This is independent static review, not independent normal-play observation. Full ISO013 integrity and whole-image hash verification belong to the separate013 review; only relevant persisted slices are verified here.

- Constructor 0x153C12 installs TOGGLE vtable0x2E9A18. Property parser 0x1546DE–0x154701 searches managers0x38D8FC then0x38D728 and saves the returned descriptor in receiver+0x80.
- Registration0xFE6FC binds COMBAT_RULE to owner+0x38. Selector0x15F290 compares descriptor+0x0C with COMBAT_RULE; descriptor+4 points to value whose+4 is the index. Jump table0x15F310 maps0→KILLS,3→MOJO,4→POINTS,7→WOODEN_MAN. Others return null. These are code indices, not observed selectable states.
- Property lookup0x113BA0 compares exact null-terminated descriptor+0x0C and returns the descriptor at0x113BFE. Literal addresses KILLS0x2F6248, MOJO0x2F6234, WOODEN_MAN0x2F621C, POINTS0x2F6208 contain unsuffixed names. No *_S suffix is synthesized.
- Registration0x1004C6/0x100554/0x1005E2/0x100670 copies those names to descriptor+0x0C and stores owner+0x40/+0x41/+0x42/+0x43 at descriptor+4. The31-byte bounded name copy concerns ASCII keys only.
- Forward/reverse methods0x155270/0x155410 preserve their receiver in ESI. Calls0x1553AB/0x15554B obtain the descriptor, store it into that receiver+0x94, and copy the byte pointed to by descriptor+4 into receiver+0x90. Null clears the flag. Vtable+0x28/+0x2C point to these exact methods.
- Vtable+0x24→0x1560C0 prioritizes primary lock+0x88. Only otherwise does nonzero+0x90 return [receiver+0x94]+0x0C. Thus lock status controls which key is returned. Other fallback subtitle cases remain separate.
- Screen0x14F6F0 branches invoke widget virtual+0x24 at0x14F75B/0x14F77B/0x14F7C1 and then0x140B50. At0x140B92 push3 selects subtitle style for factory0x137FD0. Geometry at0x140BC8/0x140BD0 supplies horizontal0..640 to0x1375E0.
- Source FES battledetails, battledetailsinitial and champdetails bind a TOGGLE to COMBAT_RULE and include SUBTITLE at y0.82,x0.5. Both battle variants specify LOCK_DEMO; championship has no explicit primary lock there. STYLE_SUBTITLE is SIMPLE, scale0.8, centered/middle, Wonk true, shadow alpha170, line spacing1.0.

## State and encoding limits
Primary+0x88 must be zero and value-lock+0x90 nonzero. Both change methods early-exit when primary lock is set or+0x106 is zero; their+0x7C check and session virtual+0x44 loops filter candidate values. This does not establish initial/default update, complete flag writers, every accepted input sequence, lifecycle, or that the subtitle updater runs in the required selected-widget state. Later property/style overrides and font residency remain unclosed.

ASCII resource-key capacity is not Korean display capacity. Display values use the established INF UTF-16LE/code-to-glyph path. Each reviewed draft is one nonblank authored row, contains no backslash controls/variables/controller tokens, and retains exactly one integer4. Curly quotes are ordinary glyphs. No token reorder, new input instruction, or normalization was made.

## Exact unchanged wording and measurements
Draft package work/remaining_rewards_package_001/draft.json, authored source workspace/text/translation/remaining_rewards_authored_002.json. All wording IDs have prefix remaining-rewards-draft-001:. Source identities/line hashes/offsets, complete bindings and metrics are in review.json.

### global_en:LOCK_COMBAT_KILLS

Wording ID: remaining-rewards-draft-001:global_en:LOCK_COMBAT_KILLS

English: Get 4 Stars On Legend Of The Drunken Bastards To Unlock

Korean: ‘어느 주정뱅이의 전설’에서 별 4개를 획득하면 해제

Source record index 30; INF byte offset 4278, length 158; line SHA256 afe01aa6aa292c739283d434b15e859ccf409d01157e40e689c3354e5115a450.

Current013 SIMPLE width 355.2000; original English/original SIMPLE width 447.2000; missing current glyphs: none.

### global_en:LOCK_COMBAT_MOJO

Wording ID: remaining-rewards-draft-001:global_en:LOCK_COMBAT_MOJO

English: Get 4 Stars On The Good, The Bad, And The Ugly Princess To Unlock

Korean: ‘좋은 것과 나쁜 것, 그리고 못생긴 공주’에서 별 4개를 획득하면 해제

Source record index 31; INF byte offset 4436, length 176; line SHA256 be329af1dbca3063432d3d085868f6f1ed25bab67b67b87a0657f09f34792b28.

Current013 SIMPLE width 465.6000; original English/original SIMPLE width 520.0000; missing current glyphs: none.

### global_en:LOCK_COMBAT_WOODEN_MAN

Wording ID: remaining-rewards-draft-001:global_en:LOCK_COMBAT_WOODEN_MAN

English: Get 4 Stars On Night Of The Living Fog To Unlock

Korean: ‘안개 짙은 밤의 결투’에서 별 4개를 획득하면 해제

Source record index 32; INF byte offset 4612, length 154; line SHA256 65b30e34b4fe04d7210c61d4a848fa1220ca577244845887a87e179af72bb45d.

Current013 SIMPLE width 345.6000; original English/original SIMPLE width 378.4000; missing current glyphs: none.

### global_en:LOCK_COMBAT_POINTS

Wording ID: remaining-rewards-draft-001:global_en:LOCK_COMBAT_POINTS

English: Get 4 Stars On Gigantic Crack To Unlock

Korean: ‘타이타닉’에서 별 4개를 획득하면 해제

Source record index 33; INF byte offset 4766, length 128; line SHA256 10e9c810c9a9f394ab465fe185b588ccf3a413a52edf2a63e8d6566ad5c4c612.

Current013 SIMPLE width 273.6000; original English/original SIMPLE width 307.2000; missing current glyphs: none.

Each sentence retains obtaining four stars, the specific stage, and unlocking the currently selected option. None invents an all-stage condition or Ninja Challenge requirement. Stage titles match current catalog bindings TIT_KUNGFU_MAIN_TITLE, TIT_FOREST_MAIN_TITLE, TIT_ADVENTURE_MAIN_TITLE and TIT_TITANIC_MAIN_TITLE/IDS_TITANIC_MAIN_TITLE respectively. The title adaptations are existing development decisions, not newly approved literal translations: especially Gigantic Crack→타이타닉. No bulk or individual prose rewriting is warranted by this route review. Existing ledger exact_numeric_correspondence=false is not changed; the direct source/draft digit check here independently establishes [4] on both sides.

## Font/layout result and next action
Persisted013 SIMPLE has998 records and ORNATE612, each including U+C99D. All four Korean repertoires are present in current SIMPLE; none uses 증, so this013 addition is not what enables them. Original SIMPLE lacks their Hangul; no fallback width is reported for Korean against original font. ORNATE is checked for artifact identity/count but is not their consumer font.

ABC left+advance at float32 scale0.8 gives Korean355.2/465.6/345.6/273.6 versus English447.2/520.0/378.4/307.2. Each unchanged draft is narrower than its full English source under the applicable family baseline. No missing glyph or demonstrated clipping defect was found. This is not a fit pass:640 is the layout rectangle, not a proven safe ink budget, and Wonk, shadow, filtering, wrapping, vertical bounds and composed-screen overlap remain runtime/layout checks. The existing audit's23-unit SIMPLE header model gives nominal single-row18.4, not verified screen occupancy.

Safe next step: retain this additive proposal; explicitly select these exact four wording IDs only in a later source-first development build and enforce this conditional style/glyph contract there. Do not retrofit013. A subsequent user-permitted runtime pass must test locked versus unlocked options, both change directions, subtitle refresh and LOCK_DEMO precedence in the exact new artifact. If runtime is unavailable, retain NOT_RUN rather than infer normal-play visibility.

## Verification and preservation
Run python -B work/combat_lock_route_review_001/review.py --check. PASS:26 unchanged input pins,12 independently decoded new ranges,10 decoded inherited ranges, persisted XBE/global/ABC comparison, four complete source/draft bindings and glyph measurements. Only this new review directory was written. No unknown_font_routes_017, audit018, current authored source, frozen selected1010, ISO/product input,013 artifact, GUI, emulator, input, HDD, EEPROM, title movie or external upload changed.

Source XBE SHA256: ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635

Persisted013 XBE SHA256: 1cea620c68836001d3d193f41085fc6ba8186cd2cd7852a9ccf585b11442f4ce

Persisted simple ABC SHA256: f0f78229cbc5262efae1459246716aeddc8a0aae69f929318bb597d4eb6a8941

Persisted ornate ABC SHA256: 4cda83bcfd45527da4c28c1a16c4b07611e9f2a2e4d1c76fe0e6428dc4ae005b

