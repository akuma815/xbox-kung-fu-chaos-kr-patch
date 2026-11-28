# UI63 development ISO003

File-only sequential-resource repair, not a release or distributable patch. No boot, emulator/UI/input/window/process/configuration operation occurred.

## Artifact

- `build/poc_menu_003/KungFuChaos_UI63_Dev_003.iso`
- 3,480,836,096 bytes;1,699,627 physical2048-byte sectors.
- SHA-256: `e25feef6fb937cdfb460866197cf0ae94079c4f313190060edd7f38889fe9bcf`
- Appended resource003 starts at byte3,478,323,200, absolute LBA1,698,400; extent is2,512,896 bytes/1,227 sectors, ending at LBA1,699,626 inclusive.
- Resource SHA-256: `5a19ef84c448f297ba211effc935d1222b3e3e615233b1857980f14c8bba08eb`.

## Immutable-source write plan

Source is the immutable original3,478,323,200-byte image, SHA-256 `3056e92c978abe7a3473b1f4d2833f00437c689690c853487583d74f1c8680f2`. Only the8-byte sector/size pair at byte547,200 changes. Its root-directory entry starts at547,196. The source group extent remains untouched in the source prefix. The complete compact003 group is appended without gaps, padding or other tails. `expected_writes.json` records exact before/after bytes, protected ranges and append hash. Exactly5 bytes differ within those8 permitted field bytes.

Full output readback compared the entire3,478,323,200-byte prefix against its expected one-write transformation and the complete2,512,896-byte append. A separately implemented iterative XDVDFS parser agreed with the source survey. All400 files and23 directory entries remain;399 unchanged files were compared byte-for-byte and hashed. Target metadata changes only as planned. Source and output file/directory extents are bounded and nonoverlapping.

The original ancillary ISO9660 PVD is preserved, including volume size1,698,400 sectors and zero root record. Pinned xemu raw-file/ATAPI source evidence in `iso_media_capacity_001.md` supports fresh insertion deriving capacity from physical size, not this old PVD. For003 that is6,798,508 backend512-byte sectors and ATAPI last LBA1,699,626. This does not establish actual guest XDVDFS acceptance, a currently cached medium's geometry, or runtime reads. No insertion or guest test occurred.

## Reproduction and records

    python -B workspace/scripts/build_ui_trial_iso_003.py
    python -B workspace/scripts/verify_menu_003_preservation.py
    python -B -m unittest discover -s workspace/tests -p '*003.py' -v

New explicit003 builder preserves001/002 producer behavior and files. It gates on003 preflight,900 old sample endpoints, exact63 selection, sequential simulation/regression, and every input hash. Output collisions fail. `build/poc_menu_003/verification.json` records full hashes, member comparisons, write coverage and source/provenance. `qa/logs/menu_003_preservation.json` verifies full hashes of original/XBE/source group, original one-glyph PoC, resources001/002, ISOs001/002 and003, all current resource inputs and historical ISO producer scripts. Separate independent final review is recorded independently rather than rewriting historical logs.

## Claim boundary

Resource003 satisfies the identified type-0 sequential byte-selection contract.001/002 remain preserved but incompatible on that path. Full runtime acceptance, allocation/residency budgets, TXD transformation, GPU upload/rendering, language/cache selection, clipping, transitions and gameplay are unverified. The63 wording choices and font designs remain unapproved. Expanded132 assets/new pause wording, Korean title video, and all other game content are excluded. Nothing was put in `dist`.
