# JAM native WMV investigation: STOPPED, CANDIDATE REJECTED

## Outcome
No native-ready WMV is selected. One bounded Microsoft WMV8 encode and explicit-padding repack were made and fully examined. The persisted `jambanner_development_explicit_padding.wmv` is **rejected failure evidence**, not a review/playback recommendation or game input. SHA256 b573792ac910fc977f2c0e9245505999b1e891243580a504608c5a8e3b5f67c9; 1,229,913 bytes. Do not integrate it.

Two material boundaries prevent completion:
1. Direct conversion of the lossless RGB master's full-range frames retained full-range YUV. Microsoft WMV8 I420 expects limited range. This clips the fade: picture194's source corner RGB237 becomes candidate255/255/254, and picture207's source17 becomes0/1/0. Lowest RGB PSNR is23.5909dB. This is a diagnosed conversion defect, not normal acceptable codec loss. The original first encode is preserved unchanged.
2. Original has232video objects but209decoded pictures. Seventeen no-picture objects are inside the6.433–7.033hold; six more are at7.533,7.566,7.599,7.632,7.665,7.698seconds. The candidate retains the209picture PTS exactly but omits all23no-picture objects. The existing640x368 terminal-only repeat procedure is not established for this640x480 source/private-data profile. No blind source packet/header copy, speculative repeat injection or additional encode was done. Intermediate sample-hold and terminal stream lifetime must be distinguished: native skip packets can affect prediction rounding state.

## Usable completed work
`corrected_limited_i420.yuv` is a **corrected input only**, not encoded or native verified. SHA25671915f43326171229e2319de02601f00d00f1caeb411a7fe7b4217e08b9bde57. All209RGB composites were read again from the pinned lossless master, converted explicitly to ITU601/MPEG limited-range I420, and checked. White maps toY235 and final black toY16. `corrected_input_and_tail_analysis.json` records every input hash, range, Y extents, RGB roundtrip metric, source packet and actual per-packet decoder output; `prepare_corrected_input.py` reproduces it.

Pinned original WMV:4b76cfdbf9532ad10f112c8d4d708e05741c69135f29748c6a2e0f893bbad046.
Pinned lossless proof master:180e3886df5c44e3bb65b2bba34a91fd7686dd1876e9087e1544d77e612205d4.
The compatible H264/AAC preview is not an encoder input. Proposed text remains `Argonaut Games PLC 그룹 소속`, unchanged layout at half-open x213..425,y442..456, active picture124..193, interval[4.133,7.033). Wording/layout remain unapproved and are not game-selected. Exact RGB composition preservation against original outside the caption mask was rechecked before conversion.

## What did pass, bounded to the rejected bytes
- Genuine installed Microsoft WMV8 DMO accepted640x480I420 and emitted209packets/pictures with exact input timestamps and durations, including the600ms hold. Its private data isf6e8ae00, not originalf410ac80 and not the017profile. No false codec-header substitution.
- All22original compressed WMA objects match payload, timing and order. Every decoded audio frame's PCM hash, PTS including unknown flush PTS, and sample count match exactly:342,016samples/channel. NoAAC use or audio transcode.
- All60ASF packets are20480bytes with explicit2byte padding fields. Full fragment/object reassembly matches independent demux for source, intermediate and result. WMA remains whole, no audio continuation. File/Data object sizes/counts, indexes and complete selected keyframe spans pass; packet send times are monotonic. The known stale-padding hazard has zero affected packets. Intermediate also had zero affected single-payload packets despite omitted fields; no causal repair claim for this asset.
- Full strict software decode passes. All209picture PTS match the lossless master exactly. Representative decoded pictures135 and194 were visually inspected, revealing the fade defect above.
- The original declared presentation duration10.859s differs from actual media coverage; candidate metadata7.987s reflects its muxed streams. Do not claim native EOF/transition equivalence from picture/audio identity. Source final audio packets and decoded flush are preserved, but original video terminal objects are not.
- All pre-existing files in the pinned prior work directories remain unchanged.

`verification.json` describes those bounded mechanical checks only; it does not override this final rejection. `candidate_disposition.json` is the final status. `input_pins.json`, `preflight.json`, `final_encoder_result.json`, `independent_packet_parse.json`, `correction_manifest.json`, `simple_index_mapping.json`, scripts, logs and decoded images preserve the evidence. The initial verifier assumptions about a single keyframe per packet and non-null audio flush PTS were corrected; no encoded artifact was overwritten.

## Next discriminating work
Before another encode, establish the new geometry/private-feature interpretation for six terminal repeat objects and the relevant native EOF/audio-drain boundary using source-first decoder/consumer evidence. Preserve intermediate holds without blindly inserting skip state transitions. Then one corrected limited-range encode and verified tail construction can be assessed. Require exact audio identity, all picture PTS/holds/tail policy, independent container and codec checks, decoded visual/fade review, and a separately authorized exact-artifact native test.017success does not establish this video's640x480compatibility. Human wording/layout approval is also outstanding.

## Scope
Only this new work directory was written. No ISO/XBE, emulator, UI/focus/input, speaker output, HDD, EEPROM, saves/settings, installation, cloud transfer or prior artifact writes. Below-normal process priority and bounded local codecs were used. No denied, pending or uncertain external action. This stopped on technical evidence, not a permission denial. No release or integrated-localization claim.
