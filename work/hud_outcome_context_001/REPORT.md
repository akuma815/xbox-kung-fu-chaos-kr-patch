# HUD outcome context 001

## Result and boundaries

Source-only analysis of 12 banner event identities, backed by 11 native texture identities (PASS is shared). No translations, asset edits, live process inspection, emulator, media, windows or input. Only this new directory was written. Original XBE SHA-256: ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635.

The new useful distinction is a complete conditional outcome decision, rather than assigning scenes from names. Door failure can be queued in addition to another reason. The two PASS events share pixels but have different animation programs. THE END is selected within a failure-state branch, not proven to mean completing the entire game. BOSS DEFEATED uses a separate one-shot latch and is not synonymous with PASS.

Evidence inherits actual pixel transcriptions and physical texture records from hud_graphics_consumer_context_001, verifies their bytes again, and extends the source consumers. The earlier report's general reference to +EC as a failure selector should not be carried forward: this exact reason selection calls +FC, +F4, +F0 and +F8. +EC is not called in this dispatch region.

## Names used below

G = *38DA68 (game-state object), C = *38D9F8 (configuration object), H = HUD object in EBP. M = C+10, S = G+0C. These names are descriptive and do not assign public menu or level titles. P(slot) means G's virtual result at that slot. There are three distinct number spaces: M, S, and P(A4). Never equate their numeric values.

## Exact bounded dispatch

16B862 first asks P(DC), a float. Outcome selection requires H+30 == 0 and P(DC) ordered greater than 0.0. C+20==2 AND C+1C==8 suppresses this path. Otherwise H+30 becomes1. The byte-indexed switch at16BCC4/16BCD0 selects failure logic for S in{4,16}, success logic for S in{8,32}, and no outcome for other S in4..32; values outside that range also do nothing.

State setter195B60 confirms these are separate terminal state values: if *38D8F8 is nonnull, requested4 is remapped to16 and requested8 to32. It records G+10 from clock+30 and writes G+0C. Its terminal mask is0x3C. This does not name the alternate global object's purpose.

### Failure states S=4 or16

When P(B4) is true and M!=3:
- M==2: enum11 FAIL, float argument60.
- Otherwise P(FC) true queues enum10 FAIL / MUST SMASH DOOR with float85, then execution CONTINUES.
- It then chooses exactly one reason by priority: P(F4) true -> enum6 FAIL / OUT OF LIVES; else P(F0) true -> enum7 FAIL / MUST KILL THE BOSS; else P(F8) true -> enum8 FAIL / BOSS WINS; else enum9 FAIL / GET MORE STARS. Enum7 uses85; others60.
- A separate movie-grade banner may then be queued. Door and reason are not mutually exclusive in the source. No claim that overlapping programs are simultaneously legible at runtime.

When P(B4) is false OR M==3:
- M==2 -> enum11 FAIL with0.
- M==0 or3 -> enum4 THAT'S A WRAP (outside target family).
- Other M: if P(10C) true -> enum14 THE END with0. Otherwise M==4 -> enum11 FAIL with0; other values -> enum3 CUT.

### Success states S=8 or32

When P(B4) true and M!=3:
- M==2 -> enum13 PASS with60.
- Otherwise grade1957C0 >=3 -> enum12 PASS with60.
- Grade<3 and P(FC) true -> enum10 FAIL / MUST SMASH DOOR; argument0 when grade==0, otherwise60.
- Grade<3 and P(FC) false -> enum9 FAIL / GET MORE STARS with60.
- A separate movie grade may follow.

When P(B4) false OR M==3:
- M==2 -> enum13 PASS with0.
- Other branches produce THAT'S A WRAP and, for the guarded M==3 path, life-award graphics already documented previously.

Thus a nominal success state does not guarantee a PASS graphic: score/door qualification can still select a failure message. Do not translate these as universal win/loss labels independent of qualification.

## Virtual predicates are now partially grounded

Constructor198290 installs vtable2DBD60 and clears flags+34/+35/+36. For THIS class:
- P(A4)=5; P(B4)=true.
- P(F0)=byte G+34 (1956F0).
- P(F4)=byte G+35 (195700).
- P(F8)=byte G+36 (195710).
- P(FC)=199180: requires C+1C==1 and C+20==0, then returns byte [ [ [*38DA60+18]+40 ] +451 ]. The actor/scene object supplying+451 is not identified here.
- P(108)=1616C0: true exactly when S in{4,16,8,32}.
- P(10C)=byte G+30 (1616E0).
- P(DC)=1961E0: zero before P(108). Otherwise clock+30 minus G+10, with additional grade-scaled P(D8) and P(E8) deductions when P(B4) is true. It is a delayed terminal-display timing result, not a life count.

