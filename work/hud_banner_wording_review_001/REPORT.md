# HUD banner wording review 001

Ten independent per-unit reviews completed. No clear mistranslation found. All five movie-grade wordings match catalog016 working terms. Tone and joke accessibility remain human choices, not agent approval.

## hud_lights (enum 0)

LIGHTS → 조명!

First film-set cue. The Korean names lighting as a shouted set call; it does not turn this into a settings instruction. Fits the subsequent camera/action rhythm. No clear semantic defect. Human voice approval remains open. No alternate wording is necessary to resolve meaning.

## hud_camera (enum 1)

CAMERA → 카메라!

Second film-set cue. The familiar Korean loanword retains the camera call rather than a camera-menu setting. No clear semantic defect. Human voice approval remains open. No alternate wording is necessary to resolve meaning.

## hud_action (enum 2)

ACTION → 액션!

Third cue starts the action in the film-set idiom. Korean loanword preserves this convention and avoids confusing it with the separately consumed ATTACK label. No clear semantic defect. Human voice approval remains open. Do not replace it with a physical attack command.

## hud_cut (enum 3)

CUT → 컷!

The concise Korean film-set stop call preserves CUT. Source enum3 is separate from wrap enum4. Nothing in the proposal claims a cutting attack or a successful result. No clear semantic defect. Human voice approval remains open. Do not generalize this cue to success/failure wording.

## hud_that_a_wrap (enum 4)

THAT'S A WRAP → 촬영 끝!

The proposed filming-complete call conveys the wrap idiom and remains distinct from CUT. It does not explicitly assert completion of the entire game. The static dispatcher has several enum4 branches; the wording does not depend on inventing their unresolved scene names. No clear semantic defect. Human voice approval remains open. Keep the filming reference rather than an unqualified all-content completion claim.

## hud_colossal_hit (enum 15)

COLOSSAL HIT → 초대박

The superlative colloquial expression conveys exceptional success and stands above the sleeper-hit grade. It does not literally mention a film, but the established movie-rating group supplies that referent. No clear semantic defect; slang intensity is a human voice choice. Human may retain the compact colloquial tone or request a more explicitly cinematic tone; no replacement adopted.

## hud_sleeper_hit (enum 16)

SLEEPER HIT → 뜻밖의 흥행작

Unexpected hit film is a faithful reading of SLEEPER HIT. The Korean explicitly supplies the film-work noun and preserves surprise rather than interpreting sleeper literally. The term need not promise a late growth curve in this short rating label. No clear semantic defect; consistent with the existing working grade term. No alternate wording is necessary to resolve meaning.

## hud_breakeven (enum 17)

BREAK-EVEN → 본전

Recouping the stake conveys BREAK-EVEN economically in a colloquial movie-success scale. It is not a tied fight, a neutral combat result, or a profit claim. No clear semantic defect; consistent with the existing working grade term. More formal financial terminology would be a voice choice, not a required correction.

## hud_turkey (enum 18)

TURKEY → 망작

Failed/bad film is the intended idiomatic TURKEY rather than the bird or country. The Korean is strongly negative, consistent with this low movie grade. It does not independently establish numeric rank; the source mapping does. No clear semantic defect; consistent with the existing working grade term. Do not soften or reorder this grade merely because another low grade sounds less negative in isolation.

## hud_straight_to_video (enum 19)

STRAIGHT-TO-VIDEO → 비디오 직행

Direct-to-video preserves the period distribution joke: bypassing theatrical release for home video. It avoids modern streaming terminology and a literal movement instruction. Some present-day readers may not infer why this is the lowest grade from the phrase alone. No clear mistranslation; joke accessibility is a human presentation/wording consideration, not automatic approval. Human may retain the period shorthand or ask for clearer theatrical-bypass meaning; no replacement adopted.

## Limits

- Wording-only independent agent review, not human approval or release eligibility.
- No edits to proposals, catalog, source images, game files, archives, or existing reports. Only this isolated review directory was written. No UI, input, window, emulator, or runtime actions.
- All ten original-sized images were viewed individually. No text masks, protected-pixel boundaries, font choice, line breaks, or Korean pixel/layout fit were evaluated.
- Static enum/dispatch bindings do not prove locale loading, residency, final rendering, timing, or normal-play route coverage.
- Grades are mapped from the preserved film_stars1_5 dispatch, not invented from texture order. The grade helper can also return zero; this review does not assign a movie-grade banner to zero. Other dispatch branches are not claimed universally identical.
- Remaining HUD/feedback labels and unresolved producers stay unresolved, not excluded. No extension to all HUD wording or every outcome scene.
- The five punctuation additions are proposed Korean voice, not source punctuation or approved style.
- All five catalog terms are existing unapproved working drafts; consistency is not approval.
