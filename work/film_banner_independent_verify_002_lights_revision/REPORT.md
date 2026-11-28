# Independent lights wording revision verification

PASS_INDEPENDENT_STATIC_CANDIDATE. Runtime NOT_RUN. User approval covers the exact replacement wording 라이트!, not overall artwork or gameplay quality.

## Identity
Candidate: work/film_banner_native_002_lights_revision/candidate_001.
TXD SHA256: 077885e5e2b54eefa7af271f9ffa71423e6a199290b2c85dc0cc32ee263ea524.
JAM SHA256: 38a67b1fa9da219b8632d5cf577602cc8a9821e812bf30c5146f71eab09b85fb.
Root selection SHA256: 744f3cfc4c72f45661e955f9624d9ecc605b010c6a9030d8dfe9205281b220e1.

## Gates
- Worklist 008 has exactly 67 entries. Only the lights entry changes; other 66 entries are identical to 007. Literal is 라이트!. Other four actual selected PNG paths and hashes equal the previous selection.
- Pinned Gamja Flower actual cmap includes 라, 이, 트 and !. Standalone reconstruction of the unchanged 1px rendering recipe, using the recorded size and position, exactly reproduces the selected new RGBA and mask twice. No producer renderer or validator imported for this claim. This is recipe verification with the same rasterizer, not independent font-engine agreement.
- Selected new glyph remains straight alpha and zero alpha outside the allowed envelope. Same palette, rim, highlight and shadow recipe, no horizontal rescaling or artificial slant. Independent exact final selected paths/hash/parent-manifest binding passes.
- Actual TXD/JAM parse, immutable source conditions and nonoverlap checks explain all 49,297 changed bytes in 3,530 planned BC3 block writes from the current ISO007-bound source. All other bytes remain exact. Every protected decoded RGBA pixel, including hidden RGB, remains identical. All final native PNG previews match independent BC3 decoding; Pillow agrees within one level. Clean references match.
- Full inverse reconstruction exactly restores baseline TXD d854a6f6fc4a1ab5ec442953b0fd30111208756aa98421d3dac4ff203f827ec9 and JAM 785fc82e09aa330107a692b35b8a5e2e66be9e67319d54f95683cd7b59f6afd8.
- Against historical native candidate001, exactly 5,089 bytes in 356 hud_lights allowed blocks differ. All other 72 native structures (including the other four cues and locked label/fonts), and every other TXD/JAM byte, remain identical.
- Eleven independent final-output negative controls reject header/protected/sibling/padding damage, truncation, tail, overlap, omitted writes and stale source. The old historical 조명! selection was separately supplied to the new producer entry point as a negative test subject; it fails the current artifact-manifest guard before any output creation. Old inputs are retained as history, not accepted latest wording.

## Visual inspection and measured loss
Viewed final_candidate_composites.png built independently from the actual final native blocks. Each triplet shows original, selected art and decoded candidate against black, dark gray and white. 라이트! is readable and uncut, consistent with 카메라! and 액션!; no original-letter residue or exterior spill is visible. Warm fill survives, with small edge/gradient losses. New lights visible-pixel mean absolute composite error is 3.64–3.91/255, P95 13.86–14.0, worst single-channel error 66.44; maximum alpha error 20. These values describe lossy BC3 and are not a human-approved acceptance threshold. Other four outputs and their previously documented compression losses are unchanged.

## Preserved limitations
Rounded font style remains unlike original angular brush lettering. Actual game background, animated scaling/lifetime, locale residency and final blend/tint are not observed. No runtime pass, whole-game release, distribution eligibility or overall user artwork acceptance is claimed. Earlier independent001 consumer/ISO007 binding and no-op evidence is inherited without repeating full ISO hashing or broad source inventory research.

Only this new verification directory was written. Prior independent001, originals, prior artwork/native candidates and producer artifacts were not changed. No UI, emulator, ISO creation/modification or transfer actions.

Evidence: glyphs.json; wording_and_stale_guard.json; final_candidate.json; revision.json; final_candidate_composites.png. Standalone verification sources reuse prior independent parser/BC3/checker code read-only by copying it into this new directory.
