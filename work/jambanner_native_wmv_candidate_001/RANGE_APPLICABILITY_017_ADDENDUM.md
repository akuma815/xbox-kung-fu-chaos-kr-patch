# Range-conversion applicability to ISO017

The JAM defect is specific to its first lossless-RGB-master ingestion route. It does not apply to the verified nc_intro encoder input used for017.

**JAM first attempt:** PyAV decoded the RGB proof master as gbrp with full color range (2) and RGB colorspace (0). Calling frame.reformat(format='yuv420p') directly retained that range: RGB white255 became Y255. Passing these raw bytes to Microsoft WMV8 caused the documented clipping. The corrected JAM route explicitly converts to limited-range ITU601 and is already separately verified.

**Existing nc_intro route:** The actual pinned render command reads the original source_verified.wmv directly, not the approved preview MP4. It uses FFmpeg's source YUV stream through tpad/setpts/fps, overlays RGBA subtitle masks, then outputs yuv420p rawvideo. The approved preview MP4 is pinned as a review reference but is not a decoder input. No full-range decoded RGB master is reformatted into the WMV8 input.

Fresh read-only measurements of the pinned nc_intro raw input:
- SHA-256 f6d7a0e49586f230359d68821de6e5bf14a05bce2ba4335bba57b3be0cda4616, matching its original manifest.
- Original decoded frames are yuv420p, range unspecified (0), colorspace unspecified (2). Unspecified metadata alone is not used as proof of limited range.
- Actual top240 luma rows, outside subtitle ink, match the mapped original source exactly in all693 raw input frames. There is no global expansion or clipping of those source samples.
- All43 subtitle-free raw frames match their source picture in every YUV byte.
- Final raw frames685..692 are exactly Y16 and U/V128, unlike the erroneous JAM full-range black/white mapping.
- Existing verification records preserve source audio, genuine codec metadata, sample-hold equivalence and decoded final blanks. Its historic693-frame assumption is explicitly superseded by555-picture/sample-hold verification; this addendum does not revive that old assumption.

No existing017 range/fade defect was established by this comparison. This is a specific conversion-path applicability result, not a new global color-quality certification. The user's recorded general normal-playback result remains unchanged and is not broadened to unconfirmed last-line, transition, skip or re-entry cases.

Evidence: range_applicability_017_addendum.json and check_range_applicability_017.py. No encoding, playback, approved-text edit, ISO/XBE modification or existing-report change occurred. The final JAM manifest and all its frozen artifacts were rehashed and remain unchanged.
