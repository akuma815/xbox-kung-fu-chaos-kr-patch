# Five film-banner font comparisons

These are newly rasterized font glyph layers, not edits of the source PNGs. The renderer never opens a game PNG; it hashes the originals for provenance. No game container, ISO, original image, or wording file was changed. No font was installed, downloaded, or uploaded. Exact text is checked against graphics_wording_worklist_007.json before output. Text remains a reviewed working proposal, not human-approved wording.

## Review

Open comparison.png for two styles at native image scale. Gamja Flower preserves handwritten movement and is more playful; Orbit has regular, angular structure. Both are clearly readable but noticeably thinner and less brush-like than the source. Neither is represented as the selected visual design. No horizontal stretch, artificial slant, geometric re-authoring of glyphs, or clipped strokes is used. Warm cream/orange/yellow fill and small dark shadow are deterministic transforms of new font masks.

## Reproduce

Run `python work/film_banner_font_001/render.py --fonts <local-font-directory>` from the project, or supply `--project <project-directory>`. The script writes only its own directory. Python, Pillow, fontTools, FreeType versions; exact font SHA-256; embedded name/version/copyright/license; cmap identities; renderer SHA-256; source/wording/plan hashes; output hash, size, ink/effect bounds, margins, and exact repeat-render check are recorded in verification.json. Reproduction requires those exact input versions. Nonspace empty glyphs and missing cmap entries fail.

## Transparency and native integration boundary

PNG output is straight-alpha RGBA. RGB is canonical zero for zero-alpha pixels in these NEW glyph layers. Each `_mask.png` is font fill coverage, excluding shadow. Each `_text_free.png` is the deterministic fully transparent reference FOR THE NEW LAYER ONLY, not an adopted reconstruction of native hidden RGB outside the envelope. Native application must use the separately verified block plan: clear/re-encode only the allowed rectangle, preserve all source native blocks outside it including transparent hidden RGB, and compare the final decoded output with its adopted native text-free reference. Do not re-encode a whole texture from these layers. The plan's rectangles are technical proposals, not artwork approval.

## License basis and bounded fallback

GamjaFlower-Regular.ttf embeds SIL Open Font License 1.1, version 3.00 build 20171102, copyright YoonDesign Inc. Orbit-Regular.ttf embeds SIL Open Font License 1.1, version 1.000, copyright 2022 The Orbit Project Authors. Only rasterized output is created here; no font files are bundled. Embedded license text and URLs are retained in verification.json.

Preferred sources were inspected first: Cafe24Shiningstar-v2.0.ttf (Version 2.000, SHA-256 6e8f5d9ace7f27e71f7081a1829fb1ea7ab979ee9cbf26e551d80114b3a86ecd) has copyright and https://fonts.cafe24.com but no embedded grant. RiaSans-ExtraBold.ttf (Version 1.020;Build 20250124, SHA-256 46ae47e643c138ebbe860d0bb69f29fdd96748e18442fcac0c3e8cad1dc4cdb8) has LOTTE GRS copyright but no embedded grant. Read-only official-page lookup on 2026-11-08 opened https://fonts.cafe24.com/ but did not expose the dynamic license body. https://www.lottegrs.com/kor/riaFont was inaccessible via the search tool; official-domain searches returned no license text. These results do NOT prove these fonts are prohibited. They leave permission insufficiently verified for this task, so neither was rendered. No access restrictions were bypassed. Two locally embedded OFL sources were used instead.

## Claims withheld

No artwork approval, real-background consumer QA, BC3 encoded quality, native insertion, runtime validation, or release eligibility is claimed. Subsequent native encoding and visual review may require revised typography. This folder is a bounded two-style diagnostic comparison and new-glyph input supply only.
