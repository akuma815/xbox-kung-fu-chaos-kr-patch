# nc_intro offline implementation harness 001

## Result

The requested bounded offline pass is complete. Its models/checks pass, but **placement adoption, native text creation, and native drawing are blocked**. This is a host-only experiment, not an executable payload, installable patch, runtime result, or approval to produce a new XBE/ISO.

All new files are under this directory. No existing project file, source image, current009, live emulator, HDD, EEPROM, UI, or paused title was modified. No new software was installed. No source/audio was uploaded. No external action was denied or left pending/uncertain.

The exact diagnostic remains UTF-16LE `라이트!` with NUL, bytes `7c b7 74 c7 b8 d2 21 00 00 00`, during [1,3) seconds after the movie baseline. This artificial interval is not audio synchronization or a transcript claim.

## What is established

- `header_model.py`: original and current009 are read and SHA-256 bound. A 41-object, 52-typed-pointer header graph is parsed. The proposed metadata shift by 0x38 and 16th-section descriptor are modeled in memory, never written as an XBE. Existing object content, descriptor fields other than declared pointers, section digests, original sections, and exact inverse restoration are checked. See `HEADER_REPORT.md` for remaining metadata/reference ownership limits. Structural success does not establish complete consumer exclusion.
- `hook_lifecycle.py`: four original hook windows are verified against both actual files. Keystone 0.9.2 assembles synthetic-address mock wrappers; Capstone 5.0.7 independently decodes them and checks codec roundtrip. A deliberately limited symbolic interpreter compares displaced effects, stack, general registers, flags, preserved mock FP token, and continuation across 256 seeded cases. This is not a full x86 emulator or ISA-conformance suite. It is not executable proof for a native helper.
- The CALL wrappers call the original function before saving its return state. The draw seam replays `mov ecx,[edi+0xF0]` after restoring helper-entry state. The destructor replays `push edi; mov edi,ecx; mov ecx,[edi+0xFC]`, preserving its changed stack shape. DF is cleared inside the mock helper and original flags restored. Exact native ret-pop sizes are checked for literal factory (12), layout (8), text draw (4), and time wrapper (8).
- Fifteen ownership/timer contract cases exercise exact filename matching, failed node allocation, multiple owners, reinit, unlink-before-destroy/free, idempotent removal, each exit state, terminal-before-first-draw, single factory attempt, half-open timing with low-word rollover, missing movie/readiness, identity/baseline changes, backward time, disabled latch, and 100 rounds of eight-owner creation/destruction with 1,600 balanced synthetic allocations. This proves the abstract protocol, not native resource balance.
- `residency_contract.py`: 21 unchanged disassembled source/current009 ranges and 17 controlled synthetic cases establish a lookup-only preflight and disabled-gate behavior. Detailed native findings are in `RESIDENCY_REPORT.md`.
- The prior design collector reruns with `--check`; original SHA-256 remains `ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635`, current009 remains `1cea620c68836001d3d193f41085fc6ba8186cd2cd7852a9ccf585b11442f4ce`. Existing009 count-loop changes are not changed by any operation here.

## Exact blocked gates

