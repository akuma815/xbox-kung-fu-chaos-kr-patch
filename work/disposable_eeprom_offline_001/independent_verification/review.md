# Independent verification and generator review

Result: PASS for offline R1 format verification only.

The verifier was authored and successfully run before the local generator was read. The generator was subsequently inspected as source only, never imported or executed by the independent reviewer. The reference was the rendered official xemu C/header pages pinned to commit fc24584ce88f0915ad7f04775bb7712c2e3f49ee. No raw endpoint, archive, software download or existing storage input was used.

The independent candidate SHA-256 matches the digest supplied by the parent. The candidate was exactly 256 bytes, a regular single-hardlink file, with no reparse points in the exact candidate path and ancestors. File identity, size and modification time were stable across the bounded read.

32 primitive tests passed: 16 ordinary SHA-1 comparisons with hashlib, 7 resumed-state SHA-1 comparisons with hashlib after one independently compressed prefix block, 3 public RC4 vectors and 6 CRC carry/arithmetic cases. All 2,048 single-bit corruptions were rejected. A further 14 negative cases passed: truncated, oversized, all-zero, all-ones and 10 semantic/default corruptions after recomputing both CRCs. Negative candidates existed in memory only.

Checks include R1 two-stage seeded SHA-1 with a 512-bit prior message length, RC4 decryption and re-encryption, plaintext security digest rehash, both exact checksum ranges, packed offsets, North American region, NTSC-M video, decimal serial, vendor MAC prefix, nonzero synthetic fields, zero padding and the full 156-byte upstream GMT/BST-English user section including zero tail.

Source audit found the generator consistent with the pinned official structure and algorithm: it initializes a fresh 256-byte buffer, uses os.urandom for synthetic fields, carries the upstream serial modulo-10 convention and MAC prefix, computes the prescribed CRCs, and encrypts only the 28-byte security section. It takes no storage input. Exclusive O_CREAT/O_EXCL creation and read-back verification protect against accidentally replacing an existing file. No correctness defect was identified in the scoped offline generation path.

Limitations: this is not a boot, firmware-version, disk-locking, game, localization or runtime compatibility test. A single file cannot prove randomness or freshness; source audit supports the intended generation route. Ordinary CRCs do not protect against deliberate modification and recomputation. Snapshot path checks are not a general defense against adversarial concurrent path replacement. The verifier uses Python assertions and must be run normally, never with -O. Its fixed exact path and exclusive report creation are deliberate one-shot evidence constraints, not a general EEPROM utility. No existing disk, EEPROM, BIOS, save, configuration, game file or cache was needed or opened.
