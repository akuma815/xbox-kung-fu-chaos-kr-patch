# Runtime cache refresh verification 002

PASS: all three removed cache files regenerated and byte-identical to exact008, different from old source

## Finding
All three deleted baseline files were regenerated in the middle cache partition at 0x2EE80000 after the exact008 runtime session. Each full logical file is byte-identical to the corresponding independently named XDVDFS ISO root entry, and each differs from its recorded original-source version.

- loader_en.group: 204,800 bytes; 13 FATX clusters; SHA256 5aab5eae35c6bb34c8521b8ca6dafacd83bcd69d43623e4077161e0aaa6fed7f. Old-source SHA256 64f9b0297bd53f3aaf6403e4eb9c2d7fe0fefc1775284e413fc6c1c0d574c1ca.
- global_en.group: 3,934,208 bytes; 241 FATX clusters; SHA256 cbbbd6054a2cac3da9d3d396bdb0c78570c6059f4ef472d63eadfca9c85f80b8. Old-source SHA256 eb012dd456b59bb37d6e07f39bd2ca8dbba59cbbf62dc65ab42909adc850d9f8.
- front_end_en.group: 387,072 bytes; 24 FATX clusters; SHA256 9557e551705ca50b95bf32be4adc5614a6ec22cd550926cc5012da970941a356. Old-source SHA256 7f96ff60d2eec7fcc91e7670f89aebba61e648b819a2ec89577b9c52d8cc9e64.

## Integrity and scope
- Inspected all three cache partition headers and bounded root-directory metadata. Read payloads only for the three selected group names. No recursion, ID payloads, saves, EEPROM, system/data partition inspection, mount, repair, emulator, GUI, or process operation. Whole-container hashes were opaque integrity reads, not unrelated-file interpretation.
- Selected complete chains have no cycles, exact ceil(logical size / cluster size) lengths, valid end markers, and are disjoint from the root and each other. This is not a full filesystem cross-link or orphan audit against unrelated files. Full cluster lists and directory entries are in evidence.json.
- Runtime target is the prepared separate copy in local_runtime_iso008_002, not prior001 or the source HDD. Prepared baseline SHA256: 5d560c07ca2edcb6aa0614e7ffa51232ec425eccc0ec1f68d15e05552180ffbd.
- Closed/offline state is inherited from the runtime worker closure.json: zero xemu processes at 2026-11-08T04:15:42.9969965Z after clean Alt+F4. No new process check was performed.
- Runtime HDD size: 1542979584 bytes; mtime_ns: 1794111296714708900; whole SHA256: 3e7df4e53dcc0f6db5239269d2721e6562436b02d322b09a938b087601a14dea. Full before/after hashes, size and mtime match each other and the runtime worker closure hash.
- ISO named entries were independently parsed and their complete content compared directly; ISO size/mtime remained stable. Whole ISO SHA256 91c008b970035fc2cedeb505d505b02d273c0603aac2d3b4a5c46d52c8c70b56 is inherited, not redundantly recomputed.
- Original six files and clean offline candidate preservation are inherited from protected_after.json, recorded 2026-11-08T04:15:44.562878+00:00, all seven matching their pre-run hashes. Original HDD SHA256 e618ea7b68f67959365c0087c62bddd051311f6c6014c4b8b6ca7736cb89e8cd. Those source files were not reopened by this verifier.
- Existing files were never opened for writing; all deliverables were created exclusively in this new work directory. Initial verify.py stopped on a misspelled Python encoding before target reads; verify_fixed.py corrected that in a separately created file and completed successfully.

## Reproduction
Run python -B work/runtime_cache_refresh_002/verify_readonly_stdout.py from the project folder. It reads the same fixed target and prints complete evidence without writing. It imports only inspected read-only QCOW2/FATX classes from original_game_cache_readonly_001, disables bytecode writes, and never runs their original main blocks. A changed target or missing historical evidence causes a failed assertion rather than silently changing the evidence baseline.

## Claim boundary
This strongly supports exact008 source-to-cache refresh behavior following selective cache removal. It does not establish a live Z: mapping, every rendered asset memory address, or a whole-playthrough pass. The separately observed Korean menu frame supports only the text/font visible in that frame. No actor or timing is inferred for the runtime configuration changes.
