# JAM loading constraints 001

Static-only analysis of the original XBE, SHA-256 `ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635`. No game files, builds, ISO, configuration, running processes, emulator, UI or input were changed. Evidence: `work/analysis/jam_loading_constraints_001.json`. Reproduce with `python -B workspace/scripts/analyze_jam_loading_constraints_001.py`.

## Result: append-only layout is incompatible with the identified normal-group loader

Both original and candidate002 global_en.group have group type 0 at file +0x21C. The loader branches on this value at 0x175661. For type != 1 it reads each member sequentially in directory order, using its rounded size, rather than seeking to directory +8 sectors. This is a concrete static incompatibility for the append-only candidate on this path, not merely an unmeasured memory budget.

Original: all 58 declared member offsets equal the sequential reader positions, and the final position is exactly 2,115,584 bytes. Candidate002: 0/58 declared positions match, and 0/58 simulated member byte slices match their declared slices. The first member, global_en.txd, is read starting at 4,096 with a requested logical size of 2,165,928; the candidate directory instead points to 2,134,016. The sequential reader ends at 2,512,896, whereas the candidate file is 4,466,688 bytes. Updating its header payload length and member sector fields does not change those reader positions.

These facts concern this identified path. They do not assert that every possible loader, runtime language or cached-file route has been observed. No runtime crash or acceptance is claimed. Existing structural re-extraction and inverse-preservation checks remain useful but do not establish loader compatibility.

## Joined code evidence

- At 0x175522 the loader reads an initial 0x800 bytes into shared scratch. At 0x175561 it resets the read-overlapped offset to zero; 0x175569 loads header +4, rounds to 0x800, allocates that many bytes, and 0x1755A5 calls transfer helper 0x175A70 for the same rounded extent.
- 0x1755E5-0x175642 relocates the directory and string-table pointers relative to header+0x214. It consumes member count at +0x220 and directory relative pointer at +0x224, steps 0x1C per record, relocates each relative name pointer at record+4, and handles optional record+0x18 relative metadata.
- 0x175661 tests group type at +0x21C. For normal type 0, 0x175790 loads record+0xC, rounds to 0x800, allocates a member staging buffer and calls 0x175A70. The loop only increments the record pointer by 0x1C; it does not load record+8 or install a new file offset.
- 0x175A70 receives the same read-overlapped structure across the header and member calls. Its 0x175B01 loop chunks transfers at 0x20000 bytes. 0x175BDC-0x175BE5 increments that structure's +8 offset by the transfer size. The read wrapper at 0x1D68C6 takes the +8/+0xC explicit offset into the kernel read call. This joins the sequential-position conclusion rather than assuming conventional file-position behavior.
- Type 1 takes a distinct bulk remainder/cache path at 0x175672, using file size minus the rounded header size. It does not establish behavior for type 0 and cannot be used to approve global_en's appended layout.

## Coordinate correction

Directory +8 is an absolute file sector number: `member_offset = sector * 2048`, not `payload_start + sector * 2048`. Original first member sector 2 resolves to 4,096. Existing `analyze_jam.py` already uses absolute file sectors. The preliminary assignment's payload-relative description was incorrect; no existing parser was changed.

## Allocation, alignment and lifetime constraints

Header and member staging allocations round byte sizes upward to 2,048 bytes. Chunk size 131,072 is a transfer granularity, not a maximum member size: the helper loops and advances the output addresses. The worker allocates 262,144 bytes of shared scratch at 0x175267 and frees it at 0x17588D. No hardcoded original 2,115,584-byte payload capacity appears in the recorded path.

Normal member staging pointers are published at record+0x10. The consumer at 0x1751E3 takes one, clears that slot, calls 0x1947A0 and frees the staging allocation after the call (0x17520E). This permits transient staging/consumer allocation overlap and potentially queued staged members; it is not a proof of one-member-only peak residency.

