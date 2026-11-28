# Required correction to combat/training context001

**The five-taunt miniseries source is IDS_INSTRUCT_VAR_NINJA_3, not IDS_INSTRUCT_VAR_LAM_3.**

The frozen context001 semantic question `taunt_threshold` and its MD contain the wrong citation. Bind this erratum JSON and hash prominently beside context001 in every new training review/package. The exact replacement question and full EN/FR/DE evidence are in erratum.json.

- NINJA_3: “You need FIVE Taunts for a Super Attack!” The first Super Attack kill wins.
- LAM_3: “You have 10 lives each!” and “Every KO is supercharged!!” It is the mountain duel, not the five-taunt source.
- Training still explicitly requires three successful taunts. Training58 wording needs no rewrite.

No authored Korean prose was changed. Frozen context001, its documents/scripts and the existing combat16 package remain unchanged. The16 package did not copy the incorrect taunt semantic question, but any later use of its context001 link for training must include this correction.

Downstream code can import build_erratum.py and call load_corrected_context(). This applies exactly one question replacement, adds the missing NINJA_3 source record in source order, and rejects the old citation. LAM_3 remains as a negative contrast. The corrected view has200 context keys; requested scope138 and next-candidate count58 are unchanged.

Reproduce: python -B work/combat_training_context_erratum_001/build_erratum.py --check

Tests: python -B work/combat_training_context_erratum_001/test_erratum.py

Default reads and validates only. --write creates absent outputs; --check requires exact bytes. No UI, process, emulator, input, canonical, font or ISO changes.
