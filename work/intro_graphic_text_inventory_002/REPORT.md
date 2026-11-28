# intro_en graphic-text inventory 002

## Result
Eight character identities now map to the exact names already selected by actual017. Ten observed English units have conservative source-PTS review windows, ending before selected transition effects rather than following every departing letter. The preserved English/artwork leaves different small source-space candidates per card; there is no verified common letterbox region. Nothing has been translated anew, adopted for the movie, drawn onto source frames or encoded.

001 remains untouched: all 83 files in its original manifest rechecked unchanged. This new002 package is a research/review artifact, not a product input.

## Exact selected names, not new translations
The names subpackage checks selection017 -> its PACKAGE_FREEZE -> candidate.expected_writes -> actual selected global_en.group014 -> byte-identical embedded strings.inf. No ISO or XBE was opened. Selected group SHA-256 f4e1aaf94438e554c1b01983e439a7c663aeaa110ff6acd516cad4da330bff15; INF SHA-256 8851e33c201446715255c51f82a9328d8072df136c3e7902c4dd47b8ef6decbc; embedded INF starts at group offset 3745792. names/mapping.json gives exact IDs, source and selected line bytes, offsets, hashes and the manual-review chain.

- MASTER SHO-YU -> 마스터 쇼-유 (PLAYER_LAM)
- CANDI ROLL -> 캔디 롤 (PLAYER_SPANKY)
- XUI TAN SOUR -> 쉬탄 사우어 (PLAYER_XUITAN)
- NINJA FU HIYA -> 닌자 푸 히야 (PLAYER_NINJA)
- CHOP & STYX -> 촙 & 스틱스 (PLAYER_CHOP)
- MONKEY THE MONKEY GOD -> name identity only: 손오공 (PLAYER_CHIKI)
- CAPTAIN WON TON -> 캡틴 원톤 (PLAYER_CAPTAIN)
- LUCY CANNON -> 루시 캐논 (PLAYER_LUCY)

The original menu label for PLAYER_CHIKI is only Monkey. The video adds THE MONKEY GOD. The selected 손오공 therefore does not settle the entire video card or authorize dropping the epithet. STARRING is likewise outside the already-selected Master Sho-Yu name. The other seven video names match original menu spellings after case and line-break normalization; XUI is not Xiu, and SHO-YU/CHOP & STYX keep the source separator/ampersand. Selected Korean names match the existing reviewed manual-based draft; the PDF was not reopened in this pass. Manual wording evidence and actual017 build selection are different claims, both retained. No historical unselected transliteration was revived.

Production and PRESENTS A SHAO TING FILM remain untranslated here. No new prose for the epithet, STARRING, credits or names was drafted. Exact selected names are reusable evidence, not human adoption of a movie caption treatment.

## Source, bounded decode and review coverage
Source remains ../intro_en_transcription_001/source_verified.wmv, SHA-256 fe02dd0d864e4c26664ce82f70a07ea2228a88e474ec7103f54c6a394f2b40eb, verified before and after. Actual source raster 640x368, 1544 decoded frames, nonuniform PTS; last video frame PTS 65.198s. The previously measured roughly 68.267 s audio is a separate clock.

One video-only FFmpeg 7.1 traversal selected these source-PTS ranges: [0,12), [18,22), [27,32), [34,38), [45,50), [59,65.231). Output 675 native PNGs. No time resampling or added/repeated source frames. Existing FFmpeg launched hidden with BELOW_NORMAL_PRIORITY_CLASS, <=2 decoder/output threads, one filter thread, no GPU/audio output. Commands/scripts/logs retained. The traversal decodes preroll/intervening content internally to select ranges;675 saved frames is not a claim that only 675 frames cost decoder work.

Displayed sheets04..15 cover 531 source frames at half-size; 28 boundary frames additionally inspected at native resolution. Sheets01..03 were generated but not visually reviewed because early emblem construction was unnecessary for the ten English units. 35 overlapping old/new PNGs compare pixel-identically. Unique union with001's 65 reviewed frames is566/1544 (36.66%);978 remain outside visual review. Saving/decoding 675 frames does not count as visually reviewing 675. No exhaustive absence-of-other-text claim.

## Practical source cue candidates
Times below are actual source PTS, in-inclusive/out-exclusive. Frame indices are zero-based. Every entry has native before/start/last/next evidence in candidate_cues_and_regions.json and native_boundaries_01..07.png. These are conservative complete-wording windows for reviewing layout, not final Korean reading cues, exact source-layer alpha bounds or runtime timing.

