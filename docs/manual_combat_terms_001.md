# Korean manual combat evidence 001

## Result

Read-only documentary evidence only. No translated wording, current terminology, source, build, emulator, UI, window, input, or running-process state was changed. New project outputs are this report and `work/analysis/manual_combat_terms_001.json`. The JSON contains exact printed excerpts, 31 intact target source records, seven rendered-page SHA-256 hashes, and 23 combo recipes.

- Taunt is contextually associated with **조롱하기** (printed pp.14, 20-21).
- Super Attack is contextually associated with **필살기** (pp.14, 20-21), specifically the attack enabled by three successful taunts / three stars and both triggers. This must not be conflated with Heavy Attack, which is **헤비 어택** (pp.14-15).
- Spin Attack is contextually associated with **스핀 어택** (pp.14-15).
- Trip / Grab / Throw is contextually associated with **넘어뜨리기/잡기/던지기** (pp.14-15); p.17 has **넘어뜨리기 콤보**. The manual does not print a separate English/Korean pair for the exact phrase “Trip Attack.”
- Block is contextually associated with **방어** (pp.14, 18), within the **방어 기술** section. Optional **자동 방어** is also described.
- Combo headings use **콤보**. The printed basic types are **폭렬 콤보**, **속사 콤보**, **넘어뜨리기 콤보**, and **연타 콤보** (pp.16-17).

These are Korean words attested in the manual with action contexts matching target English strings. They are **not printed English/Korean bilingual pairs**. The English action labels come from the project's preserved source records. An incidental true bilingual pair is Game Options / 게임 옵션 on p.18.

## KO remains unresolved

The immediate target is `global_en:IDS_INSTRUCT_VAR_LAM_3`:

- “You have 10 lives each!”
- “Every KO is supercharged!!”

No direct KO / K.O. / Knock Out Korean label was found in the inspected combat/control/gameplay pages 14-26. Printed p.14 says:

“쓰러진 캐릭터를 빨리 일어서게 하려면 왼쪽 엄지스틱을 흔들면서 단추를 연타합니다.”

That recovery context resembles `IDS_TRAIN_FIGHT_SUB` (“When Knocked Out, Press Buttons To Get Up Quicker!”), but it is not a named KO label and does not settle the immediate modifier “supercharged.” Do not infer that KO means 필살기, death, trip, or one universally equivalent state. No replacement wording was drafted.

## Four means total action groups in the printed recipes

Printed p.26 labels recipe groups **2연타 콤보**, **3연타 콤보**, and **4연타 콤보**. Every displayed recipe has exactly the named number of comma-separated action groups:

- 2연타 example: Y, X+A.
- 3연타 example: X, Y, X+A.
- 4연타 example: X, X, Y, X+A.

A chord such as X+A is one action group, not two successive moves. The initial action is included in the count. The four basic combo illustrations on pp.16-17 independently show three numbered frames (1, 2, 3) for three action groups.

This provides documentary support for **four total ordered moves**, not four follow-on moves after an uncounted opener and not a proven count of successful hit events. The printed label 연타 is retained as evidence, not used to claim collision or damage-event counting.

Limits:

1. No inspected manual sentence explicitly states that the universal maximum is four.
2. A recipe does not prove that each action lands exactly one hit or that every attack must hit.
3. The exact target instruction `IDS_TRAIN_WOOD2_SUB14` (“The Maximum Combo Length Is Four!”) is not reproduced in the manual.
4. The manual's regional/revision equivalence to the project's binary is unproven.
5. `docs/combo_length_unit_001.md` still lacks the concrete target sequence-table length / applicable actor link. This manual evidence adds support for total-action counting, but does not close that technical gap.

The existing draft “콤보는 최대 네 번까지 이어진다!” was not changed or newly approved.

## Physical controls are separate evidence

The manual's default diagram prints X for attack, Y for fast attack/counter, B for trip/grab/throw, A for jump, right trigger for block, left trigger for taunt, and both triggers for 필살기. White button / X+A is 헤비 어택.

Preserve the diagram exactly: p.14 associates the black button with **스핀 또는 러닝 어택** and prints **Y+B 또는 A+B**. The separate p.15 prose specifies Y+B for spin and Y+B while running for running attack. Do not silently normalize or resolve this difference.

The target's action tokens remain separate: `\a`, `\f`, `\g`, `\j`, `\b`, `\t`, `\x`, `\h`, `\s`, and `\r`. Prior target consumer evidence establishes configuration-dependent mappings. These tokens must not be replaced by fixed physical button letters.

## Source and reproducibility

- Manual: [archival Korean Xbox manual reproduction](https://archive.org/details/Kung_Fu_Chaos_2003_Microsoft_KR).
- PDF SHA-256: `828a0cacca6eccb1fb07a803481f11ebd86516d102b70ddac52165821825307a`.
- Part number: X09-42043. Sixteen PDF spreads; printed pages 1-29 plus cover.
- Korean edition identity and limits are inherited from `work/analysis/deferred_character_names_001.json`. This is a third-party archival reproduction, not a publisher-hosted copy or a byte-exact target-revision match.
- The already present PDF remained in its existing temporary directory. No manual/game binary was copied into the project or uploaded.
- New images: installed `pdftoppm -f 9 -l 13 -scale-to 3000 -png <pdf> <temp>/combat`. Existing pp.24-27 renders were reused.
- Full relevant spreads were inspected using file image viewing, not a desktop application. The incomplete text layer was searched only as a supplementary check.
- JSON records each render's absolute temporary path, printed page numbers, rendering scale, and SHA-256. These are rendered PDF images, not runtime screenshots.

No terminology adoption, semantic approval, runtime verification, build eligibility, or distribution claim follows from this audit.
