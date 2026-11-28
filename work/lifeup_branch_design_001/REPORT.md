# LIFE UP branch-separated native design 001

## Result and decision

A bounded design is available at the ownership level: keep feedback enum 3 and the existing seven tables unchanged; extend the individually heap-allocated feedback object from 0x4C to 0x54 and retain one extra native handle pair at +4C/+50. Initialize and release it through wrappers around the existing owner lifecycle, and rebind only after the energy branch has actually been selected. This is the strongest extra-handle candidate, NOT an implementation-ready or globally proved patch. No hook storage/placement has been established, and exhaustive indirect owner/reference coverage and native-decoder residency are still open. Consequently no final feasibility PASS or implementation adoption is claimed.

Two new decisive facts narrow the design substantially:

1. Allocation is exactly `push 0x4C` at B02AF, returned object published to actor+C08 at B02D7. Release loads that pointer at B0588, calls 1310F0 at B0592 and then frees the same allocation at B0598. The original complete object ends at material[6], +48..4B. A tail extension is physically straightforward on this identified allocation route; enum 7 would still be invalid.
2. Sprite setters +10/+14 are 14E30/14E40 and merely store pointers at sprite+40/+44. They do NOT retain or release either resource. On-demand lookup with alleged sprite-owned retention is therefore rejected. The owner, not the borrowed sprite binding, must keep the extra native live.

The user established observed lives wording as 목숨. `목숨 +1!` / `체력 회복!` are parent-authored experimental phrases, not adopted user wording. This design does not select either phrase or create artwork.

## Exact baseline and evidence

Read-only original `extracted/disc/default.xbe`: SHA256 ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635.

Fresh direct current009 default.xbe from the declared ISO extent: SHA256 1cea620c68836001d3d193f41085fc6ba8186cd2cd7852a9ccf585b11442f4ce, ISO offset 91541504. Current009 ISO is `build/poc_integrated_1010_009/KungFuChaos_Integrated1010_Loading_Locked_HUD11_MovieGrades5_Dev_009.iso`. Its inherited, NOT freshly whole-image-rehashed identity is d7d2cc44d9f6d719e1ddcdd00f7297d286ed9d9c6cc3030da30f75bbcbc122cd.

Fresh current009 group SHA256 73935c15ae94e11907b9f53beead2eb9a9d61b86da6f5ec5a689db7e09bff084. Forty-six gap-free bounded instruction slices, including all 28 prior residency slices, are freshly byte-identical between original and current009. Exact bytes, offsets, hashes and disassembly are in evidence.json/source_disassembly.txt. Existing residency conclusions previously bound to008 are now pinned to009 for those 28 slices; missing runtime proof is not upgraded by this re-pin.

Reproduce: `python -B work/lifeup_branch_design_001/analyze.py --verify`. It reads source and bounded ISO extents only; no source/native/XBE/JAM/ISO writes. Non-verify mode only writes evidence in this directory. Capstone is a preexisting dependency; no installation occurred.

## Alternatives and bounded selection

- Same-name graphic replacement cannot differentiate the effects; not the requested design.
- Add enum7: rejected. Texture[7] at +30 overwrites material[0], material[7] at +4C is beyond allocation. Enum and priority changes create unnecessary impact.
- Lazy named lookup and sprite retention: rejected because setters borrow pointers. Borrowing dictionary residency alone has unproved release ordering.
- Global sidecar keyed by owner: possible in principle but needs its own allocation, mapping, cleanup, duplicate-key and concurrency contracts. It adds more moving parts than an 8-byte owner extension.
- **Owner tail pair, candidate selected for further proof:** one allocation size, two lifecycle call sites, one branch-local detour, one new uniquely named native, no table/enum change. Its hard remaining gates below prevent claiming ready-to-install feasibility.

## Additional comparison: two stacked labels in one native

A128x64 hud_lifeup containing two128x32 labels is a real bounded alternative, not disproved by the ownership evidence. It keeps the original seven handles and their established refcounts. No new name, owner allocation or extra release would be required. It still grows native payload from4096 to8192 BC3 bytes and changes height/header/container sizes, so same-size/no-op residency evidence is insufficient.

The source UV API is identifiable: sprite vtable+18 points to14E50, accepting one pointer to four floats (u0,v0,u1,v1), ret4. It writes quad vertices at render-data+24/+28, +38/+3C, +4C/+50 and +60/+64. If sprite flags bit0x800 is set it scales coordinates by sprite+48/+4C; feedback's descriptor flags are0x507, so this bit is clear and normalized coordinates are applicable on the inspected constructor path. Factory38750 defaults UV to(0,0,1,1). Therefore an upper/lower half selection (nominal v0..v1=0..0.5 or0.5..1) has an actual API rather than speculative fields.

