# Frozen baseline exit cache check 001

## Result

PASS for a bounded static starting point free of active root files named scifi.level and scifi_closing_scene.level. Neither name appears in active entries, deleted entries, or anywhere in the complete root-directory allocations including slack after the end marker, case-insensitively, in any of the three scoped cache partitions.

A future fresh copy of this exact frozen baseline can avoid stale direct-name cached versions of these two files under the previously established filename-preserving cache selector. This is conditional on requests for these exact filenames through that selector. It is not a runtime source-selection, rendering, transition, or whole-game cache-clean pass.

## Baseline integrity

Only work/cache_excluded_hdd_001/xbox_hdd_cache_excluded.qcow2 was opened as a disk, always rb. SHA256 before parsing, after parsing, and after the independent check is 5d560c07ca2edcb6aa0614e7ffa51232ec425eccc0ec1f68d15e05552180ffbd. Size is 1,542,979,584 bytes and mtime_ns is 1794110682601450500; all three identity records agree exactly. Full-image hashes are opaque integrity reads, not interpretation of unrelated content.

## Bounded inspection

- Roots checked at guest offsets 0x80000, 0x2EE80000, and 0x5DC80000. Complete root allocations were searched only for the two specified ASCII names, case-insensitively. Both names have zero hits in every root.
- The middle game-cache partition has 23 active ordinary files, 3 deleted entries, and no active directories. Root plus all active chains account for exactly 3,028 allocated clusters. No unowned allocation, chain overlap, or cycle remains under this FATX parser. There is no hidden allocated chain/directory in this flat partition that supplies the two missing direct root names.
- Unrelated directory entries in the first root were recorded as metadata and NOT traversed. No save/data directory contents or file payloads were read. The other roots contain unexamined directories or unrelated files; absence is limited to the direct root path and full root allocation. No recursive search was performed.
- An independent existing QCOW2/FATX parser was imported without calling main(). Its middle-cache active-name inventory agrees exactly and contains neither requested name. No disk copy was made.

## Consumer and alias basis

Existing work/english_texture_residency_001/CACHE_ADDENDUM_001.md records 0x175C60..0x175D8B constructing source-prefix + requested filename and, in the optical-like volume-query branch (0x800) or for an _online. request, z:\ + the same filename. Under that checked routine the two preferred paths are z:\scifi.level and z:\scifi_closing_scene.level. There is no basename rewrite, hashed-name alias, alternate extension, locale suffix rewrite, or loose-member alias in that checked selector. Case differences were covered by lowercase comparisons.

Z:\monsters.tmp is a source-transfer staging path, not an established alternate read alias. No monsters.tmp root entry exists in this baseline inventory. build.id and language.id are invalidation markers, not aliases or pointers to either level file. This check did not reread their payloads; the prior frozen-baseline report establishes their contents. Matching markers can leave an existing file eligible without any size/time/hash freshness comparison, but do not supply an absent direct filename.

This is reuse of the existing bounded source/cache-consumer analysis, not new whole-program alias analysis and not a fresh exact013 executable equivalence check. It does not establish which filename a level caller actually requests, which partition becomes Z:, whether another loader exists, what is resident, or what later startup/caching operations write. Unrelated retained group/stream payloads were not searched for embedded duplicates.

## Combined six-name conclusion and caveats

Combined with work/dojo_cache_baseline_check_001/REPORT.md on this identical pinned disk:

- global_en.group, loader_en.group, front_end_en.group: no active direct-name entries; the middle-cache deleted directory entries remain. The prior check established all original chain FAT entries zero. Names and data remnants were not securely erased and are not recovered by ordinary active-file lookup.
- dojo_deleted_scene_en.group: prior check found no active/deleted root entry or full-root-allocation name match.
- scifi.level, scifi_closing_scene.level: this check found no active/deleted root entry or full-root-allocation name match.

Thus the six exact root filenames have no active cached version in the frozen baseline under the established direct-name selector. This does not mean the disk is empty, globally cache-clean, or free of arbitrary matching bytes or embedded resources. It does not prove current013 requests, selected paths, loaded-byte identity, rendering, exit transitions, or runtime correctness. Same-size data would not prove identity. Future source-to-cache content verification or independently authorized live selected-path/loaded-byte evidence remains necessary for the runtime claim.

Before any separately authorized fresh copy is used, rehash this baseline and verify the copy against its pin. Never run the immutable baseline writable. No copy, emulator, mount, process inspection, focus/input operation, EEPROM access, original H: HDD access, runtime004/runtime002 HDD access, ISO change, repair, install, or HDD write was performed.

## Evidence and reproducibility

verify.py adapts the prior bounded parser for exactly the two new names, omits file payload reads, records root entries/FAT-chain metadata and complete-root target matches in evidence.json, and cross-checks middle-cache names using the independent parser. Source modules have main guards and were imported with Python -B and dont_write_bytecode; their original HDD paths were never opened. probe.D is overridden to the authorized immutable baseline before any disk operation. All new files are confined to this new evidence directory; all prior reports remain unchanged. Output creation is exclusive and refuses to overwrite existing evidence. No failed disk inspection attempt occurred.
