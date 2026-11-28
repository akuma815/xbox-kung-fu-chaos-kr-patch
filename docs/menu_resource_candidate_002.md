# Menu resource candidate 002

Static-only development resource, not approved or distributable. Current integration entry point is `python -B workspace/scripts/build_menu_resource_candidate_002.py --output-dir work/<fresh-name>`. Existing destinations fail closed. Historical unversioned resource and ISO builders still reproduce 001 and must not be used for current work. Their files and all 001 artifacts are retained unchanged.

## Exact input and scope

Uses explicitly pinned `work/font_menu_candidates_002/verification.json` and `work/analysis/menu_font_candidates_002_provenance.json`; see `menu_font_candidates_002.md` and `font_sampling_review_001.md`. Both integrated ABCs independently enforce all 900 old V endpoints as float32(V/2), exact oldHeight*oldV == newHeight*newV, unchanged U/metrics/codepoints, and doubled heights. New glyph placement remains unverified in-game.

The same three frozen draft inputs supply 63 explicit development selections. Wording bindings are unchanged. All 1,052 other records remain exact. New Final Cut 21 and six warning drafts are excluded, as are system/numbers fonts, XBE, video, audio and all other game files.

## Artifact and evidence

- `work/menu_resource_candidate_002/global_en.group`: 4,466,688 bytes; SHA-256 `cce11ee0b7f71e8d1c7ff26a7cf6f4c82675f8cc3e886ab7db602b71e14acf00`.
- `verification.json` beside it records every input hash, 5 metadata writes, all appended members/padding, complete original-prefix/inverse check, member/texture checks and exact wording bindings.
- 58/58 members re-extracted; exactly four replacements, 54 preserved. 73 textures retained with 71 byte-identical and only ORNATE/SIMPLE changed.
- Compared to resource001, only the two relocated ABC old V fields differ (1682 actual differing bytes). Strings, TXD and all other bytes are identical.
- `qa/logs/menu_resource_preflight_002.json` is a producer-side read-only preflight adapted from the earlier verifier, without builder imports. It is not a substitute for the separately commissioned independent final audit.
- `python -B workspace/tests/test_menu_resource_candidate_002.py`: 16 checks passed. These include controlled sampling fixtures accepting half-scaling and rejecting endpoint-ratio scaling, protected metric changes and wrong height, plus artifact reproduction and corruption checks. Artifact checks and synthetic tests have distinct claims.

Fresh build sequence: build the resource, run `python -B workspace/scripts/verify_menu_resource_candidate_002.py`, then build ISO002. The preflight currently targets the canonical 002 directory and refuses an existing audit log; alternate resource build directories are suitable for byte reproduction. No file is silently overwritten. No UI/runtime operations occurred.
