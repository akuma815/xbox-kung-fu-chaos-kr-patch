# LIFE UP two-cell atlas proposal 001

## Result and status

Two fixed units only: upper `목숨 +1!`, lower `체력 회복!`. Exact existing Galmuri experimental artwork is selected only for this development proposal. Human wording, artwork and layout approval remain false. Product-build selection and distribution eligibility remain false; runtime is NOT_RUN. This atlas proposal is not a working game feature. The separate `lifeup_inplace_review_002` is not assumed to pass.

Independent semantic review found no issue within these two units. The original zero branch increments stock by one, so the explicit +1 preserves quantity. The nonzero branch restores energy and clamps it; 회복 does not promise a full refill or introduce a fixed amount. Existing CHIKI_3/PoisonLair instructions say 체력이 빠르게 줄어든다 and 체력을 늘려라, consistent with the second label. Existing 라이프 업 system-name wording is not globally renamed. No new translation prose was generated and no existing translation record was edited.

## Frozen identity and exact artwork reuse

`input_pins.json` pins source/current009 TXD, current009 JAM, original decoded art, both exact Galmuri candidate/fill/glyph files, font, renderer, original geometry/native metadata, semantic evidence and the authoritative wording record. That wording SHA256 is `90a0d758c644a1a5e30878af1ec05de5f7d57007402121be51e205f29973b9aa`. Galmuri11 Bold 2.403 font SHA256 is `5265b2f437fe81f0c8095b44c0173dd9a276b58a42552bf983f21c0e69e6e8af`; its OFL evidence is pinned. No other font was sought or selected.

Each full 128×32 candidate is pasted unchanged into a 128×64 canvas. There is no rescale, crop, rearrangement, text re-render or changed spacing. The selected pixels retain their source-informed white/purple gradient, dark outline/shadow, and full transparency outside the proposed mask. This is not a recreation of the original brush letterforms. The inherited mask is x=[8,124), y=[0,32) in each cell and remains a proposal, not human adoption.

The original native's SHA256 is `7cbb1eb2f5c5bed937a6e03a3eccb422d5c6737128f2bc931ed37005e2410365`. Current009 native bytes are freshly compared against it using the pinned current009 TXD. This packet does not freshly rehash the full ISO or establish runtime residency.

## BC3 and protected pixels

`prepare.py` compresses the atlas to diagnostic BC3 in memory using Pillow DXT5. It replaces all outside-mask compressed blocks with the corresponding original blocks in each half, including their hidden RGB. No encoded payload, modified native, DDS, TXD, JAM or ISO is saved. Selected full/glyph PNGs and both decoded PNGs are saved.

- BC3 payload would be 8192 bytes, versus source4096. Diagnostic payload SHA256 is in proposal.json.
-48 retained source blocks protect768 pixels. All768 full RGBA values, including hidden RGB, match the original through Pillow decoding. The independent arithmetic BC3 decoder differs from Pillow by at most1 channel unit, as expected from rounding.
- Full visible bounds remain upper(18,3)..(113,28) and lower(10,3)..(121,28), using half-open coordinates inside each cell.
- No alpha-support pixels are added or lost. No formerly opaque source pixel decodes below alpha128.
- Maximum lossy alpha error is36/255 for the life tile and50/255 for the energy tile. These are not lossless edits inside the mask. Native-size/2× views show readable complete characters and symbols with preserved counters, but the decoded energy outline has visible compression flecks. This is a review tradeoff, not human quality approval.

The no-op baseline remains retained source native/block identity. No full lossy source encode is claimed identical. Only the explicitly proposed mask is recompressed here.

## Exact half UVs, guards and sampling diagnostics

Original consumer descriptor stays128×32 game-space units. It is not a guaranteed128×32 screen-pixel rectangle. Planned UVs are exactly(0,0,1,0.5) for life and(0,0.5,1,1) for energy. Both u coordinates remain unchanged. Each half still covers one full128×32 cell; no half-texel inset or glyph shrink is substituted.

