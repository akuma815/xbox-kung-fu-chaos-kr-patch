# Ending caption 003: phase proof and actionable construction decision

## Current result
The render-phase question is narrowed to an exact conditional path, and the allocation question now has a complete bounded ledger for the diagnostic. The next implementation is an allocation-free specialized object builder, not a small wrapper around the unsafe native factory. No installed hook, game code payload, new XBE, ISO or runtime exists. Package002 and earlier evidence are unchanged.

Use only '자막 확인' as a diagnostic for the two selected adventure four-star alternatives, one caption per voice lifetime. Four visible Hangul glyphs are FIVE native glyph nodes including the space, hence TEN render-queue entries. This is not translated speech.

## Exact render reachability
- 0x1A1620 loops while state owner+8 equals owner+0xC and state is nonzero. Each stable iteration calls update 0x1A1C10 and render 0x1A1CD0 once.
- 0x1A1CD0 clears all 24 scheduler-bucket counts. If owner+0xC & 0x66, it calls 0x15ECF0 for scene/HUD submission; after render setup it tests the same mask and calls 0x15EA80 to build/execute the scheduler.
- 0x15ECF0 calls current scene vtable+0x14 and calls HUD draw 0x16C270 only if global HUD 0x38DA3C is non-null. 0x15EA80 calls current scene vtable+0x18 before adding scheduler commands.
- The exact `adventure_closing_scene` constructor branch stores the object returned by 0x44E50 into current scene+0x40. Its final vtable is 0x3083A8; both +0x14 and +0x18 point to the one-instruction RET at 0x44750. Thus those two closing-scene callbacks cannot themselves suppress the phase or fill scheduler bucket17. This is an actual constructor/vtable link, not a class-name guess.
- Scheduler bucket17 at 0x34FFE0 has initial [count=0, capacity=1, sort=0, pointer=0]. At 0x15EB47 it adds command type10 only if count<capacity. Scheduler tail-jumps to 0x183310. Jump-table entry10 resolves to 0x1833EA, which pushes queue index1 and global queue, then calls 0x3A420 at 0x1833FD.
- 0x3A420 snapshots index1 count at queue+0x14, draws that many existing sprite pointers, and clears the count. Other scene submission/registered objects can fill scheduler slots through computed writers; this bounded trace does not prove global exclusion or assert that bucket17 is always free.

This establishes the precise conditional route. Actual state values during the selected voice, bucket availability, and once-per-visible-frame behavior across pause/transition remain runtime observations, not assumed passes. Non-null HUD is only an existing submission gate, not proof of caption ownership or residency.

## Improved injection point: late queue append
Prefer evaluating a wrapper immediately BEFORE the existing index1 drain, rather than direct-drawing after it or appending next to the HUD subtitle call.

Before original drain snapshots count, an eligible independent text object can add exactly ten pointers if count<=capacity and nodes<=(capacity-count)/2. Use the actual object node count, not string length, and require the bounded diagnostic's expected five valid nodes. Invoke the original drain once on every path. Other queue indexes, failed owner/scene/generation checks, insufficient capacity and invalid counts produce no caption writes. The original queue prefix stays unchanged.

This is a more useful phase contract than the early check: scene/HUD producers have finished and no intervening scene producer is called between append and drain's count snapshot. Calling 0x137030 at alpha1 skips its scale-change/layout call paths and appends pointers without issuing GPU commands. Actual sprite rendering remains in the original drain. This avoids inventing an additional GPU capture/restore wrapper; it does not certify the eventual native wrapper's CPU/FPU ABI or all callback behavior.

33,410 capacity combinations, 256 mask combinations, index/owner skips and original-prefix preservation pass host arithmetic tests. These are NOT game execution or full ISA hook verification. candidate_write_plan.json deliberately contains writes=[] and no adopted placement.

## Exact additional native allocations
For the fixed five UTF-16 code units, no control sequences:
- One text object, 0x6C bytes, factory call0x138068.
- One copied string including NUL,12 bytes, call0x136BC7.
- Five glyph objects,0x118 bytes each, call0x136CA0.
- Ten sprite geometry blocks,0x68 bytes each, call0x388B3. Each glyph contains foreground/shadow sprite records inline, so there are no additional sprite-object allocations.
- Five glyph list nodes plus one manager list node,0x10 bytes each, calls0x136D01/0x1380B0 when the global node pool is empty. Pool hits remove only these six heap calls.

Maximum23 heap calls requesting2,656 payload bytes; minimum17 calls if all six node requests use the pool. This excludes allocator metadata and exceptional resource-library branches, and is not a process-memory estimate.

The text constructor initializes sprite flags0x147. Bit0x10 is clear, selecting0x68 geometry instead of0x18. Bit0x100 is set and0x400 clear, so sprite constructor0x387C0 dereferences a null geometry result at0x388E9..0x388FE before returning. Glyph setter0x136240 returns true even for the space; all five nodes are retained. Allocation ledger and exact source bytes are frozen.

## Which failures can actually be guarded
- An explicit allocation for an independent outer owner can be checked locally before publishing any caption. The native text factory's outer null result cannot make its internal operations safe.
- String-copy failure: native constructor copies to null before its caller can check. Requires a specialized borrowed literal or changed constructor.
- Glyph-object failure: native constructor uses EDI=0 at0x136CC8. Requires changed constructor, not caller-only checking.
- Sprite-geometry failure: null is used inside0x387C0 for these exact flags. Requires changed sprite construction, not checking the returned glyph.
- Glyph/manager list-node failure: unchecked node writes happen before return. Requires private preallocated nodes or changed list insertion.
- Missing ABC/texture and fallback glyphs: do lookup-only preflight before acquiring anything; validate the exact five codepoints, style, descriptor and texture identities. Preflight is not allocation or lifetime proof.