The member-type jump table at 0x194914 routes type 7, used by ABC and strings members, to 0x1948BD: allocate exact record+0xC bytes, copy from staging, and retain the result at record+0x10. Type 4, the TXD, routes to 0x1947BC and invokes stream-based deserialization. Its resulting dictionary pointer replaces record+0x10, and a subsequent callback changes record+0xC. The original TXD byte extent is therefore not a complete measure of dictionary or GPU residency.

The recorded normal-group path does not allocate the complete header +8 payload length as a persistent buffer. Nor does it read stale original extents merely because those bytes remain in an appended file. It follows its sequential schedule, which is already wrong for candidate002. No general claim of no duplicate memory is made: type7 staging overlaps its new retained copy, and TXD transformation allocations are not fully traced.

## Bounded implications and unresolved links

The next implementation direction supported by this evidence is to assess a sequential rebuild preserving directory order, member identity and 2,048-byte padding, with every sector recomputed and every member re-extracted. This report does not create or approve such a build. A code hook is not justified merely to retain an append-only strategy.

Header +4, directory count and member sizes are consumed generically in the inspected path. Header +8 and record+8 are not consumed there; this is not a whole-program nonuse claim. All callers, flags, cache identity/refresh, actual language selection, texture transforms, upload, allocation failure behavior and peak/free memory remain unjoined. Static incompatibility can be established without opening an emulator; runtime acceptance and memory feasibility still require later evidence under the user's UI restrictions.

Nine fully decoded bounded ranges, original/candidate hashes and all 116 member-coordinate comparisons are preserved in JSON. Ranges are explicitly bounded evidence, not claims of complete functions or an exhaustive control-flow graph.

## Follow-up: minimum sequential-repack conditions

A compact-layout simulation using candidate002 logical member sizes gives a final size of 2,512,896 and payload length 2,508,800. All 58 rounded sizes are positive and fit signed 32-bit arithmetic. This is a layout calculation only, not a produced file or memory approval.

The first divergence is member 0: sequential start 4,096 versus declared 2,134,016. After consuming its enlarged, rounded 2,166,784-byte extent, member 1 starts at 2,170,880 instead of its declared 1,777,664. Every subsequent sequential position, declared position and actual byte-slice hash is in the JSON. The first enlarged read would mix the stale original TXD with later original/appended bytes; this is already a wrong input even before the next member is considered.

Within 0x175775-0x17582F there is no per-member type, flag, sector or zero-length skip branch: count controls iteration, record+0xC controls allocation/read, and stride is 28. Type-specific interpretation occurs later. The consumer has a group flag-2 bypass at 0x1751AA, but that is not a change to this worker's sequential read ordering. The separate group-type-1 branch is outside the global_en type-0 scope.

Minimum new-repacker invariants for this path:

1. Preserve the 58 directory identities, order, member types and all untouched metadata, relative names and optional +0x18 pointers. Preserve header size 4,096 and the existing header-relative table layout if no metadata growth is needed.
2. Select the intended bytes for every member, including the four replacements and all 54 preserved members. Lay them out in directory order beginning exactly at the rounded header extent.
3. Set each exact logical size; pad each allocation/read extent to 2,048 including the last member. Set each absolute sector to that member's file offset divided by 2,048. Do not put stale extents or unexplained gaps between members.
4. Set header payload length to final size minus header extent, even though this bounded normal-group reader does not use it. Preserve relevant filesystem/ISO length metadata when a later authorized image is built.
5. Fail on overflow or negative/signed-invalid count/lengths and overlapping writes. Independently verify all 58 declared and sequential extents coincide and both views return exactly the selected bytes; final sequential position must equal file size. Test with the pinned original XBE and do not inherit candidate002's loader-compatibility claim from a structural-only verifier.

These conditions satisfy the identified byte-selection/alignment mechanism. They do not settle TXD parsing, transformed allocation budgets, graphics upload, language/cache selection or runtime acceptance. No existing source asset, candidate, builder or test was changed for this investigation.
