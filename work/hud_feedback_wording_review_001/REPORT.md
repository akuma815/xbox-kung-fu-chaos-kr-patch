# Independent HUD feedback wording review 001

## Result

Four drafts may proceed to explicitly labeled, unapproved development rendering: GOOD KILL, AMAZING KILL, SO BORING, and YOU COOL. This is a semantic review recommendation, not selection, human approval, glyph/layout clearance, runtime proof or release eligibility. Withhold DONKEY→바보! from rendering/build selection until its adaptation decision has sufficient context. Do not silently revise any draft. All five retain human_approval=false, selected_for_build=false and distribution_eligible=false.

Exact original PNG review independently confirms YOU COOL!!, with TWO exclamation marks. The old catalog's single mark is a transcription error. See SOURCE_CORRECTION_ADDENDUM.md. The native source is unchanged.

## Baseline and methods

Input: workspace/text/translation/hud_feedback_authored_001.json, SHA256 29927b6f266e0a562a67913e33bdd3becf3ceac2d9f9f7286cda9a93a08ea931. All five exact 256x32 source PNGs were individually opened at native resolution and read, not inferred from names, author rationale, OCR, or a contact sheet. Their file and RGBA hashes match the supplied identities. Original native struct slices were independently rehashed against extracted/jam/global_en/global_en.txd. Current009's actual ISO global group was read at the existing bounded extent and verified at SHA256 73935c15ae94e11907b9f53beead2eb9a9d61b86da6f5ec5a689db7e09bff084. The verified current TXD occurs exactly once in that group. All five corresponding current009 native structs equal original bytes, including moved SO BORING and AMAZING offsets. Whole-ISO identity is inherited, not freshly rehashed. No runtime/cached source identity is inferred.

mechanical_review.json pins individual PNG/native/RGBA identities, current offsets and context-document hashes. verify_review.py reproduces the mechanical checks and writes only that JSON in this directory. Mechanical PASS means identities and punctuation counts, not semantic or artwork approval. Existing source/context reports were read without alteration. Localization translation-workflow and graphics-text guidance was applied. Five denominated units, zero silent substitutions.

## Consumer context and limits

Feedback table 2D8320, seven 12-byte records: enum0 GOOD, enum1 YOU COOL, enum2 AMAZING, enum3 LIFE UP, enum4 SO BORING, enum5 DONKEY, enum6 SUPER KILL. Selector131170 binds one whole-expression native, material and dimensions and sets age/duration/active/enum. It is not tokenized KO/KILL popup composition. Priority suppression protects active enum1/2 against incoming0 and active2 against incoming1. That proves replacement priority, not an earned rank ladder or numerical trigger.

The four producers for0/1/2/4 remain unknown. Their lexical evaluations do not require a particular trigger, score, number, named speaker or player identity. The proposed generic wording can preserve that limited meaning without solving reachability. No producer-independent claim that the HUD actually displays them is made. Casual Korean register is a reviewable HUD style choice, not proof of a director/character voice. A later scene/audio link imposing a specific voice must reopen those units.

LIFE UP design context is separate: enum3 can represent life gain or energy restoration; existing seven-handle/whole-sprite design and unproved extension/atlas options are not permissions to change these feedback meanings or graphics. A later UV/ownership redesign must preserve all feedback states. This review makes no inference from the LIFE UP phrase proposals.

## Unit reviews

### hud_good: GOOD KILL! → 멋진 킬!

Mechanical: one terminal exclamation in source and draft; native source GOOD KILL! confirmed. KILL remains explicit and distinct from KO and SUPER KILL. No counts, control tokens or substitutions introduced.

Semantic: concise, natural arcade praise of the named outcome. 멋진 preserves a positive qualitative judgment rather than literal moral goodness. 킬 is a loanword candidate, not a declaration of permanent elimination, death count or exact life depletion. The existing KO/KILL evidence permits generic category wording but does not prove a universal physical-death definition. The draft neither adds one nor collapses KO into KILL. Existing statistics' 처치/사살 wording and proposed 킬 category remain a terminology/style decision for humans, not an approved global replacement.

Remaining uncertainty: producer, exact threshold and recipient do not change this category-preserving evaluation. Conditional development rendering may proceed. No replacement alternative is needed to repair a demonstrated defect; do not swap in 처치 merely to enforce apparent uniformity across different roles.

### hud_amazing: AMAZING KILL!!! → 환상적인 킬!!!

Mechanical: three exclamations preserved; full KILL category retained. Original pixels independently confirm the triple punctuation.

Semantic: strong, enthusiastic praise; 환상적인 is idiomatic in praise and does not imply a literal fantasy event here. More intense than 멋진 킬!, matching AMAZING versus GOOD. It remains distinct from the named SUPER KILL outcome; it does not translate AMAZING as a special attack, multi-kill, rank, exact score or permanent elimination.

