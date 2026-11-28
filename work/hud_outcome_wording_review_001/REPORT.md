# Independent HUD outcome wording review 001

No semantic defect identified in the 11 exact authored proposals covering 12 event identities. This is independent model review of working proposals, not human interpretation approval. No input or game asset was changed.

## Evidence inspected

All 11 individual full-resolution decoded original PNGs were viewed independently, including combined failure/reason graphics. Their visible inscriptions match the preserved transcriptions. The checker validates each PNG file and RGBA hash against the frozen texture evidence, each original native TXD struct and compressed pixel payload, and original XBE selection bytes and animation pointers. Source context verifier reproduced all 19 bounded code regions and source switch evidence. This establishes source binding, not Korean graphic rendering or runtime behavior.

Current worklist 017 agrees on 서든 데스 (COMBAT_RULE_SUDDEN_DEATH and IDS_SUDDEN_DEATH_TITLE), 통과 조건, 별 ... 받고, 목숨 and 물리쳐라. The Titanic and Sci-Fi instruction records provide comparison examples, not evidence that these generic HUD messages refer to those levels. No new terminology approval is inferred.

## Per-unit result

See review.json for all 11 unit-level roles, findings, wording, event identities and visual inspection records. The exact reviewed input is preserved in reviewed_baseline.json solely to bind review scope. All 11 remain working proposals pending human decisions.

- Shared PASS retains both event 12 and 13 with distinct animation pointers. Neither is an unconditional win label.
- Terminal success states can select qualification failure when grade is below 3; no numeric star requirement was inserted into the generic graphic wording.
- Door failure can be queued before a separate reason. Reason priority is lives, boss obligation, boss wins, then stars.
- THE END is selected on a failure-state route. 끝 deliberately remains neutral; no full-game victory, final chapter or game-over interpretation is established.
- The boss requirement prompt, failed unmet requirement and completed defeat notice remain separate. BOSS DEFEATED can coexist with qualification failure and cannot alone prove pass.
- Rating stars were not changed into pickup collectibles. SUDDEN DEATH adds no unproven gameplay mechanic.

## Reproduce and interpretation of checks

Run python -B work/hud_outcome_wording_review_001/verify.py from the project root. verification.txt records the successful run. Dependencies are the project's available Python, Pillow and Capstone used by the existing source verifier.

Eleven branch boundary cases, three completed-notice latch/terminal boundaries and twelve mutations passed. Mutations cover shared-event loss, failure polarity, winner reversal, requirement/completion swaps, invented level and whole-game meaning, fixed star count, pickup semantics, sudden-death mechanics and unsupported approval. Semantic mutation detection is exact reviewed-baseline drift detection, NOT an automatic Korean meaning classifier: even a harmless alternative requires renewed review. Source record/event mutations also fail independent source identity constraints. The bounded branch model is a transcription tied to verified code, not emulator execution; unsupported non-rated-success modes explicitly raise rather than inventing a result.

## Remaining decision and product limits

Human judgment is still needed for the exact proposals, including neutral 끝, conventional 서든 데스 and kill/defeat adaptation. This review does not decide high-impact interpretation for a human. Layout, glyph coverage, original effects and masks, texture replacement, language residency, timing, normal-play legibility and runtime are untested. No build selection, distribution eligibility or release claim is granted. No UI, foreground app, emulator, media playback, process inspection or input was used. Writes were confined to this newly created review directory.
