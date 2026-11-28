# Addendum002: central draw-time UV selection/reset

## Decision

A common draw hook genuinely removes the need to reset UVs at every producer **for feedback rendered through the established shared draw route**. It does not by itself distinguish the two LIFE UP effects. A single hook that compares texture pointers and re-reads UseLongEnergyBar at draw is NOT yet a supported design: the pointer is identical for both effects, and activation-to-draw stability of the configuration flag is unproved.

Do not choose either atlas or extra-owner implementation from this result alone. A narrower two-hook atlas variant is worth retaining as a finite option: latch top/bottom UV at the existing LIFE UP discriminator; at common draw, restore full UV for non-enum3 and preserve the latched UV for enum3. This avoids both per-producer resets and draw-time rereading of a potentially changed flag. It still needs shared-render coverage, sampling/seam proof, code placement and native-growth reachability. No implementation was performed and no implementation-ready PASS is claimed.

## Exact identity and reproducibility

Additive files only; prior REPORT.md/evidence.json/analyze.py remain untouched by this follow-up.

- Source XBE SHA256 ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635.
- Fresh current009 XBE extent SHA256 1cea620c68836001d3d193f41085fc6ba8186cd2cd7852a9ccf585b11442f4ce, offset91541504 in the previously declared009 ISO. No whole-ISO hash repeated.
- Eleven complete bounded code slices and two data slices were independently re-read and gap-free decoded for this addendum; all equal source/current009. draw_uv_evidence_002.json carries raw bytes, VA/file offsets, hashes, disassembly and bounded raw-reference results.
- Run `python -B work/lifeup_branch_design_001/analyze_draw_uv_002.py --verify`.

## What the common draw route proves

131170 accepts enum in EDI and owner in ESI. For any of the seven supported enum values it selects owner+14+enum*4 and owner+30+enum*4, assigns them to the owner's **same sprite at+10**, sets age/duration/active and stores enum at+0C. This is one state object and one sprite, not a separate sprite per enum.

198AD0's inlined LIFE UP path also obtains actor+C08 and binds that owner's+10 sprite, using the cached enum3 pair and storing enum3. Complete198500..198846 and198850..198ACF establish the known DONKEY/SUPER KILL calls into the generic selector with enum5/6. Those paths therefore converge on the same owner representation. The source facts cover generic selection of all seven enums plus all three currently identified event-producer routes; event producers0/1/2/4 remain unidentified and must not be advertised as exhaustively traced.

B26DE loads actor+C08 into EAX; B26E7 directly calls131200. At131204 the draw method copies EAX to ESI, tests owner.active and skips all drawing if inactive. For active feedback it updates alpha/position on owner+10 and finally queues that same sprite at131325..131339 into queue38DA10. It does not select a separate renderer or skip an enum on the examined path. The method contains no enum-based bypass around its queue operation.

Thus a UV adjustment once per active call, before the sprite is queued, would govern that drawn sprite regardless of which known activation path last assigned it. A later non-LIFE-UP activation could leave old half-UVs in storage between activation and drawing, but common draw would restore full UV before visibility through this route. Repeated draws and priority-suppressed activations need no producer reset: the retained active event governs the next draw.

The executable-section E8/E9 pattern audit finds one call to131200 atB26E7 and no raw absolute pointer to131200. That does NOT prove that nobody directly queues owner+10 elsewhere, computes an indirect call, copies the sprite, or renders through an alias. The previous whole-object alias gap remains. This follow-up establishes conditional convergence, not exhaustive all-renderer coverage. The draw method is a direct function on the observed call path, not a newly proved virtual callback.

## Pointer equality and event identity

At draw, the current bound texture/resource is `sprite=[owner+10]; current=[sprite+40]`. Cached enum3 texture is `[owner+20]`. 14E30 merely writes the bound pointer;14E40 does likewise for secondary pointer. Neither changes event identity or UVs. Both LIFE UP effects bind exactly the same cached pair before the branch is evaluated, so equality cannot distinguish life gain from energy recovery.

Pointer equality is a useful consistency check for the established path, not a globally unique event discriminator. The static seven-entry table contains different native names, but that alone does not prove different runtime GPU-resource addresses under all dictionary/decoder behavior, nor exclude another writer assigning the same handle. Null-equals-null must never be interpreted as a valid LIFE UP binding. Pointer equality also cannot recover whether an old pointer belongs to a particular activation.

Owner+0C is the explicit event enum and is stronger than pointer equality for deciding whether to restore full UV. Generic selection and the LIFE UP inline producer both write it; the selector's priority rejection leaves the prior event in force. A future check can use enum3 plus nonzero pointer agreement as a consistency condition, but even those conditions do not encode which of LIFE UP's two mutations occurred.

