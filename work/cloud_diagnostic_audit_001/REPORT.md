# Cloud diagnostic audit 001: blocked materialization, local gap review only

## Result and evidence boundary

**CLOUD_PACKAGE_BYTES_UNAVAILABLE. CLOUD_CODE_UNAVAILABLE. NO_CLOUD_COMPARISON_PERFORMED.**

The requested bundle could not be materialized: the authorized Library operation returned HTTP 403 `scope_violation` before action invocation because the file is outside the Library folders selected for this turn. No bundle bytes were transferred, extracted, executed, installed, or audited. The failed operation was stopped; no alternative route or retry was used. The bundle directory remains empty.

Library reference: `libfile_fde3_f-e441c1769c68819181a1ae638e059373_e1904f4550408191bf522d7d372537a9`.

The parent reports that the cloud work passed isolated xemu offscreen initialization and tool unit tests only, with no game/subtitle execution proof. This is **reported background, not independently inspected evidence**. No test names/counts, package manifest, source code, logs, xemu version, platform, storage chain, graphics driver, or launch configuration from that package were available here. Do not infer any of these from the word “cloud.”

This report is a bounded review of already authorized local records. It is not a substitute cloud artifact or a successful comparison. Newly fetched current Library transfer helpers are stored under `_transfer_helpers/`, but were not run. They are neither cloud diagnostic bundle contents nor reusable game-tool evidence.

## Preserved baseline

- Source checkpoint: `docs/STATUS.md`, checkpoint063, November 9, 2026 UTC. Its historical paused status was not edited.
- The user has since requested resumption. This does not itself enable UI, debugger connections, xemu control, game execution, or storage access in this review.
- current017 remains selected. current018 is a development-only static artifact, NOT_SELECTED, NOT_RUN, with wording/layout UNAPPROVED. No game image, selection, settings, save, HDD, EEPROM, process, or UI was accessed or changed here.
- Local diagnostic plan: `work/ending_diagnostic_plan_001/PACKAGE_FREEZE.json`, status PLAN_ONLY_EXECUTION_NOT_READY. Stored plan SHA-256: `00b0a1ae2d8e32c045a374930aa15ed6cd4223c391f8f4559c993e4aee0482ac`.
- client001 remains an unfinished historical draft. Its PAUSED.md requires session invalidation after unrecovered RSP errors, 32-bit i386 core-register validation, and correction of the regex warning. The independent client002 work is separate and was not audited here.

## What the local evidence actually establishes

### xemu version and platform

CAPABILITY_REPORT.md identifies a previously inspected Windows PE x64 xemu executable at version 0.8.136, embedded commit `fc24584ce88f0915ad7f04775bb7712c2e3f49ee`, 22,258,780 bytes, SHA-256 `7da537938ea2ac09f894186ba793c9ae51dff37c95903b0002273b8d363818b7`. This review read the report, not the executable; the current installed bytes were not reverified.

That prior inspection found GDB remote-stub, QMP, HMP, trace and memory-dump strings. It did not prove a listening endpoint, negotiated packet layout, actual command registration, address basis, breakpoint implementation, cleanup, or guest-thread identity. Cloud xemu identity/platform is unavailable, so source/build/OS equivalence cannot be evaluated.

### Protocol assumptions and fixture coverage

The local design requires bounded RSP framing, checksums, acknowledgments, escaping/RLE, partial packets, timeouts and disconnect handling; negotiated target/register descriptions; stop parsing; bounded memory reads; owned control state; and no blind retry of uncertain control commands. QMP greeting, request-ID and asynchronous-event validation are separate. One execution-control owner must prevent RSP/QMP races.

The unfinished client001 is deliberately restricted to an exact in-memory FixtureTransport. This review did not import, compile, execute, or test it. A successful fixture suite would establish behavior for its asserted synthetic inputs, not an actual xemu connection.

Concrete client001 findings, forwarded to the independent client002 worker:

1. `diagnostic_client.py:221` rejects JSON NaN/Infinity tokens using `parse_constant`. A numeric-overflow case such as nested `1e999` also needs rejection, because ordinary floating-point parsing can yield nonfinite values without using that callback. This is a static test recommendation, not a reproduced result.
2. Lines 225-226 allow QMP `qmp_capabilities` and `query-status` only. The future capability-discovery plan additionally names `query-commands` and `query-qmp-schema`. Document the omitted discovery as an unmet future interface requirement rather than claiming the plan is implemented; do not open arbitrary HMP forwarding.
3. Line 161 rejects target-description XML includes. A target.xml that refers to included register files must remain unsupported unless a bounded, independently reviewed include implementation is later provided. “i386” alone does not establish register offsets, widths, endianness or packet compatibility.
4. The 256-byte per-read limit at line 18 is not the plan's cumulative 512-byte event budget, 64 relevant events, 32-KiB total log budget, 256 candidate limit, 120 resumed seconds and 10-minute wall budget. The bounded observation/event controller remains separate from a packet client.
5. Lines 187-194 validate only caller-supplied byte ranges. Matching these ranges does not establish whole actual017 RAM/source identity, cryptographic texel identity, or Xbox guest-thread identity.
6. The paused document's invalidation/core-width/regex issues remain client001 historical deficiencies. This report makes no claim about whether concurrent client002 work has fixed them.

