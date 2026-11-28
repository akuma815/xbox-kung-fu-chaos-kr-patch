# ISO015 relocation design and claim boundary

This is a new isolated, non-distributable development image. No prior image is a construction input. build.py invokes the existing ISO014 source-first prepare graph, preserving its selected 1014 strings, fonts, HUD/images and code. Prior images are comparison and applicability evidence only. Use the existing source profile and path injection inherited by that graph; never replace its source identity check with filename recognition.

The additional media input is the sealed approval record workspace/text/translation/nc_intro_user_approval_001.json, SHA256 38be9723f39eb6fcb74c142a1847ae22d782e815c27939897546feeb895f72b0. Approval covers eight source groups/nine displayed cards in MP4 version2. It does not make uncertain English a verified verbatim transcript. The selected native WMV is a different lossy encoding and remains development-only. Content selection remains 1014, not 1022; no other title, video, string, or artwork is promoted.

## Source and location ownership

The supported original ISO is 3478323200 bytes, SHA256 3056e92c978abe7a3473b1f4d2833f00437c689690c853487583d74f1c8680f2. The XDVDFS video/nc_intro_en.wmv node is at 3292424584, with little-endian uint32 sector at +4 and logical size at +8. Source location is sector1695613 / offset3472615424, length5448871, rounded allocation5449728. The builder independently parses the full 400-file/23-directory tree, rechecks unique ownership against every other source extent, and verifies the source video hash. The preserved allocation is [3472615424,3478065152).

The new media cannot fit that allocation. It is appended after all inherited appends, at offset3482644480. Its only original-prefix write is the combined8-byte sector/length field at3292424588. It leaves directory links, attributes, name, tree population, old payload and slack intact. The final output has only declared source-prefix changes, the inherited append bodies, the exact new video, and zero sector padding. No writer overlaps; all original preimages are checked before writing; output creation is exclusive and existing output directories are rejected.

## Bounded consuming path

The11 decoded ranges and kernel imports in work/nc_intro_insertion_preflight_001/loader/evidence.json are verified against immutable source, current ISO014 and source-recomposed default.xbe. The game creates the language-suffixed filename, opens that filename, obtains current size from the resulting handle, bounds decoder requests with that size, and reads with file-relative offsets. This path delegates sector mapping to XDVDFS and has no separate source-video position/size value to update. The old report's recommendation to keep the sector referred to a shorter candidate; that recommendation is NOT adopted for this larger video. Only the established handle/dynamic-size consumer evidence is reused.

This is a bounded connected consumer claim, not universal absence of arbitrary constants or complete executable analysis. Filename, code and other language media are unchanged. The media's12.25MB size remains below the uint32 file-size interface limit. Actual Xbox decoder buffer residency, peak-throughput tolerance, natural EOF and skip transitions remain NOT_RUN.

## Ancillary ISO9660 and support limits

The original ISO9660 PVD root record and path-table fields are empty; its volume-space count is the original source-sector count. The new build, like inherited appended development images, preserves those descriptor bytes exactly. It does not normalize the PVD, create ISO9660 navigation, or claim universal ISO9660/device/tool support. The static placement claim is restricted to the established XDVDFS consumer. A reader that treats the ancillary source volume-size count as an absolute image cap is outside this bounded support claim. Runtime on the intended exact-image consumer remains required.

## Verification and reproducibility

Run from the project with Python bytecode disabled: python -B work/integrated_development_image_015/build.py --emit. Output is create-only; do not rerun emission over an existing build directory. Read-only replay uses --verify. The inherited graph performs its existing source/profile, translation, glyph, archive, image and code checks. The added builder rejects invalid reference data, duplicate writers, bad append offsets, payload truncation, nonzero padding and wrong EOF, in addition to inherited corruption fixtures.

The final verifier streams the whole original prefix and all appended bytes, compares the exact planned result, inverts source-prefix writes, reconstructs the ISO014 comparison hash by reversing the media metadata write and dropping the new tail, verifies EOF, reparses with both existing filesystem parsers, and hashes every re-extracted file. All inherited changed assets must equal the source-recomposed expected bytes; exactly one file may differ from ISO014. Old allocation and full ancillary descriptor region are directly rechecked. Independent final review is separate and pending until a separate reviewer completes it.

No GUI, xemu, keyboard/controller, live or frozen HDD, EEPROM, title movie, crate work, external transfer, installation or distribution was performed. This design document is not runtime permission.
