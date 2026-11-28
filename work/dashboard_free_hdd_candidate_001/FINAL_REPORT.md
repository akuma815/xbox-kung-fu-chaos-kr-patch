# Dashboard-free disposable storage candidate

2026-11-10 UTC. **STATIC PREPARATION AND INDEPENDENT VERIFICATION PASS; NOT RUN.**

## Result and exact files

This package is a new derivative of the user-attached, structurally clean HDD. It removes the only bundled executable so the unverified dummy dashboard cannot be loaded from C. The supplied ZIP, preserved extracted HDD, earlier disposable copy and source synthetic EEPROM remain unchanged. This is not a claim of official release identity or successful boot.

- xbox_hdd_no_dashboard.qcow2: 4,521,984 bytes; SHA-256 032f72e600775f4e85f77624f72e268c6bd409766b373fe1811421ba15f0032d.
- test_eeprom_r1_disposable.bin: 256 bytes; SHA-256 05afc9b0f2c1b3fa98eb0e9921bf8ca6fe7bce46be6733ef2ec352143fd94f62.

Both files have distinct filesystem identities from their preserved sources, are regular single-hardlink files with no reparse components, and were opened read/write without writing. Their bytes were then rechecked. The EEPROM is newly synthesized inert R1-format data, independently verified earlier, not an existing console/account secret. Pairing here means separate prepared input files only, not proven BIOS/locking compatibility. No xemu configuration selects them.

## Exact transformation

The removal plan was reviewed independently before creation. Only these C-partition guest ranges may differ (end-exclusive):

- 0x8CA81004..0x8CA8101A: zero FAT16 entries 2 through 12 (22 bytes).
- 0x8CA91000..0x8CA91040: replace the sole xboxdash.xbe directory record with FF (64 bytes).
- 0x8CA95000..0x8CAC1000: zero the target's eleven owned clusters, including file slack (180,224 bytes).

C root cluster 1 remains allocated. There is no deleted directory record or executable residue in the freed payload. Total planned span: 180,310 bytes; actual changed bytes: 118,710. All other bytes, including QCOW2 metadata, are identical to the preserved input. Reverse restoration of only those spans exactly reproduces the supplied HDD hash eb35d069715dfc0d37cfac086a0b73a89a02e8f12519cd8eda82ad479d1a4eed.

Both the builder and independent verifier checked the persisted output, not only an in-memory plan. Independent verification recomputed the expected entire file without importing or inspecting the builder. C is now empty; X/Y/Z remain empty and E retains only empty TDATA/UDATA. Every original physical QCOW2 cluster, mapping and refcount remains accounted for. No backing file, external data, snapshot, physical alias, orphan FAT allocation or unexplained payload is introduced. The four inactive formatter slots in E were retained and checked as exact inert patterns.

Source ZIP hash remains d9f5a4c1224ff24cf9066067bda70cc8b9c874ea22b9c542eb2edbfc4621bb39. A deliberately repeated builder invocation refused the existing output before writing, and the output hash stayed unchanged.

Evidence: BUILD_VERIFICATION.json, PAIR_PREPARATION.json, independent_review/verification.json and EXCLUSIVE_CREATE_TEST.json.

Reproduce the independent transformation check without writing files:
python -B work/dashboard_free_hdd_candidate_001/independent_review/verify_dashboard_free.py --check

Run normal Python, without optimization flags. The checked scripts are for this exact candidate, not general HDD utilities.

## Remaining runtime gates and minimal future check

File-storage preparation is complete for this dashboard-free candidate. The following are not complete and are not authorized by this document:

1. Establish a fresh private xemu configuration and all writable paths. It must reference only this package's disposable HDD/EEPROM, never an active/default user configuration, old HDD, backup, overlay backing image or save-state. Preserve the input hashes and define the exact process/session owner.
2. Separately establish authorized executable, BIOS/boot-ROM and selected game-disc inputs, and confirm the R1 EEPROM variant is appropriate for the selected firmware. No such files were opened, copied or selected in this task.
3. If a runtime session is explicitly coordinated, perform one bounded boot with the intended game disc already selected. Verify it reaches the disc boot path and record storage/EEPROM errors. There is intentionally no C dashboard: no-disc or failed-disc boot may produce a missing-dashboard/service error. Treat that as a stop condition, not permission to fall back to the original embedded XBE, use another HDD, repair data or change settings.
4. Limit observation to the agreed boot/storage question, with separately established UI/input/audio/network isolation. No debugger, game intervention or additional execution follows automatically. Afterward verify preserved source bytes remain unchanged and record writes only to the new disposable files.

Actual boot, disk locking, correct firmware behavior, game loading, guest-thread/debugger capabilities and natural audiovisual behavior remain untested. Removing the dashboard avoids that specific unverified executable; it does not prove runtime safety or general game compatibility. The supplied image's official distribution identity remains unconfirmed, and this derivative is not an official image.

No emulator, embedded XBE, firmware or game execution occurred. No original/current/historical user storage or settings were accessed. No mounting, UI interaction, input/audio, debugger connection, listening service, process control, installation, upload or deletion of an existing file occurred.
