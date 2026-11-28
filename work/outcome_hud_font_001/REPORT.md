# Outcome HUD font candidates 001

## Result

22 candidates completed for all 11 fixed phrases / 12 event identities. PASS → 통과 and BOSS DEFEATED → 보스를 물리쳤다!!! are green, failure/requirement labels red, THE END → 끝 gold. Source-snapped masks suffice for every candidate; no wider alternative was needed or adopted. All original assets and all 11 per-asset diagnostic sheets were individually viewed. No native/archive/ISO edits, UI, input, process query, live HDD or EEPROM access occurred. Only this directory was written.

Galmuri11 Bold is the stronger technical readability candidate, especially for long two-line failures and the reduced boss-completed notice. It is squared/pixel-like rather than the original angular brush lettering. GamjaFlower gives rounded handwritten rhythm and smaller horizontal footprint, but thinner irregular strokes lose definition sooner. This is a recommendation, not font/artwork adoption or human approval.

User observation relayed by parent: “boss defeated도 미번역됨” (Sentinel_6a7f87bf09d08191892d1c1c355be24c), characterized by parent as ISO008. This is an observation, not a captured scene or proof of exact locale. No wording change was made.

## Review first

- fe_pass_diagnostics.png: native/base 256×64,75%192×48,opening-half128×32. Both 통과 candidates remain recognizable on dark, gray and light. Galmuri effects121×61 fit the160×64 source envelope with19/1/20/2px margins. Gamja101×62 has29/1/30/1px margins.
- hud_boss_defeated_diagnostics.png: source512×64 is consumed at384×48, then diagnostic288×36 and192×24. Galmuri effects414×50 retain the phrase better; Gamja307×50 becomes noticeably small and thin at opening half. Dense 쳤 and punctuation still need compressed/native and gameplay review.
- hud_fail_must_kill_the_boss_diagnostics.png and hud_fail_must_smash_door_diagnostics.png: both lines fit without shortening. Galmuri is clearer at half scale. The dark lower gradient has less contrast on dark backgrounds, and Gamja’s smaller strokes are especially vulnerable after reduction. Neither restores the original individual bevel planes or sharp brush cuts.
- hud_defeat_boss_to_pass_diagnostics.png: Galmuri351×102 effects fit the narrower356×120 source envelope with2/9/3/9px margins; no silent wider-mask escape. This is the tightest horizontal fit.
- hud_the_end_diagnostics.png: 끝 is naturally50×50 Galmuri or39×50 Gamja. It is deliberately not stretched to the original239px ink width.

All11 sheets show native, consumer base,75% base and opening-half base, each on dark/gray/light with original/Galmuri/Gamja side by side at actual raster sizes. They are synthetic diagnostics, not gameplay. Straight-RGBA bilinear reduction approximates one sampling choice; actual GPU tint, blend, filtering, compression and scene background are unproven. Full alpha isolates contrast. Opening half corresponds to t=0.2 under the verified opening formula; zero-alpha start is not treated as a readability gate.

## Fixed layout

Raw text, UTF-8 hashes and actual newline-bearing layout are recorded separately in verification.json. Only three original two-line layouts are wrapped, each by replacing one existing space:

- 실패 - 보스를 / 물리쳐야 한다!!!
- 실패 - 문을 / 부숴야 한다!!!
- 보스를 물리쳐야 / 통과!!

Here slash denotes the recorded line break, not an added glyph. All other spaces, hyphens and punctuation are unchanged. The other eight phrases remain single-line. Both font styles use the same layouts. No prose transformation or human wording approval is implied.

## Coexistence

