# Independent review: one-shot integer append wrapper

## Result

**Pass for the stated bounded static review, not for installation or native execution.** The final 115-byte wrapper is internally consistent with the proposed one-shot append contract and the original queue-drain call ABI. The reviewed bytes contain no native layout call, resource operation, floating-point/SIMD instruction or hidden indirect transfer.

The producer addressed two review qualifications: normal 32-bit non-debug entry is required for the EFLAGS claim, and the prospective hook CALL relocation is recorded separately from the wrapper's three external references. It also explicitly requires a borrowed resource lease to remain valid across skipped/retried drains or to be disarmed before that lease expires.

Reviewed input SHA256:

- wrapper_plan.py: 39a4b3b3120c49575c7b06b9cab0246b7f1fe1d366e8c7771d45d7814b88c90d
- wrapper.asm: 58cc57dcefdbcccdead0f98ca99c0c30ecf07024931a15181dce0778ad4272f2
- wrapper_review.json: e4503f7ab25e75f8025d94514db9c2fe712a25e744eb9ad0385e4d6aefe4bff8

No producer module was imported to derive the following conclusions. The review decoded the emitted byte arrays independently, used independently specified instruction boundaries and branch/write expectations, and read the source executable from the selected actual017 image.

## Original call and stack contract

The actual017 XBE hash is 1cea620c68836001d3d193f41085fc6ba8186cd2cd7852a9ccf585b11442f4ce. At 0x1833FD, exact bytes E8 1E 70 EB FF decode to CALL 0x3A420, with return address 0x183402. The call site is shared by queue indexes 0, 1 and 2. Both original drain exits retain RET 8.

At wrapper entry, let ESP be S:

- [S] is the original return address.
- [S+4] is the queue pointer.
- [S+8] is the queue index.
- PUSHFD and PUSHAD together consume 36 bytes, so the queue and index become [ESP+40] and [ESP+44]. The emitted instructions use those exact offsets.
- POPAD and POPFD restore the original integer register state, ordinary EFLAGS and ESP=S before the tail jump. The drain receives the original stack arguments and return address; its RET 8 returns to the original caller with the same stack cleanup.

PUSHFD/POPFD is not equivalence for arbitrary debug/virtual contexts. The accepted contract requires VM, RF and TF clear and normal 32-bit execution. The wrapper adds 36 bytes of transient stack writes, whose valid mapping/headroom remains a placement precondition. It does not alter x87 or SIMD state itself; the original drain remains responsible for its existing behavior.

## Control flow and stores

Each placement contains 38 decoded instructions covering all 115 bytes. All nine skip branches target offset 108, the common POPAD/POPFD restore sequence. The only backward branch is offset 94 to offset 83, with EDX initialized to 10 and decremented once per loop. The only external control transfer is the final JMP 0x3A420 at offset 110. There is no CALL or RET inside the wrapper.

Index 0/2 calls skip before touching owner or queue data. Index 1 requires armed==1, a nonzero queue matching both the live global and expected owner field, a nonzero matching buffer, the expected 256-slot capacity contract, and an unsigned queue count <=246. High-bit values and negative DWORD encodings reject.

Besides the saved stack, the only explicit writes are:

1. Offset 83: ten DWORD suffix slots, buffer + 4*(old_count+j), with j from 0 through 9.
2. Offset 99: queue+0x14 receives old_count+10, after every suffix entry exists.
3. Offset 102: owner+0 receives zero, disarming this successful append.

Since old_count<=246, the largest suffix slot is 255 and the committed count is at most 256. The original queue prefix is untouched. This arithmetic does not prove that the native buffer really owns 1024 mapped bytes; setup and lifetime evidence must establish that.

Queued sprite pointers are owner+64+224*j. The final sprite begins at offset 2080, its full sprite and geometry pair ends at offset 2304, and the sequence agrees with the fixed 007 payload. No runtime text, glyph or ABC pointer is generated.

These writes are safe as a transaction only under the explicit sole-producer/consumer and stable-owner preconditions. No lock, rollback after a memory fault or concurrency protection is implemented. A successful disarm records one dispatch, not rendered pixels or GPU completion. Skipped drains leave armed set, so lease expiry requires explicit disarm or retention across retries.

## Relocation and emitted-byte checks

The wrapper has three external reference fields:

- Offset 10: owner absolute DWORD.
- Offset 29: revision-pinned queue-global address 0x38DA10.
- Offset 111: signed rel32 displacement from wrapper end to 0x3A420.

Independent rebasing of the first case's owner field and drain displacement produces the second case byte-for-byte. Internal branches are unchanged. The queue-global field is unchanged because both cases target the same executable revision.

The hook is a separate prospective CALL rel32 at 0x1833FD, with displacement field at 0x1833FE and origin 0x183402. The review independently encoded and decoded that CALL for each synthetic placement; neither was applied. No instruction relocation or overwritten prologue is hidden in this hook proposal: it replaces a single complete five-byte CALL only if later placement and expected-write review approves it.

At synthetic code/owner addresses 0x10010000/0x10000000, wrapper SHA256 is 6b70460b6c0655a56514921b83c3918889192f4bf37fd2c826e63e2dde8dede4. At 0x11010000/0x11000000, it is cf5ecd7bda6fd58819c78a6411e23a40a30373ca38770c9e08bd8149cc20b611.

Capstone 5.0.7 decoded every byte. Keystone 0.9.2 independently reassembled each decoded instruction at its original address, yielding exact byte identity for all 76 instruction instances across the two placements. This is a per-instruction byte roundtrip over the emitted code, **not native CPU execution, complete IA-32 semantic validation, full ISA coverage or a proof of arbitrary assembler/disassembler correctness**.

## Remaining gates and next action

- Actual code/data placement, mapped extents, stack headroom, guest-loader acceptance and exact final Expected Writes.
- The queue object's and buffer's true lifetime/capacity, plus exclusion of concurrent producers, consumers and teardown.
- A valid initialized 2304-byte payload and all 21 data relocations before arming.
- Actual texture identity, native retention and GPU-safe retirement. The wrapper neither acquires nor releases resources.
- A deliberate arming/disarming and observation plan for the first visibility test, separate from eventual per-voice synchronization.
- Independent verification at final placement, followed by authorized native execution and visual/lifetime observation.

On this evidence, continue exact placement and ownership planning. Do not install the hook or equate the one-shot queue commit with a successful renderer PoC.

The review wrote only wrapper_independent_review.md and wrapper_independent_review.json. It did not execute generated code, alter any XBE/ISO, access runtime/UI/input/audio, read a save/HDD, install software or change settings. No operation was denied or has an uncertain outcome.
