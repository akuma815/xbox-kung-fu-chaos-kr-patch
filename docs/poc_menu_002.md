# UI63 development image 002

Status: **static-only, unrun, unapproved, non-distributable**. No bootability, loader acceptance, rendering, interaction or gameplay claim is made. This is the corrected font sampling integration, not a release candidate.

## Reproduction

Use `python -B workspace/scripts/build_ui_trial_iso_002.py --output-dir build/<fresh-name>` after the resource002 and its producer-side preflight. It explicitly selects resource002 and rejects version/hash/selection/sampling mismatches and output collisions. Source image location comes from local configuration or `--source`. The original unversioned builders are historical001 only and are not the current route.

- Output: `build/poc_menu_002/KungFuChaos_UI63_Dev_002.iso`
- SHA-256: `a15ea526d00d4466c3ef39278321b8742517322d9adb4df0dc0faf42ab12cd0d`
- Size: 3,482,789,888 bytes (1,700,581 sectors).
- Source SHA-256: `3056e92c978abe7a3473b1f4d2833f00437c689690c853487583d74f1c8680f2`.
- Historical ISO001 SHA-256 rechecked unchanged: `26d8ab0d0c92551fc89bbc9628a0051e9108918a041ae48dadb7631252e69f7a`.

## Final-write verification

`expected_writes.json` plans one 8-byte XDVDFS sector/size update at offset 547200 and one exact resource append at offset 3478323200. Full original prefix verification compared 3,478,323,200 bytes; 5 bytes actually differ inside that field. All 4,466,688 append bytes match resource002 exactly. Final size and full output SHA-256 were verified after writing and before final rename.

Independent parsing within the builder retained all 400 files and 23 directories. All 399 other files were directly byte-compared and hashed. The original group storage remains untouched. Resource verification covers all 58 members, all 73 textures and exact 63 wordings. See adjacent `verification.json` for full hashes and checks, and `NON_DISTRIBUTABLE.txt` for restrictions. External independent post-build review remains separate and pending at production time.

The ISO9660 PVD volume count remains intentionally 1,698,400, with its empty root record unchanged. Acceptance of appended sectors beyond that ancillary declared length is **unverified**. No unrelated header normalization was performed.

`python -B workspace/tests/test_ui_trial_iso_002.py`: 15 synthetic contract checks passed (chunk boundaries, before bytes, write bounds, corrupt/truncated prefixes, append corruption/tails, directory bounds/tree pointers/extent overlap and output collision). Resource checks: 16 passed, including 4 synthetic normalized-sampling cases. These counts do not establish runtime behavior.

Limits remain: XDVDFS/JAM relocation acceptance, allocator capacity, texture upload and residency, new glyph sample bounds/design, layout/clipping/filtering/transitions, conditional SIMPLE lock-key path and gameplay. Final Cut 21, warnings6, system/numbers, XBE, title video/audio and the full corpus are excluded. No emulator, window, input, focus or configuration operation was performed.
