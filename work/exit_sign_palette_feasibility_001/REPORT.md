# EXIT bounded BC3 palette feasibility 001

## Useful result

A viable **static compression option exists without widening the old pixel mask**. The revised exact-mask decoded mip0 visibly retains complete 출구 in the frozen Galmuri7 8 px layout. All 43 ink pixels survive, no extra foreground pixels appear within its 15x7 rectangle at a stated intensity threshold, and every RGBA pixel outside the prior mask plus every original alpha byte remains exact. No native/game output was written. This is technical feasibility, not human artwork adoption or runtime legibility approval.

Prefer the exact-mask candidate for any next decision. Its background is still the prior explicitly synthetic dark plaque reference, not recovered historical pixels. That reference removes old mottling and needs a human quality decision. No font change, glyph thinning, wording substitution, header/format/mip identity change, asset growth, or sign enlargement was used.

## Method and refinement

The script freshly reads the pinned native structures from the immutable original ISO and verifies their SHA256, each encoded mip hash, and direct decoded RGBA against the existing source PNG. It also verifies the frozen original/proposed/mask PNG hashes against prior per_mip_plan.json, the original report hash, and the font file hash. Prior native/current011 equality and whole-ISO hashes remain inherited from the prior study, not newly asserted for current files. Current012 was not touched.

One bounded endpoint-fitting method combines source endpoints, all pairs of RGB565-quantized target colors and channel extrema, and exact protected-color slot fitting. Channel fitting enumerates 1024 red pairs, 4096 green pairs, and 1024 blue pairs separately, assigns protected colors to palette slots, retains the four best channel pairs per assignment, and combines them. This is not all-RGB565 pair brute force. Every proposed coupled palette is checked using the actual Pillow BC3 decoder, and every protected pixel must have an exactly matching palette entry. Among accepted palettes, target SSE plus a strong penalty for lost bright ink selects the result. Alpha bytes are copied unchanged.

The initial independent-channel shortlist recovered strokes but produced an unnatural purple patch in block (9,8). That block had ZERO protected pixels, so this was a search-quality failure, not unsatisfiable protected-color constraints. Including the bounded coupled target-color endpoint pairs eliminated that patch. The final exact-mask mip0 evaluates 2479 candidate palettes across 24 touched blocks per asset. No unsatisfiable constraint or global impossibility is claimed. This is a bounded successful construction.

The prior failed index-only study remains intact at ../exit_sign_proposal_001, including its defective decoded simulations. No evidence was overwritten there. The first channel-shortlist intermediate was superseded inside this new development experiment; final reproducible outputs are from the combined method.

## Mip0 quality evidence

For each of sci_exit and scics_exit, unchanged font and wording produce 43 ink pixels in a 15x7 rectangle at (24,29). Exact-mask decoded ink mean RGB ranges from 122.667 to 129.667; maximum background mean RGB inside that rectangle is 40.333. Classifying mean RGB >=80 gives exactly the frozen glyph mask: zero missing ink and zero added ink. This quantitative topology check complements inspection of native-size and enlarged comparisons; it is not a runtime or human readability approval.

Exact-mask maximum target-to-decoded RGB channel error is 16 (prior index-only error 114). Frame pixels, door, handle, outside-mask source texture and source alpha are exact. Some small letter color variation remains. The expanded comparison has maximum error 11 and uniform ink mean 122.667 but requires unnecessary extra changes. The reduced numerical error is not a reason to adopt the broader mask.

## One distinct expanded comparison, unadopted

An expanded comparison was declared after the initial channel-only visual failure and retained for honest comparison; the final exact-mask refinement makes it unnecessary. expanded_scope_DECLARED.json and each declared mask are written before encoding. Its mip0 scope is only the old touched BC3 blocks clipped to the existing [16,27,50,40) plaque/frame envelope. Those blocks occupy [16,28,48,40), wholly inside the envelope. No door/handle/outside-envelope pixel changes. No lower-mip mask is enlarged.

It declares 148 additional editable pixels, of which 31 actually change per asset. evidence.json compares RGBA before/after for ALL 148 newly editable pixels, including unchanged ones. Actual frame geometry/position is retained as the target, but four left-edge pixels at (16,28)..(16,31) change from [71,70,60,255] to [66,69,57,255]. These frame color changes are explicitly not protected or approved. Top edge y=27, bottom y=39, right edge x=49 and all exterior pixels remain exact. Other newly changed plaque pixels lose or alter subtle source color/texture. Human adoption of this mask/reference is FALSE.

## Every mip separately tracked

Both native identities remain separately verified and reported even though their pixel chains match. evidence.json includes 28 records: two assets x seven levels x two comparison variants. Each individual PNG is at native resolution; the comparison sheets show mip0 both native and enlarged and show every lower level. Mip dimensions and maximum target RGB errors (same for both assets):

- mip0 64x128: exact 16, expanded 11. Complete Hangul strokes, static topology passed.
- mip1 32x64: exact/expanded 48. Frozen downsampled target is already subpixel; complete glyph readability is not claimed.
- mip2 16x32: exact/expanded 26. Subpixel lettering, not readable whole syllables.
- mip3 8x16: exact/expanded 15. No readable lettering claim.
- mip4 4x8: exact/expanded 5. No readable lettering claim.
- mip5 2x4: exact/expanded 1. No readable lettering claim.
- mip6 1x2: exact/expanded 1. No readable lettering claim.

Lower levels retain the prior per-level signed-delta BOX target and old edit masks exactly. Their remaining quantization/scale loss is not confused with the previous mip0 stroke omission. The experiment does not certify distance rendering, mip transition quality, temporal stability, or unknown scics_exit runtime consumption. No mip is silently dropped or replaced with another identity.

## Protection, write scope, and reproduction

For EVERY result, assertions check decoded RGBA outside its declared mask exact; alpha decoded values and each BC3 alpha half-block exact; all blocks outside the touched set byte-identical. Encoded outputs exist only in memory and their hashes are recorded; no .bin, native, TXD, JAM, ISO, or candidate asset is saved. Source files were opened read-only. Only this experiment directory was written. No emulator/UI/input/playback, live HDD/EEPROM, installs, uploads, title or autograph work occurred.

Run `python work/exit_sign_palette_feasibility_001/fit_palette.py` from the project using installed Python/Pillow/NumPy. Then run `python work/exit_sign_palette_feasibility_001/quality_check.py` for topology/frame checks and the output hash manifest. Both scripts resolve paths from their own locations. Source dependencies remain local and pinned; no fonts/assets are redistributed.

Deliverables: fit_palette.py, quality_check.py, identity.json, expanded_scope_DECLARED.json, evidence.json, quality.json, output_hashes.json, 28 decoded simulation PNGs, 28 declared masks, and one native/enlarged/all-mip comparison sheet per asset. Native masks retain their own dimensions. Old failed PNGs remain in the prior study.

## Remaining decision

Technical palette feasibility no longer blocks this fixed layout. A human may review whether the displayed synthetic plaque cleanup and final exact-mask appearance preserve enough original atmosphere. Expanded-mask adoption is unnecessary and remains false. Runtime verification and any actual native candidate are outside this experiment and remain NOT_RUN / NOT_WRITTEN. Do not call this final quality approval or ship it silently.