1. **Placement and actual loader acceptance:** The selected runtime is xemu 0.8.136 with the project's configured `bios_retail_4627.bin`. The official xemu XBE parser is an introspection reader, not the guest kernel loader. Its source cannot establish whether that BIOS accepts a changed signed header, shifted metadata, or a new 0x07 preload section. Actual guest loader source/patch policy is unverified. The host model also retains 499 unclassified numeric matches as an audit, not proven references or proof that all consumers were excluded; residual-header ownership is not established. Candidate VA 0x3A3000/file 0x37C000 and metadata/name/refcount allocation are therefore not adopted. The old signature is preserved but its relation to the changed header is invalidated.
2. **Native CPU preservation:** The synthetic helper is integer-only and makes no game calls. No FXSAVE/FXRSTOR sequence is emitted or presumed OS-supported. Native text/allocator helpers require a proven save/restore contract before these mock wrappers can become deployable. The synthetic symbolic FP token does not prove that contract.
3. **Native creation/refcounts and allocation failure:** ABC/texture existence lookup can be non-acquiring. However, the native text constructor increments ABC resource WORD+0x16; no matched decrement was found in the bounded text/glyph destructor paths inspected. This is an unresolved balance contract, not a proven whole-program leak. Additionally, factory list-node and glyph allocation results have unchecked dereferences. Existence preflight alone does not make native creation fail-safe. Do not add a guessed decrement or infer ownership from the abstract model.
4. **GPU capture/apply:** Native sprite draw changes texture/shader/render state and restores defaults in places, not the exact entering state. No complete bounded capture/apply wrapper was established. Neither the final clip restoration nor invented desktop D3D COM indices closes this gate. Draw remains disabled.

No gate was relaxed to make tests green. Passing host checks and failing deployment gates are separate results.

## Smaller feasible next diagnostic

Use lifecycle/timer-only instrumentation with no native text factory, layout, sprite, ABC reference acquisition, or GPU mutation. Its protocol is modeled here. It still needs an adopted placement/loader contract and safe native allocation/free plus CPU-preservation proof before a game artifact may be produced. The next useful evidence is those specific contracts, not another general subtitle scan. Enabling text additionally requires resolving the ABC ownership and native allocation failure paths; enabling drawing requires an exact state restore implementation.

A later product integration must remain source-first, combine current009 writers without overlapping .text-digest owners, relocate the larger default.xbe disc extent, reparse all 400 entries, and perform full protected-media/final-difference verification. None of those product steps ran here.

## Reproduce

From the project root:

    python work/video_subtitle_offline_harness_001/run_checks.py

This runs the frozen evidence checkers without emitting game binaries. Expected terminal summary:

    OFFLINE_CHECKS_PASS; PLACEMENT_ADOPTION_BLOCKED; NATIVE_TEXT_CREATE_DISABLED; NATIVE_DRAW_DISABLED; NO_GAME_ARTIFACT

Machine-readable evidence and text listings are local investigation artifacts. They are not intended as a source-game distribution bundle.

## Qualitative alternative: WMV2 video burn-in with preserved audio packets

No alternative was executed or built in this assignment. Unsupported native wrapper behavior does not mean captions are impossible.

For a small fixed cinematic cue, a separately authorized WMV2 burn-in experiment is likely a smaller engineering surface than closing the native path above. It would replace video frames in the movie, while attempting to stream-copy its existing audio rather than touching game hooks, header metadata, ABI preservation, fonts, reference ownership, or GPU state. Existing movie start/stop/skip behavior would remain the consumer, subject to an actual playback check. This is a complexity comparison, not a finding that the present file can already be remuxed safely.

The burn-in alternative has different gates: confirm the actual WMV2/ASF stream properties and target decoder constraints; preserve video dimensions, frame rate/time base and intended full duration; prove audio packet payload hashes, ordering and relevant timing are unchanged across demux/remux; preserve stream synchronization including the late audio tail; inspect Hangul pixels and compression quality; and rebuild the replacement movie extent/directory through the source-first filesystem plan with all other media protected. Byte-identical ASF files are not expected after replacing video, so packet-level audio preservation must be stated and checked separately from whole-file identity. Successful FFmpeg output alone would not establish Xbox decode acceptance, native skip behavior, or unchanged audio playback.

Costs/limits: video is re-encoded and may increase size or lose quality; captions are baked into the frames and cannot be independently toggled; changing wording/timing requires another encode; every affected movie still needs content/timing review. For the diagnostic, the same artificial [1,3) interval can test pixels but cannot certify speech alignment. Compare one isolated burn-in playback result against the native path's still-open loader, resource and GPU contracts before committing to broader implementation. Root is evaluating this alternative separately; this harness neither executes nor adopts it.
