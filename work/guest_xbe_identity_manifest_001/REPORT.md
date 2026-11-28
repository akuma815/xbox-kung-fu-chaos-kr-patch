# Source-bound guest XBE identity whitelist 001

## Result

FILE-ONLY READY, NOT RUNTIME VERIFIED. Seven exact virtual reads total 96 bytes, with no masks or pointer chasing. The offline validator passed 22 synthetic good/bad cases, including the real original XBE as a negative fixture. Every whitelist range decodes to complete x86 instructions.

- `identity_manifest.json`: source identities, disk mapping for all 15 sections, fixed whitelist, all eight original event boundaries, exclusions and claim limits.
- `validate_capture.py`: strict offline capture validation; no debugger/transport capability.
- `SYNTHETIC_CAPTURE.json`: explicitly synthetic example of the expected capture format. Never relabel this as runtime evidence.
- `TEST_RESULTS.json`: synthetic cases and decoded instructions.
- `derive_manifest.py`: reproducible source-only derivation and protection checks.

## Authoritative input

The actual XBE was read directly from selected ISO017 at byte offset 91,541,504, for 3,653,632 bytes. Its freshly computed SHA-256 is `1cea620c68836001d3d193f41085fc6ba8186cd2cd7852a9ccf585b11442f4ce`.

The existing `extracted/disc/default.xbe` is the original, not the patched selected XBE. Its verified SHA-256 is `ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635`. It was used only for the original-boundary comparison and negative fixture, never substituted for actual017.

The selected ISO SHA-256 remains `36322b618b5092e8d2a2d6e91b53259589e75f9fe2134720218cca621f6342e4`. This pass checked selection metadata and ISO size and hashed the actual XBE slice, not the entire 3.49 GB ISO. Full media identity is a separate launch-artifact binding, not a claim derived from these 96 bytes. Other integrated ISOs may contain exactly the same XBE.

All files named in the existing diagnostic-plan and builder009 package freezes were verified. Those files and the original XBE were rechecked unchanged. The selected XBE slice was reread unchanged. Only this new work folder was written. The already completed RSP discovery was not rerun.

## Mapping and byte budget

XBE base `0x00010000`, header size `0x1000`, image size `0x3924A0`, image end exclusive `0x003A24A0`. The section table is at VA `0x0001036C`; the manifest records all raw and virtual extents and verifies all section disk digests. Gaps, BSS tails and unmapped/cross-section spans cannot be translated using a guessed base offset.

All prospective reads lie in `.text`: VA `[0x00011000, 0x002328E0)`, raw offset `0x1000`, raw/virtual size `0x2218E0`, flags `0x16`. These flags specify preloading/executable/head-page-readonly, with writable bit clear. These are source properties, not proof of actual residency or immunity to arbitrary self-modification. No executable bytes are masked to tolerate unknown changes.

| Read | Guest virtual address | Bytes | Purpose |
|---|---:|---:|---|
| entry | 0x001D8CB0 | 24 | Original decoded retail startup boundary |
| selected_revision | 0x00136722 | 37 | Entire modified instruction sequence distinguishing selected XBE from original |
| reader_call_return | 0x001F558C | 9 | Original indirect reader call and return cleanup |
| dictionary_return | 0x001947E9 | 4 | Original return LEA |
| frame_call_return | 0x001A163E | 9 | Original CALL and TEST |
| drain_call_return | 0x001833FD | 7 | Original CALL and shared continuation MOV |
| release_call_return | 0x001F28D5 | 6 | Original CALL and shared continuation POP |

Total: 96 bytes. The last five reads cover all eight boundaries in frozen `address_schema.json`, including return offsets within shared ranges. Their exact bytes and phases are in the manifest. Short boundary fingerprints are not independently strong identities; acceptance requires the complete seven-read set.

The selected-revision range includes every actual017-vs-original changed executable byte. The only other changed bytes are the `.text` disk digest in its descriptor. The ranges do not form a full loaded-XBE hash.