However, feedback_select131170 and the entire inlined LIFE UP producer do not call this UV setter or reset those UV fields. Texture setters14E30/14E40 also do not reset UVs. An energy-only half selection would consequently persist when DONKEY/SUPER KILL/other feedback reuses the same sprite, cropping those unrelated full-image natives. LIFE UP life-gain branch must set its own half on every event; all other feedback activation paths must restore(0,0,1,1), including inlined producers, not merely the two direct selector calls. Current reference coverage does not establish that full set. Updating common131170 alone is not proved sufficient.

Descriptor width/height at enum3 record2D8348/2D834C can remain untouched for the same apparent display size. Yet this is not an exact texel-sized128x32 pixel guarantee: those are game-space layout dimensions, with animation and display transforms. The proposed atlas must preserve each label's cell-scale and be inspected on screen.

There is also no safe-seam proof yet. Both source halves may contain ink up to their edges. Exact half UVs can sample the neighboring label under bilinear filtering; repeat/wrap can sample the opposite edge. Descriptor defaults include sampling-state values, but their GPU meaning and half-texel convention were not traced. Do not label these as proved clamp/nearest merely from numeric constants. Required proof is actual filtering/address modes and texel-center convention, plus a protected transparent gutter/inset or equivalent demonstrated no-bleed layout that does not silently crop ink or shrink approved text. BC3 block boundaries at row32 help encoding separation, not linear-sampling isolation. One mip avoids lower-mip mixing but not the base-level seam.

Decision: **do not adopt the stacked atlas now**, because complete UV-reset coverage and seam/sampler behavior are unproved. Do not claim it is impossible or necessarily higher total cost. It might become lower-cost than the tail extension if those two finite checks close cheaply. This report pursues one extra-handle lifecycle as requested, not a proven global minimum among all layouts. Before choosing implementation, compare the atlas's UV-reset/sampling proof with the extension's owner/reference/placement proof; both need a real code-placement solution and exact native-growth loader verification. No atlas or UV hook was built.

## Actual layout, lifecycle and ownership

Feedback object layout from source consumers:
- +00 active byte; +04 age float; +08 duration float; +0C enum; +10 sprite pointer.
- +14..+2C seven texture/resource pointers.
- +30..+48 seven secondary/material pointers.
- Original allocation 0x4C; proposed tail +4C extra texture/resource, +50 optional secondary/material, proposed size 0x54. This is a new allocation request, not reuse of adjacent memory or allocator slack.

131000 creates its sprite, then loops table 2D8320..2D8374 by 12-byte records. It initializes both output slots to zero, searches dictionary names and obtains two native/raster-extension handles. At 13109F it dereferences the FIRST handle with no null guard, then retains it with resource flag/parent handling. It does not AddRef the second array in this loop. Therefore keep original ownership unchanged and do not infer both original arrays are owned references.

1310F0 first sets BOTH sprite pointers to zero through setters, then releases the seven first handles, then deletes the sprite. Zeroing matters: sprite destructor38910 calls named-binding38950, which would otherwise release nonzero sprite pointers. The feedback owner deliberately treats its assigned sprite handles as borrowed and prevents the destructor releasing them again.

For the extra pair, take explicit owner references to the nonzero texture and, if nonzero, secondary handle using existing 2BAC90 (one stack pointer argument, ret4). The second may legitimately be zero; a zero texture denotes unavailable. Release exactly those acquired references via2BACD0, also one stack pointer argument/ret4. Extra retention of a nonzero secondary pointer is explicit, unlike the source's borrowed secondary array; it avoids depending solely on dictionary lifetime for that pointer. Refcount overflow, allocation failure and low-level resource validity remain implementation/runtime gates.

Proposed init wrapper executes original131000 unchanged, then initializes tail to zero, performs named lookup, and retains/stores valid results. Do not call AddRef on zero. Proposed destructor wrapper executes original1310F0 FIRST, which unbinds and deletes sprite, then releases nonzero tail references and zeros the tail. Allocation remains alive until callerB0598 frees it. This ordering avoids double release and cannot leave the deleted sprite borrowing a just-released tail resource.

The extra refs remain across active/inactive feedback and replacement by other enums; they are released once at owner teardown. Repeated energy events do not acquire new references. Multiple actors naturally have separate tail fields and refcounts. A locale reload must recreate/reinitialize owners or explicitly refresh these pairs; current code does not prove arbitrary locale hot-swapping. Do not claim hot-reload support.

## Branch-local selection and ABI boundary