Remaining uncertainty: producer/threshold identity does not alter this generic praise. Conditional development rendering may proceed. Longer Korean has to be rendered and checked, not shortened on character count alone. No semantic repair alternative is necessary.

### hud_so_boring: SO BORING! → 너무 지루해!

Mechanical: one exclamation preserved; source negative appraisal remains negative.

Semantic: natural, direct Korean boredom criticism. 너무 carries the degree of SO; 지루해 keeps boredom rather than turning the line into a command, failure verdict or quantitative penalty. Subject omission preserves the source's unspecified target. It does not say 'you are boring', 'move faster', 'stop repeating attacks' or identify an impatient director. Informal ending is a style proposal appropriate to terse feedback, not a verified speaker relationship.

Remaining uncertainty: inactivity/repetition/poor-performance trigger is unknown but none is encoded in the draft. Conditional development rendering may proceed. No substantive alternative is required. If future voice evidence makes a neutral label necessary, revisit the register rather than treating this review as voice approval.

### hud_you_cool: YOU COOL!! → 멋진데!!

Mechanical: TWO exclamations pass against actual native pixels, despite the old catalog's one. Resolve source-field consumption via the additive correction record before selection; do not normalize draft punctuation to the erroneous catalog.

Semantic: natural colloquial appreciative reaction. Korean can omit the addressed pronoun, so lack of 너 is not automatically loss of addressee. The draft does slightly shift a direct personal appraisal to an observational 'that's/you're cool' reaction via -는데. It does not add a named speaker, cause or achievement. This is a low-impact style choice for human review, not a confirmed error. Meaningful option only if stronger explicit address is preferred: '너 멋진데!!'. That option increases directness and marked familiarity and must not be adopted automatically. No need to invent a Korean equivalent of the source's nonstandard English grammar.

Remaining uncertainty: exact addressee/producer need not be named to preserve praise. Conditional development rendering may proceed using two marks and the correction addendum. Human wording/register judgment remains open.

### hud_donkey: DONKEY! → 바보!

Mechanical: one exclamation preserved; source DONKEY! confirmed. This is a lexical adaptation, not transliteration, and omits animal imagery.

Evidence for insult: whole-expression feedback table placement, critical feedback neighbors, and the proven life-processing enum5 branch support a taunting/derogatory reading. At1985F2 the shared value is tested unsigned >=1;198838 selects5 on the controller-designated actor's+C08, not necessarily the life-handler's target. There is a no-decrement route. This is not evidence of game over or last-life exhaustion. The brief reported sighting is consistent but not a verified scene. An unjoined taunt_unsuccessful_donkey.wav filename does not prove audio/persona/recipient.

Uncertainty that CAN change the draft: life-processing code identifies function, not which derogatory sense or whether the animal metaphor is a salient joke/voice motif. DONKEY can criticize foolishness, clumsiness or stubbornness; 바보! chooses generic foolishness and loses donkey imagery. A literal animal label is less supported by the known HUD context, but the available evidence does not establish all audiovisual context or exclude a recurring animal-based joke. Do not describe literal-animal meaning as conclusively disproved.

Naturalness: 바보! is a concise, ordinary taunt if that adaptation is intended. It is not inherently a mechanical or grammatical failure. Nonetheless exact taunt severity/voice and the acceptable loss of animal imagery are unresolved semantic choices. HOLD this affected unit rather than treating the author's plausible rationale as proof. Keeping original DONKEY! in builds preserves the unresolved source; it is not a new translation. '당나귀!' would preserve animal imagery but sound like an animal callout in Korean, so it is an option to evaluate only if scene/voice evidence makes that imagery material, not an automatic safer translation. No option is approved.

Next discriminating evidence: join actual scene or linked audio to this enum5 feedback and assess the insult/animal motif; or present a source-backed adaptation decision for human review while retaining uncertainty. Permission to test is separate. This task performs no runtime action.

## Rendering and release gates

For the four conditional units, a future developer may create review-only samples under an explicit development-input policy. They must keep source identity, whole-expression roles, exclamation counts1/3/1/2, KILL distinctions and all protected native/container information. This review does not establish protected artwork masks, clean background, font coverage, decoded BC3 quality, on-screen readability or unchanged roundtrip. All remain required before actual asset adoption. 256x32 storage alone is not proof of a 256x32 on-screen capacity. Do not shorten drafts to fit without a wording decision.

For DONKEY, do not render/select the Korean candidate as if context-ready. The hold is unit-specific; it need not block the other four development samples. No artwork, native TXD, XBE, ISO, frozen catalog, input proposal or live state was changed. No UI/input/process/live HDD/EEPROM access occurred. Runtime NOT_RUN. No denied action. A missing optional inventory.py lookup and one default-encoding read failed harmlessly and were replaced with existing audit.py and explicit UTF-8 reads; final checks passed.