## Early natural-load wait candidate

The on-disk encoded entry is `0xA8E1DB1B`. Retail XOR `0xA8FC57AB` yields `0x001D8CB0`, inside `.text`. Debug XOR gives `0x3C644650`, outside the declared image, and is not adopted. This is an original startup entry, not an injected hook.

A separately reviewed non-patching host breakpoint at this address before natural resume could preserve the earliest game-load observation. This package does not install or approve a breakpoint. Actual breakpoint semantics, stopped-context virtual-memory semantics, accelerator selection and bounded resume/cleanup belong to the independent debugger-contract work. The manifest is compatible with validating all seven reads at a natural entry stop before any later event observation.

An EIP match alone is insufficient. A hit must be followed by the complete whitelist check in one uninterrupted stopped epoch, with the debugger's current virtual address space established. A BIOS-time mismatch can mean not loaded yet. Missing bytes, a miss/timeout, unknown mapping or any altered bytes remain unresolved/fail closed; no scanning, relocation fallback, guest call, EIP edit or forced load is permitted by this package. Disassembly does not prove that the entry will be reached.

## Deliberate mutation exclusions

No header bytes are compared at runtime. Header signature, entry encoding, kernel-thunk encoding and section raw offsets/digests are disk inputs; runtime normalization is not assumed equal to disk. Section reference counts/shared-page counters, import resolution, TLS, data/BSS and runtime objects are excluded.

The actual entry provides direct evidence of one mutation: it loads the certificate pointer from `[0x10118]`, computes available header space and conditionally writes the certificate size via `MOV [ECX],EAX` at `0x1D8CC6`. Therefore even apparently stable certificate structure must not be blindly compared to disk. The instruction bytes performing this write are stable candidates; the memory they write is not in the whitelist.

No runtime relocation information is guessed or masked. Expected code contains fixed absolute operands and exact rel32 calls. A relocated or changed image is not automatically accepted. Matching this small set also cannot prove that no alternate image or copied bytes exist elsewhere.

## Validation use and limits

1. First review the separately established runtime/transport permissions and virtual-memory semantics. This package is file-only preparation.
2. A future collector may issue only the seven specified reads for this identity stage, at one stopped-context epoch. All addresses/sizes are literal manifest entries. Read failure must stop the stage; never fill missing bytes from this manifest.
3. Serialize the bounded capture using the exact example fields, changing provenance to `observed_unattested` only for actual observations. `stopped_context_token` must identify the collector's stop epoch. This text token is bookkeeping, not cryptographic attestation.
4. Run `python -B validate_capture.py <capture.json>`. Inputs above 8192 bytes, duplicate keys, unknown fields, unapproved addresses/read IDs, changed/short/extra bytes, missing context or a wrong manifest pin fail closed.
5. The result is only `BYTE_FINGERPRINT_MATCH_ONLY`. The validator does not attest that a supplied file came from a live emulator. The caller must keep real capture provenance and verified virtual-address-space evidence separate. No full-image, media, EN texture or guest-thread claim follows automatically.

Unknown Xbox thread identity remains explicit. RSP vCPU/thread IDs and a matching stack are not automatically guest-thread identity. The existing guarded stack phases and EN object/lifetime observations remain separate and are not authorized or implemented by this identity package. A full guest-kernel reverse-engineering task is not a prerequisite for the limited byte comparison.

Reproduce locally, with no emulator running needed:

- `python -B derive_manifest.py --check`
- `python -B test_validator.py --check`
- `python -B validate_capture.py SYNTHETIC_CAPTURE.json`
- `python -B verify_package.py`

No runtime/UI/input/socket operation, real Win32 process/TCP operation, game/BIOS transfer, patch injection, product build or existing package edit occurred. No user HDD, EEPROM, save-state, configuration or used private storage was opened. No action was denied, pending or uncertain.
