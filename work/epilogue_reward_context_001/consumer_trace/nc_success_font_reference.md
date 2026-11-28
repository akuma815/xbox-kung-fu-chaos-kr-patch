# Four NC success strings: exact font-route reference

Auxiliary source-only evidence for the current668 font audit. No epilogue scope expansion and no changes to frozen v001/v002 files.

Original XBE SHA-256: ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635.

- LOCK_TRAINING_COMBO1_NC_S: reward92, record0x35E958, success pointer at0x35E968. Producer0x15FC00 loads92, level10 dispatch branch.
- LOCK_TRAINING_COMBO2_NC_S: reward93, record0x35E96C, success pointer at0x35E97C. Producer0x15FDFA loads93, level2/scene2 branch.
- LOCK_TRAINING_FAST_COUNTER_NC_S: reward94, record0x35E980, success pointer at0x35E990. Producer0x15FD24 loads94, level1/scene2 branch.
- LOCK_TRAINING_TAUNT_NC_S: reward95, record0x35E994, success pointer at0x35E9A4. Producer0x15FC4E loads95, level0/scene2 branch.

Each success pointer is field+16 of its exact20-byte record at0x35E228+20*index. All four category fields are0; their large title at+8 is a different key and different style. The JSON preserves every record byte, target key bytes, source INF row, actual producer instructions and dispatch table.

The inspected caller0x165BDE requires rating>=3 before calling0x15FBE0. Scene2 is explicit in the three level0..2 branches; level10 has no scene test in its branch.0x15F260 additionally checks still-locked byte[manager+0x28+index]. If nonzero it enqueues unlockgeneric.fes and the reward index through0x15F190/0x15F1F0. Gameplay display names for these raw coordinates and difficulty-specific scoring thresholds are not inferred from key suffixes.

Accepted consumer: unlock initializer0x1452F0 pops that queued index, stores+0x7C and clears its status byte. Getter0x145FC0 indexes0x35E238+20*object(+0x7C), returning the exact *_NC_S pointer. Vtable0x2EC428 slot+0x24 points to that getter. SCREEN subtitle dispatch calls virtual+0x24 then0x140B50. The subtitle factory pushes style3 at0x140B92 and calls0x137FD0 at0x140B9B. Source STYLE_SUBTITLE uses FONT_SIMPLE, scale0.8, LineSpacing1.0. unlockgeneric.fes supplies SUBTITLE at(.5,.82). Thus all four success strings require SIMPLE coverage, not the ORNATE large-title font.

This is a conditional static route. Valid entered state, resident lookup/style/font and allocation success are required. Other producers, aliases, overrides and duplicates before queue consumption are not exhaustively excluded. Full font asset reachability, current668 glyph demand and rendered layout belong to the sibling font audit. No UI/emulator/input/process action or runtime claim.

Reproduce from the project root:
python -B work/epilogue_reward_context_001/consumer_trace/generate_nc_success_font_reference.py --check

PASS: exact regeneration, pinned original XBE, all4 joins and13 gap-free bounded code ranges. JSON SHA-256:397c32fc38566e443cc1a9d1464f77c6f05d886c3d897c71403eab7b3cd2d845.