## Why reading UseLongEnergyBar again at draw is not proved safe

The actual effect reads `[38D9E4]+64` at198B62 exactly once for its decision. Property-descriptor codeFC762..FC782 binds that field to UseLongEnergyBar, and configuration-owner publishing is pinned atFBDE0..FBEB0. These facts identify the setting, not its immutability.

The active feedback survives multiple update/draw steps for approximately one second: age is accumulated atB116F..B1176 and compared with duration atB1179..B1183. Therefore selection and display need not occur in the same instruction interval or even the same update. This follow-up has no complete writer/alias audit proving the field, global rules pointer or underlying configuration cannot change while feedback remains active. No observed mid-event change is claimed, but assuming it never happens would be unsupported. A fresh read can theoretically choose a label for the current setting rather than the effect that already occurred.

Consequently the proposed **single draw-only hook** trades producer-reset coverage for an unresolved configuration-lifetime invariant. It does not eliminate the hardest semantic obligation. Do not add that invariant as an unstated assumption.

## Stronger finite atlas variant: event-latched UV + common reset

This is a design option only, not hook code or a newly adopted implementation:

1. At the actual LIFE UP branch, set the shared sprite's UV to the chosen half from the SAME condition that dispatches the effect. Every LIFE UP activation must overwrite its half choice. Do not rely on default UVs for the life branch, because an earlier energy event may have left the other half selected.
2. In131200, before queueing, if owner+0C is not3, restore full(0,0,1,1) UV. If enum3, preserve the half already latched by step1. Do not re-read UseLongEnergyBar.
3. Repeated LIFE UP draws preserve the event's own half; LIFE UP-to-other-feedback transitions regain full UV before draw; other-to-LIFE-UP transitions acquire a fresh half in step1. No extra native handle, new allocation, enum expansion or borrowed-handle lifetime change follows.

The existing UV geometry is used for its actual purpose, not treated as spare memory. No unproved padding byte is proposed as a latch. This approach still needs evidence that no intermediate writer resets or overwrites the UV while enum3 remains active, and that every relevant visible submission crosses the common draw reset.

A candidate event boundary is198B62..198B69: complete instructions `mov al,[edx+64]`, `test al,al`, `je198BA1`. An eventual replacement must preserve the same single evaluation and branch outcomes, exact ESI owner, EDI actor, ECX=1.0 live value, original ESP and x87 behavior. It cannot call a clobbering helper then blindly branch on helper flags. The old branch is part of the owned unit and must be deliberately reproduced after UV selection. Prior energy-only198B69 hook is insufficient by itself for this atlas variant, because life-gain events also need to reset to their half.

The established UV API14E50 writes four vertex UV pairs and uses x87. No claim is made that merely invoking it inside these sites preserves source x87 status/stack automatically; a future implementation must prove the ABI or use independently verified integer stores to the established normalized fields. Feedback flags0x507 exclude UV scaling bit0x800 on the inspected allocation path. Source/current pins do not replace emitted-code or ISA tests.

## What this removes and what remains

Relative to resetting each producer, common draw removes the need to find and modify every reset site, provided every visible use of this feedback sprite passes that draw route. The semantic coverage problem becomes a bounded shared-render/UV-writer audit instead of modifying all event-producing code.

Relative to extra-owner0x54 design, the event-latched atlas avoids new native-name lookup, extra object size, new resource references and custom teardown. It retains the original hud_lifeup ownership. It adds a LIFE UP decision-site UV operation plus a common-draw UV reset, and grows the native to128x64. The source dimension descriptor can remain unchanged, but on-screen size and sampling must be verified.

Remaining gates are concrete:
- Establish complete relevant queue/render and UV-writer coverage for this owner's sprite, including the presently unidentified producers where they could bypass common rendering.
- Prove texture sampler addressing/filtering, texel-center convention and cross-half seam protection. A row32 BC3 boundary does not prevent bilinear blending; existing text at cell edges cannot be cropped silently.
- Prove new native height/payload metadata, TXD/JAM/ISO growth and actual loaded identity through cache/dictionary selection, with the native decoder/resource-extension gap still explicit.
- Establish safe code placement, complete site-entry references and final code ABI/ISA correctness; no code cave is assumed.
- Runtime tests must include back-to-back life/energy events, repeated draws, every supported feedback transition, expiration/reuse, teardown/reload and actual visible no-bleed/no-crop behavior. No runtime action is authorized by this addendum.

Stop point: draw centralization is supported as a conditional architectural simplification, while **single draw-time pointer/setting selection is not proved semantically safe**. Keep the event-latched atlas and extra-owner design as documented options; neither receives final feasibility approval here. No denial or uncertain operation occurred; no executable/native/archive/ISO or prior report was modified.