- Golden Marvellous Productions: f151..196, 5.038..6.539s,1.501s. Text appears fully at151; production card cleared at196, with minor compression remnants not treated as a caption cue.
- PRESENTS A SHAO TING FILM: f202..206, 7.207..11.044s,3.837s. Circular wipe begins occluding SHAO at206. Partial words persist through later wipe frames; this candidate deliberately stops before them.
- STARRING MASTER SHO-YU: f468..470, 19.986..21.340s,1.354s. Stop before entering foreground/action and sliding card. Wording continues briefly after this conservative stop and later clips at right.
- CANDI ROLL and XUI TAN SOUR: both f696..699, 28.962..31.008s,2.046s. Stop at the beginning of the transition interval, before incoming ninja and narrowing red panel obscure letters. Both names remain separate units even though timings coincide.
- NINJA FU HIYA: f842..849, 36.002..37.337s,1.335s. Stop before the first sword/slice effect; lettering persists on the falling panel later. The short duration is a reading-risk flag, not permission to abbreviate the selected name.
- CHOP & STYX and MONKEY THE MONKEY GOD: both f1137..1140,47.113..49.416s,2.303s. At1140 the moving card pushes STYX into the bottom image edge; later motion and foreground feet obscure the remainder.
- CAPTAIN WON TON and LUCY CANNON: both f1480..1483,61.061..63.196s,2.135s. Explosion begins at1483; later broken-panel shards continue to carry lettering. Those shards are preserved art, not usable reading time.

Long PTS gaps are important: f204 at 7.273 -> f205 at 10.010; f469 at 20.020 -> f470 at 21.340; f698 at 29.028 -> f699 at 31.008; f1139 at 47.180 -> f1140 at 49.416; f1482 at 61.127 -> f1483 at 63.196. The review windows use next-frame PTS as a candidate held-frame endpoint. This is a plausible playback model, not fresh runtime proof or a promise that the source decoder holds identically in-game. Do not calculate these cues as framecount/29.97 or align them to the ASR cumulative-audio clock.

## Source geometry versus selected consumer
Verified directly in actual017's selected front_end_en.group input:
- Input work/expanded_text_resources_005/spacing2/front_end_en.group SHA-256 9557e551705ca50b95bf32be4adc5614a6ec22cd550926cc5012da970941a356.
- Exact 497-byte specialtrailer.fes source occurs once at group offset 262144, hash c5b8f1c852bc782d2ac31f027e45639fb50d4c89e893525c83abda289e29c40b.
- VIDEO width="640" height="360", horizontalposition="0.5" verticalposition="0.5", filmeffect="FILM_EFFECT_ATTRACT", filename="video\intro". Return target specialfeatures.fes; target itself not opened.

Thus 640x368 is the encoded image, while 640x360 and 0.5/0.5 are the selected declared display fields. Runtime screen canvas, exact anchor semantics, scaling versus cropping, film-effect borders, aspect behavior and observed bounds remain unverified. A centered 640x360 rectangle on an assumed 640x480 screen would imply 60px bars, but neither that canvas nor empty outer bars was established here. Do not present this conditional arithmetic as an actual caption area. No title assets were inspected to settle geometry.

## Candidate free space with English/art retained
Coordinates below are half-open source-raster boxes (x0,y0,x1,y1), valid only for the conservative windows. They identify visually unoccupied textured red background, not erasable background, adopted masks or proven font capacity. No original text or portraits would need erasing merely to test these candidates, but adding captions would still change protected artwork and needs separate treatment approval.

- Production: (40,308,600,350),42px tall below the emblem/credit.
- Film credit: (275,308,605,350),42px tall below FILM, beside rather than across the portrait.
- Master: (340,272,605,312),40px tall below the English name, right of portrait.
- Candi: (42,285,310,327),42px tall below the English name.
- Xui: (350,12,605,50),38px tall above its English name, avoiding the lower-right portrait.
- Ninja: (40,220,295,262),42px tall below the English name, left of portrait.
- Chop: (42,331,310,363),32px tall below STYX; only 5px remain to source bottom, so this is marginal and should not be adopted without actual display/crop tests.
- Monkey: (350,6,605,38),32px tall above the English epithet; likewise marginal, and its Korean epithet is not yet decided.
- Captain: (40,310,310,352),42px tall below the English name.
- Lucy: (350,12,605,50),38px tall above the English name.

These alternatives show why one common bottom band is not established: right-hand portraits reach roughly y336, while STYX extends to roughly y327 before moving beyond the edge. At a future trial font size around 24px, a 32px-high strip leaves very little outline/padding room; this is only a geometric concern, not a measured glyph result. Actual selected font shaping, line width, readability, compression, video compatibility and runtime safe area are untested. A separate top/right or bottom/left line also changes visual hierarchy and must be judged, not silently adopted. No caption image or movie was generated.

## Concrete next step
Use the preserved native frames and exact selected names to prepare a source-and-wording review outside the frame, without inventing missing prose. Explicitly flag STARRING, THE MONKEY GOD and both credits as unresolved. Human choice is needed on retaining English with supplementary Korean versus investigating replacement, and on the missing-wording scope. Before an in-frame PoC, resolve the marginal Chop/Monkey regions and actual 640x368-to640x360 display behavior; then measure the chosen font against the chosen windows/boxes. The short Master/Ninja windows and two-name pairs need reading-time review. No movie insertion or release claim is supported yet.

## Invariants
No source/prior package changed. No new ASR, audio playback, media edit, title work, ISO/XBE access or changes, UI/input, emulator/HDD/EEPROM/settings, installation or upload. Only002 evidence and diagnostic source-image contact sheets were written. Source stills are local investigation assets, not distributable patch content. Audio speech uncertainties remain open; visual findings do not infer absence of speech.
