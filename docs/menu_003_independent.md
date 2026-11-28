# Independent compact UI63 audit 003

Status: PASS_STATIC_ONLY_NON_DISTRIBUTABLE. No UI, emulator, window, focus, input, configuration or existing artifact modification. No runtime execution claim.

## Reproduce and evidence

Run `python -B workspace/scripts/verify_menu_003_independent.py`. Optional `--resource-only` audits resource (including original ISO binding). No builder imports. Full evidence: `qa/logs/menu_003_independent.json`; resource evidence: `qa/logs/menu_003_resource_independent.json`. Test discovery and stable file hashes: `qa/logs/menu_003_independent_tests.json`, with separate root/workspace text logs.

## Independent sequential simulation

Based on `docs/jam_loading_constraints_001.md` and corresponding JSON, start at aligned header+4 and advance using2048-rounded directory member lengths. Directory sectors are never used to locate read bytes. Expectations come from original extracted members directly bound to original ISO, externally pinned63 drafts and font002 ABC/native binaries. TXD is independently reconstructed from original children and selected native binaries. Font001 supplies the001 negative control.

- Original:58/58 expected reads,58 sector agreements, exact EOF2,115,584.
- Append-only001 and002: each0/58 expected reads and0 sector agreements. Sequential end2,512,896 differs from file4,466,688.
- Compact003:58/58 expected reads and58 sector agreements, exact EOF2,512,896; all padding zero.

Header identities/order/types/relative names/other metadata are preserved except independently derived sector/size fields and payload length.58 members include54 unchanged. TXD73 textures include71 unchanged. INF1115 records include63 exact external draft bindings and1052 complete raw records preserved. Font002 preserves900 exact old V-times-height endpoints, original metrics and decoded pixels; required glyph coverage and nonempty new compressed glyphs pass.

## Actual ISO

Size3,480,836,096; SHA-256 `e25feef6fb937cdfb460866197cf0ae94079c4f313190060edd7f38889fe9bcf`.
Resource size2,512,896; SHA-256 `5a19ef84c448f297ba211effc935d1222b3e3e615233b1857980f14c8bba08eb`.

Entire3,478,323,200-byte source prefix and exact appended resource compared. Only permitted8 root-directory bytes can differ, actual5 bytes differ. Independently reparsed XDVDFS400 files/23 directories;399 other files and metadata byte-identical. Source, one-glyph PoC, UI63001/002 full hashes preserved.

PVD1,698,400 versus physical1,699,627 sectors intentionally retained. Host raw backend capacity uses physical file length under `docs/iso_media_capacity_001.md`; actual guest filesystem append access remains unverified.

## Limits

Identified type0 sequential byte-selection mechanism passes static simulation; actual loader execution, complete caller/cache/reference behavior, allocation/residency, TXD transforms, GPU upload/state, filtering, clipping, interactions, SIMPLE lock-key route and gameplay remain unverified. New glyph sampling/design and63 wording approvals remain open. Expanded132-font work, pause38 and title-video design are not integrated. Not a release candidate.

## Final test discovery

11 root +207 workspace =218 tests passed. A catalog script change after the first run caused a full rerun; all Python test/script hashes were stable throughout the final run and final recheck. Historical186 snapshot is superseded.