coexistence.json and ten *_coexistence.png sheets keep all five selected grade neighbors unchanged from work/movie_grade_native_001/candidate_001/*_native.png, with exact file pins and selection/verification inputs. Five grade calls push0xc2700000=-60, yielding grade center-y300 from240-offset; their exact bounded evidence addresses are recorded and checked. Outcome centers use the verified180/155/122 values. Each sheet has three640×480 dark/gray/light panels. These are geometry scenarios, not assertions that all listed events share the same visible frame, age or final draw order.

PASS with 본전 or 뜻밖의 흥행작 has zero alpha overlap; BOSS DEFEATED at122 with PASS at180 and 초대박 at300 also has zero static overlap. Door/lives and door/boss combinations are not safely readable if simultaneously fully displayed: Galmuri overlaps7764 and15910 alpha pixels respectively; Gamja4269 and8071. Both variants visibly collide. Grade neighbors at300 remain separate. This existing source-dispatch coexistence risk is explicitly NOT solved by font fit, hidden by moving banners, or declared a runtime defect without observation. Lifecycle/queue/order and actual simultaneous visibility remain gates.

## Reproduction and safeguards

Run python -B render.py, python -B coexistence.py, python -B verify.py. render.py regenerates only this candidate directory. Two fresh renders of each glyph/fill pair compare byte-identically, and two complete renderer/coexistence runs matched all JSON/PNG/license-text outputs (repeat_test.json).

Exact shared font files are Galmuri11-Bold.ttf SHA2565265b2f437fe81f0c8095b44c0173dd9a276b58a42552bf983f21c0e69e6e8af and GamjaFlower-Regular.ttf SHA25639c519118fe8a8e78a402d0977ca05c4dd585228acd8dbf24df492ecfe9399cf. Embedded Windows-Unicode version, copyright, OFL text/URL, license hashes, cmap names and compiled glyph-outline hashes for every required character are retained. All nonspace glyphs rasterize nonempty. No missing glyph substitution.

Galmuri uses direct native rasterization; Gamja uses4× rasterization and isotropic BOX reduction,1px fill stroke. Both use2px outline,2px shadow and deterministic source-family gradient/edge highlight. No glyph stretching, advance adjustment, freehand construction or source-image repaint. Two-line ink gap is8px before outline. A bounded descending fit search records every rejected size and exact effects extent. Chosen font sizes and all native margins are in verification.json.

New transparent *_glyph.png layers contain all new text/effects; *_fill.png holds fill coverage. *_candidate.png are diagnostics against proposed text-free references, not adopted backgrounds. *_allowed_mask.png records exact source-snapped rectangles. Clean-reference RGBA hashes match the native plan. Every candidate retains exact outside RGBA including hidden RGB; all alpha remains within masks with at least1px guard. Every asset has protected pixels; intentionally altering a protected hidden RGB channel is detected for all22 candidates. SHA256.json freezes artifacts/code/report; verify.py rechecks inputs, fonts, output identities and protected pixels.

## Remaining gates

Parent/human chooses font, layout, source-snapped clean references and acceptable style tradeoff. Wording/art approval remains false. Native BC3 encoding quality, header/payload/protected-block preservation, archive/ISO reinsertion, locale residency, real consumer rendering, lifecycle and simultaneous result/failure overlap are not tested by these PNGs. No final adoption, release eligibility or runtime pass.
## Added contrast alternative (parent-requested review)

Six explicitly separate per-line-gradient alternatives (three two-line assets × both fonts) are in per_line_gradient_alternative/{Galmuri,Gamja}. Existing baseline files remain preserved. per_line_gradient_alternative.json pins baseline verification and each new output. The three *_dark_comparison.png sheets show Galmuri baseline left versus alternative right at base and opening half; all three were individually viewed.

The SAME four-stop red gradient is restarted for each line, determined from the actual separated fill-row bands. Font, exact text, line breaks, point size, stroke, gap, outline, shadow, masks, alpha and placement remain identical, with assertions for every alternative. The second line now regains bright upper strokes instead of sitting in the globally dark gradient segment. This improves the whole boss/door obligation sentence on dark backgrounds, and makes 통과!! in the boss requirement equally prominent. Technical preference is the Galmuri per-line alternative for these three assets. No adoption is implied.

Evidence against unconditional approval: repeated line-level gloss is more visibly banded and geometric than the original irregular brush bevel; the font remains pixel-like, and native BC3/GPU/gameplay checks are still absent. It does not address same-center door/reason collision. There is no added spill, geometry, alpha or wording tradeoff.

Reproduce in order: python -B render.py; python -B coexistence.py; python -B per_line_gradient.py; python -B verify.py. The final two-run repeat test includes alternatives. Baseline22 plus alternative6 =28 glyph candidates total. verify.py additionally verifies all alternative hashes, baseline identity, identical alpha and protected RGBA. A pre-freeze assertion caught a diagnostic row-gap variable shadowing the recorded layout-gap metadata; it was corrected before these final outputs, without changing the baseline or glyph geometry.
