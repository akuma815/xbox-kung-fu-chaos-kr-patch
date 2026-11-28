# Sunscreen label: bounded native-fit assessment 001

**HOLD. No replacement PNG created or integrated.** This is a local feasibility result, not a human art approval or an assertion that every possible font must fail. All writes are in this directory. Current014 remains the 1014-selected-text baseline. No source container, selection, font, code, ISO, runtime, foreground UI or external transfer was changed.

## Useful result

Exact individually authored wording is `선크림` and `차단지수 15`, with one space before 15. Source says SUN CREAM / FACTOR 15. No new wording, branding, SPF/PA certification, ingredients or gameplay effect is introduced.

Source is only **64×128**. Visual text envelopes (inclusive pixel coordinates, diagnostic only) are top x13–47/y75–84 (35×10) and bottom x18–56/y86–97 (39×12). These are not approved text-only masks: they contain source background and BC3 mixing. The sun disk ends immediately above the top lettering and its gradient continues through the text rows.

Measured unmodified installed Malgun Gothic Bold rasterization:
- `선크림` at 10 px: 30×9 ink pixels, within the top envelope.
- `차단지수 15` at 7 px: 38×7, nominal one-line fit.
- Same factor phrase at 8 px: 45×8, six pixels wider than lower envelope.
- At 9 px: 49×9; at 10 px: 56×10.

The 7 px candidate retains all codepoints but has fragile gray, tightly packed strokes even before BC3. The enlarged diagnostic does not prove native readability. No strokes were removed, glyphs squeezed, canvas resized for a replacement, spacing changed, or factor numeral discarded. A generic rectangular erasure would alter protected orange/sun-gradient pixels; an exact text/background decomposition from already compressed pixels is not established. Therefore there is no defensible clean reference/text-only mask yet, and no replacement is presented as meeting the preservation contract.

## Evidence and identity

- Original island.level / island.txd, member index0, member offset6144, ISO offset294963200, size4509020.
- Full member SHA256 b0ec924e436531b45d5b836bd5fec7764081a0a71fdf1001931049509438cd43.
- Texture ordinal40, isl_suncream, native struct offset3207636, size11060, SHA256 d8f755fa747a69227bfe6e8800686a3013c0083bd5a4611e1c1748291c3f00a0.
- Read entire source and current014 members independently and compared byte-for-byte: identical. Verified all seven native BC3 payload bounds and hashes. Mip0 decoded RGBA exactly matches the pinned earlier source PNG.
- Current014 recorded ISO SHA256 0be0e23a3783a11c7baa636680d16bee37fe45bca0017ab57d5f5892b18be307. Its full 3.48 GB hash was not recomputed here; this pass freshly verifies the entire relevant TXD region only. Source ISO identity outside that region remains inherited from authored provenance.
- `evidence.json` contains precise absolute and member payload offsets, bytes/hashes for each mip, header bytes, source pins, exact authored entries and font identity/version/copyright/license metadata.
- Existing graphics_text_population_006 inventory adds no `suncream` entry; its only recorded code hint concerns isl_theend, not this texture. No new material/code linkage was found in these reviewed records. Actual sunscreen consumer stays UNKNOWN.

## Mip and BC3 limits

Mip dimensions: 64×128, 32×64, 16×32, 8×16, 4×8, 2×4, 1×2. A nominal 7 px-high line becomes approximately 3.5, 1.75, 0.875, 0.4375, 0.219, 0.109 pixels high at successive levels. These are scale budgets, not generated replacement mip measurements. Complete Hangul cannot be claimed legible in the small mips. Actual filtering, scale, UVs and mip selection remain unverified.

BC3 RGB endpoints and indices are shared within 4×4 blocks. Re-encoding only a text bounding rectangle can change adjacent non-text pixels in intersecting blocks; whole-image encoding is an even broader risk. Exact decoded protected pixels, alpha, unchanged native metadata and all untouched bytes would require dedicated verification if an eventual masked edit is approved. No encoding experiment was run because masking and glyph-quality conditions already remain open. No false source decode/re-encode equality is claimed: source extraction and lossless PNG decode preservation passed, but BC3 re-encode round trip has not been established.

## Artifacts and reproduction

- `source_mip0.png` … `source_mip6.png`: complete original decoded mip images, not replacements.
- `source_current014_native_comparison.png`: 1:1 full source/current014 comparison (left original, right identical current014). No proposal exists to compare.
- `source_diagnostic_8x.png`, `source_text_crop_12x.png`: nearest-neighbor inspection only.
- `font_fit_native_diagnostic.png`, `font_fit_3x_diagnostic.png`: plain-background font sizing, not a bottle edit. 7 through12 px rows.
- `candidate_text_envelopes_UNAPPROVED.png`: spatial budget guide only, **not a safe paint/erasure mask**.
- No synthetic clean reference was fabricated or adopted. A clean reference that changes protected background cannot satisfy the task simply by being labeled synthetic.

Run `python -B work/sunscreen_label_proposal_001/assess.py` from any directory on this machine. It verifies pinned source/member/native identities, full current014 member equality, mip bounds, authored wording and required cmap coverage before regenerating diagnostics. `inspect_source.py` reproduces the 8× source diagnostic. Installed C:/Windows/Fonts/malgunbd.ttf is used locally; its font file is not copied/distributed. No download or install occurred. PNG diagnostics are local-only and do not establish a license for distributing the game art or font.

## Next safe step

Keep this label unchanged in014. A bounded future investigation can compare an existing, provenance-verified compact Korean font at the same envelope, without altering wording or art. Even a better glyph fit must still resolve text/background attribution and per-block/mip protected-pixel preservation before producing an eligible replacement. If that cannot be achieved, present the actual tradeoff for a human scope decision: retain the original label or explicitly permit a wider redesigned text zone. Do not silently shorten the factor wording, drop 15, move into the sun motif, or claim runtime readability. The present result needs no runtime action and has not established that a larger redraw is authorized.
