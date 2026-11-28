# Ending caption 009: exact boundaries, not a runnable diagnostic

## What this package closes

009 makes the acquisition and placement candidates concrete without changing any game image or running the game. It preserves 008 and all earlier packages. It does not emit a complete initializer, approve storage, or claim that only a visibility run remains.

The strongest acquisition candidate is the existing native-reader call at 0x1F558C. Its successful result has not yet been inserted into the named texture dictionary. The source call chain preserves the group descriptor and completion-job context in EBX/EBP. Exact caller-stack guards allow invocation-local EN source validation instead of a racy shared global loading flag. The proposed guards include the bounded global_en.group job name and actual dictionary descriptor, not merely a same-named texture.

Acquisition remains provisional because later wrapper/dictionary extension processing can fail. Publication must correlate with successful dictionary return at 0x1947E9; failure must release the provisional reference without arming. Shared owner state still needs a complete atomic claim/commit/cancel protocol. No initializer is emitted while those transitions and deferred cleanup are unresolved.

## Concrete placement result

The RAM-only structural candidate adds one 4 KiB section at virtual address 0x3A3000 and raw offset 0x37C000. It contains the unarmed 2304-byte data template, the relocated 115-byte wrapper at +0x900, and an unused initialization reservation at +0x980. The reservation is not evidence that a complete initializer fits.

The producer simulation verifies 58 nonoverlapping, source-first Expected Writes, all 5,200 changed/appended bytes, inverse restoration and all 16 final section digests. It exists only as a transient bytearray. No XBE, ISO or payload image was emitted. `placement_evidence.json` distinguishes this complete inert-fixture write graph from the still-empty complete-diagnostic write plan.

Two lower-cost alternatives were evaluated once and rejected:

- A duplicate section table cannot fit in the existing header tail: 24 bytes remain, while table/name/counter need at least 904. Growing headers would overlap the first code section.
- Extending the last existing section is not a transparent storage change. $$XSIMAGE is a 0x1000-byte XPR0 resource. Actual017 exports the entire descriptor-sized section to SaveImage.xbx. Expansion would export diagnostic bytes as part of that image. Existing flags 0x38 also lack the proposed preload/executable semantics; changing them affects the existing resource's loading and protections.

No source padding, BSS or protected image resource is adopted as free code space.

## Why the visibility test is not ready yet

Static blockers remain:

1. A complete provisional capture/commit/rollback and non-reentrant retirement implementation, bound to exact source hooks and ABI.
2. Ownership/reference closure for moved header metadata and residual bytes. Numeric scans and a linear decoder are not a complete computed-reference proof.
3. Complete initialization extent, final relocated machine-code verification, and integration of the larger XBE into the immutable-source XDVDFS build graph.

There are also genuine runtime/loader questions: actual EN job spelling and source identity, owner-thread/drain/teardown relation, new-section loading and protections, and visible glyph output. These are not used to relabel the static blockers as solved.

The source render-return call at 0x1A163E is a plausible cleanup boundary, but GPR preservation and a zero queue count do not prove callback/reentry or complete floating-point-state safety for a newly inserted final Release. A teardown wrapper at 0x1F28D5 can use the nonfinal integer release path only while its original raster reference and CPU-quiescence preconditions actually hold. Neither shortcut is adopted.

## Next discriminating observation, with separate permission

The next useful runtime observation is one focused baseline trace of the intended EN-load-to-frame path on the unchanged actual017 artifact, in separately approved safe test storage. It should record the bounded job/descriptor identity and caller guards at capture, dictionary success/failure, verified thread identity, the relevant frame invocation and index1 drain, and any matching raster teardown/reentry. No active-save HDD should be read or used under the current authorization.

This observation can accept or reject the concrete owner-boundary design. A quiet sample cannot certify universal concurrency safety. It is an observation of the unmodified baseline, not permission to install the current inert fixture. No runtime/UI action was performed or scheduled here.

After the static plan is genuinely complete and a test artifact is separately approved, the first visibility experiment can remain one controlled “자막 확인” owner cycle: initialize/retain, capture one qualified sprite dispatch, disable, and balance Release. It need not implement full per-voice ending synchronization. No process-lifetime leak is silently substituted.

This package fixes the current scope and blockers. Further equivalent counter tests, alternate padding guesses or repetition of the same structural simulation would not improve the next decision.

## Reproduction

Use Python with `-B`:

- `inspect_prepublication.py --check`
- `placement_analysis.py --check`
- `verify_package.py`

The first two tools read source/current017 and prior evidence, then compare only their 009 reports. The last verifies the frozen package and unchanged prior-file pins. No source XBE/ISO, runtime/UI/input/audio, active save/HDD, EEPROM, settings, installation or upload was changed. No protected action was denied and no external write outcome is uncertain.
