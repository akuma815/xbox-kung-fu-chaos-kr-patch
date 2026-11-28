# Remaining banner classification 001

## Useful result
The Japanese warning is a silent graphic, not English dialogue. All 319,488 decoded floating-point channel samples are exactly zero (159,744 stereo sample frames at 44,100 Hz, 3.622312925 seconds). This closes its decoded-audio classification without ASR or listening. The two company banners have nonzero audio; speech versus musical sting/effects remains unresolved because no audio-listening channel was available. No no-dialogue claim is made for them.

The actual warning text is: このゲームには暴力・ホラー、その他グロテスクな表現などが含まれています。
Source-grounded Korean draft: 이 게임에는 폭력, 공포 및 그 밖의 잔혹한 표현 등이 포함되어 있습니다.
This is a draft for a possible graphic replacement, not approved text, a subtitle implementation or evidence that the Korean runtime selects this screen.

## Source and decoding
Only three exact original ISO extents were extracted into this new directory. Each matches the previous matrix SHA-256, and all three were reread and matched again at completion. Full ISO SHA-256 is inherited, not recomputed: 3056e92c978abe7a3473b1f4d2833f00437c689690c853487583d74f1c8680f2. Source identities, extents and complete decoded-frame coordinates are in jambanner.json, msbanner.json and warning.json; final_source_integrity.json verifies source equality.

PyAV decoded every video and audio frame, with two codec threads and below-normal process priority. Existing FFmpeg independently wrote local float32 PCM WAVs, also below-normal/two-thread; no audio playback occurred. decode.py retains extraction/measurement procedure. Initial attempts stopped before extraction for missing Pillow in the ASR venv and default cp949 text decoding; the installed base Python Pillow was used via its local site-packages path and UTF-8 mode selected. No installation was performed.

## Visual classification and timing limits
- jambanner: 209 decoded frames, first PTS 0, last PTS 7.500 s with 0.033 s reported duration. Actual decoded audio 342,016 stereo sample frames, 7.755464853 s; peak 0.9239441, RMS 0.08847633. Source animation culminates in Just Add Monsters branding. The non-brand sentence is clearly readable in source frame 135 at 4.500 s: part of the Argonaut Games PLC Group. Korean draft: Argonaut Games PLC 그룹 소속. It is also legible in sampled 5.000, 5.500 and 6.000 s pictures. The next sampled picture at 7.033 s is blurred. These samples do not establish exact first/last readable frame or runtime display interval. There is a source PTS gap around the hold; dividing 209 by 30 would be wrong.
- msbanner: 300 decoded frames, first PTS 0, last PTS 10.043 s with 0.033 s reported duration. Actual decoded audio 450,560 stereo sample frames, 10.216780045 s; peak 0.5548327, RMS 0.13318516. The sampled frames show a liquid-metal company ident resolving to Microsoft game studios. This is branding, not verified spoken narration. No separate prose was found in the sampled frames; sampling does not prove every frame lacks other text.
- warning: only three decoded video frames, at PTS 0, 0.066 and 0.100 s, all reporting duration zero. The first full-resolution picture was inspected and shows the Japanese warning above. Nominal ASF length 6.54 s and silent decoded audio length 3.6223 s are not final-picture hold or transition times. Exact runtime display-end is unresolved. The intermediate progress message rounded the second frame incorrectly to 0.067; the recorded exact PTS is 0.066.

Contact sheets preserve approximately half-second selected pictures with actual PTS labels. They are source observations, not replacement mockups. Full frame hashes and PTS are recorded; source audio-frame PTS are distinct from cumulative decoded sample time. No timestamps here should be blindly used as runtime subtitle cues.

## Consumer selection: established and unresolved
routes.json retains exact source FES bytes and hashes for EN/FR/DE/JA and verifies each extracted FES byte sequence is present in its corresponding existing source group file.

EN/FR/DE declare devmicrosoft.fes -> devjam.fes -> attractmovie.fes. Microsoft VIDEO stem is video\\msbanner; JAM stem is video\\jambanner. Microsoft entrance/exit fade declarations are 0.3/0.5 s, JAM 0.3/0.3 s.

The JA group contains the alternate devjam.fes: both nextscreen and countdownscreen lead to japanwarn.fes. japanwarn.fes uses video\\warning and countdownscreen attractmovie.fes, with 0.3 s entrance/exit black fades. Thus warning has a real Japanese frontend consumer and is not an unexplained English-caption asset. The EN/FR/DE devjam sources do not take this warning branch.

Prior byte-grounded movie-loader evidence in work/nc_intro_insertion_preflight_001/loader and work/video_subtitle_path_001 establishes construction of %s%s_%s.wmv, language probes, final en fallback and filesystem-based opening. With only one physical warning video in the source matrix, the _en file is the available fallback candidate for that stem. This does not establish that front_end_ja is loaded/overrides devjam under the current Korean configuration or that this route executes in ISO017. Active locale, group precedence and runtime-selected movie filename were not observed. Do not call the warning globally unused or selected. The bounded XBE string-reference scan in string_refs.json is exploratory only, not a completed disassembly/caller proof.

Existing movie draw evidence says the prior texture is drawn when no next picture is due; decoder termination causes completion. Therefore a static last-picture timestamp cannot settle the warning hold. No runtime/UI action was authorized or performed to settle it. User's ISO017 general playback confirmation does not establish these individual transitions, holds or skip behavior.

## Next discriminating steps
1. Before editing warning, establish whether the current Korean frontend selects the JA override, using an authorized selected-group trace or focused startup observation. If selected and retained in scope, replace/localize the warning graphic while preserving its consumer/timing; no dialogue subtitles are needed for its exactly silent decoded audio.
2. Review the short banner audio locally only with suitable listening capability and permission. The saved WAVs cover about 7.76 and 10.22 seconds. Determine speech versus nonverbal sting/effects; only genuinely identified speech merits one new local ASR pass. No ASR was run here because speech was not established. An ASR guess alone would not prove absence of speech.
3. If the affiliation sentence is adopted for localization, first review exact frame boundaries/layout and branding policy, then prepare an overlay replacement proposal. Draft text is separate in draft_visible_text.json. No company logo redesign or title work was done.

## Boundaries
Only work/remaining_banner_classification_001 was written. No ISO, existing evidence, title kfc_logo EN/FR/DE, crate label, source group, save, HDD, EEPROM, emulator, settings or UI was changed. No install, upload, external transfer or playback. No denied, pending or uncertain external action. This closes a bounded source inspection with explicit unresolved audio/selection/display endpoints; it is not a release, subtitle completion, or blanket scope exclusion.
