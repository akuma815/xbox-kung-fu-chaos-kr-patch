# Original game cache: read-only inspection 001

## Result

The original source HDD contains a real FATX filesystem file `global_en.group` whose complete bytes equal the immutable original game group and differ from exact ISO008. `loader_en.group` is also original, not ISO008. This is filesystem/path/allocation-chain evidence, not a byte-string search.

All four requested files are in the root of physical cache Partition4, virtual disk offset `0x2EE80000`:

- `global_en.group`: 2,115,584 bytes; SHA256 `eb012dd456b59bb37d6e07f39bd2ca8dbba59cbbf62dc65ab42909adc850d9f8`; byte-identical to extracted/disc/global_en.group. ISO008: 3,934,208 bytes; `cbbbd6054a2cac3da9d3d396bdb0c78570c6059f4ef472d63eadfca9c85f80b8`.
- `loader_en.group`: 204,800 bytes; SHA256 `64f9b0297bd53f3aaf6403e4eb9c2d7fe0fefc1775284e413fc6c1c0d574c1ca`; byte-identical to extracted/disc/loader_en.group. ISO008 has the same length but SHA256 `5aab5eae35c6bb34c8521b8ca6dafacd83bcd69d43623e4077161e0aaa6fed7f`.
- `build.id`: 13 bytes, exactly `10.14.01.2801`.
- `language.id`: 2 bytes, exactly `en`.

The source HDD hash equals the recorded prelaunch source HDD hash. The existing launch report documents a complete hash-checked clone. Therefore the launch clone inherited these original cache files at creation. Neither the clone's current content nor its runtime use was observed in this investigation.

The cache hypothesis is now supported by actual original cached assets plus matching build/language markers. It remains a hypothesis about the English menu's cause: runtime Z: mapping, selected source path, startup invalidation outcome, loaded buffer identity and later resource/dictionary precedence remain unobserved. Do not claim a verified mounted CD or that cache presence alone proves causation.

## Scope and source preservation

Only `H:\xemu-win-release\xbox_hdd.qcow2` was opened for disk inspection, always Python mode `rb`. No mounts, repair tools, emulator, process query/control, GUI/input, EEPROM parsing, live clone access, cache changes, download/install, transfer or original-file writes occurred. All output is confined to this new work directory. No game cache payloads were dumped; only hashes, selected metadata, short game marker contents and allocation-chain evidence were retained.

Full-file hashing was used solely for source identity, without parsing/exporting unrelated contents. Before and after every disk-inspection pass:
- physical size: 1,542,979,584 bytes;
- mtime_ns: 1794058638102235300;
- SHA256: `e618ea7b68f67959365c0087c62bddd051311f6c6014c4b8b6ca7736cb89e8cd`.

These equal original_before.json and original_after.json from local_runtime_iso008_001. Each hash read also checks stable size/mtime. This establishes unchanged recorded bytes, not perpetual absence of an external writer. No writer/process inspection was attempted.

## Format and completeness

QCOW2 v3, 8 GiB virtual disk, 64 KiB clusters, active L1 table at physical 196608, 16 L1 entries, no backing file or encryption, incompatible feature flags zero. The bounded reader resolves L1/L2 guest mappings, supports zero/unallocated clusters, rejects compressed clusters or unsupported incompatible features, and checks physical/virtual bounds. It never opens another disk. Active mappings are used, not snapshots.

Only the three standard cache-partition headers and root directories were inspected: offsets `0x80000`, `0x2EE80000`, `0x5DC80000`, each 786,432,000 bytes. No system/data/save partition was traversed; no directories were recursively scanned. Each has FATX signature, 32 sectors per cluster (16 KiB), FAT16, 98,304-byte FAT, root cluster 1. Root chains each end at one cluster; explicit 0xFF directory-end markers were reached. Their active entry counts are 3, 26 and 1. Deleted entries were skipped, not recovered. Requested names occur only in the middle partition's root.

For selected files the parser validates names/uniqueness, normal-file attributes, full allocation chains, cluster bounds, no cycles, exact chain capacity for file size, and EOC. Selected chains and root chain are disjoint. It reads only logical file size, excluding allocation slack. Exact directory-entry bytes/offsets and complete selected chains are in comparison.json. Nonselected root names were initially discarded. Full file equality against the immutable original confirms the selected file reconstruction independently of name interpretation.

