# Native prepublication acquisition: package 009

## Result

The cheapest source-established acquisition candidate is the six-byte indirect call at 0x1F558C, not a late global name lookup. Its expected target, 0x207220, constructs a new wrapper and independently allocated native texture before the wrapper enters the dictionary. Capture may obtain one native reference in this interval. This closes the particular borrowed-wrapper lookup-to-AddRef race under the pinned native reader and constructor callbacks. It does not yet provide a complete safe first-visibility implementation.

No executable hook, image, native initialization, runtime observation, or process-lifetime pin was produced. Frozen packages remain unchanged.

## Exact call and ownership boundary

- Original bytes at 0x1F558C: FF 15 30 37 39 00. Candidate replacement size is CALL rel32 plus NOP. Placement and relocated bytes remain unimplemented.
- ABI: cdecl(stream, output_wrapper_pointer, chunk_size). The caller removes 12 bytes at 0x1F5592. EAX success and the output pointer are checked separately at 0x1F5595 and 0x1F5599. Forward all three arguments unchanged; do not infer a different return contract.
- A forwarding wrapper can clone the arguments, call the original reader, remove only its cloned arguments using LEA ESP,[ESP+12], preserve EFLAGS/GPRs around capture, restore, and RET. Its caller retains responsibility for the original arguments. Use only integer operations in capture; do not disturb x87 or SSE state. A failure path must preserve the original reader result without dereferencing its output.
- Reader 0x207220 saves/restores EBX and EBP. Successful completion writes the wrapper through the output pointer at 0x20748B. Wrapper construction sets dictionary +4 to zero and wrapper count +0x54 to one. Native header/backing ownership is the separately allocated, reference-counted path established in 008.
- Wrapper insertion into the dictionary occurs at 0x1F55BA, after extension parsing at 0x1F55A8. Before insertion it is not reachable through the audited dictionary named-wrapper search. The dictionary itself is already globally linked by 0x1EFDD0, so describing the entire dictionary as unpublished would be incorrect.
- The known wrapper constructor registration at 0x1ED93C selects 0x1ED480, which writes two zero fields and does not publish the wrapper. The known raster plugin registration supplies null callbacks. These are bounded registrations, not proof against dynamically changed plugin registries. Expected dispatch/registration state is an eligibility prerequisite.

## Invocation-local EN source context

A global active-context flag is unnecessary and would be unsafe under nested or concurrent loading. The caller chain carries useful context in preserved registers:

0x175205 calls 0x1947A0 with EBX = resource descriptor and EBP = completion job +0x40. At 0x1947E4, that loader calls 0x1F54B0. The dictionary reader reaches 0x1F558C without assigning EBX or EBP. Capture their entry values rather than obtaining identity from a global lookup.

At replacement-wrapper entry ESP = S, exact stack accounting yields:

- [S+0x30] = 0x1947E9, the dictionary reader return.
- [S+0x6C] = 0x17520A, the group resource constructor return.
- If group entry is A, dictionary entry is A-60 and wrapper entry is A-108. The collector asserts this arithmetic from the visible stack adjustments.

These are eligibility guards for this exact caller chain, not an unrestricted stack walk. First reject a different immediate caller chain. Then validate EBP against the job array starting at 0x3824C0, stride 0x54, current count at 0x382478, with overflow-safe bounds. Validate the current signed descriptor index against group +0x220 and EBX against group +0x224 plus index times 0x1C. A runtime implementation still needs bounded, valid memory preconditions for these reads; no speculative pointer probing is proposed.

The job filename is at EBP-0x40. The fallback formatter at 0x1945A5 uses the literal %s.group, but another branch uses configured format strings. Accept only an explicitly established, bounded exact global_en.group value for this first diagnostic. Reject full-path variants rather than silently normalizing them. Whether this exact spelling occurs in the intended load is an observation gate.

Further identity checks: descriptor hash 0x5EF60DA1, type 4, pinned original dictionary extent/length; exact terminated fe_font_simple wrapper name; dictionary field zero; wrapper count one; expected raster and native format/dimensions, no secondary texture, regular native type 0x40000; eligible low reference count. Name, format, and descriptor checks are not byte hashes. The selected actual017 EN source and its pinned atlas bytes remain explicit prerequisites. Do not claim the same-named texture from an arbitrary language or dictionary is equivalent.

The original completion lock at 0x382248 is released before resource construction. This analysis does not prove all callers are on one thread. Do not hold that lock across callbacks or invent an FS/thread identity offset. Per-invocation stack/register context removes cross-job context confusion; shared capture/arming state still needs a separately reviewed atomic claim/publication protocol. Contending or nested candidates must safely skip, without modifying native counts.

## Failure must remain a transaction

Reader success is not dictionary success. The wrapper extension parser can fail before insertion, and the dictionary extension parser can fail after insertion. The failure path destroys the dictionary's inserted wrappers. It does not visibly prove destruction of the just-returned, not-yet-inserted wrapper on every failure; do not assume otherwise or modify this native behavior.

