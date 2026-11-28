# Life10 native development candidate 001

Frozen technical development selection: ten Galmuri baseline images, exact authored wording, source-snapped masks and deterministic source-exact clean references. No experimental LIVES or LIFE UP asset was used. This is 009+life10 only, not action14/outcome11, and no ISO was created.

## Preservation
Fresh named ISO009 global_en.group resolution, exact current TXD/JAM hashes and source-native geometry passed. Retained-encoded-block noop_001 changes zero bytes. All 63 sibling natives, including LIVES, LIFE UP, locked labels, prior HUD16, movie grades and fonts remain byte-identical. Native headers, metadata, chunks, dimensions, mip count, names, JAM members and padding remain exact. Full inverse restores complete009 TXD/JAM. Exact block allowlist and whole-container diff checks pass. All pinned original art, plans, source, font and authored corpus inputs were unchanged before/after.

## Encoding and verification
BC3 always-four-color encoder and independent decoder verified, including endpoint0<=endpoint1 regression vector. Candidate_001 preserves ALL selected-art alpha bytes exactly (max alpha error0 for each of10), nonzero support and opaque endpoints, plus protected hidden RGBA. No fringe loss was found, so no rejected candidate exists. Color is lossy: visible premultiplied RGB mean error ranges1.8983..3.9487 channel units; visible RGB maxima22..57. See independent_review.json for each asset and candidate verification.json for dark/gray/light composited errors. Independent decoder and Pillow agree within1 unit. Ninety mutation controls reject headers, protected blocks, every sibling, stale source, overlaps, changed art/wording, JAM padding and source-no-op masquerading as candidate. Checked build gates run before artifact writes; repeated encoding is byte-identical.

## Consumer and visual limits
comparison_native.png, comparison_consumer.png and comparison_stress.png show source/art/independently decoded BC3 on three backgrounds. All ten consumer-board entries were visually inspected; wording, color meanings, punctuation and spacing remain legible with no new visible cropping. Known extras +1/+2/no-extra/-1/-2 use512x64 native to256x32 descriptor base;128x16 is stress only. LAST LIFE uses style2, separately from unchanged numeric LIVES style0:384x48 at t0,192x24 at t.5,131x16 rounded at t.9. last_style2_samples.png is full-alpha typography only; actual tint, fade, sampling and projection are not simulated. No code/layout/atlas movement or string reorder occurred.

BONUS and +3/+4/+5 consumers remain UNKNOWN. Their native and half-native stress images do not establish trigger, recipient, residency or normal-play presentation. Runtime NOT_RUN; human art approval PENDING; release eligibility NOT_ESTABLISHED. No UI/input/process/live HDD/EEPROM/cloud activity occurred. Writes were restricted to this directory.

## Artifacts and reproduction
candidate_001 contains full native structures, BC3 payloads, decoded previews, reversible write_plan.json and complete private TXD/JAM development outputs. Source-containing outputs are not distributable patches.
Run python -B build_checked.py <new_child_directory> for a checked create-only repeat; pipeline.py --output <new_child_directory> without selection creates a retained-block no-op. Run python -B verify_independent.py for read-only independent gates; --record is create-only evidence generation and must not be rerun on frozen outputs. selection.json pins the adopted inputs; final_hashes.json pins this entire packet.

TXD SHA256: c2742184f2c56c98b1287612c6e0ff023da3a831433a2dc81427d6a7542dbae8

JAM SHA256: 8a0aa945bfe4cb0de05f519c2a5e5d096d341fd2b015c68eec762609a46a0fe2

Changed blocks: 13091; changed bytes: 182938
