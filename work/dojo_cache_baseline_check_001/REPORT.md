# Frozen baseline dojo cache check 001

## Result

PASS for a bounded static cache-clean starting point for these exact root filenames: dojo_deleted_scene_en.group, global_en.group, loader_en.group, front_end_en.group. This is NOT a runtime source-selection, rendering, or whole-game cache-clean pass.

The inspected immutable baseline is work/cache_excluded_hdd_001/xbox_hdd_cache_excluded.qcow2. Full SHA256 before parsing and after all checks: 5d560c07ca2edcb6aa0614e7ffa51232ec425eccc0ec1f68d15e05552180ffbd. Physical size 1,542,979,584 bytes; mtime_ns 1794110682601450500. All three values remained exact. No new HDD was created.

## Directory and allocation findings

- All three cache-partition root directories were read at guest offsets 0x80000, 0x2EE80000, and 0x5DC80000. There is no active or deleted dojo_deleted_scene_en.group entry in any root, and its exact ASCII filename is absent throughout each complete root-directory allocation, including root slack beyond the terminator.
- The middle game-cache partition has a flat root: 23 active ordinary files, 3 deleted entries, no active directories. All active chains and root allocation account for exactly 3,028 allocated clusters, without crosslinks, cycles or unowned allocation. Thus there is no hidden allocated directory/chain in this partition that the checked filename lookup could use to resolve an old dojo file.
- The three deleted entries are loader_en.group, global_en.group, and front_end_en.group. Their directory name-length bytes are E5. All 13, 130, and 24 original chain FAT entries, respectively, are zero. The old directory names and file data remnants are not a secure erase; ordinary file lookup does not recover deleted entries or free-cluster remnants.
- The other roots contain unrelated directory/file metadata. Directories were NOT traversed, unrelated payloads were NOT read, and no saved-game content was parsed. The root-level direct-name result does not claim their unexamined subdirectories contain no matching bytes or files.
- The independent existing QCOW2/FATX implementation in cache_excluded_hdd_independent_001/verify_final.py was imported without calling its main function. Its middle-cache active-name inventory agrees exactly and all four target names are absent.
- build.id contains 10.14.01.2801 (13 bytes), language.id contains en (2 bytes). These are cache invalidation markers, not file aliases or pointers to a dojo payload. Other retained .group/.streams files were inventoried by directory and FAT metadata only; their content was not searched for duplicate embedded resources. No monsters.tmp entry is present in these roots.

## Lookup basis and limits

Existing source-code evidence was reviewed in work/english_texture_residency_001/CACHE_ADDENDUM_001.md and work/original_game_cache_readonly_001/cache_code_current008.json. At 0x175C60..0x175D8B the candidate construction preserves the requested filename: source prefix plus filename; in the optical-like branch (volume-query value 0x800), or for an _online. name, the preferred candidate is z:\ plus that same filename. Hence a request for dojo_deleted_scene_en.group corresponds to z:\dojo_deleted_scene_en.group, not a basename alias, hashed cache name, or loose member name in this checked routine. Z:\monsters.tmp is a staging name for source transfer, not an established alternative read candidate for dojo.

Existing matching build/language markers can leave an existing file eligible without size/time/hash freshness comparison. Here the four direct named files are absent as active entries. Other names and cache markers do not supply the missing filename under this checked direct-name selector. This statement is conditional on that requested filename and selector: it does not prove which dojo group is requested, which cache partition becomes Z:, what is already resident, whether another loading path exists, or whether startup/caching later writes new files. Source-code equivalence to exact008 is recorded by existing evidence, not a fresh exact012 executable comparison in this check.

A separately authorized future copy can therefore use this exact frozen baseline as cache-clean for these four names under the established direct root lookup rules. It is not globally empty or universally cache-clean. Rehash the source baseline and verify the fresh copy against the pin before use; never run this frozen baseline writable. No copy or emulator operation was performed here.

Expected current012 dojo SHA256 7a3af0cbf85b1cf2d00cab3c8366e010b526f434acb87c6265a9fe8ed4a9e5a2 is supplied task context, not independently validated by this HDD-only check. No cached dojo payload exists at the checked paths to compare. Same size would not establish identity. Independent future live selected-path/loaded-byte evidence or source-to-cache content verification remains necessary.

## Scope and evidence

Only this baseline disk was opened, always rb. Original/current/live HDDs, EEPROM, runtime004 storage, processes, UI, input, focus, emulator, mounts, repairs, installations, transfers, and ISO changes were not accessed. Existing reports and parser scripts were read. Full-image hashes were opaque integrity reads, not unrelated content interpretation. All new files are confined to this evidence directory.

verify.py records complete relevant root entries and FAT chains in evidence.json. verify_deleted_chains.py independently checks the old target chains against the existing static write plan, without opening its original source path, and records deleted_chain_check.json. Imports do not execute source-path main blocks; Python -B and dont_write_bytecode prevent writes outside this folder. Output files use exclusive creation, so repeating these scripts against existing outputs deliberately refuses to overwrite evidence.

The first verification attempt stopped on encountering an unrelated root directory before entering it; no evidence file or disk write occurred. The final bounded implementation records that directory metadata without traversal and applies complete allocation reconciliation only to the flat middle game-cache partition. This scope change does not weaken the exact root-path absence finding.