No broad global allocator interception is proposed; it would affect unrelated threads/objects and does not make this caption fail-closed.

## Ownership operations and a concrete alternative
Native text construction increments the ABC resource WORD once. Ten sprites acquire the primary texture if present and the optional secondary texture if present, up to20 sprite-level increments. Zero-count dependent textures can additionally acquire their parent. Earlier video_subtitle_offline_harness_001 already records unresolved native ABC release accounting, native creation failure and placement limitations; those findings are reused, not presented as newly solved.

Concrete candidate: one16-byte-aligned2,960-byte private arena (allocation_plan.json gives every nonoverlapping slot):64-byte event/owner state, one0x6C text object,12-byte stable literal, one0x78 texture-owner record, five0x118 glyph objects, ten0x68 geometry blocks, five0x10 private list nodes. Alignment padding is included. No global manager list node, global node pool or native text-manager registration is used.

A specialized builder would initialize equivalent fields directly and use existing verified layout/queue consumers. It would NOT call the native text/glyph/sprite constructors or their destructors. Those would allocate or free arena interiors. All five private nodes and ten geometry blocks exist before construction begins; no internal allocation can fail because there is no internal allocation call. A single heap-backed arena can fail cleanly before construction, or a proved new loaded section can supply the arena without runtime heap allocation. Neither storage option is adopted yet.

Resource contract for that candidate:
1. Read-only preflight and exact glyph/style/texture binding while scene resources are stable. Failure publishes nothing.
2. An explicit private ABC acquisition with overflow check is owned by this builder and matched once on teardown. Do not invoke native constructor acquisition and then guess its missing decrement. The release operation and stable owner phase still require verification.
3. The separate texture-owner record acquires primary/secondary through established native resource operations; ten glyph sprites borrow those retained references. Only that owner releases them. Do not run ten native sprite destructors on borrowed pointers. Account for aliasing and reference-count bounds before acquisition; failed construction rolls back only successfully acquired ownership.
4. Publish the ready pointer after full object initialization/layout; logical stop hides immediately. Retire/reclaim only at the proved post-drain/pre-next-frame boundary, before scene/font unload.

This is a feasible smaller engineering surface, not an implemented memory-equivalent builder. The missing work is now specific: derive every required object/geometry field from the pinned constructor paths; prove lookup/acquire/release and layout callees add no unbounded allocation on the constrained path; implement atomic publication/rollback; independently compare generated object graphs with native semantics. Do not bypass these with a free-memory estimate.

## Executable placement: static versus runtime
The prior new-section model can statically demonstrate section layout, exact header-pointer relocation, nonoverlap, original-section preservation, digests, inverse restoration, rel32 reach and a final write set. It has NOT excluded all old consumers of moved header metadata or residual header bytes. Those are static adoption gaps and cannot be waved away as runtime-only.

A new last section with an explicitly owned arena could remove heap-storage ambiguity only AFTER those static gates. The final existing source sections are $$XTINFO/$$XTIMAGE/$$XSIMAGE with flags0x38, not proved reusable executable storage. .data ends before .XAPIX and later sections; extending it in place is not free of overlap. No section/padding is silently reclaimed.

After static placement is sound, the configured guest BIOS accepting a changed header/extra section, loading/zero-initializing intended bytes and applying usable memory protections are genuinely runtime-only validation for this target. An xemu introspection parser does not prove the guest loader. No new XBE is emitted just to move an unresolved static issue into a runtime test.

## Lowest-cost next work and precise observations
Next independent implementation: allocation-free object/geometry builder plus resource-transaction tests for exactly this arena, before machine-code hook work. Installed Capstone/Keystone can support decoding/assembly; an existing general x86 emulation package was not found. No software was installed, and a partial symbolic interpreter must not be called full-ISA verification.

Later authorized read-only runtime observation on the exact baseline should record: selected resident hash and returned wrapper/voice identity; state-owner+8/+0xC for that same frame; current scene object/vtable; HUD pointer; bucket17 count/capacity at insertion; index1 drain count and number of drain invocations per frame; resource identities before start through teardown. Include natural completion, replacement/stop, pause/resume and scene exit. This determines the live phase/owner gates. It does not itself prove construction failure handling or approve a hook.

Once a statically verified isolated candidate exists, separate runtime tests must verify loader acceptance, actual Hangul pixels,10 added queue entries without baseline loss, font lifetime, repeated entry without resource growth and audio-lifetime clearance. No current user movie observation supplies this evidence.

## Verification
verify_phase.py --check:18 complete code ranges and3 typed data tables match original/ISO017. Direct in-range branch targets are instruction boundaries; indirect edges remain explicit. Prior002 freeze is unchanged. Full ISO hash/filesystem traversal not repeated.
phase_contract.py --check:33,410 bounded capacity cases and256 flag masks, plus skip/order cases.
allocation_plan.py --check:23-site worst-case ledger,2,656 native requested bytes and2,960-byte nonoverlapping private arena.

All outputs only in work/ending_caption_consumer_003. No source, old evidence, build, title/crate assets, active selection, UI, audio output, emulator, HDD, EEPROM or settings changed. No operation was denied or has an uncertain outcome.
