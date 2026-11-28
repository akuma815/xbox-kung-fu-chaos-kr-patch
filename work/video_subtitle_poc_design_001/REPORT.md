# Native nc_intro subtitle PoC design 001

## Decision and scope

Implement one diagnostic caption, **라이트!**, during the deliberately artificial interval [1.000, 3.000) seconds after the game's movie start baseline. This is a development cue, NOT a source-audio timing claim or a reviewed transcript. It can establish Korean rendering, lifetime and timer gating before speech synchronization. No source audio was reviewed here. The eight first-ASR groups, three held groups and five unverified drafts are not inputs to this experiment.

Recommended implementation: a small VIDEO-owner sidecar, the existing literal text factory, native movie elapsed time, and a draw detour before cinematic fades. Do not use the HUD subtitle queue, alter WMV bytes, add INF keys, or add glyphs for this four-character test.

This is an implementable component design, not an installable patch. A new executable placement must first pass the explicit offline gate below. GPU state restoration must be resolved during implementation before enabling the draw call. Neither missing check is a reason to wait for user wording approval or conduct another general subtitle scan.

## Fixed evidence and checks

Original XBE SHA-256: ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635.
Current009 XBE SHA-256: 1cea620c68836001d3d193f41085fc6ba8186cd2cd7852a9ccf585b11442f4ce, read directly at ISO offset 91541504, length 3653632.

`collect.py --check` verifies 18 complete disassembled ranges unchanged between original and 009, four proposed hook windows, actual009 font records, a representative rel32 detour, and 11 host-only timer cases. Evidence is in `evidence.json`. No XBE, ISO, game asset or executable payload was produced. The host model is not x86 execution or game testing.

## Clock: resolved rather than deferred to runtime

The import at VA 0x2D2D0C contains ordinal 0x80000080. OpenXDK's own export definition identifies ordinal 128 as `KeQuerySystemTime@4`. nxdk's own header declares `VOID NTAPI KeQuerySystemTime(PLARGE_INTEGER CurrentTime)` and explicitly documents 100-nanosecond intervals since 1601, GMT. Microsoft documents the same units. This is a system/wall clock, not a monotonic performance counter or audio sample position.

Primary implementation/documentation sources read 2026-11-08:
- https://github.com/XboxDev/OpenXDK/blob/master/src/xboxkrnl/xboxkrnl.exe.def (ordinal 128)
- https://raw.githubusercontent.com/XboxDev/nxdk/master/lib/xboxkrnl/xboxkrnl.h (KeQuerySystemTime declaration and unit comment)
- https://learn.microsoft.com/en-us/windows-hardware/drivers/ddi/wdm/nf-wdm-kequerysystemtime-r1 (100 ns API unit)

Game wrapper 0x24F663 takes two stack arguments and returns with `ret 8`; 0x24E8C7 ignores the first and passes the second, an output pointer, to the stdcall kernel import. The kernel call itself consumes four argument bytes and returns no timestamp in EDX:EAX. Use an eight-byte scratch output and either the same wrapper with arguments `(0, &now)` or the direct import, not an assumed 64-bit return register.

Use integer 64-bit subtraction `now - movie[0x68:0x70]` and half-open comparison against 10,000,000 and 30,000,000. Require movie+0x70 == 0 (first frame baseline established). Reject now < baseline and backward elapsed movement; latch disabled until re-init rather than rebasing a clock and resurrecting a caption. Reject elapsed beyond the diagnostic window naturally. The timing test includes low-word rollover. Unit resolution does NOT establish media PTS alignment, update granularity on the target, stalls or the late audio tail.

## Ownership: explicit sidecar, no hidden field reuse

Do not reuse VIDEO+0x24. It is initialized and destroyed by inherited code, but base transition 0x15CF40 actively moves/fades it. That is not an unused field contract, and a complete exclusion of attribute writers is unnecessary if we avoid it.

Do not change VIDEO allocation 0x114 or movie allocation 0x250. New writable payload data owns `head` initialized to zero. Each node is a separately allocated 0x28-byte block:
- +0x00 next node; +0x04 VIDEO owner address.
- +0x08 movie identity snapshot (zero before movie is ready).
- +0x0C text object pointer (zero means no owned text).
- +0x10 flags: attempted, disabled, exit-latched.
- +0x14 reserved zero, +0x18/+0x1C previous elapsed low/high.
- +0x20/+0x24 baseline snapshot low/high.

