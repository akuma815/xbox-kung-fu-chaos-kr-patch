# Future runtime recipe, not executed

Status: NOT_RUN. This recipe grants no permission to operate a UI, modify saves/HDD/EEPROM, inject state, or launch xemu. No such action was taken. Bind any later authorized run to the exact ISO014 SHA256 in verification.json and record emulator/build, configuration, save provenance and image identity.

## Combat value-lock variants

1. Through normal authorized navigation, reach each applicable COMBAT_RULE toggle in battledetails, battledetailsinitial or champdetails. Record actual selected screen and option, not only a presumed menu route. Complete flag initialization/writer closure is still unknown; if an option cannot be reached, record BLOCKED/NOT_OBSERVED rather than successful coverage.
2. Establish primary lock +0x88 is zero, change eligibility +0x106 permits changes, and candidate acceptance (+0x7C/session virtual+0x44) allows the target option. These are observed diagnostic conditions, not instructions to edit memory. Reach a value-locked option (+0x90 nonzero, +0x94 descriptor matches the key).
3. Individually observe indices 0 KILLS, 3 MOJO, 4 POINTS, 7 WOODEN_MAN, where reachable. They must resolve to LOCK_COMBAT_KILLS, LOCK_COMBAT_MOJO, LOCK_COMBAT_POINTS and LOCK_COMBAT_WOODEN_MAN respectively. Compare subtitle text exactly against strings.inf.actual, including the named stage and integer 4. Observe both forward and reverse selection, selected-widget refresh, focus change, screen exit and re-entry.
4. Inspect actual SIMPLE style3/scale0.8 rendering for complete glyphs, Wonk/shadow/filter edges, clipping, line wrapping, vertical placement, neighboring UI overlap and clearing of the previous longer subtitle. ABC widths and the 0..640 rectangle are not fit approval. Capture the actual scene and evidence, not a synthetic screenshot.
5. On an eligible unlocked counterpart (+0x90 zero), verify no stale locked explanation persists and permitted interaction behaves normally. Do not assume a null descriptor or an unvisited selector value establishes this check.

## Separate LOCK_DEMO precedence case

6. In each battle FES variant carrying LOCK_DEMO, observe a naturally primary-locked state (+0x88 nonzero). The getter must choose the primary lock rather than the combat-specific value lock, and the change methods must not advance the locked toggle. Record which subtitle actually resolves; inability to obtain that state is NOT_RUN, not a precedence pass.
7. Re-enter a primary-unlocked, value-locked state and observe restoration of the applicable four combat-specific explanations. champdetails has no explicit LOCK_DEMO property in the reviewed FES; do not infer identical primary-lock setup there.

No route, normal-play availability, lock/unlock writer coverage, font residency, lifecycle, real layout, human wording approval or release readiness is established by this static recipe. Any contrary runtime finding reopens the associated source/style/selection proof. Wider cumulative014 boot/navigation/image/font regressions and distribution/application evidence remain separate required gates.
