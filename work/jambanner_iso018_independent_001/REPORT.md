# Independent persisted ISO018 readback

PASS, static file evidence only. The actual 3,488,116,736-byte ISO has SHA-256 13944783a12b8dd07b4185a0291ca526a9f6545fe7614ada69fd2fb8ee8cbaeb.

The independent verifier imports no producer emitter/composer/verifier. It uses its own chunk-based source-graph comparison, per-write original preimages and final bytes, inverse restoration, original and output hashing, exact017 prefix comparison, append checks, and logical-member hashing. Only the separately pinned historical XDVDFS parser is reused.

Verified: all 5,782 registered writers; full complement and inverse original hash; entire017 prefix unchanged except the registered8-byte JAM reference; old JAM/nc_intro allocations and descriptors unchanged; candidate append and zero padding; exact EOF; full423-entry metadata tree and disjoint rounded extents; all400 logical file hashes with399 unchanged versus017; actual reextracted JAM identical to the independently reviewed candidate. All6,020 independently reconstructed pins passed full pre/post rehash, as did the current017 selection document. A final full output reread matched the expected SHA. The exact15 retired images and separately unavailable015 remain absent.

Input lineage is recorded in VERIFICATION.json. The authorization record is pinned and its user quote matches the supplied conversation evidence. Its scope is a separate file-only development artifact under the continuing task, not approval of wording/layout. No selection or activation was performed. No source, game image, build output, settings, or prior review was written by this verifier.

Remaining: wording/layout UNAPPROVED; broader loader-reference coverage unresolved; native exact-image loading, hold/fade, audio drain, natural transition, skip/re-entry and preserved nc_intro regression NOT RUN. No release or distribution claim.

Evidence: verify.py, run.log, VERIFICATION.json. Original code-review records remain unchanged in the separate review directory.