All nodes are reached only from head and keyed by owner. Never dereference an owner from a node to decide it is alive; draw/init/destructor supply the live owner. Walk node links only. No additional global static owner slot, assumptions about singleton VIDEO, nor pointer into an existing allocation are needed.

Initialization hook at 0x139DE7 replaces only the call to 0x15CD70. Wrapper first calls that original function, then preserves its complete return state while removing any prior node for EDI and allocating a zeroed node ONLY when the fixed 32-byte filename field at EDI+0xCC exactly equals `video\\nc_intro` followed by NUL. Compare the actual source FES spelling/bytes; do not use a case-folded basename or substring. If allocator 0x208315 returns null, do not attach a node, and preserve original movie behavior. This ordering happens before movie allocation/initialization; no movie field is read here.

First eligible draw binds node.movie to VIDEO+0xEC and captures the established baseline. A change in movie pointer or baseline without a fresh init disables the node rather than adopting an unverified new session. Text creation occurs once per session, guarded by manager/style/resource availability; failed creation disables further attempts. Do not allocate per frame.

Cleanup unlinks the node first, clears its text field before calling cleanup, then for a non-null text pointer calls 0x136DF0 with EAX=text, followed by `push text; call 0x208310; add esp,4`. Finally free the node using 0x208310. This matches existing subtitle and VIDEO base-text cleanup. The factory list membership is removed by 0x136DF0; freeing only the object would leave manager bookkeeping behind.

Destructor hook runs before original VIDEO teardown, including before original vtable replacement. It removes the owner node even if init failed midway, playback never started, or the cue was never visible. On re-init, the same remove-first operation prevents duplicate nodes. Other VIDEO instances without a node follow original behavior.

Transition wrapper at 0x13A2B4 calls original 0x15CF40, then if owner state +0x20 is 3, 4 or 5, destroys/removes the node. Original base code identifies these as exit/exit-complete branches. Draw independently suppresses and removes on those states and on VIDEO+0xF4!=0. State 1/2 is eligible only with first-picture-ready. Thus late destructor timing cannot leave the text drawing over the following screen. A skip path that bypasses transition update is still covered at the next draw or destruction; if no more draw occurs, there is no caption submission to clear. Actual input-to-skip ordering remains a runtime regression, not a claim of proven controller dispatch.

## Text creation, encoding, layout and residency

Prefer literal factory 0x138060 instead of adding an INF key. ABI from full function:
- EDI = manager `[0x38D6E0]`, EAX = style index 3.
- Push 0 (prefix-mode flag), then 4 (existing subtitle constructor option), then pointer to NUL-terminated UTF-16LE `라이트!`.
- Call 0x138060; it returns text pointer in EAX and `ret 0xC` balances arguments.

This uses the same style selection and 0x136AF0 constructor as keyed factory 0x137FD0. Literal mode passes constructor ownership mode 0, which copies the UTF-16 string using 0x20832C and 0x2088AC. At 0x136DD0..0x136DDA the constructor applies SETE to ownership mode and stores text+0x39: literal mode0 sets ownership1. Destructor 0x136E29..0x136E39 frees text+0x14 when +0x39 is set. The copied literal is therefore properly owned. It must not guess calling conventions from C++ names. Style3 is existing FONT_SIMPLE/scale0.8, avoiding HUD style4 appearance-sound and queue dependencies.

For layout 0x1375E0: ECX points to a 4-float rectangle; EAX and EDX may be null output pointers. Push 0, push text, call; callee `ret 8`. Proposed single-line diagnostic rectangle is (32, 300, 608, 348) in the existing 640-wide frontend coordinates, to be judged on the actual 640x360 movie viewport. Do not claim those bounds are visually verified. After successful layout, draw via EAX=text; push float32 1.0 (0x3F800000); call 0x136F60, which `ret 4`.

The actual009 global_en.group parsed by the existing JAM parser contains one and only one FONT_SIMPLE ABC record for each U+B77C, U+C774, U+D2B8 and U+0021. Full raw records and hashes are in evidence.json. Glyph records use `<4f3hH`; the code is at record+22. No re-encoding substitution, glyph generation, atlas expansion, or font write is necessary for this cue. Store the four code units plus NUL, not UTF-8. No reuse of another translation key is needed.

