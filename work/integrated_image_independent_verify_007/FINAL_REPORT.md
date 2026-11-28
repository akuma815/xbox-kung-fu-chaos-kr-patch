# Independent final ISO007 verification

PASS_INDEPENDENT_FINAL_STATIC. Runtime NOT_RUN. No discrepancy found within the checked static scope. This is a local development artifact, not a release or human artwork approval.

## Verified artifact
- ISO: build/poc_integrated_1010_007/KungFuChaos_Integrated1010_Spacing2_Loading_Locked_Dev_007.iso
- Size: 3,482,644,480 bytes
- SHA256: 3b2942477e26db1e823bb66c27ae03c5323de7ab7bce6eaf38c1ec3b341d547f
- Global group SHA256: 785fc82e09aa330107a692b35b8a5e2e66be9e67319d54f95683cd7b59f6afd8
- TXD SHA256: d854a6f6fc4a1ab5ec442953b0fd30111208756aa98421d3dac4ff203f827ec9

## Independent gates
1. Parse actual final XDVDFS tree and sector allocations: all 400 files and 23 directories. All filesystem metadata and allocations equal ISO006.
2. Parse named global_en.group JAM table and named global_en.txd RenderWare dictionary, then identify fe_locked structurally. Payload absolute address is independently derived as 3,479,211,536.
3. Exactly 2,048 bytes in all 156 permitted BC3 blocks differ from 006. All 100 protected blocks and all other archive bytes remain exact. The group, dictionary and payload equal the selected candidate.
4. Independently decode final extracted BC3: all pixels equal selected native preview and Pillow decoding. Protected pixels are exact. Black/dark/white preview composites agree. Alpha and visible RGB also equal source-rendered artwork.
5. Compare every final image byte with 006 plus only the selected label delta, including metadata, slack, original extent, append and EOF. Full inverse byte reconstruction equals 006 and hashes to a96bf80dd34d2c08b871c88513af5590d78145bdf605a903af7f4711375dc13b.
6. Original-aware whole-file hashes: only default.xbe, front_end_en.group, global_en.group and loader_en.group differ; all other 396 files equal original. All 399 non-global files equal006.
7. Independently audit original-to007 write plan: 2,295 nonoverlapping prefix writers explain exactly 29,810 changed prefix bytes; source conditions are exact. Two contiguous append records explain 4,321,280 bytes and exact EOF. All 156 locked plan writers match independently parsed 006 source bytes and 007 output.
8. Hash all 1,538 declared frozen files in full before and after verification. Every hash matches. Check manifest artifact identity and all four metadata hash links.
9. Valid selected input accepted; 13 meaningful in-memory controls rejected: JAM header, TXD header, native header, protected block, sibling texture, padding, truncated final, extra final tail, overlap, stale source, nonlabel delta, missing write and wrong permitted candidate bytes. No artifact was corrupted for tests.

## Scope and provenance
The independent checker copies standalone prior independent XDVDFS/JAM/TXD parser and BC3 decoder functions. It imports no producer checks and executes no producer writer. Producer plans and pins are treated as declarations to cross-check against raw bytes, never as pass evidence. Frozen hash coverage is the declared 1,538-file list, not a claim covering every project file. Prior 006 bytes are preserved; this review does not independently re-review inherited translation meaning or artwork quality. Static byte parsing does not establish live loader acceptance, texture upload/residency, actual blending/display, transitions, or whole-screen presentation.

Only this new verification directory was written. No GUI, focus, input, emulator, transfer, installation, original modification or frozen-artifact modification was used.

Evidence: verification.json, write_plan_crosscheck.json, frozen_hashes_verified.json. Standalone source: verify.py and crosscheck.py. Scripts use create-only evidence output, so review in place rather than rerunning over existing reports.
