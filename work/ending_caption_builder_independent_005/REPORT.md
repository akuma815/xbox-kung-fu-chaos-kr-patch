# Independent audit of frozen ending-caption host model 005

## Outcome

Two reproducible input-validation defects and one conservative range-boundary inconsistency were found. No rollback leak, incorrect release of another live owner, or early reclamation was found in the independently exercised legal host lifecycles. This is not a native readiness statement. The default fixture is not affected by the three findings.

The target PACKAGE_FREEZE.json is SHA256 36aba73d3c7ad58d379a1a996311e621b3a7973bacce853e84ab317bce64cbcf and REPORT.md is 866e5862052ea10be67a0a201f2f87a1def47b945daed46e6467d283d4cd51fa. The script verifies the freeze and hashes every file in 005 before and after. All target hashes remained identical, including the directory file population. The external allocation-plan dependency is separately pinned in audit_results.json. No 005 file was edited.

## Findings

### F1: Refcount numeric type is not validated (bounded host validation defect)

Resource.acquire and OwnedCaption.validate test the numeric interval, but do not require an integer count. An ABC resource with count 65534.5 is accepted by prepare, becomes 65535.5, and completes layout-fixture/submit/retire/drain/reclaim. That retained value exceeds the implied 16-bit maximum and cannot represent a reference count. The original fractional count is restored, so this is not an observed rollback leak.

Suggested next revision: require actual integral counts before acquisition and enforce the same rule in Resource.acquire/release; explicitly choose whether Python booleans are allowed. Add rejection assertions for fractional and boolean counts without changing owned-resource state. This concerns malformed host inputs, not actual native reference-field behavior or evidence that a native caller supplies fractions.

### F2: Rectangle fit is checked in a different representation from stored coordinates (bounded host validation defect)

The diagnostic width is 70.19999694824219. Rectangle (40, 390, 110.19999695824218, 450) satisfies width < x1-x0 during validation. The stored float32 rectangle becomes (40, 390, 110.19999694824219, 450), making the stored extent equal to the width, violating the exact strict-fit predicate. prepare still succeeds. This establishes inconsistent host validation, not visible clipping or native layout failure.

Suggested next revision: normalize the rectangle to the exact stored float32 representation first, validate bounds and fit against that representation, then store those same normalized values. If native arithmetic uses a different representation, keep that distinct pending the 006 ABI/layout investigation.

### F3: Upper bound rejects the final aligned non-wrapping extent (low-priority range-contract clarification)

For a half-open 32-bit address range, start+size may equal 0x100000000 while every occupied byte remains <= 0xffffffff. Current checks use start <= 0xffffffff-size, excluding the following mathematically valid aligned ranges:

- Arena: start 0xfffff470, size 2960.
- ABC: start 0xffffa254, size 23980.
- Descriptor: start 0xffffffe4, size 28.
- Texture: start 0xffffffe0, size 32.

This is false rejection, not unsafe acceptance. No claim is made that these locations are usable Xbox guest allocations. Either describe the intentionally narrower address domain or, if the contract is truly the full 32-bit byte domain, validate exclusive end <= 2**32. Do not broaden native guest addressing based on this host-only test.

## Independently exercised scope

The audit inspected the complete builder.py, its producer transaction tests, field fixture, report, and frozen manifest. It used new focused counterexamples rather than rerunning the producer's 494-store/ten-stage/100-cycle checks to increase counts:

- Exact adjacency versus four-byte crossing of each resource extent with the arena, from either side, against an independently expressed half-open interval oracle.
- A second caption sharing the same actual Resource objects while the first owns a saturated texture count. Rejection preserved the first caption's bytes and both resource counts.
- Two independent arenas sharing resources, with real host submissions, truthful drain, resubmission of the first owner, reverse retirement order, stale stop token, and reclaim blocked until each outstanding queue drains.
- A completed prior lifetime followed by a second-acquisition refusal: the new transaction clears its token, bytes, metrics and ownership and restores the earlier successful acquisition.
- Malformed numeric counts, rectangle serialization precision, and the top-of-address-space boundary.

The pairwise overlap implementation is sound for the declared sizes and ordinary integer addresses inspected here. Resource objects are treated as canonical ownership objects; independent wrappers for the same native allocation are not evidence of independent native refcounts. An allocator or adapter must establish canonical identity and disjoint live arenas before extending this single-arena model.

## Limitations

The model explicitly assumes stable external ownership, no acquisition mutation before failure, no release failure, unique owner/generation tokens, and truthful current drain notifications. This audit does not reclassify violations of those prerequisites as discovered model defects. The callback has no generation parameter, so a native adapter still must supply an actual current drain proof rather than forwarding stale/duplicate completion events indiscriminately. Concurrency, live group unload, GPU completion, actual ABC/texture acquisition/release, native layout, x87 behavior and event ABI were not established. The separate 006 investigation remains authoritative for its own native scope.

No emulator, UI, input, audio output, HDD, EEPROM, settings, installation, upload, source image write, or game patch was used. Only this independent audit directory was written. Python bytecode writing was disabled.

## Reproduction

From this directory run:

    python -B audit_host_contract.py --check

Without --check the script regenerates audit_results.json only here. Findings are asserted as current counterexamples, not marked passing desired behavior. A repaired future revision needs a separately pinned audit target and reversed assertions for F1/F2. The existing 005 remains immutable.
