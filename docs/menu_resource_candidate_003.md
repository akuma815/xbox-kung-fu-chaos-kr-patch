# Menu resource candidate 003: sequential type-0 repair

Development-only UI63 resource. Not approved wording, not a release candidate, and not distributable. No emulator, window, input, process, configuration, or runtime operation was performed.

## Why 003 exists

The original XBE type-0 JAM worker at 0x175775–0x17582F advances a shared OVERLAPPED read position through all directory members, using each rounded record+0xC length. It does not seek using record+8. Thus append-only resources001/002 are statically incompatible with this identified path, despite passing their historical directory-based checks. Those artifacts, scripts and logs remain untouched historical evidence. See `jam_loading_constraints_001.md` and its pinned JSON for bounded disassembly and limits.

003 changes placement only relative to002: the exact four replacement member byte streams are identical. The same63 development-only wording bindings and corrected menu font002 are used. Expanded132 font candidates, pause drafts, title graphics/video, system/numbers fonts, XBE and other game files are excluded.

## Output and placement

- Path: `work/menu_resource_candidate_003/global_en.group`
- Size: 2,512,896 bytes; growth over source:397,312 bytes.
- SHA-256: `5a19ef84c448f297ba211effc935d1222b3e3e615233b1857980f14c8bba08eb`
- Header+4 remains4,096; header+8 is2,508,800. Group type at+0x21C remains0.
- All58 identities/order/types and all other metadata/relative name pointers are preserved. Each member is packed in original directory order from4096, with zero padding to2048. Record sectors are absolute file offsets divided by2048.
- 54 members are byte-identical. Four replacements are `global_en.txd`, `strings.inf`, and the ORNATE/SIMPLE ABCs. TXD has73 textures, exactly2 replaced;71 unchanged. INF retains1,052 unselected records, with exactly63 externally bound changes. All900 original normalized V sample endpoints remain identical.

## Reproduction and evidence

Run from project root (builders refuse output collisions):

    python -B workspace/scripts/build_menu_resource_candidate_003.py
    python -B workspace/scripts/verify_menu_resource_candidate_003.py
    python -B workspace/scripts/verify_jam_sequential_003.py
    python -B -m unittest discover -s workspace/tests -p '*003.py' -v

The resource builder is an explicit version derived from002's unchanged input-selection pipeline, with its own sequential assembler and write verifier. `verification.json` contains all59 header-field write intents with before/after bytes, plus a contiguous member/padding body plan and all input hashes. Header writes are nonoverlapping; all other header bytes are protected. Every body byte belongs to a member or verified zero padding. Full output readback, independent directory extraction and exact wording/font checks follow assembly.

`verify_jam_sequential_003.py` independently follows the accumulated read schedule from rounded header+4, using sizes only for selection, never record sectors. It checks all58 selected hashes and exact EOF. The regression passes original and003 and rejects both001 and002 (0/58 matched for each append-only candidate). The003 simulation ends exactly at2,512,896. This is a byte-selection contract test, not a runtime test. `qa/logs/menu_resource_preflight_003.json` retains the detailed preflight;32 new003 tests passed, including source/header corruption, overlap, tail, wording mutation, old-font sample preservation, sequential corruption and historical rejection.

## Remaining limits

The identified normal-group byte-selection mechanism is satisfied. Other loaders/callers, actual language/cache path, TXD deserialization, staging/transformed allocation overlap, available memory, texture/GPU upload, visual sampling/filtering, layout, clipping, interaction, and gameplay remain unverified. No general memory-feasibility or runtime-acceptance claim is made. SIMPLE lock-key routing remains conditional. Human wording/font-design approval is absent. Existing one-glyph PoC remains immutable.
