# Independent cache-excluded HDD review 001

## Result: PASS for bounded static candidate integrity

Candidate: `G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos\work\cache_excluded_hdd_001\xbox_hdd_cache_excluded.qcow2`
Physical bytes: 1,542,979,584.
SHA256: `5d560c07ca2edcb6aa0614e7ffa51232ec425eccc0ec1f68d15e05552180ffbd`.
Original HDD SHA256: `e618ea7b68f67959365c0087c62bddd051311f6c6014c4b8b6ca7736cb89e8cd`.

Independent code was written in this directory. No producer mutator or validator was executed or imported. Prior read-only format evidence was reviewed as reference; source mapping, filesystem chains, payload identity and the complete expected final difference were independently derived. All image opens were read-only. Output was restricted to new files in this review directory. No emulator, GUI, input, process operation, mounting, installation, transfer, source modification or candidate modification occurred.

## Exact change scope

Middle cache partition virtual start 0x2EE80000 only. Three named root entries are marked deleted by changing only their first byte to 0xE5: global_en.group, loader_en.group and front_end_en.group. Their complete allocated FAT16 chains, respectively 130, 13 and 24 clusters, are freed by writing zero to each two-byte FAT entry. There are 170 disjoint writes totaling 337 addressed bytes and 324 actually different bytes. No file payload is overwritten or wiped. Exact original/final byte pairs and both physical/virtual coordinates are retained in final.json.

The selected cached payloads equal the immutable original extracted files and differ from independently resolved named resources in exact ISO008, including front_end_en.group (old 391,168 bytes versus ISO008 387,072 bytes). The entire ISO was hashed before and after that inspection: 91c008b970035fc2cedeb505d505b02d273c0603aac2d3b4a5c46d52c8c70b56.

## Independent acceptance evidence

- QCOW2 v3, 8 GiB virtual image, 64 KiB clusters, no backing file, encryption, snapshots or incompatible flags. Touched data mappings are allocated, uncompressed, nonzero, outside metadata, uniquely referenced by active guest mappings, and refcount 1.
- All middle-cache active root entry metadata and complete allocation chains were boundedly parsed, without reading unrelated payloads or traversing save/system/data partitions. Original active count 26; candidate active count 23. Allocated cluster count 3,195 to 3,028; no source/candidate orphan clusters or crosslinks. No outside FAT edge points into a freed target chain.
- The three target names are absent as active entries. Root-chain/end position is preserved. Every retained entry and allocation chain is identical. build.id, language.id, global_common.group and front_end_common.group payload hashes are unchanged.
- Every byte of the entire physical candidate was checked against source plus the independent exact plan. The complement is byte-identical, including QCOW2 metadata, all other cache partitions, private data and payload slack, without interpreting those contents.
- An inverse was reconstructed only in memory and checked byte-for-byte against source and by SHA256. Original and candidate size, mtime and full hashes were stable before and after final verification.
- Controlled in-memory defects rejected stale old bytes, overlaps, wrong replacement values, missing writes, protected-entry substitution, wrong partition/coordinates, incompatible header flags, snapshots, refcount sharing and guest aliases. Source-identity and protected-complement predicates were also exercised as minimal controlled checks. No negative-control disk was written.

## Limits and runtime handoff

This is a static integrity PASS for this exact disposable candidate, not proof of successful cache recreation, actual kernel Z: mapping, game-selected resource path, Korean menus, or runtime stability. Retained shared resources remain intentionally unchanged. Deleted payload bytes remain present in now-free storage, as expected for ordinary FATX deletion. The candidate may be used for the separately authorized runtime retest with exact ISO008; runtime observations must be recorded separately. The source and old running copy remain outside mutation scope. Prior clones were not opened or rehashed by this reviewer because no separate clone identity list was supplied; their preservation is not independently claimed here.

Evidence: final.json, counts.json, prepared.json, controls_and_iso.json. Verifier: verify_final.py. Controls: controls.py. No unresolved format/write ambiguity was detected within the declared profile.
