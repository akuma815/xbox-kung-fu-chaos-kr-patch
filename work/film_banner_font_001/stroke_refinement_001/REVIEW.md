# Single Gamja Flower refinement

Recommendation: **stroke_1px** for a development/native-codec trial. Reject stroke_2px: counters and tight component gaps visibly close, particularly in 명, 액, and 촬영. This is a technical recommendation, not human artwork approval or runtime QA.

Review images: `comparison_native.png` (native texture scale) and `comparison_2x.png` (nearest-neighbor enlargement, diagnostic only). Ten independent RGBA layers were rendered directly from the same OFL Gamja Flower file. Original images and previous comparison outputs remain unchanged. Only this new subdirectory is written.

## Five-item visual comparison

- 조명!: 1px keeps 명's ㅁ and ㅇ discernible; 2px makes them much smaller and heavier.
- 카메라!: 1px retains the open handwritten rhythm; 2px crowds 메 and removes most punctuation interior detail.
- 액션!: 1px keeps the syllable components distinct; 2px fills 액's ㅇ and visually merges nearby components.
- 컷!: both remain identifiable; 1px is more balanced and less rounded/heavy.
- 촬영 끝!: 1px is readable at the diagnostic native size with distinct word spacing; 2px clogs the dense first syllable and round components. This is the most important native-compression/runtime test case.

The 1px result is not claimed to preserve every original font counter exactly. Small decorative voids, including exclamation-dot details, shrink or disappear under the requested stroke. Raw binary counter-area measurements at alpha 128 are included as a diagnostic in verification.json; counts alone are not semantic readability proof. The 2px result is rejected rather than repaired with custom counter reconstruction. The final renderer uses only normal font rasterization with Pillow stroke, no counter-restoration masks, per-character drawing rules, horizontal stretch, tracking edits, or painting of old PNGs.

## Style and safeguards

Both candidates share the exact same font size and baseline per string. The size is chosen against the 2px envelope so comparison changes stroke only. New glyph masks receive a cream top, orange middle, bright-yellow base, a subtle dark lower edge and shadow, and a thin cream top-edge highlight. Supersampling is 4x with Lanczos downsampling. PNG is straight-alpha RGBA; fully transparent pixels in the new layer are canonical zero.

All 10 repeated PNG renders are byte-identical; nonspace glyphs exist and rasterize nonempty; effects remain within the native plan rectangles with at least 4px envelope margin. The five exact strings are asserted against the unchanged wording report. Fonts, source reports, renderer, versions, output hashes and geometry are recorded in verification.json. `_mask.png` is fill/stroke coverage; `_text_free.png` is a transparent reference for the new layer only. Native protected blocks and their hidden RGB must still be preserved separately.

Reproduce: `python work/film_banner_font_001/stroke_refinement_001/render.py --fonts <local-font-directory>` with optional `--project <project-directory>`. No font installation or download is required. No source bitmap is opened by the renderer. No container or ISO is written.

Native BC3 encoding, actual game-background contrast, motion/scale readability, and runtime reachability remain unverified. A 1px development trial is not release readiness.
