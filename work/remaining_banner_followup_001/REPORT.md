# ISO017 banner applicability and affiliation feasibility

## Actionable conclusion
The JAM affiliation sentence is a concrete, source-grounded localization candidate on the normal English/Korean frontend route. The Japanese warning is not selected by the normal disc-only language initializer in ISO017: Japanese requires a global_ja.group file which the actual017 directory does not contain. Do not enable JA or edit warning as if it were an observed Korean startup screen.

No video or translation was changed. Banner speech versus music/effects remains unresolved. Parent's one supported audio-content attempt reported audio input unsupported; no listening occurred. No audio probe or ASR was repeated.

## Actual017 selector comparison
selector.py reads actual017 with the pinned independent XDVDFS parser, extracts only relevant file bytes in memory, and compares to prior machine evidence. iso017_selector_evidence.json contains all results.

Actual017 file: build/poc_integrated_1014_017/KungFuChaos_Integrated1014_HUD64_BioNames9_Exit2_IntroSub_Dev_017.iso, 3486926848 bytes. Whole-image identity 36322b618b5092e8d2a2d6e91b53259589e75f9fe2134720218cca621f6342e4 is inherited, not newly rehashed. Actual file membership, code bytes, selected data tables and group content were read directly from this file.

All 19 previously traced bounded regions match original bytes, including language initializer 0x174AC0, its language/region query wrappers, frontend queue 0x1487C0, archive-name queue 0x1944F0, VIDEO factory/filename/init, and movie loader 0x1D0140. The language switch table at 0x174DB8, archive templates at 0x34F924 and referenced suffix/format strings also match source exactly. The complete original XBE identity was checked against prior evidence before comparison.

Exact normal conditions, unchanged in017:
- Region result 2 proposes default ja, but requires filesystem existence of root-prefix + global_ja.group. Existence failure (-1) replaces default with en at 0x174B1B.
- Language result 1 requests en, 2 ja, 3 de, 4 fr; other values use default. Every requested suffix must have root-prefix + global_<suffix>.group. Failure at 0x174B6E/71 branches to the default assignment at 0x174B7C/82.
- Current suffix is [0x382240], default [0x382234], root prefix starts at 0x386498. Actual017 contains global_en/de/fr.group and no global_ja.group. Consequently Japanese/default-Japanese requests resolve to en on this disc-only root. German/French can remain their respective languages; the code does not globally force English.
- Frontend queues localized names via the selected suffix at 0x194542. EN frontend therefore uses front_end_en.group, not front_end_ja.group. Actual017 has a modified Korean/English group, but the devmicrosoft and devjam source FES byte sequences are unchanged within it. Its chain is devmicrosoft -> devjam -> attractmovie.
- Actual017 front_end_ja.group is byte-identical to original. Its alternate devjam -> japanwarn -> attractmovie chain remains authored but conditional. Merely having front_end_ja is insufficient to pass the global_ja language gate.

These conditions establish normal disc-only applicability, not actual current runtime memory. Root-prefix files supplied outside this image, an explicit later suffix override, or an alternative group route could change the result. No user HDD, EEPROM, settings, UI, or runtime memory was inspected. No need to ask for those merely to prepare the independent affiliation candidate. If warning support becomes a product goal, a narrowly authorized selected-suffix/root/group observation would distinguish the unresolved alternative; do not silently create global_ja or change language behavior.

## Full affiliation frame interval
Re-decoded only the already hash-verified jambanner source into offline source crops/stills, using existing tools, two decoder threads and below-normal priority. No new audio decoding. The 95-frame strip covers every emitted picture from frame114 to208, not sparse samples. All frame numbers are zero-based; times are actual source PTS in seconds.

Source: part of the Argonaut Games PLC Group.
Proposed Korean wording, not adopted: Argonaut Games PLC 그룹 소속
Preserve Just Add Monsters branding and the exact company name Argonaut Games PLC.

Visual inspection of every crop establishes:
- Frame123, PTS4.100: no visible sentence.
- Frame124, PTS4.133: first faint complete sentence, entering fade.
- Frames124..131, PTS4.133..4.366: entrance opacity increases.
- Frames132..193, PTS4.400..6.433: clear sentence; shadow moves through its neighborhood in frames135..138.
- Frame193, PTS6.433: final emitted clearly readable sentence.
- Frame194, PTS7.033: horizontally smeared exit, no longer readable as text. Frames194..207 retain a fading smear; frame208, PTS7.500, is black.

Thus the exact emitted-readable-frame set is124..193 inclusive (70 pictures, with faint onset distinguished). The media-presentation candidate interval is [4.133,7.033) seconds IF the prior texture is held until the next PTS as the established player path indicates. Frame193 is held across the 0.600-second source timestamp gap before frame194; do not infer duration from frame count/30 or stop at6.433. This is source/frame scheduling, not an observed wall-clock interval or skip test. Do not replace frame194 onward with a sharp Korean sentence, which would contradict the source exit effect.

## Pixel bounds and non-text preservation
At stable frame180, measured core text pixels with mean RGB below220 occupy half-open bounds x170..472, y414..429 (302x15). A softer threshold245 gives x169..473,y413..432. Near-white codec/background pixels prevent treating a looser threshold as an exact glyph mask. Measurements and explicit thresholds are retained in affiliation_roi_measurements.json; the analysis ROI is x140..500,y405..440, not an approved replacement rectangle.

Important constraint: the moving branded character's shadow crosses the affiliation neighborhood at frames135..138. The source is not a uniformly white clean plate at all frames. A fixed white rectangle would erase non-text animation. The exit transforms the entire image into a horizontal smear. Therefore a blind rectangular replacement and fixed subtitle on/off edit do not meet non-text preservation.

## Concrete implementation choice to prepare next
Lowest-risk candidate for review: preserve all source video/branding and add a small one-line Korean explanatory caption beneath the English affiliation, within the lower unused area, synchronized only to [4.133,7.033), with matching entrance fade and clearance before the blur. This avoids painting out the moving shadow and company ident. Layout/safe-area and existing native VIDEO overlay ownership need a bounded proof before adoption; original English would intentionally remain visible, so this presentation choice needs user review. No new renderer or mockup was implemented here.

If the desired result requires replacing English instead, first build a reviewed frame-specific glyph mask and background restoration across124..193, protect every non-text pixel and handle the shared exit smear. This is a materially more involved graphics/video edit and should not be approximated by a white box. In either approach retain source audio bytes, timing, logo and company-name spelling; audio classification is a separate unresolved question.

No further general locale scan or repeated ASR is needed for this next bounded proposal. Exact source-only timing and shadow evidence are now available; implementation still requires the chosen presentation and offline/runtime validation under the existing project rules.

## Preservation
Only work/remaining_banner_followup_001 was written. Prior sealed remaining_banner_classification_001 unchanged. No ISO, existing source/evidence, media, user state, game settings, UI, title videos or crate labels changed. No upload/install/playback, no denied or uncertain external action. This is static applicability and candidate feasibility, not an applied localization or release claim.

Actual017 jambanner was also independently resolved through its directory entry and hashed: 4b76cfdbf9532ad10f112c8d4d708e05741c69135f29748c6a2e0f893bbad046, identical to the decoded source.