Residency chain already established statically: style font index 2 -> ABC name table 0x3608D0 and texture name table 0x3608C0 -> resident ABC lookup 0x194A60 -> resource pointer/refcount -> glyph constructor -> named font texture. The inspected constructor dereferences the resource result without a null check, so merely checking manager!=0 is NOT a residency proof. Implementation must preflight ABC/texture existence via verified non-acquiring or balanced lookup paths before calling the factory, or initialize during an existing font-resident frontend lifecycle boundary. No invented reference-count increments/decrements. Actual movie-state residency and draw visibility cannot be certified by static presence in global_en.group.

## Hook ABI and exact displaced instructions

Instruction windows and original bytes are recorded in evidence.json; all four are unchanged in009.
1. Init CALL site [0x139DE7,0x139DEC): replace five-byte CALL with rel32 wrapper CALL. Wrapper calls 0x15CD70 first; original return address remains 0x139DEC. Owner EDI. Preserve all original return state around the added work.
2. Draw seam [0x13A108,0x13A10E): replace six-byte `mov ecx,[edi+0xF0]` with JMP rel32 + NOP. Entry EDI is VIDEO; EBX is VIDEO+0x100; ESI is the movie pointer; original completion test and +0xF4 write have already run. After helper, restore entry state, replay the six-byte MOV exactly, jump to 0x13A10E. No conditional branch needs relocation. Skip all overlay work if movie absent, terminal/exit, not ready, no node or outside the cue interval. Preserve the original fade passes and final 0x2BA300 restoration.
3. Destructor entry [0x139D50,0x139D59): nine bytes `push edi; mov edi,ecx; mov ecx,[edi+0xFC]`. JMP rel32 plus four NOPs. Save incoming state; remove sidecar using incoming ECX; restore; replay those three instructions exactly and jump to 0x139D59. This preserves original stack shape and effect object destruction.
4. Transition CALL [0x13A2B4,0x13A2B9): redirect call to wrapper that calls original 0x15CF40, then safely performs exit cleanup keyed by ESI. Return to 0x13A2B9 with original result state restored.

Each added-work region uses PUSHFD/PUSHAD plus an explicitly aligned scratch frame and FXSAVE/FXRSTOR to preserve x87/MMX/XMM/MXCSR. Save the prealignment stack pointer separately; restore it before POPAD/POPFD. Empty the working x87 stack for added native text calls, retaining the game's saved control word for their arithmetic. Restore the saved FPU image before returning. Confirm existing runtime support for FXSAVE (Xbox CPU capability alone does not prove OS configuration); otherwise use the game's established save sequence. Clear DF only inside the helper and restore original flags. Never treat PUSHAD as FPU preservation. All native argument cleanup must match the observed `ret N`; no change to segment registers, interrupt enable, kernel IRQL or global FPU mode.

CPU preservation is NOT GPU preservation. Text drawing submits sprites and can change device state. Before enabling it, implement and audit a bounded state capture/apply wrapper for every state touched by the native sprite path, using existing game D3D routines or a verified state-block API. Do not blindly guess retail D3D8 COM slots from Windows, and do not claim the existing 0x2BA300 clip rectangle restore covers textures/blending/shaders. Creation/layout without the draw call can be the first offline-assembled component while the sprite-state contract is closed. Runtime must still test text, both fades and subsequent screen drawing.

## Exact placement and source-first build gate

There is NO adopted executable expansion helper in the inspected009 build chain. `work/inf_count_xbe_candidate_001/build.py` only changes an existing 37-byte count-loop region plus its .text digest. `work/integrated_development_image_009/build.py` composes009 from immutable source through previous stages. Existing009 XBE writes are exactly four disjoint records: one20-byte digest and three code-difference records. Do not claim that font/JAM expansion tooling also loads new executable code.

The current XBE has 15 sections; table starts at header offset0x36C and ends0x6B4. Bytes immediately afterward are referenced page-refcounts, not a spare sixteenth descriptor. The final existing virtual end is0x3A24A0. A new page-aligned section can START at VA0x3A3000; source EOF is0x37C000 and is already page aligned. Proposed capacity is0x2000 bytes, new image end0x3A5000, SizeOfImage0x395000, new XBE file size0x37E000. Proposed section flags are 0x07 (writable, preload, executable), matching the established executable library-section flag combination; validate against the intended loader implementation, not a guessed PE flag interpretation. Writable is required if it contains head; alternatively use two explicitly described sections. No existing section VA changes.