Header filterAddressing is freshly read as0x1102. Existing source-cited format interpretation is LINEAR/U-WRAP/V-WRAP. It does not prove that the game's eventual GPU state is never overridden. The atlas has one mip; no mip-chain safety is claimed.

After BC3 decode, each cell retains completely transparent rows0,1,2 and28,29,30,31. Therefore the internal seam has seven transparent rows28..34. The outer vertical wrap has the same guard. Horizontal outer edges are transparent; retained source blocks preserve their RGBA. No guard was created by removing existing ink.

Tests sample v=0/0.5/1 across513 u locations and u=0/1 across257 v locations, for selected and both decoded images, at−0.5,0,+0.5 texel phases. All boundary alpha samples are zero. Six full half-domain tests, each129×129 locations, compare atlas half sampling to isolated-cell sampling; maximum alpha or premultiplied-color difference is zero. This specifically excludes cross-label bleed within that base-level bilinear wrap model. It does not prove arbitrary filter footprints or actual Xbox pixels.

`sampling_scale_fade_DIAGNOSTICS.png` separately labels full-descriptor128×32,64×16 stress,192×16 anisotropic geometry stress, and25% alpha fade. Anisotropic geometry is NOT anisotropic GPU-filter emulation. Final shader/tint/blend, backdrop, screen projection, animation and a positive readable minimum remain unresolved. Narrowed-height/faded stress specimens visibly lose readability. They are not asserted gameplay endpoints.

## Header and container growth, not built

The92-byte native header plan changes only height at native+82 from32 to64 and payload length at+88 from4096 to8192. Width128, alpha flag, format1280, depth32, single mip, type4, Xbox format15, names and filter stay unchanged. Native struct body4188→8284; enclosing texture-native chunk body4212→8308. The enclosing TXD dictionary chunk increases by4096; texture count and order stay unchanged. Exact source/current chunk offsets and lengths are in proposal.json.

Current009 TXD would grow3,607,720→3,611,816. Its global_en.group member starts at4096 and is followed by57 members. The first following member is pausecontrolleroptions.fes at sector1764; adding4096 cannot fit into the existing856-byte gap. Under the simple ordered rebuild, every following member shifts by two2048-byte sectors. Update the TXD size, later sector fields, group payload length and group length, preserve all unrelated member contents and metadata, and validate all bounds. Rebuild ISO directory file length and allocation records, with collision and protected-data checks. Merely enlarging the texture or appending bytes is not sufficient. No group/native/ISO was created or modified here.

Storage→lookup→load/transform→residency→consumption remains unresolved for the enlarged texture. The original assets and consumer metadata are established; the first new unproved boundary is construction and acceptance of a correctly enlarged native/TXD/JAM/ISO by the real loader. A later controlled run must cross group load, establish cache/source identity, observe both effect branches, transitions to other feedback and teardown/reload, and verify actual GPU sampling and readability. A paused post-load state cannot establish fresh loading.

## Reproduction and limits

From the project root: `python -B work/lifeup_atlas_proposal_001/prepare.py`. It first checks every input pin and writes only this proposal directory. Two runs must produce identical output hashes; repeat_test.json records this. Font rendering is not repeated because exact previously verified pixels are the selected input. Existing renderer and font pins preserve their reproducible provenance.

Start visual review at `full_glyph_decode_review.png`, then `life_selected_full.png`, `energy_selected_full.png`, the respective glyph and BC3 decode files, and the clearly labeled stress board. Exact per-pixel metrics, sampling cases, planned chunk arithmetic and all current JAM members are in proposal.json.

No UI, input, emulator, process, live HDD, EEPROM, upload, paused-title interaction, executable change or integration was performed. No action was denied or pending. The remaining blockers are engineering and human-review gates, not access restrictions. If decoded quality or actual layout proves unacceptable, compare a better bounded BC3 encoder or a separately reviewed layout proposal; do not silently rewrite either fixed phrase.
