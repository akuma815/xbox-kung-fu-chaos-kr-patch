# Loading-logo native result

Selected development variant: candidate_002_codec002. Native output exactly reproduces the parent-reviewed optimized preview. Independent final archive verification is still a separate gate. No ISO or runtime work performed.

Rejected codec output remains untouched in candidate_002. The first Pillow encode assigned visibly poor palette indices. The nearest-index-only experiment remains in codec_comparison_001; optimized endpoint/nearest-index comparison remains in codec_comparison_002. Original imagegen artwork and full resized composition are unchanged across comparisons.

Final reproducible producer is build_native_candidate_v2.py. It pins opaque_bc3_v1.py, installed Pillow/NumPy/decoder modules, input image and source profile. Source opaque BC3 is encoded with deterministic RGB565 endpoint fitting, four-color interpolation, nearest palette indices, and opaque alpha. No creative painting or typography changes. New endpoints are canonicalized color0>=color1; equal endpoints use index0.

Format reference: https://learn.microsoft.com/en-us/windows/win32/direct3d9/textures-with-alpha-channels
Microsoft defines BC3 color data as four-color regardless of endpoint order. Tests cover 28 palette cases including reversed/equal endpoints plus 80 random deterministic opaque blocks. A defect in texture2ddecoder1.0.6 was found: it wrongly uses BC1 three-color rules for color0<=color1. Standards checks therefore compare that case with the explicit reference palette and Pillow. Actual final canonicalized candidate agrees exactly between Pillow and texture2ddecoder; this is not a claim that the latter generally implements BC3 correctly.

Native metrics are descriptive, not quality acceptance thresholds. Final all-RGB MAE1.56659, editable RGB MAE2.80330/RMSE6.94090/max99. The parent visually reviewed and accepted the optimized preview for development. Candidate002's severe speckling is absent from the selected preview. Protection retains 1807 original native blocks, including TM, bar/frame and bottom, exact bytes and decoded pixels. Guard before restoration contains only 16 noise pixels at RGB<=1, no Hangul strokes. All headers, other textures, archive length and padding remain unchanged.

Both actual end-to-end no-op outputs no_op_source_001 and no_op_source_002 contain original-identical TXD/JAM and zero expected writes. Optimized execution is rejected so assertions cannot be silently disabled. Final variant has 2289 registered editable block writes against original source bytes; independent review should verify all differences and parse boundaries without trusting producer constants.

Exact output identities and original-source Expected Writes: candidate_002_codec002/verification.json. Visual and guard findings: candidate_002_codec002/visual_guard_check.json. Static consumer chain: consumer_links.json. No runtime, full-GPU-path, all-loading-states, release-quality or ISO006 claim.
