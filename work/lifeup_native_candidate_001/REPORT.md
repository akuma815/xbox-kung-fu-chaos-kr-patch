# LIFE UP native atlas candidate 001

## Result and gates

One bounded BC3 alpha endpoint refit improved the fixed artwork without changing any authored pixel, glyph, wording, geometry, UV, or compressed RGB block. Native-size and 2x decoded comparisons were actually inspected in `quality_review.png`: both labels remain readable, and energy outline flecks are reduced. RGB compression artifacts remain; this is not a lossless native rendering or human quality approval. No further encoder sweep was performed.

Fixed authored top `목숨 +1!`, bottom `체력 회복!`; wording record SHA256 `90a0d758c644a1a5e30878af1ec05de5f7d57007402121be51e205f29973b9aa`. Exact previously authored Galmuri full-cell PNGs are reused without rerendering, rescaling, cropping, re-spacing or repainting. The original proposal directory and frozen011 files were not changed.

**STATIC DEVELOPMENT COMPONENT ONLY.** Human artwork/quality/layout approval false. Runtime NOT_RUN. No ISO or executable built here. Requires the separately reviewed exact in-place code A; the enlarged atlas with the unchanged011 executable is not a claimed runnable combination. This component is not selected for release or distribution.

## Bounded compression experiment

The established candidate003 constrained BC3 alpha method was applied once to the 464 editable blocks: enumerate 65,536 endpoint pairs, minimize alpha squared error, retain exact zero/255 and prohibit positive alpha becoming zero. This is one fixed algorithm, not multiple layout or encoder candidates. Color endpoint/selectors were kept byte-identical to the old proposal to isolate alpha improvement.

- Life maximum alpha error: 36 → 0; squared alpha error: 133452 → 0.
- Energy maximum alpha error: 50 → 16; squared alpha error: 256175 → 3647.
- All alpha support and formerly opaque pixels remain exact. No opaque pixel falls below128.
- All48 source compressed blocks and768 complete protected RGBA pixels remain exact, including hidden RGB.
- Both halves retain transparent rows0,1,2,28,29,30,31; internal seam rows28..34 are transparent.
- Pillow and independent BC3 reference decodes agree within1 channel unit. Alpha perfection for the upper tile does not imply RGB perfection.
- Re-tested normalized UVs exactly(0,0,1,0.5)/(0,0.5,1,1), unchanged u and128x32 descriptor. Boundary samples at ±0.5/0 texel phases have zero alpha; 99,846 half-domain comparisons to separate cells have zero alpha/premultiplied difference. These are base-level bilinear wrap diagnostics, not GPU sampling proof.

## Source-first artifacts and exact preservation

The frozen011 manifest supplies current TXD/JAM hashes. The actual011 ISO was freshly hashed and its named group independently parsed/extracted and compared, rather than reusing009 member coordinates.

- Native `hud_lifeup.native`: 8284 bytes, SHA256 `df9073d9b8070f64cb2c863ba1b46660d2b70d3570e6f8665a760f540ab8050c`.
- TXD `global_en.txd`: 3611816 bytes, SHA256 `99dc7c90324abc347b247da675b6985f78a3e43d06302f37f0f6768ca74956b9`.
- JAM `global_en.group`: 3938304 bytes, SHA256 `74956bc14c000b86386beee8a55e99abd297a42fd40fbc1a4aff1da67c3465a4`.

Native header changes only height32→64 at+82 and payload4096→8192 at+88. Width128, platform5, format1280, alpha1, depth32, mip1, type4, Xbox format15, name/filter and all other header bytes stay unchanged. Three containing TXD chunk lengths grow4096. There are73 natives, and all72 siblings preserve their complete current011 native bytes exactly, including every prior in-scope update. `native_inventory.json` records every identity/hash and movement.

`source_first_txd_plan.json` reconstructs the cumulative TXD from the immutable original TXD and named current011 replacement chunks plus the new LIFEUP native; it exactly equals the final output. The JAM is rebuilt from immutable original `extracted/disc/global_en.group`, selecting the cumulative verified member contents. Original/current JAM and current TXD inverse reconstructions are byte-exact. No-op TXD/JAM rebuilds are byte-exact. JAM58 identities/order, names, types, flags, relative metadata, header size4096 and untouched bytes are retained. TXD remains first at4096, grows4096, and all57 following members move exactly two2048-byte sectors, preserving content/alignment. Complete final byte coverage and negative tests reject protected-header/data changes, wrong fields, truncation/tails and malformed expected native bytes.

## Static loading prerequisite boundary

Pinned `docs/jam_loading_constraints_001.md` and its disassembly analysis identify the normal type0 loader: header size and each rounded member size control sequential transfers, with a128KiB transfer loop rather than a member-size cap. All58 new directory offsets equal these sequential positions; sizes remain positive signed32 and aligned staging extents. This satisfies that bounded byte-selection prerequisite, not memory/residency or real-loader acceptance.

Both texture dimensions remain powers of two; the BC3 block payload exactly matches128×64=8192, and native/TXD chunk lengths and independent decode agree. The actual enlarged native deserializer, GPU creation/upload, allocations, cache/language route, effect branch selection, blend/tint, projected scale/readability, transitions and teardown/reload are unproven. First runtime boundary still unproved is fresh loading and accepting this enlarged native in the actual composed game. A paused preloaded state cannot verify it.

## Future ISO integration, not performed

Actual011 ISO SHA256 `5f4bd2c681fd367d2873e75a21d3715efc520073cbf06e27cbeb9867f1b71d56`, length3482644480.

- global_en.group: sector1698400, offset3478323200, length3934208, end3482257408; directory entry547196.
- front_end_en.group immediately follows at sector1700321, length387072, end3482644480; directory entry546920.
- Enlarged global at the same offset would end3482261504 and overwrite4096 bytes of front_end. There is no spare gap. A future source-first integration must relocate/repack the following archive and update relevant directory sizes/sectors and total image allocation. A straightforward preserved ordering would move front_end by two sectors and grow EOF4096, but this is not an executed or independently approved ISO plan.

## Reproduction and evidence

From project root: `python -B work/lifeup_native_candidate_001/build.py` regenerates only this candidate directory. `--verify` reproduces and checks all generated bytes without writing. `python -B work/lifeup_native_candidate_001/audit.py` separately checks pins, rehashes011, reads its named archive, verifies wrapper metadata/sequential layout and repeats half-UV sampling, writing only audit.json. `input_pins.json`, `output_pins.json`, `repeat_test.json`, `negative_tests.json`, `audit.json`, and source-first plans retain evidence.

No UI/input/focus, emulator, process, live HDD, EEPROM, upload or paused-title operation was performed. Nothing was denied or pending; remaining gates are engineering/runtime and human review.

## Final selection decision

**NOT_SELECTED.** This two-phrase128x64 development component is retained as evidence only and depends on unapproved executable code. Parent reports the separate code candidate's exhaustive ISA-profile gate is not established and therefore will not adopt it. The user's authorized fallback is a separately scoped shared128x32 `생명 증가` image with unchanged XBE. That fallback is not built here; this candidate's fixed two phrases and bytes remain unchanged. No further enlarged-loader work is planned in this component.
