# Additive training/category clarification

This supplement preserves all finalized files. It supersedes the earlier unknown training-mode flag / unknown success-function identity and clarifies the scope of blockers. No Korean prose or source assets changed; no runtime/UI/process actions.

Reproduce: python -B work/remaining_reward_context_001/predicate_trace/generate_training_supplement.py --check

PASS: 128 training boundary cases. training_supplement.json SHA-256 9468616dd7065e13cb9a36219cf38e7a49cff40d5e2159ed0bff26b5ff050cd9. Whole original XBE pin remains ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635. Default/check read-only; write create-only.

## Training from Ninja Challenge is distinguished from standalone training

The exact frontend state tokens at 0x2EBAC4/0x2EBAB4 are TRAINING_FROM_CHALLENGE / STORY_TRY_AGAIN. Parser branches 0x14AF87..0x14B038 call 0x162290 / 0x162350. Those copy training state and set state byte+0x254 to1 at0x162341 /0x162416. The retry branch copies saved training mode+0x250 to active mode+8. Result/intro getters0x167650 and0x167670 use the flag to select storyresults.fes/storyinitial.fes, versus trainresultfail.fes/trainingintrocombat.fes. This closes the previous identity gap, without claiming all possible writers are enumerated.

Symbolic parser exact comparisons/stores0x1636F9..0x1638BF bind modes1 WOODEN_COMBO1,2 TAUNT,7 FAST_COUNTER,10 WOODEN_COMBO2. This was rechecked against source bytes, not merely inherited from the earlier report.

## Four exact grant routes

Normal entry accepts active rules success virtual call+0xCC OR state byte+0x255. It passes active mode+8 and challenge flag+0x254 to0x15F8F0. A nonzero challenge flag and an already-clear corresponding NC training lock are required for the individual level grant call. Target reward must still be locked for the helper to queue it.

- Mode1 WOODEN_COMBO1: training lock manager+0x84 clear -> reward2 LOCK_LEVEL_1_MAIN_S.
- Mode2 TAUNT: manager+0x87 clear -> reward3 LOCK_LEVEL_2_MAIN_S.
- Mode7 FAST_COUNTER: manager+0x86 clear -> reward22 LOCK_LEVEL_SURVIVAL2_S.
- Mode10 WOODEN_COMBO2: manager+0x85 clear -> reward5 LOCK_LEVEL_4_MAIN_S.

Training setup0x166730 -> factory thunk0x1668E0 -> factory0x161C80 is now joined to the success predicates:

- Combo modes1/10: rule10, constructor0x161AE0, vtable0x2E5B28, slot+0xCC ->0x161930. Signed rules dword+0x38 >= dword+0x34.
- Fast counter mode7: rule14, constructor0x1617D0, vtable0x2E5498, slot+0xCC ->0x1617B0. Signed rules dword+0x40 >= dword+0x3C.
- Taunt mode2: rule20, constructor0x1619B0, vtable0x2E69B8, slot+0xCC ->0x1619F0. Rules byte+0x48 nonzero.

Base constructor0x195750 sets active rules global0x38DA68 before the derived constructor installs its vtable. Exact tables, constructors and predicates are pinned in the supplement.

These are exact conditional predicates, not a new claim about how many player actions update each counter. All counter/flag writers, configured target overrides and the provenance of state+0x255 bypass remain outside this bounded trace. Do not invent star thresholds or fixed action counts from them.

## Notification versus grant scope

LOCK_GAME_VARIETY_S, reward1, is also presentation-pending on the inspected normal routes. Episode paths directly clear manager+0x29; the final NC path clears it at0x160177 before SPANKY/CAPTAIN whole-series grant calls. No individual grant candidate1 appears in the exhaustive NC dispatcher cases. Any ordinary episode grant opens the global miniseries category; it does not require every scene.

The same bounded presentation qualification applies to companion episode messages67/68/76/77/82/83. Their state unlock and literal source meaning are established, but these normal routes directly clear their statuses rather than separately queueing those texts. This is not proof the strings are globally unused.

Earlier wording that described rewards2/3/5/22 as blocked for prerequisite prose must not be read as blocking translation of their literal Go Play notifications. Their source text contains no prerequisite. Exact counter-event semantics remain a grant-context limitation only. Presentation/build-scope status is separate from translation-meaning eligibility.
