# Disc-error fallback PNG development candidate 001

Selected Galmuri11-Bold 12px art is preserved pixel-for-pixel, including independent font rerender and 640x480 fallback composition equivalence. One unchanged two-sentence translation, two source representations; this changes only the fallback PNG. Native load_error and loading-logo archives are untouched.

Source PNG is opaque RGB, 512x256, 8 bits/channel, no palette/transparency/interlace. Original IHDR, gAMA (22727/100000), cHRM and IEND payloads are retained exactly; only IDAT changes. Proposal RGBA alpha was verified fully opaque before lossless RGB extraction. No scaling or color conversion was applied. PNG decoder display may apply the original gamma/chromaticity as before; raw pixel equivalence is not a human perception approval.

Candidate: 1249 bytes, SHA-256 225801bbe6932d4f002469435f32d73bfe5eb939fc9cd3c2e33b251a8ee05ed2. Source: 6121 bytes in 3 sectors (6144 bytes). Retained-byte no-op is exact original identity, not a claim that recompression reproduces original IDAT. Deterministic filter-0 zlib-9 encode/redecode is checked. Valid-CRC dimension mutation, CRC damage, truncation, valid-PNG art corruption, missing cmap glyph, protected-background corruption and create-only collision are rejected.

Both original and current010 were independently reparsed read-only. Their named loadfail/load_error_en.png entry, actual bounded payload and full 6144-byte extent are identical; this file was not relocated in current010. No whole-image hash was recomputed. Current010 recorded hash is a contextual identity only, not reverified here.

Proposed source-first writes are payload at 1569959936 for 1249 bytes and 4-byte directory length at 1569957896. Preserve original unused residual bytes to the extent boundary, including original 23 bytes of padding. The new logical file ends at IEND with exact directory length; no stale residual bytes belong to the PNG. Sector pointer and ISO size remain unchanged. Integration must enforce these checks and reject overlapping writes; this proposal is not an ISO build or runtime proof.

No UI, emulator, error induction, HDD, EEPROM or uploads. Human presentation NOT_RUN; runtime NOT_RUN; independent candidate review pending. Development only, non-distributable. Frozen input hashes and outputs are in manifest.json. Reproduction: run prepare.py in a fresh copy of this output directory containing only prepare.py; existing outputs deliberately cause failure.