Original198AD0..198BE5 suppresses the award for two existing guards, loads actor+C08 into ESI, binds original enum3 pointers at198B2B..198B43, resets age, writes1-second duration, active=1 and enum=3. Only then198B62 reads UseLongEnergyBar at rules+64.

Zero goes to198BA1 and increments actor+158C and the shared life value, synchronizes HUD state and records event0x29. Nonzero enters198B69 and restores normalized energy, clamping at1. Preserve every one of those effects, event calls and guards.

**Best detour entry is energy-only198B69**, not an earlier extra read of the discriminator. Its first instruction is the complete five-byte `A1 F4 D8 38 00` (`mov eax,[38D8F4]`). A future five-byte JMP can replace exactly that instruction and resume at198B6E. The helper rebinds the sprite from the owner's tail, then reproduces the overwritten MOV. It does not alter enum3, dimensions, duration, age, normal life-branch cached pointers or the original discriminator evaluation.

At entry ESI=feedback owner, EDI=actor, ECX=0x3F800000 is LIVE (later energy clamp uses it), EDX is the rules pointer and ESP is the original producer frame. The wrapper must preserve all registers except EAX's intentional original-MOV result, ESP, flags, DF and x87 state. It may use saved GPRs/flags and stack locals; it must not use x87/SIMD. Setter calls consume their single argument with ret4. Reproduce original MOV after restoring state; jump to198B6E. Preserving ECX is mandatory, not an optional calling-convention courtesy. No return address should remain on the source stack after the detour.

The initialization wrapper replaces ONLY the rel32 CALL atB02CC. Incoming stack is return address, owner pointer; original131000 returns EAX=owner and ret4. Wrapper must forward that owner to original, preserve original observable nonvolatile registers, return EAX=owner and ret4 exactly once for the caller's argument. The release wrapper replaces ONLY CALL atB0592; EBX is owner, no stack argument, plain RET; preserve EBX/EBP/ESI/EDI and original caller stack. No initializer/releaser prologue instructions need relocation with these callsite wrappers.

These are instruction-aligned candidate sites and ABI contracts, NOT emitted/assembled hook code. Incoming indirect jumps, overwritten-site reference closure and final detour location remain unproved. The source file offsets are VA-0x10000 for these sites; evidence.json carries exact mapping instead of assuming that for every section.

## Lookup, name and failure behavior

Candidate name `hud_energy_restore` has18 ASCII bytes and fits the existing32-byte native-name field with NUL. There is no case-insensitive exact collision in1737 recorded native texture entries, nor this ASCII spelling in original XBE or current009 global group. This is a bounded catalog check, NOT a whole-disc/future-dictionary uniqueness proof.

Use19E820 with EAX=name address, ESI=&texture output, EDI=&secondary output. It zeroes output slots. 1EFEB0 traverses the resident dictionary list;19E7F0 uses1F00A0; case-folding comparison1EFD20 folds ASCII. First matching dictionary from the head wins, which means a later-created resident dictionary may shadow earlier names. A found texture resolves raster extension at [texture]+[393670], returning the two pointer values. Absence leaves outputs zero; no automatic fallback native is supplied. Search result is not itself a reference acquisition.

If extra texture is absent, do not dereference it, retain it, or silently show the life-gain label for an energy event. Proposed defensive failure path sets feedback active=0 on the energy branch and continues the unchanged energy mutation, recording diagnostic failure in a later authorized test. This is degraded behavior, NOT a passing translation. A final build must reject absent/colliding required native inputs; runtime absence fails the feature acceptance test. This contingency is a design proposal, not an adopted user choice to omit feedback. If the product requires feedback even on failure, obtain a specific fallback decision instead.

## Mount, conversion and residency

Use the existing selected locale's global TXD, not an unrelated replacement asset. The source conditionally requests global_en.group when locale slot382240 isen. Group type4 member conversion1947BC -> TXD reader1F54B0 -> dictionary1EFDD0 -> native insertion1F0060 feeds the SAME dictionary list used by19E820. Dictionary insertion is head-first. The new native must be added structurally to the chosen TXD with count/chunk/member/container extents and image filesystem records rebuilt, never by assuming an extra byte tail is loaded.

1F54B0 calls the native decoder indirectly through[393730] at1F558C; successful decode/plugin conversion and resulting resource handles are still not fully traced. The existing report's unresolved decoder binding remains unresolved, not solved merely by reusing BC3 dimensions. The name needs compatible native format (planned128x32, one mip BC3, as current shared LIFE UP) and retained dimensions/UVs; artwork legibility is separately unverified.