### Bounded game observation still required

The frozen plan targets one EN dictionary load, one qualified graphics frame and its index-1 drain, plus a matching natural raster release if it occurs within the authorized window. It does not target four-star Tomb Robber replay, caption injection, ending speech synchronization or a full playthrough.

Exact plan points, for review only:
- reader_return 0x1F5592: before ADD ESP,12; P=ESP, guards P+0x2C and P+0x68, output argument P+4 pointing to P+0x20. Replacement-wrapper and post-cleanup offsets must not be substituted.
- dictionary_return 0x1947E9: C=P+0x30, preserved EBX/EBP and caller guard C+0x38; EAX is result before descriptor store.
- frame_call/return 0x1A163E/0x1A1643: paired stack F and owner identity.
- drain_call/return 0x1833FD/0x183402: queue index 1, outstanding invocation token and return ESP=Q+8. The return PC is shared.
- raster_release_call/return 0x1F28D5/0x1F28DA: matching live raster/native pointer and ESP=T+4. The continuation is shared; no post-release dereference is allowed.

Failure/absence conditions are not passes: dictionary failure forbids stale wrapper/raster/native dereferences; shared return PCs require matching outstanding calls; absent natural release or its return is unresolved; no forced release, unload, quit or state edit may manufacture completion.

QEMU vCPU/host thread IDs are not Xbox guest threads. Without a verified guest-aware mapping the guest-thread field remains null/unknown and concurrency claims remain unresolved. CPU drain completion is not GPU completion. Stops/breakpoints alter execution timing, so a diagnostic trace cannot establish natural audiovisual timing.

### Storage isolation

The local records establish no approved clean test HDD/EEPROM pair. Original/active HDDs, their backups, historical cache-cleaned clones descended from them, existing EEPROMs and save states are not usable bases under the current plan.

A future separately approved pair needs verified clean provenance, correct format/boot/locking compatibility, independent paths and configuration, backing-chain independence and no aliases/hardlinks to protected storage. A snapshot still reads its base and does not isolate EEPROM/configuration by itself. A new config filename does not prove all caches/logs/writable paths are private. An offscreen initialization claim supplies none of these proofs.

This review did not open, hash, copy, create or modify HDD, EEPROM, BIOS, game or save files, nor inspect active settings or running processes.

## Reuse assessment

**No cloud code or test is approved for reuse from this audit**, because neither its bytes nor its asserted coverage was available. Parent-reported initialization and unit-test success cannot close a local Windows or game-runtime gate.

The frozen local plan can be reused as a requirement/source-point specification with its existing baseline pins and limitations intact. The historical client001 draft can inform synthetic regression cases, but is not a verified debugger. No test result transfers from cloud to Windows merely because the interface names match.

If authorized package access becomes available in a future task, that task must first preserve the archive unchanged, inventory its paths before bounded extraction, reject traversal/symlinks or unsafe member types, pin the bytes, and inspect its code/logs without executing it. Then compare actual test cases and build identity to this requirement list. This is a future condition, not an action scheduled or attempted here.

## Remaining evidence gates

1. Independently finish and review client002's fixture-only implementation, malformed/partial/error cases, session invalidation and uncertain-control state. Keep claims at tested synthetic scope.
2. Establish actual installed Windows xemu identity and an explicitly authorized isolated transport/session, with clean independent storage and a documented graphics/input/audio policy.
3. On that separately authorized session, verify real QMP command/schema negotiation, RSP target/register descriptions and stop behavior; do not treat XML includes or unsupported packets as permission to guess.
4. Verify breakpoint capacity/implementation/removal and distinguish unchanged disk bytes, guest RAM/register intervention and timing alteration.
5. Verify selected actual017 RAM/instruction/source identity and bounded event/shape adapters; establish guest-thread mapping or retain an explicit unresolved limitation.
6. Capture the bounded EN-load/frame/drain/natural-release sequence with context and safety guards. This supports only the observed sequence and does not prove universal reentry safety or private-reference rollback.
7. Keep game/subtitle rendering, natural audio/video timing, target loading/hold/fade/drain/transition/skip/reentry/nc_intro regressions and release readiness as separate, unperformed claims.

## Artifact verification

`SOURCE_PINS.json` records the local files read for this review, their hashes and the frozen plan's eight-entry hash comparison. `AUDIT_RESULT.json` records the failed transfer and claim boundaries. `OUTPUT_MANIFEST.json` records the report and metadata digests. No bundle digest or archive manifest exists because no bundle bytes were obtained.