The source's root begins at virtual 787058688 (`0x2EE99000`). Actual directory entries and all four selected file chains, not arbitrary hits in the disk, anchor the result. ISO008 global/loader entries were independently resolved through its XDVDFS root tree and read from their named extents. The whole ISO hash was inherited from the recent launch identity, not redundantly recomputed. Its global group hash matches the pinned current008 evidence.

The cached global's member0/type4 global_en.txd and member34/type7 strings.inf both differ from the corresponding ISO008 members. Full member hashes, lengths and offsets are in comparison.json. This supports both text and graphics being stale candidates, but not actual in-memory identity.

## Additional same-game cache metadata

A bounded re-read of the same middle cache root retained only names also present as files in immutable extracted/disc, plus the two game marker files. In addition to global_en.group and loader_en.group:
- global_common.group: 7,501,824 bytes, shared global resources by filename.
- front_end_common.group: 7,245,824 bytes, shared front-end resources by filename.
- front_end_en.group: 391,168 bytes, English front-end resources by filename.

Those three payloads were NOT read or compared. Their roles here are filename-level descriptions, not newly established resource-consumer traces. Nineteen other root names were not retained or explored. game_cache_root_metadata.json contains the selected directory metadata only.

## Runtime mapping and possible next test, proposal only

A conventional table labels these physical cache partitions X/Y/Z, but this does not establish the current game's kernel Z: symbolic-link target. The game files found in physical Partition4 must not be mislabeled as a proven live Z: path. Partition headers/IDs and file presence alone do not prove runtime mapping. No config-area cache association records or kernel state were inspected.

For a separately authorized fresh-copy test keeping exact ISO008 fixed, the smallest focused intervention for the present evidence is to exclude only the identified middle-partition root global_en.group and loader_en.group in a NEW offline disposable clone. This would test whether those two original cached containers explain the observed localization gap, while retaining other conditions. It would not exclude stale front-end/shared caches as a separate influence. An expanded same-title cache-isolation test would also exclude the three identified same-title shared/front-end groups, or reset only this verified game cache partition through a trusted validated method on a NEW offline clone. The latter has wider effects and must first resolve the remaining root entries; it is not recommended as a blind deletion. Do not touch the original, the possibly running clone, saves, other cache partitions, or ISO008. Do not change build/language IDs to force a broad reset without explicit authorization.

No such test, copy, deletion, reset, restart or other mutation was performed or requested by these scripts. A future runtime capture should also observe the selected path/source flag or loaded group identity; a Korean screen alone would be useful but weaker causal evidence.

The original-XBE CACHE_ADDENDUM_001.md remains untouched. A final named-XDVDFS extraction of actual008 default.xbe (SHA256 1cea620c68836001d3d193f41085fc6ba8186cd2cd7852a9ccf585b11442f4ce) closes its revision-binding gap: all 8 code slices and all 12 exact path/marker strings in cache_addendum_evidence.json are byte-identical in source and actual008. Each VA was independently mapped through each XBE section table before comparison; no assumption of identical file layout was needed. cache_code_current008.json retains ranges, hashes and the named ISO extent. This includes startup build/language gate, language-cache deletion, source selection, attribute wrapper, sector query, reset wrapper, source prefix initialization and strings-parser lookup. It binds those static instructions to008, not their execution or successful reset/deletion.

## Reproduction and references

From this directory, with the original offline/stable and the same read authorization: `python -B probe.py`, `python -B inspect_cache.py`, `python -B compare008.py`, `python -B root_metadata.py`, `python -B verify_cache_code008.py`. They write only this work directory and open all source files read-only. Python standard library only. The first comparison invocation encountered a local cp949 text-decoding error before comparison; UTF-8 was specified and rerun successfully. No source/disk action was retried following a denial, and no access denial occurred.

Format references inspected, without downloading or executing third-party code:
- QEMU's official QCOW2 format: https://www.qemu.org/docs/master/interop/qcow2.html
- XboxDev FATX implementation, geometry calculation: https://raw.githubusercontent.com/XboxDev/fatx/master/libfatx/fatx.c
- XboxDev raw directory/superblock structures and terminators: https://raw.githubusercontent.com/XboxDev/fatx/master/libfatx/fatx_internal.h
- Cache partition layout: https://xboxdevwiki.net/Hard_Drive

The official Microsoft FATX specification is not publicly established here. Community implementation/structure references plus this image's validated chains and full original-file matches are the evidence. An additional community explanation was consulted but not used for its disputed FAT-entry-index formula: https://hackmd.io/DXo0p8VnQLy3XQ7YR1Ny_w?view= . No borrowed mount or write-capable library was run.
