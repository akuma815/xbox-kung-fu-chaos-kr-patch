# Non-title subtitles: bounded source-only plan

## Result and recommended first target
Start with `video/nc_intro_en.wmv`, the 26.199-second story-opening candidate explicitly selected by `front_end_en/storydemo.fes`. Its exact video-contained dialogue is not yet transcribed. It is shorter than the general intro/trailer (71.091 s) or attract reel (133.971 s). Do not start an all-game transcription job.

No game files, ISO, emulator configuration, HDD, EEPROM, build selection, title mockups, or paused title outputs were changed. No UI, playback, source upload, external transcription, new installation, subtitle burn-in, or translation was performed. Only this work directory was created. Original non-title video bytes were piped to the already installed local ffmpeg for metadata, not written as media. One original speech member was decoded to null to establish decoder availability; no audio was played or saved.

## Source and evidence
Source ISO: `original/Kung Fu Chaos (USA, Asia) (En,Fr,De).iso`, 3,478,323,200 bytes. Recorded full-source SHA-256: `3056e92c978abe7a3473b1f4d2833f00437c689690c853487583d74f1c8680f2` (not recomputed this pass). `evidence.json` records newly computed SHA-256 for all 12 non-title video ranges, 24 English/common speech archives, all 1,267 members in those archives, and the original extracted XBE. Each video includes exact ISO offset and byte size; each speech member includes archive offset and ISO offset. Existing inventory is the coordinate authority, not a fresh disc-tree audit.

Prior sources: `work/remaining_translation_inventory_001/media_and_other_populations.json`, `work/runtime_video_duration_001/evidence.json`, `workspace/config/source_profile.json`, `docs/survey.md`, and original extracted FES/XBE. Original XBE hash agrees with the recorded source profile. No external game facts were needed.

## Complete non-title root-video population
| Exact file | Bytes | Nominal seconds | Encoded geometry |
|---|---:|---:|---|
| video/attract_de.wmv | 34592553 | 132.624 | 640x480 |
| video/attract_en.wmv | 35002159 | 133.971 | 640x480 |
| video/attract_fr.wmv | 33896233 | 132.624 | 640x480 |
| video/intro_de.wmv | 17532341 | 71.184 | 640x368 |
| video/intro_en.wmv | 17388981 | 71.091 | 640x368 |
| video/intro_fr.wmv | 17450421 | 71.444 | 640x368 |
| video/jambanner_en.wmv | 1127501 | 10.859 | 640x480 |
| video/msbanner_en.wmv | 2499673 | 13.227 | 640x480 |
| video/nc_intro_de.wmv | 6165671 | 26.462 | 640x368 |
| video/nc_intro_en.wmv | 5448871 | 26.199 | 640x368 |
| video/nc_intro_fr.wmv | 6165671 | 26.509 | 640x368 |
| video/warning_en.wmv | 226357 | 6.540 | 640x480 |

All 12 show ASF / WMV2 video and WMAv2 stereo 44.1 kHz 64 kb/s audio in the installed decoder. Normal main-content videos report 29.97 fps; jambanner reports 30 and warning 30.30. All inspected ASF file-property prerolls are 6,486 ms. Duration is play-duration minus preroll, NOT measured presentation length or emulator wall time. Intro and nc_intro encode 640x368 while their FES display rectangle is 640x360: baseline crop/scale and subtitle safe area must be measured before positioning text. Do not blindly carry timings between languages: even these nominal durations differ.

`intro_{en,fr,de}` is selected by attractmovie and specialtrailer, `attract_{en,fr,de}` by attractdemo, and `nc_intro_{en,fr,de}` by storydemo. This establishes declared consumers, not observed runtime execution. Storydemo also declares `charactervolume=true`, a skip OPTION, and return to storycharacter; it is an especially useful bounded target. Banners chain devmicrosoft -> devjam -> attractmovie. The warning consumer remains untraced. Banners/warning are low-priority content-classification candidates, not assumed dialogue-free.

The existing inventory lists three `kfc_logo_*` title assets; they are excluded and were not opened. There is no separate ending/interstitial WMV in this root-video population. This does not prove every ending is identified. `cdx/blinx/blinx.xmv` is an extra-content candidate outside these Kung Fu front-end routes, not a Kung Fu ending; do not mix bonus/demo media into the dialogue denominator.