Complete life-decrement unit198500..198846 joins the OUT OF LIVES and BOSS WINS flags to real accounting. It has terminal, actor and debug/config guards preserved in the evidence. On the ordinary decrement route it decrements actor+158C and *[actor+1534], and sends the familiar LAST LIFE/LIVES feedback. When the shared counter is unsigned less than1, except C+20==2 or C+1C in{10,11,12}, it calls A5FC0. A nonnull record with first byte nonzero sets G+36; otherwise G+35. A5FC0 returns the selected 12-byte record at owner+1B74 +4+12*owner+1B78, or null. This explains why BOSS WINS and OUT OF LIVES are distinct failure labels after depleted lives; the selected record's provenance is still not a named boss/level proof.

Complete update198BF0..198EB8 sets G+34 on its guarded late-time route (C+20==0, C+1C not10/11/12, special C+1C==6 with M==2 excluded, not terminal, clock past a pre-end threshold). It may first reduce score by grade-dependent formulas, then requests state4 after the later time comparison. This is stronger than guessing MUST KILL THE BOSS from a filename, but the upstream scene timer and boss actor remain unproven. Global+18C8 true requests state8 early in this same update, supporting an outcome relationship without proving the flag's producer.

G+30 for THE END is captured in195B60 from C virtual+20, except special guards clear it; its accessor is proven. The meaning of that configuration virtual method is not traced. Do not label THE END as full-game victory, final chapter, or game over solely on this evidence.

## Separate banners

SUDDEN DEATH enum5:16B6F6 tests P(A4)==6. It uses threshold T = reference time minus0.75, where reference time is0 for M6/7 and otherwise [*38DA60+18]+54. With current t=[*38DA84+44] and preceding t-delta, ordinary finite values trigger exactly when t-delta<T and t>=T. It queues enum5 with0 and calls B7B90. Vtable2E68A0 returns type6 via71360 and is installed at161DC6. No tie, extra-time, one-hit-kill or life-rule mechanics have been established; preserve the source label without adding such rules.

BOSS DEFEATED enum21:16B81C requires byte[*38D8F4+18C8]!=0, P(108) true, and H+31==0. It sets H+31=1 and queues enum21 with118. It is evaluated separately before the delayed outcome dispatch. For the proven class, P(108) accepts all four terminal states. Therefore do not claim this banner alone establishes a pass grade. The producer of+18C8 and actor identity remain open.

DEFEAT BOSS TO PASS enum20: complete function A5FE0..A61FB, not the outcome dispatcher. After processing a selected record, the function requires its first byte nonzero, owner+1B14 nonnull, and that object's virtual+8 returning a nonnull actor. The result is stored at owner+18CC. It queues enum20 with80 unless M==2 AND byte[C+270 pointer +74] is nonzero. It then sets HUD child+D8, clears+DC, and stores the resolved actor on another HUD child. This is a requirement prompt attached to a resolved actor, distinct from the later failure reason. The record-selection caller and actor's identity are not established, so no level title is assigned.

## Texture sharing and wording readiness

12 target event identities / 11 textures are byte-bound in selected_banners. Enums12/13 both refer to fe_pass at2E5038, dimensions256x64, but use animation pointers2D7244 and2D7440 respectively. One edit affects both paths; retain event identities. Other target events each have distinct texture names/physical structs, including combined FAIL/reason text. Do not split the baked reason lines into independent runtime strings.

Enough context for a later faithful generic wording proposal: all failure reasons, generic FAIL, shared PASS, the boss requirement prompt, and BOSS DEFEATED can be presented with the exact restrictions above. This is source-semantic readiness only, not approved prose, insertion eligibility or release readiness. Keep SUDDEN DEATH's conventional label and THE END's neutral ending sense as candidates requiring review; any added gameplay rule or full-game-completion meaning is unsupported. None of these results authorizes naming a specific level or boss. Named scene qualification, global flag producers, language dictionary lifecycle, final rendering and normal-play timing remain unverified.

## Reproduction

Run python -B work/hud_outcome_context_001/verify.py --verify from the project. It rereads the original XBE, pinned prior evidence/report hashes, original global_en.txd and all11 selected native texture structs; reproduces19 gap-free bounded code regions,12 event records and the state switch; and compares the entire frozen JSON. Source functions are explicitly named; dispatch and constructor fragments are marked bounded regions, not whole functions. raw_relative_call_candidates scans every executable byte for E8 targeting16CB70, so candidates alone are not instruction proof. Their outside-dispatch hit A6126 is independently decoded in the complete function. No global reference-completeness claim is made.