Global release148840/194600 ultimately destroys type4 dictionary via194945/1F0940, removing it from the lookup list. Owner-held native resource references are intended to keep assigned resources alive until owner teardown, but full raster/plugin destructor interaction and ordering across scene/locale changes are not yet proved. Static refcount code alone is insufficient to claim all reload paths safe.

Cache can select a preexisting language group without comparing patched disc content. No cache or live HDD was read or changed here. Later runtime testing must establish the actual group identity before extra-name lookup. Existing save state after mount cannot prove new native loading.

## Reference impact and coverage limits

Full file-backed executable-section E8/E9 pattern audit found one constructor callB02CC, one release callB0592, two selector calls198838(enum5)/19897F(enum6), and one draw callB26E7. Those are raw rel32 candidates; bounded function/callsite disassembly establishes the listed relevant instructions. Pointer-to198AD0 is present at2DBDB4 and no direct E8/E9 call was found, so this producer must not be described as a directly called isolated routine. Its table dispatch and indirect caller closure are still a gate.

Enum3 table width/height absolute refs2D8348/2D834C each appear only in this producer's inlined selection, while generic131170 indexes the seven-entry table. Constructor/release and selection loops remain unchanged. Texture array+20 and secondary+3C remain original enum3 handles. Age updateB1164..B1186 and drawing131200 consume active/age/duration/sprite, not the proposed tail.

The C08 raw-pattern audit includes known actor owner access sites and unrelated coincidences, including indexed arithmetic atAA5DA and immediates in other sections. It is not a type-aware complete owner-alias proof. No assertion that no memcpy, serialization, alternate allocator or indirect owner construction exists is warranted from these searches. Complete owner/reference coverage is expressly still required before adopting extension as globally safe.

## Planned atomic write set, not applied

1. Allocation immediate B02B0:4C ->54, source instruction B02AF=`6A 4C`.
2. Existing CALL B02CC..B02D1, retarget to init wrapper; expected bytes e82f0d0800.
3. Existing CALL B0592..B0597, retarget to teardown wrapper; expected bytes e8590b0800.
4. Energy detour198B69..198B6E, source bytes a1f4d83800; original effect continuation198B6E remains unmodified.
5. A NEW explicitly mapped executable region for three helpers plus immutable name data. Placement, size and any section/header/signature/digest edits are UNRESOLVED. Repeated padding or presumed unreachable source code is not usable space. This is the immediate hard installation blocker.
6. One additional native in the selected language dictionary; new source-authored art, structural TXD/JAM/ISO length/offset changes, and all digest/filesystem postprocessing under one declared composed write plan. No overwriting other assets and no enum-table expansion.

Existing/current009 unrelated edits remain protected. Later build must reject source/hash mismatch, writer overlap, unexplained final diff, wrong placement, unresolved native name/collision and any missing required glyph/art input. Bounds must be derived from final output; do not copy prototype displacements or assume source offsets survive rebuilding.

## Finite next plan and stop conditions

1. Close the bounded owner/reference audit: resolve indirect producer table2DBDB4, actor-owner alternate construction/destruction/copy routes and any size-dependent consumers. If another route cannot be safely updated, reject this tail-extension design rather than broadening into an engine rewrite.
2. Establish NEW code placement and loader acceptance using actual XBE section/header rules and current009 free address ranges, not a code cave assumption. If no representable safe mapping is proved, stop this design before executable work. Header/signature acceptance remains a separate runtime gate even if metadata is statically representable.
3. Resolve native decoder/resource-extension creation and destruction enough to prove the retained pair's ownership. Verify exact unique-name coverage for the declared resident dictionary population and language scope. If the extra pair cannot outlive dictionary teardown as intended, require an explicitly safe unload/reload ordering or reject the design.
4. After design adoption and separate implementation authorization, construct wrappers from source with pinned ABI/bytes, independent assembly/decode/ISA verification, register/stack/flags tests, refcount balance tests including optional secondary null, lookup failure and repeated/multi-owner events. No hook was assembled here.
5. Build one native and full composed artifact with atomic write/diff verification. No final wording/art choice is implied by engineering feasibility.
6. Under separately authorized isolated runtime testing: start before group load, verify selected group/name/handles; life+1 versus energy restore/clamp and event count; active1-second/enum3 priority; repeated alternating feedback and other six feedback messages; actor teardown/recreation; scene exit/reload; supported locale transitions; missing native; source/cache identity; leak/double-release/use-after-free checks; on-screen Korean quality. Both semantics and complete changed asset chain must pass.

Current status: bounded ownership and candidate hooks established; final executable placement, owner-reference completeness, decoder/resource lifetime and runtime remain OPEN. No tool denial, access failure or uncertain external operation occurred. The blocker is missing engineering proof, not denied permission. All work artifacts are analysis only in this directory.


