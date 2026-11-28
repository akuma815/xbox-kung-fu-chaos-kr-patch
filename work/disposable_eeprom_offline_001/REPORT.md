# New synthetic EEPROM: offline verification complete

2026-11-10 UTC. Status: **EEPROM OFFLINE STATIC PASS; HDD/EEPROM PAIR NOT READY; NOT RUN**.

## Result

A fresh, independent 256-byte R1-format test EEPROM was synthesized and verified without reading any existing user EEPROM, HDD, clone, save-state, configuration, BIOS or game file. This file contains only newly synthesized inert emulator-test fields. It is not a live account credential, an access grant, a firmware image, or a copy of user data.

File: test_eeprom_r1.bin
SHA-256: 05afc9b0f2c1b3fa98eb0e9921bf8ca6fe7bce46be6733ef2ec352143fd94f62
Variant: R1 only. Size: 256 bytes.

The generator is a small local Python standard-library adaptation of the official installed-version xemu structure and generator. It is not an executed download or an invocation of xemu. Source commit, license, attribution, layout, retained behavior and intentional changes are in NOTICE.md and SOURCE_PROVENANCE.json. Raw upstream source/archive downloads previously denied were not retried or acquired by alternate routes.

## Verification

- Five generator test methods passed, covering standard SHA-1 boundary lengths, public RC4 vectors, CRC carries, synthetic in-memory format and invalid input rejection.
- The exact output was created with O_EXCL, read back, checked as a regular single-hardlink file, and checked for reparse points in its path. A second creation attempt was deliberately rejected before write; the file hash stayed unchanged.
- A separately authored verifier was completed and run before its author read the generator. It never imported or executed the generator.
- Independent verification passed 32 primitive tests: 16 standard SHA-1 comparisons, 7 resumed-state SHA-1 comparisons, 3 RC4 vectors and 6 CRC cases.
- R1 decryption, security-section rehash, both CRCs, packed offsets, region/video/default user section, synthetic-field shape, zero padding/tail, exact length and file identity passed.
- All 2,048 single-bit corruptions and 14 additional malformed/semantic cases were rejected in memory, for 2,062 negative tests. No corrupted candidate was written.
- Subsequent source audit found no scoped defect. The generator consumes fresh operating-system randomness without using any existing storage. A single resulting binary cannot itself prove entropy or provenance, so creation evidence and source review are retained separately.

Independent evidence: independent_verification/verification_report.json and independent_verification/review.md.
Creation evidence: CREATION.json and GENERATOR_TESTS.json.

## Reproduce without changes

Run normal Python, without -O:

python -B work/disposable_eeprom_offline_001/verify_package.py

This checks pinned package bytes and repeats the independent positive and negative tests. It reads only this new package and writes nothing. The one-shot generator and one-shot original verifier refuse existing outputs and need not be rerun. PACKAGE_FREEZE.json pins final package files; it is a reproducibility manifest, not a cryptographic authenticity signature.

## What remains unresolved

No HDD was created. HDD_ASSESSMENT.md records why the accessible official build recipe does not provide a sufficiently complete from-scratch FATX initialization specification and depends on tooling absent from the bounded PATH discovery. No denied archive was downloaded, reconstructed, mirrored or used as a source.

This EEPROM has not booted and is not declared compatible with a selected BIOS, disk locking, game, saves, emulator session or target hardware revision. Only its specified offline R1 format and this implementation were checked. No private xemu configuration, writable-path isolation, runtime storage pair, diagnostic endpoint or session was created or authorized by this package. The HDD/EEPROM prerequisite is only partially progressed.

Existing user storage and frozen earlier project packages remain untouched. No UI, input/audio, sockets/service, debugger, process control, installation, firmware/game transfer, upload or deletion occurred. Only files in this newly created package were written; no existing file was overwritten by data generation. Raw generated key/identifier bytes are absent from reports.

The file must remain disposable and offline. Any future use still needs separately established safe storage/configuration, correct variant selection and explicit runtime scope. Static validation does not establish boot or locking compatibility.