## Embedded subtitles and script evidence: what is and is not established
Every local ffmpeg metadata probe reports one audio and one video stream and no recognized subtitle stream. This is a decoder observation, NOT proof of absent hidden tracks, script commands, timed metadata, burned-in text, or an unrecognized format. No full visual content or complete packet/script scan was done.

The FES files use VIDEO filenames rather than a caption sidecar declaration in the inspected elements. Existing `<SUBTITLE>` widgets and `subtitle="IDS_..."` properties are demonstrably used for menu selection descriptions. They are not automatically a synchronized dialogue-caption facility. XBE printable strings include `%s%s_%s.wmv` at file offset 2926816, `hud_subtitleappear_01` at 2972896, `SUBTITLE` at 3000444, `subtitle` at 3002284, `STYLE_HUD_SUBTITLE` at 3017452, `STYLE_SUBTITLE` at 3017472, and `CStateAngWooSpeech` at 3081356. These are RE leads only: no verified caption hook, playhead callback, speech event mapping, draw order, or renderer synchronization yet. A later static xref pass should distinguish menu help, tutorial subtitles, and actual dialogue.

Existing text tutorial/lesson strings already have separate text consumers and translation work. They must not be counted as missing FMV dialogue or retranslated from guessed speech. Filename words such as intro/outro identify candidates, not transcripts or exact scene semantics.

## Real-time/cutscene speech, separate from FMV audio
The inventory has 70 speech archives across en/fr/de plus common. This pass hashes and records the 23 English archives plus global_common below. English-language archives contain 1,250 members; common adds 17. These include taunts, status, UI, music/effects candidates and speech, not 1,267 unique dialogue lines. All 1,267 parsed members have WAVE headers: 1,262 are format tag 0x0069 mono 22050 Hz; 5 are PCM stereo 44100 Hz. Avoid calling every member speech without listening/context.

- adventure_closing_scene_en.streams: 7 members
- adventure_deleted_scene_en.streams: 7 members
- adventure_en.streams: 16 members
- dinosaur_closing_scene_en.streams: 7 members
- dinosaur_deleted_scene_en.streams: 7 members
- dinosaur_en.streams: 17 members
- forest_closing_scene_en.streams: 7 members
- forest_deleted_scene_en.streams: 7 members
- forest_en.streams: 16 members
- front_end_en.streams: 163 members
- global_common.streams: 17 members
- global_en.streams: 485 members
- island_en.streams: 60 members
- kungfu_closing_scene_en.streams: 7 members
- kungfu_deleted_scene_en.streams: 8 members
- kungfu_en.streams: 12 members
- multipayoff_en.streams: 273 members
- mystic_en.streams: 95 members
- scifi_closing_scene_en.streams: 7 members
- scifi_deleted_scene_en.streams: 7 members
- scifi_en.streams: 16 members
- titanic_closing_scene_en.streams: 7 members
- titanic_deleted_scene_en.streams: 7 members
- titanic_en.streams: 12 members

Six closing-scene families are `adventure`, `dinosaur`, `forest`, `kungfu`, `scifi`, and `titanic`, with matching `.level`/common-group and en/fr/de `.streams` entries in the inventory. Each English closing archive has 7 members including intro and 3/4/5-star outro candidates. Six deleted-scene families have 7 members each except kungfu (8). These are separate candidates for rendered scene/dialog subtitles, not additional FMVs. Global director subpaths also include `outro_bigend_fail`, `outro_critic_pass`, `outro_4star`, `outro_3star`, and `outro_nolives`; actual final-ending coverage remains unresolved until triggers and scene routes are mapped. `multipayoff_en.streams` adds 273 payoff candidates.

One bounded test: `adventure_closing_scene_en.streams` member `adventure_closing_scene\ang_outro_4star_advcs_01.wav` decoded to null successfully with the existing ffmpeg as adpcm_ima_wav, approximately 4.03 s output. See speech_sample_decode.txt and its exact member hash in evidence.json. This establishes local decoding for that sample only, not semantic accuracy, timing correspondence, or every member.

