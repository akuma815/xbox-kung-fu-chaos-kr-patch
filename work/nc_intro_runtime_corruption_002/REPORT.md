# ISO016 runtime screenshot comparison002

## Finding
The new screenshot matches zero-based decoded picture179, candidate PTS5.973s, on card2. The nearest original picture is179 at PTS5.972s. Both corresponding offline decoded pictures are visually clean. The new corruption is therefore not visibly baked into this candidate picture under PyAV/FFmpeg decoding. This does not certify the native decoder, runtime bytes, rendering, or whole movie.

This is a different scene/time than ISO015 screenshot's picture266 at8.876s. The user's impression of overall improvement can be recorded, but these two isolated screenshots cannot quantitatively establish a reduction in corruption frequency or coverage across the whole intro.

## Fixed evidence
- Runtime screenshot1586x974: runtime_user_original.png, SHA256 d28b28feeb04d3e7df01d3979f06b68e0e8d416d760a8b00a4aaf2dd92fa4e7f. Byte-identical copy of C:\Users\akuma\kfc_iso016_corruption_evidence_001\image(2).png.
- Exact016 candidate work/nc_intro_microsoft_tail_dummy_002/nc_intro_microsoft_wmv8_tail7.wmv, freshly verified SHA25668dc6e83cf45b153542a999aaac4f7f2f5d10f81884364a4929adb5ef471d36d.
- Original work/nc_intro_subtitles_001/source_verified.wmv, freshly verified SHA2564584c11f5a3fc02c98a8b9f69942a0d7fa0ca4a6499f77b1d578c80513bdfa91.
- ISO association is the parent's fixed identity, not a fresh full ISO rehash in this task.

## Frame matching and coordinate limits
Movie rectangle is approximately screenshot x50..1487,y65..872, represented as half-open crop[50,65,1488,873]. Resize to decoded640x368 with Lanczos. Screen scaling is approximately2.246875 horizontally and2.195652 vertically; do not use the screenshot's raw row numbers as codec rows. Black borders, bottom interactive UI, and outer screenshot area are excluded.
Upper240rows, without captions or the obvious defect, were compared against candidate frames through12seconds. Lowest RGB MSE is126.8146 at picture179/PTS5.973. Runner-up picture178/5.939 has204.5909; next180/6.006 has328.5062. Pose and clean scene match visually. This is a nearest-frame inference, not an exact captured runtime clock. Screenshot resampling, aspect scaling, filtering and possible display timing differences prevent pixel-exact registration. Coordinates below are approximate to1–2 decoded pixels, not byte-exact damage bounds.

## Observed damage
- First caption line (approximately rows248..279) is intact.
- Second line occupies approximately rows286..320. Severe missing/replaced glyph and block texture begins near x496,y288 on its right side and extends to aboutx560,y320.
- The broad lower strip begins near y304 and ends near y320, spanning approximately x84..560 where corrupted glyph/texture is visible. Not every pixel within this bounding rectangle is proven damaged; black outlines and background make that impossible from one screenshot.
- In screenshot coordinates, these approximate boxes are right-side[x1164,y697,x1308,y768] and lower strip[x239,y732,x1308,y768].
- Mean absolute RGB difference over each whole640px row jumps from8.1 at287 to13.2 at288, reaches59.7 at304 and69.7 at307, then falls to15.5 at319 and10.0 at320. Rows321..329 are approximately7.5..8.7. These measures include normal registration/filtering error and are not a standalone binary corruption detector.
- Strong displaced/dark subtitle pieces make the defect high confidence. The broader image below320 appears restored, unlike a complete bottom-of-frame crop/stride failure. No visible evidence supports claiming all pixels/rows below the subtitle are corrupted.

## Boundary interpretation
There is moderate-to-high visual evidence of16pixel macroblock-row alignment: the right-side onset near288, broad onset304 and recovery320 are multiples of16. Main horizontal onset near496 and right extent near560 also fit16pixel boundaries within registration uncertainty. This is stronger than the hypothesis of a clean text-layout clipping rectangle: the cut crosses the second glyph line, moves up one macroblock row on the right, and contains displaced glyph/texture fragments rather than a uniformly empty strip.

The exact candidate's recorded extradataeee8be00 has slice code4, unlike the original code1. Under the established WMV2 integer slice-height interpretation23MBrows/4 =5MBrows, expected slice starts are y0,80,160,240,320. Damage ONSET near288/304 is NOT a slice boundary. Recovery at320 IS compatible with a subsequent slice/predictor reset containing prior damage, but coincidence with caption bottom and localized changed blocks remains an alternative. This image alone neither identifies the first invalid macroblock nor proves slice parsing is causal. Native function0x290E6D division behavior is documented in prior parent evidence, not freshly disassembled here.

Live alternatives include native bitstream/reference/coefficient handling, delivery corruption, selective block-update/rendering behavior, or another runtime state difference. Macroblock alignment cannot distinguish these. Subtitle-specific visibility does not prove a subtitle compositor defect: captions are encoded video pixels here. The terminal7dummy packets occur around22.89s onward, long after this5.973s scene; direct decoding of those terminal packets cannot temporally explain this screenshot, though this comparison does not isolate container/remux behavior.

## Outputs and constraints
match_frame.py reproduces screenshot_match.json, runtime_normalized.png, offline_candidate_nearest.png and offline_source_nearest.png. measure_regions.py reproduces diagnostic difference_magnitude.png and the two caption-detail crops. The difference visualization is an analysis product, not the runtime image or a repair. Original screenshots and clean frames were personally viewed.
Only this newly created directory was written. Existing artifacts were read-only. One decoder thread and below-normal priority were used for frame extraction; no UI, live emulator, HDD, EEPROM, settings, audio output, upload or existing-file mutation occurred. No replacement media or ISO was created. Runtime defect remains OPEN; no confirmed cause or repair.
