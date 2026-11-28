# Next-video source-first rebuild entry point

## State and scope

This package prepares a development/diagnostic build only. No ISO is created by the default command. The next WMV identity and its scoped build authorization are still missing. ISO015 remains the exact known runtime-corruption diagnostic baseline; static reconstruction does not overturn the user's corruption observation. No runtime, decoder, audiovisual quality, release or distribution claim follows from this package.

## Construction and retention

Construction uses the immutable original plus the independently verified frozen ISO015 source-prefix write graph and identified source-derived assets. ISO015 is hashed as retained comparison evidence, never used as construction bytes. The new video replaces only the original eight-byte XDVDFS sector/size reference and the video/padding append at byte 3,482,644,480. The old source video allocation remains untouched. All 1,014 strings, fonts, HUD, biography/exit graphics, fallback PNG and executable changes remain exactly frozen.

RETENTION_POLICY.json pins both explicit cleanup records and enumerates all 15 deleted comparison ISOs. The eight of those present in the independent015 pin graph are recorded as RETIRED_NOT_RERUN, with their historical expected hashes. The other seven are checked absent too. This is not a fresh PASS for any missing media. The frozen independent015 report proves complete original-to015 reconstruction and the previous014 inverse. The present run independently streams the complete surviving source graph to the same015 hash without creating a reconstruction ISO. Every non-retired input is still required and hash-checked, including exact historical external font/reference files. No missing derivative is silently substituted.

Historical protected_ranges and old delta fields in the frozen plan describe earlier stages, not the final complement. The operative final write ownership is the exact pinned writes array, checked for ordering, nonempty equal lengths, bounds and overlap, plus contiguous appends. Every byte outside that final write set is compared with immutable source in the full forward and inverse pass. Candidate writes must equal that frozen set except the one video sector/size field. The descriptor and old-video ranges have explicit protection. New output filesystem is fully reparsed with the pinned independent015 parser, including directory links, cycles, ordering, names, rounded extent ownership and full400-file re-extraction hashes.

## Commands

Run with Python -B. Default:

    python -B work/next_video_source_rebuild_001/build.py

This pins retained inputs, reconstructs015 in memory, reparses and hashes all400 logical files, verifies complete source inverse and exact EOF, rechecks input hashes and creates base_readiness.json exclusively. Existing report names are never overwritten; use --report another_name.json for a fresh check.

Negative controls:

    python -B work/next_video_source_rebuild_001/test_guards.py

Candidate preparation requires --approval PATH --approval-sha256 SHA256. The approval must be supplied/confirmed by the parent with exact candidate identity; do not fabricate authorization. Without --emit it constructs and verifies only an in-memory candidate. --emit additionally requires that same scoped authorization and creates only candidate.development.iso.partial, candidate.expected_writes.json and then, after full persisted verification and input drift checks, candidate.development.iso in this package. All outputs are create-only. Failed partials are retained for diagnosis, never overwritten or automatically removed. No old ISO is recreated.

## Required approval JSON

Fields:
- schema: kungfu_next_video_scoped_approval_v1
- approved_wording_timing_sha256: 38be9723f39eb6fcb74c142a1847ae22d782e815c27939897546feeb895f72b0
- scope: replace video/nc_intro_en.wmv only; preserve all 1014 strings/fonts/HUD/assets/code
- payload: object with project-relative path, sha256, bytes
- authorization_evidence: exact applicable user authorization or linked parent decision
- allow_build: true
- development_only: true
- release_candidate: false
- native_runtime: NOT_RUN

The payload must have an ASF/WMV header, exact separately pinned bytes/hash and differ from known-corrupt015 payload. This does not prove codec suitability or preservation of subtitle timing; candidate technical analysis and the parent's scoped selection must establish those before authorization. Approved Korean wording and timing are unchanged. The build rejects a payload/header/hash/size mismatch, unrelated writer, protected metadata change, overlap, append gap, nonzero padding, source mismatch or malformed filesystem.

## Deliberate boundaries

The frozen pure filesystem parser function is extracted from authenticated verify_v2.py via Python AST. Its module top-level historical ISO glob and main procedure are never executed. The old recursive producer prepare methods are not called because they require deliberately retired comparison media. This package is not an independent review of its own new candidate. A new candidate still needs independent artifact review and native runtime validation; no UI, xemu, playback, HDD, EEPROM, settings, installation, upload or distribution occurs here.
