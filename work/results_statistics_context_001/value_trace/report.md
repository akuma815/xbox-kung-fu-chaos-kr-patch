# Statistical value semantics, source-only

Baseline: original default.xbe SHA256 ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635. No runtime or UI interaction was performed. Only this new value_trace directory was written.

## Display contract

The 46-key table at VA 0x346698 joins index-for-index to the 46 format selectors at 0x346750. The generic formatter is 0x1C12B0. Given manager M, stat index i and player index p, N is float [M+8+36*i+4*p], and D is float [M+24+36*i+4*p]. This is four numerator floats and four denominator floats per stat, not one universal accumulated integer. Reset 0x1C11B0 clears all 46 records. A shared freeze byte M+0x67C gates the inspected writes.

- Type 0: float32 -> truncation toward zero -> UTF-16 %d. Not nearest-integer rounding.
- Type 2: if D is nonzero, N/D*100; if D is zero, N*100; format using UTF-16 %.0f. It does not itself append a percent sign or look up IDS_PERCENTAGE. Exact CRT midpoint/exception behavior was not reconstructed.
- Type 4: truncate float32 seconds toward zero, signed divide by 60 for minutes, append localized IDS_TIME_SEPERATOR, append signed remainder with UTF-16 %.2d. This is minutes:seconds, not hours:minutes:seconds; 3600 yields 60:00 when the separator is a colon. No fractional seconds.
- Type 5: truncate float32(source*10), multiply by float constant 0.1, format %.1f, append space plus localized IDS_STARS_OUT_OF. It is not nearest-tenth rounding.
- Types 1 and 3 exist in the switch but no one of these 46 current table entries selects them. Type 1 quantizes percentage to an integer and scales by .01 for %.2f; type 3 formats numerator %.0f, localized IDS_FRACTION_SEPERATOR, denominator %.2f. Do not transfer their behavior to type 2.

The truncation helper at 0x17A630 explicitly stores float32 then CVTTSS2SI. This rejects a tempting but incorrect generic round-to-nearest interpretation.

## Exact target distinctions

- STAT_STUNTMEN_ACCURACY (index 14, type 2): N already contains controller+0x3C divided by (controller+0x3C + controller+0x40), or zero for a zero sum, at 0x6B5D8..0x6B665. Controller+0x3C increments alongside STAT_STUNTMEN_SAVED at 0x6C33A..0x6C381. The other component increments at 0x6C474. This establishes saved events / (saved events + other counted events), but the precise real-world event represented by every +0x40 increment is not yet established. These producer blocks do not write the stat D field; the generic zero-D fallback multiplies the already-normalized N by 100. A complete absence-of-other-writers claim is not made.
- STAT_NINJA_SAVE_ACCURACY (index 20, type 2): N is controller+0xC0 / (controller+0xC0 + controller+0xC4), or zero for a zero sum, at 0x7C50C..0x7C5D6. +0xC0 increments alongside STAT_NINJAS_SAVED at 0x7D492..0x7D4F1. Exact +0xC4 event origins remain unresolved. Same zero-D caveat as above.
- STAT_PIRANHA_HIT_ACCURACY (index 22, type 2): N is controller+0x260 / (controller+0x260 + controller+0x264), or zero for a zero sum, at 0x5181A..0x518CD. +0x260 increments in the same block as STAT_PIRANHA_HITS at 0x533EA..0x53419. +0x264 increments at 0x52427. Exact failure/miss trigger and all possible paths still need semantic joins. Same zero-D caveat.
- STAT_NINJA_KNOCK_ACCURACY (index 16, type 2): this one genuinely uses the separate stat denominator D. At 0x5FDC0..0x5FE41, lookup ForestCSTemplate_Hard reads signed integer template+0xC8 into D. At 0x60AFC..0x60B7B, N increments alongside STAT_NINJAS_KNOCKED. The template field's declared name, exact value and possible overrides are not established here. Do not assume it is attempts, throws, spawned ninjas or time.
- STAT_GOLD_STOLEN (index 17, type 2): at 0x48917..0x4898C, D is set from unsigned controller+0xD4, N increments by 1, and STAT_GOLD_STOLEN_NUM (index 18, type 0) increments by 1 for the same event. Another helper path is captured at 0x48D50..0x48DAF. The source of controller+0xD4 and exact event gate are unresolved; percentage of available gold is plausible but not proven by the key name.
- STAT_TAUNT_SUCCESS (index 29, type 2): N at +0x41C, D at +0x42C. Functions 0x196900 and 0x1995A0 add 1 only to D. Functions 0x196AA0 and 0x199600 add 1 to both N and D. Thus the inspected scheme is successful-event count divided by both successful and denominator-only event counts, rather than successful/failed. Callback-to-gameplay-action mapping remains unresolved. The alternative pair includes a session virtual-call gate; do not collapse all branches into a universal unconditional event rule.
- STAT_WOODEN_MAN_PERCENTAGE (index 2): type 0, not ratio formatting. At 0x1D378D..0x1D37C4 the stored N at +0x50 is increased by 1 and marked active. No denominator, multiply-by-100, or percent suffix occurs in this producer/display join. Do not translate solely from PERCENTAGE in the internal key. Exact unit/event and possible upstream/downstream transformations remain unresolved.
- STAT_SUICIDE_DEATHS: no cause-of-death inference is made from its key. English source is Nasty Deaths, as supplied by the parent context. Its formatter is type 0 only; gameplay meaning requires separate event evidence.

## Numeric font separation

The formatter passes its completed UTF-16 value to 0x138060 using the caller-supplied style argument, not the label's style. At 0x1439B0..0x143A21 the story list creates the keyed stat label with style 0x1C (28), then asks the value formatter for style 0x1E (30). These are separate text objects. The numeric producer must not inherit a label font merely because both appear on one row. The caller/style-to-font bindings are owned by the parent report; this bounded artifact does not claim all callers use style 30.

## Remaining questions that affect wording

1. Identify exact counted failures in controller fields +0x40, +0xC4 and +0x264. Determine whether unattempted/disappeared targets enter the denominator and whether counters reset per round, per attempt, or other scope.
2. Join ForestCSTemplate+0xC8 to its descriptor and actual Hard member values and any later override.
3. Establish initialization/writers of gold controller+0xD4 and whether repeated encounters can change D during one result record.
4. Join taunt callback functions to gameplay senders and distinguish failed, missed, interrupted, ineligible or other denominator-only cases.
5. Identify wooden-man increment event, target total and any other writers; raw display is not by itself proof that the gameplay total is 100.
6. Runtime layout, current fonts, accepted event routes, clipping and current game state remain untested.

## Evidence and verification

report.json contains 24 bounded gap-free instruction ranges with raw bytes, the 46 exact index/key/type/field joins, dispatch table, UTF-16 format bytes and hashes for XBE, English strings.inf and fontstyle.txt. build_value_report.py --write creates only a missing report.json and refuses overwrite. Running without arguments regenerates and compares the report, checks source guards before/after, and exercises mutated-source rejection, unmapped VA, negative span and split-instruction failure cases. Additional finite examples check truncation and time boundaries. These models are not x86 emulation or CRT verification.

survey_refs.py and manager_reference_windows.json are exploratory scratch only: their reference windows can begin mid-instruction and are NOT accepted instruction evidence. Use only the explicitly bounded report.json evidence for claims. They are retained transparently rather than silently presented as valid decoding.
