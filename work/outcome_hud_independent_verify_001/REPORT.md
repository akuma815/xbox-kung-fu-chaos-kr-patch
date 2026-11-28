# Independent outcome11 candidate003 audit

PASS: bounded static final-byte verification of candidate_003, cumulative009 + outcome11 only. No producer verifier or producer decoder was imported or executed. Fresh XDVDFS, JAM and RenderWare parsing, independent BC3 decoding and independent Galmuri artwork reconstruction are in audit.py. No ISO was created or modified. All writes stayed in this verification directory. No UI, emulator, input, live HDD or EEPROM operation occurred.

## Proven

- Actual named ISO009 global_en.group extent resolved afresh and matched the pinned baseline, including its embedded TXD. French/German named archives matched extracted originals. Whole ISO hash was not recomputed.
- 73 natives and 58 members parsed. All 62 non-target natives, complete target headers, chunk structure, archive metadata, other members and padding remain byte-exact. Selected native and BC3 exports match actual final TXD bytes.
- Exactly 17,500 changed 16-byte blocks and 248,218 differing bytes derived from final bytes. Forward writes reproduce the entire candidate; full inverse restores the entire009 TXD and group.
- Source alpha bounds independently snap to the declared editable rectangles. No changed block lies outside them. Protected decoded RGBA, including hidden RGB, is exact. Selected-art nonzero support and 0/255 alpha are exact with no spill. Independent BC3 and Pillow differ by at most one channel unit.
- All eleven selected artworks reconstructed independently from pinned Galmuri11 Bold outlines, exact wording, fixed line breaks, palette, effects and placement. Three two-line assets use the per-line gradient; eight use baseline gradient. Reconstructed RGBA equals selected PNG pixels exactly. Font, glyph, code and input hashes checked.
- Actual ISO009 XBE event-record bytes match frozen consumer records and dimensions. PASS12/13 share fe_pass; BOSS notice is512x64 native,384x48 base,288x36 at75%,192x24 at half base.
- 101 independent negative controls rejected native/header/sibling mutations, protected tails, archive exterior mutations, missing writes, truncation and alpha-support loss. These test the audit, not the producer build's rejection implementation.
- Frozen input manifest checked before and after audit. Rejected candidate001/002 remain retained and unchanged, never selected.

## Visual review

Inspected independently decoded all-eleven native/base/75%/opening-half contact sheet and five source-versus-candidate composition boards. Isolated wording remains recognizable; dense details soften at smaller scales. Red failures/requirements, green success and gold ending remain distinct. No isolated clipping or leftover English is visible. Decoded composition includes unchanged final grade natives. PASS/grade and BOSS/PASS/grade examples have no alpha overlap.

Door/lives and door/boss deliberately retain source placement. Conditional simultaneous-full-display boards visibly overlap in both source and candidate. This does not establish an actual gameplay defect, nor a fix. Dispatch coexistence, timing, GPU blend/filter/order and actual backgrounds remain unobserved. Opening-half means half base size, not earliest animation scale or half duration.

## Identity and limits

TXD SHA256:66d3929c9f3eb055393a759704643ccdac00997a5b2016020b8864ae579c0a59

Group SHA256:2c397779e04b144a10fe9bf407277ed8a63023f9be998566d613d1fabc6dd048

Runtime NOT_RUN. Human artwork approval PENDING. No production-completion, gameplay-pass, action14 integration or release-readiness claim. No technical blocker found within this static scope. Per-asset fidelity, conditional overlap counts and all control names are in results.json. Largest alpha error is21, below the declared24 ceiling; premultiplied RGB mean errors are quantified per asset rather than described as lossless.

## Artifacts

- audit.py: independent reproducible verification and board generation; python -B audit.py.
- results.json: machine-readable measurements and exact scope.
- *_decoded.png: final-byte independent native decodes.
- native.png, base.png, base75.png, opening_half.png: original / selected / final-byte-decoded rows on three backgrounds.
- decoded_four_scales.png: compact all-eleven decoded visual review.
- pass_breakeven.png, pass_sleeper.png, boss_notice_pass.png, door_lives.png, door_boss.png: source/candidate geometry comparisons, not gameplay.