## Installed local tools and permissions
Installed Python 3.12 and imageio_ffmpeg provide ffmpeg 7.1 at the exact path recorded in evidence.json. ffmpeg/ffprobe/whisper/whisper-cli were not found on PATH. Python module checks found no whisper, faster_whisper, vosk, or torch. This is a bounded environment check, not proof no ASR exists anywhere or in another interpreter. No ASR model cache has been verified. Do not trigger automatic model downloads.

Entirely local with existing tools: metadata/hash inventory, original audio extraction into a bounded work copy, decode/PTS measurement, manual transcript preparation when permitted local listening/review is available, timing sidecar preparation, Korean text/font/layout checks, and static XBE/FES tracing. The next evidence loop need not upload any game content.

Not authorized by this plan: new software/model installations, source/audio/video transfer to cloud, online ASR, emulator/UI control or modifications to live HDD/EEPROM. These need future explicit permission under the current restrictions. Runtime testing must wait for a separately authorized isolated workflow. Installing a local ASR package/model is one optional route, not a requirement if a verified transcript can be supplied. Never silently fall back to an upload service.

## Finite prioritized experiment plan
1. **One 26.199 s original clip only:** verify `video/nc_intro_en.wmv` hash and declared storydemo route; extract just its audio locally into a future scratch work copy and measure packet/frame PTS, decoded end, silence, and preroll. Establish the English transcript through local human review or an approved local ASR install followed by correction. Mark uncertain words and speaker/context; do not translate guesses. No output video or game edit yet.
2. **One reversible sidecar:** create one reviewed English/Korean timed transcript for a short fully intelligible utterance. Store original audio timebase, cue ID, speaker, start/end, source hash, text review state, and confidence in JSON plus SRT/ASS as review files only. SRT/ASS are not claimed to be supported by the game. Begin with one or two readable lines; choose exact font/size and safe area only after local original-frame review, accounting for 640x368 -> 640x360 display. No burn-in.
3. **Static native-route decision:** trace the VIDEO consumer's language suffix, playhead and draw path from XBE references, and separately trace STYLE_HUD_SUBTITLE / CStateAngWooSpeech. Determine whether a timed overlay can reuse verified Hangul rendering without changing audio/video. If no native path is demonstrated, report the missing hook instead of claiming subtitle support. FES menu SUBTITLE alone does not satisfy this step.
4. **Separate speech mini-case:** use only the already identified 4-star adventure closing member; map member identity -> event trigger -> voice start/end -> scene and renderer. Confirm whether paired `_01`/`_02` entries are alternatives or sequential lines. A new caption system must handle interruption, overlap, skip, branching, and clearing; a fixed FMV timecode solution cannot caption this safely.
5. **Only after text/presentation choice and separate runtime approval:** consider a temporary isolated proof using the single cue. Prefer an overlay that leaves the video byte-identical if viable. Burn-in/re-encode is an alternative requiring an explicit later choice, no longer this investigation. Preserve WMV2/WMA compatibility, frame geometry/rate, audio, skip/end/loop behavior, ASF timing and exact filesystem-size accounting. Original byte size is a current extent budget, not a proven maximum codec limit: a larger file needs verified XDVDFS relocation/directory updates and loader evidence. Do not overwrite adjacent extents or silently lower quality. Rebuild from immutable ISO with expected-write checks and verify untouched title assets byte-identical.
6. **Scale only after the first cue works:** complete nc_intro_en, then intro_en (also specialtrailer), then attract_en. Keep en/fr/de timing separate and decide the intended language-selection scope. Next tackle the six closing-scene speech families and known final-ending candidate triggers. Banners/warning and extra-disc demo material remain classification items, not automatically in or out of localization scope.

Acceptance for the first cue: exact transcript reviewed; original PTS mapped to chosen runtime clock; Hangul and full text visible without clipping; correct start/end and skip clearing; audio unchanged; return to storycharacter intact; source/artifact hashes recorded. Until those checks, report a plan/prototype, never working in-game subtitles. Stop if source hash, decode interpretation, cue semantics, loader assumptions, or runtime authorization does not match.

## Limits and blocker
The present deliverable is complete as a source-only plan. The next transcript step lacks a verified transcript and verified local ASR setup; no install or transfer was attempted or denied. The next integration step lacks a demonstrated timed subtitle hook and authorized isolated runtime observation. Neither is a proof that the game cannot support subtitles. No Korean dialogue translation or finished subtitle product is claimed.
