# One-shot fixed-renderer diagnostic wrapper

## Implemented review artifact

`wrapper_plan.py` assembles a 115-byte integer-only IA-32 wrapper and records two synthetic placement cases in `wrapper_review.json`. `wrapper.asm` is the readable source. These are review artifacts, not an installed hook or executable image. No placement is adopted and the image write list remains empty.

The prospective hook is the shared CALL at 0x1833FD, whose exact actual017 source bytes are E8 1E 70 EB FF. It calls drain 0x3A420 and returns to 0x183402. Scheduler indexes 0, 1 and 2 share this site. The wrapper touches only an eligible index1 call; all other paths restore entry state and tail-jump to the unchanged drain.

The wrapper contains three external references: owner absolute address, queue-global absolute address 0x38DA10, and a relative jump to original drain 0x3A420. The prospective source CALL has a separate rel32 relocation, documented but not applied. Internal branch targets are decoded instruction boundaries. The final placement must be assembled and checked again; synthetic review bytes must never be copied into an image as if placement were approved.

## Exact ordinary-call ABI

At entry, stack words are return address, queue pointer and queue index. PUSHFD and PUSHAD reserve 36 bytes; the original arguments therefore reside at ESP+40 and ESP+44. The wrapper restores integer registers and flags before tail-jumping. The original drain still sees its original return address/arguments and uses RET 8. There are no new native CALLs, x87 instructions or SIMD instructions.

The scope is ordinary 32-bit protected-mode execution with VM, RF and TF clear. PUSHFD/POPFD is not claimed to preserve arbitrary debugger or virtual-mode flag contexts. Sufficient mapped stack space and a non-reentrant owner phase remain prerequisites.

## Owner/control contract

The existing 64-byte owner prefix uses:

- +0: armed flag. Exactly 1 enables one successful append; success stores 0.
- +4: expected valid queue object.
- +8: expected valid index1 pointer buffer.
- +12: validated capacity 256.
- +24: the independently retained primary native texture pointer.
- +64 onward: the ten sprites at stride 224 from package 007.

Setup must finish and validate all 21 payload relocations before setting armed. The wrapper neither allocates nor looks up resources. A count no greater than 246 leaves ten slots in the 256-entry buffer; unsigned comparison rejects negative/corrupted high counts from the append path. The ten suffix slots are written first, then queue count is committed, then armed is cleared. Existing prefix slots are untouched.

On wrong index, disarmed state, changed queue/buffer, or insufficient capacity, no append occurs and original drain still runs. Capacity/identity skips leave the request armed. A retained texture lease must remain valid across retries. A frame-borrowed alternative must disarm before its owner's lifetime ends, even when no append succeeded. A successful disarm is proof of dispatch only, not observed pixels or GPU completion.

This deliberately omits per-voice timing and scene synchronization. One controlled initialization, one captured dispatch, then retirement can test core rendering before building full ending-event support. The diagnostic will need a planned frame-capture method because one frame may not be obvious to a person watching normally. No runtime action or capture was performed here.

## Lifetime correction from the actual texture path

Package 007 conservatively left native texture retirement open. The separate texture analysis in this package traces actual SIMPLE loading into separately allocated GPU header/texel storage, wrapper/raster teardown, device holds and final synchronized destruction. Use its exact applicability conditions.

For that proven native resource type, retaining the native GPU texture directly is preferable to retaining an ABC descriptor or RenderWare wrapper. After acquiring a valid independent reference, our balanced native Release may legally be the last application reference. An external/group reference need not remain forever. Native device holds and final synchronization govern GPU-safe cleanup; do not manually decrement or invent a barrier merely because CPU drain has completed.

The unresolved setup boundary is still real: a borrowed pointer returned by lookup must be valid until AddRef completes. The live resource's exact identity/type and the main-thread/owner phase must be verified. Device destruction is not covered by merely holding a texture reference.

## Independent verification and remaining gates

The independent reviewer checks actual emitted bytes, each instruction's byte-identical round trip, stack offsets, all branch exits, write regions and the two rebased cases. This is scoped static machine-code review, not native execution or an exhaustive correctness certificate for every IA-32 instruction.

Before installation:

1. Establish the actual live texture identity and stable lookup-to-AddRef phase; construct one controlled diagnostic owner and its balanced retirement path.
2. Adopt a nonoverlapping, mapped code/data placement and audit the old header/reference consumers required by that choice. Review exact Expected Writes and final relocated bytes. The previously unresolved loader/section questions remain open.
3. Prove setup, wrapper and retirement run under a sole-producer/consumer phase, with no reentry or teardown race. Validate current queue/buffer extent and renderer state.
4. Perform an authorized isolated runtime test of the exact artifact: capture the one-shot frame, confirm unchanged queue prefix and normal return, then exercise native Release and verify no persistent resource growth.

Full per-voice timing, stop/replacement behavior and repeated ending playback follow the first renderer proof. They are not silently treated as prerequisites for seeing the first diagnostic glyphs.

No process-lifetime pin or intentional leak is adopted. If a bounded init/retire phase cannot be established, a process-lifetime reference or strictly frame-borrowed test requires an explicit scope decision and its own documented limits. Neither may be substituted silently for the balanced-reference design.