A retained private reference must remain provisional until the correlated dictionary return at 0x1947E9 succeeds. A separately specified completion interception must commit or roll back that provisional capture and prevent it from being rendered on failure. An unarmed provisional native reference is enough to keep its GPU allocation alive independently of group storage, but is not permission to leak it. Nested/concurrent completion must correlate to the same invocation and native resource, not just the most recent texture pointer.

This means the acquisition call replacement alone is not a complete initializer. Bootstrap data must be loaded and initialized before this font load; 009 placement analysis is separate. No supported runtime address for the sidecar is claimed here.

## Balanced retirement, without adding a GPU fence

The original primary raster Release call is at 0x1F28D5, target 0x2BACD0. The native pointer is on the stack and the raster's own native reference is still held. If private submission is disarmed, no private sprite remains queued, and no private drain is in flight, a matching teardown wrapper may release the private extra reference first and then execute the original Release.

For the ordinary resource with at least the two owned application references, the extra Release uses the integer-only decrement path at 0x2BAD11. It cannot be the final-destroy path while the raster reference remains intact. The original Release then sees the baseline application count and retains the native device-hold/completion-wait destruction contract established in 008. No additional external group reference, manual GPU fence, or manual count decrement is required.

This is conditional, not a finished cleanup solution. If raster destruction reenters while private sprites are queued or being drained, releasing our last protection is unsafe. Simply deferring at this hook may strand the private reference because no second raster destruction is guaranteed. The existing 008 tail-jump wrapper has no post-drain callback. A complete design must either establish that this teardown cannot overlap the private drain or add an explicit, state-preserving post-drain/deferred cleanup route. Native Release may wait and invoke callbacks when it becomes the final reference; it is not generically FPU/state-neutral. A single global busy flag without atomic ownership and a complete transition protocol is insufficient.

## Bounded post-render cleanup assessment

An alternative cleanup candidate is the five-byte call at 0x1A163E to frame render 0x1A1CD0, returning at 0x1A1643. The input object is in EAX, copied from ESI immediately before the call. No caller stack arguments are pushed at this site. Frame render saves ESI/EDI and returns with plain RET. The immediate continuation ignores returned EAX/ECX/EDX and old flags: it starts TEST [ESI+0xC],6. ESI is live. This supports an original-first call wrapper preserving nonvolatile registers and the original stack shape, not an arbitrary stdcall replacement.

Render includes x87 FLD/FSTP at 0x1A1D8A/0x1A1D93 and calls other routines afterward. Those two instructions balance their own stack contribution, but do not prove a default or empty x87 environment at return. Native final Release may wait and invoke callbacks. Saving GPRs/flags alone therefore does not establish its safety at this new point. Restoring only a control word would not preserve the full floating-point environment, and preserving CPU state alone would not prevent callback reentry or mutable scene effects.

A done flag and zero queue count are necessary but insufficient: they must refer to this completed invocation and exclude concurrent publication, nested drain, and deferred teardown. The bounded frame body has indirect/global-dependent renderer calls; this pass does not establish that every intended index-1 drain belongs to this particular frame invocation. Thus post-render cleanup is a plausible structural location, but not yet an approved native Release insertion. No extra speculative machine code is justified.

## Next narrow observation

Freeze the current source-only design. The next discriminating observation is a single read-only trace of the intended EN-load-to-frame path, focused on whether the index-1 drain returns inside the 0x1A163E frame invocation and whether matching raster teardown or native Release callbacks can reenter it. At the same transaction, record exact job filename, descriptor and two return-address guards so the proposed invocation-local acquisition scope is either accepted or rejected. Use verified debugger thread identity, not guessed FS offsets. This observation requires separate runtime permission and has not been performed. A single clean run is diagnostic evidence, not universal concurrency proof.

Until that owner boundary is established, the concrete blockers remain provisional capture commit/rollback and balanced non-reentrant cleanup. Do not emit an initializer, silently keep a process-lifetime reference, or broaden to more model tests. First fixed-renderer visibility remains separate from voice timing; neither has been demonstrated.

## Reproduction and pins

Run python -B work/ending_caption_builder_009/inspect_prepublication.py --check from the project. The script reads only the selected XBE extent and frozen evidence inputs, reproduces 17 bounded disassembly ranges, and verifies the key call bytes and stack arithmetic. It does not execute game code or hash the whole ISO.

Actual017 XBE SHA256: 1cea620c68836001d3d193f41085fc6ba8186cd2cd7852a9ccf585b11442f4ce.
Original XBE SHA256: ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635.
Evidence SHA256: 178772458625810ed5f406c91ffceeaeb81224de90ad3cb6ee046b3859645d82.
Source texture, dictionary, group, and callback backing evidence is pinned through frozen 008; individual input hashes are in prepublication_evidence.json.