Candidate header strategy for the next OFFLINE implementation: insert one56-byte descriptor at0x6B4 by relocating the existing metadata block0x6B4..0xAB6 upward0x38 bytes. The logo end0xAB6 derives from header logo pointer0x10804+size0x2B2. The preserved PE header begins0xB80; relocated metadata ends0xAEE, leaving0x92 bytes before PE. The new section name and two WORD refcounts can be allocated within that candidate residual header area ONLY after all existing consumers of it are excluded. Preserve original metadata content, update all section name/head/tail-refcount pointers and affected header debug/library/logo pointers by the relocation map, retain certificate, TLS, original section table addresses, original raw ranges, PE data, and every unchanged field. Recompute section digests with SHA1(LE32(raw_size)+raw bytes), including .text affected by hooks and the new section. Signature is not regenerated; intended loader acceptance remains a runtime gate.

These coordinates are a concrete placement PROPOSAL, not proof of safe header padding. The implementation must first parse the full header object graph and enumerate metadata pointers into the relocated block plus any code/data references to it. Verify inverse relocation, all object contents, disjointness, page refcounts and each original section's exact bytes. If an unexplained header consumer exists, STOP this placement and report that exact consumer; do not turn zeros into evidence. For format comparison see https://xboxdevwiki.net/Xbe and, for a primary implementation, use the selected loader's XBE parser source before adoption.

For product integration, the larger XBE cannot overwrite the current source disc extent. Append it via the same source-first XDVDFS append/relocation approach used for group assets, update default.xbe's directory sector AND size, and account for append ordering/output size. Rebuild all009 resource changes from immutable originals, not from patched009 as build input.009 is comparison evidence only. Current009 immutable write plans must be combined with the new hook/metadata/append plan; .text digest is one merged final writer, not overlapping old/new digest writers. Require complete final byte comparison, all400 filesystem entries reparse, protected media equality, manifest hashes, branch target/stack/assembler-disassembler verification and source-to-output expected writes before any artifact is emitted.

## Minimum next step and honest blockers

Next action, after parent design review: implement a non-game header-placement model and independently checked x86 hook/object-lifecycle harness in a new isolated directory. Close the residency preflight and sprite-state save/apply contracts in that same bounded implementation pass. Emit only host tests/assembly listings initially. This is routine isolated code work; no new wording confirmation is needed for the user-chosen technical cue. Do not build or run the game under this design-only assignment.

Then a development-only cumulative artifact may be prepared with one cue and explicit NOT_RUNTIME_VERIFIED status, once all static gates pass. No release claim, transcript claim or full subtitle support follows from this.

Cannot be settled by static code alone: loader acceptance of changed headers/new preload section; actual font and texture residency during the movie; final Korean pixels, clip/layout and fade ordering; device-state restoration across the next screen; real clock/media/audio offset and stalls; natural terminal timing including late black audio tail; A/B skip and immediate re-entry without stale text or leaks. Those require separately coordinated runtime observation on a fresh isolated environment. Do not modify live HDD/EEPROM or touch the user's UI in the meantime.

All changes in this assignment are limited to this new work directory. No game build, runtime, media playback, UI, upload, installation or paused-title edit occurred. No action was denied or left with an uncertain external outcome. A collector initially checked the wrong ABC field; it was corrected to the documented record+22 and all final checks passed.

### Supplemental exact encoding binding

This cue uses the existing native Unicode-word lookup, not an invented Hangul conversion hook. Current009 has no new Hangul lookup patch: its XBE delta is the count-loop fix and digest. At0x13624B the glyph setter reads `mov di,word ptr [ebp]`, then0x136252 calls0x136330. That binary search compares DI unsigned against the uint16 at ABC record+0x16, over indices1..count-1, with24-byte stride. Missing codes fall back to record0, which this PoC must never rely on. The collector verifies actual009 records1..N are sorted and unique and all four literal code units resolve exactly once. Full input and binary-search disassembly is preserved and equal in original/009. UTF-16LE literal including NUL is `7c b7 74 c7 b8 d2 21 00 00 00`. Exact filename bytes including NUL are `76 69 64 65 6f 5c 6e 63 5f 69 6e 74 72 6f 00`; the path contains one backslash. This avoids any ambiguity from escaped prose examples.

The new build's preservation contract must compare every existing009 XBE byte outside explicit new hook windows and declared header/digest metadata writers. The existing count-loop replacement stays byte-identical; changes to its final encompassing .text digest are intentional and derived from the combined final .text. A larger XBE still requires source-first composition, not009 mutation as an input chain.
