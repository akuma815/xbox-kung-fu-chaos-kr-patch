# Attached HDD: static validation and disposable preparation complete

2026-11-10 UTC. **STATIC FILE PREPARATION PASS; OFFICIAL RELEASE IDENTITY UNCONFIRMED; NOT RUN.**

This final result supersedes the initial materialization blocker described in REPORT.md and ATTACHMENT_STATUS.json, which remain historical records. The first supported transfer failed on Windows metadata application and left the destination empty. After explicit authorization of one corrected retry, the same prepared transfer succeeded through the unchanged official helper and existing Windows ADS metadata adapter. Identity/version metadata were applied and independently read back. No older denied release URL or bundle was retried.

## Input provenance

The user supplied the file in the current task, identified by the parent's exact attachment reference libfile_8e98ff7653588191a6448653100e27e1. This is not a reconstructed user quote. The service resolved it to xbox_hdd.qcow2.zip, version 0, 68,552 bytes. The canonical identity is retained in MATERIALIZATION_COMPLETED.json and the original file's metadata streams.

The content matches the official legacy template's described layout: three empty caches, empty E:/TDATA and E:/UDATA, and one C:/xboxdash.xbe. A targeted public hash search found the extracted HDD SHA-256 in a third-party RetroBIOS catalogue, but no verified chain from a published official release hash was established. That corroborates a known byte variant, not its official origin, license or executable trust. No catalogue files or firmware were downloaded. Filename, timestamp and compressed size alone are not proof.

Classification: **user-provided image consistent with the documented legacy template structure; official distribution equivalence unconfirmed**. No redistribution is authorized or performed.

## Preserved bytes and exact candidates

All paths below are beneath this package.

- incoming/xbox_hdd.qcow2.zip: 68,552 bytes, SHA-256 d9f5a4c1224ff24cf9066067bda70cc8b9c874ea22b9c542eb2edbfc4621bb39. Exact supplied ZIP preserved.
- supplied_original/xbox_hdd.qcow2: 4,521,984 bytes, SHA-256 eb35d069715dfc0d37cfac086a0b73a89a02e8f12519cd8eda82ad479d1a4eed. Exact archive member preserved.
- disposable_pair/xbox_hdd_disposable.qcow2: full independent byte copy of the supplied HDD, same size/hash, different filesystem identity. It retains the unverified XBE and is **not the preferred runtime candidate**.
- disposable_pair/test_eeprom_r1_disposable.bin: 256 bytes, SHA-256 05afc9b0f2c1b3fa98eb0e9921bf8ca6fe7bce46be6733ef2ec352143fd94f62. Separate copy of the independently verified synthetic EEPROM, not an existing user EEPROM.

A separately authorized dashboard-free derivative is recorded in sibling work/dashboard_free_hdd_candidate_001. Its final report determines that derivative's exact status. No configuration has selected any file.

## Validation evidence

The ZIP has exactly one ordinary unencrypted file, with a safe basename, bounded decompression size and matching CRC. No path traversal, link, executable host script or extra member was extracted.

QCOW2 v3 declares an 8 GiB virtual disk and 64 KiB clusters. It has no backing file, external data, encryption, snapshots, dirty/lazy flags or unsupported features. Its 69 physical clusters comprise 60 mapped guest clusters and 9 metadata clusters; reference counts match exactly, with no aliases or orphan allocations. Header/L1 padding and extension bounds were checked.

FATX inspection covers all five fixed partitions. X/Y/Z are empty; C contains only the 172,032-byte xboxdash.xbe (SHA-256 338e6e203d9f1db5f2c1d976b8969af42049c32e1a65ac0347fbc6efcf5bd7c6); E contains empty TDATA/UDATA. There are no deleted records, orphan FAT chains or unexplained free-space payloads. Four unused child-directory slots are constrained to their exact inert FF-filled attribute/cluster pattern; arbitrary data after a directory terminator is not ignored. The 512 KiB config area is zero except for the BRFR signature. Nothing is interpreted as user saves or account data.

Main and independent implementations agree. The main inspector rejects 17 synthetic corruptions covering backing/external data, snapshots/encryption, aliases/refcounts, config/FAT/entry/tail contamination. All mutations were in memory. The original inline independent reports are retained; independent_review/verify_review.py is explicitly a subsequent independent reimplementation that reproduces and strengthens those facts, not an alleged preserved copy of the original inline code.

Reproduce the independent result without writing files:
python -B work/attached_hdd_validation_001/independent_review/verify_review.py --check

The new writable HDD and EEPROM were opened read/write without writing, then rehashed. Each is a regular single-hardlink file with no reparse component and a filesystem identity different from its source. Original ZIP, extracted HDD and synthetic source EEPROM remain unchanged.

## Boundaries

The static clean-data, independent-copy and supported-file-transfer subgates are satisfied. The statement 'official file' and runtime readiness are not established. No xemu, embedded XBE, BIOS or game was executed. No mounting, emulator/debugger connection, settings change, listening service, installation, upload, explicit deletion or existing user-storage access occurred.

Before a future run, use the separately reviewed dashboard-free candidate if accepted; recheck its pins, private configuration and writable-path isolation, approved firmware/game inputs and EEPROM variant, execution ownership and stopping conditions. Do not fall back to a configured user disk or the unverified dashboard. Boot and locking remain untested.

## Public references

- Official template description: https://github.com/xemu-project/xemu-hdd-image
- QCOW2 format: https://www.qemu.org/docs/master/interop/qcow2.html
- Xbox fixed layout: https://xboxdevwiki.net/Hard_Drive
- FATX overview: https://xboxdevwiki.net/FATX
- FATX detailed community notes: https://hackmd.io/DXo0p8VnQLy3XQ7YR1Ny_w?view=
- FATX EOC definitions in historical implementation: https://lists.debian.org/debian-kernel/2008/07/msg00214.html
- BRFR recognition: https://xboxdevwiki.net/Porting_an_Operating_System_to_the_Xbox_HOWTO

The community format notes include uncertainties. This report is limited to the exact observed profile and independent byte-level checks, not a general FATX certification.
