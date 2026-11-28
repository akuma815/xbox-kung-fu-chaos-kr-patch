# Lights wording revision only

`hud_lights.png` newly renders the user-directed exact phrase **라이트!** using the prior selected Gamja Flower 1px style. The original renderer is imported read-only only after its SHA-256 is checked. It supplies identical normal-proportion layout, stroke, warm color gradient, highlight, rim, shadow, supersampling, and safety-envelope policy. No new style choice is introduced. The font itself is unchanged and its embedded OFL 1.1 basis and hash are recorded.

The new text selects font size 54px, 4x-supersampled drawing position (223,27), on a 256x64 canvas. Final alpha bounds are [55,13,206,59), within the allowed [32,8,228,64), with left/top/right/bottom margins 23/5/22/5px. Alpha outside the permitted envelope is zero. No horizontal stretching, altered spacing, per-letter reshaping, source-image painting, or clipping is used. Cmap and nonempty glyph coverage pass for 라, 이, 트, and !. Two independent in-memory renders produce identical PNG bytes and mask bytes.

I visually inspected `sequence_native.png`: 라이트! is legible, its 이 counter remains visible, and it matches the adjacent unchanged 카메라! in size and treatment. 액션! remains the previously chosen, smaller per-string layout; it has not been normalized or re-rendered. `sequence_2x.png` is nearest-neighbor technical enlargement only. The diagnostic dark background is not a game-background readability test.

`artifact_manifest.json` is the exact five-item candidate input manifest. The other four selected PNGs are referenced by original project-relative path and both file/RGBA hash, not copied or modified. All existing files under the prior refinement directory were hashed before and after this run and remain unchanged. Previous lights variants remain historical and untouched.

Reproduce with `python work/film_banner_font_002_lights_revision/render_lights.py --fonts <existing-font-directory>`, optionally `--project <project-directory>`. Only this new directory is written. No source game image is read as editable art. `_mask.png` is fresh glyph fill/stroke coverage; `_text_free.png` is the transparent baseline of the new layer only, not a replacement for protected native blocks or hidden RGB.

Exact wording approval applies only to 라이트!. No overall artwork approval, native texture encoding, ISO change, game/runtime test, or release eligibility is claimed. Those stages are separate.
