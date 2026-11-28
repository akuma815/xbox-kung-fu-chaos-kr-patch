# Attract graphic text inventory 002

## Result
The opening is resolved as **A NEW GENERATION OF KUNG FU HEROES!!**. Twelve later promotional cards retain their exact spellings and native-size punctuation checks. Thirteen source units are recorded; the staged ...AND card is one semantic unit, not one simultaneously readable image. No broad Korean prose pass, sidecar, video edit, or product input was created.

## Pinned evidence and method
- Source: ../attract_audio_classification_001/source_verified.wmv; SHA-256 9cee252aaf8822193849dbdbeb3c99b820e133f5519fd6095ac1d8ebf205d0a7.
- Prior REPORT.md: SHA-256 140d8fc8a92bb9529d0bb113e0fa5bfc138d37f2a935fd527a44f6925b321839. Both matched before investigation. Prior 001 was read only.
- Existing sample_003 through sample_011 inspected at native 640x480 first. A NEW / GENERA / TION / OF / KUNG / FU / HERO / ES!! are connected by ordered scrolling evidence, corroborated by the bounded intermediate frames. f293-f294 distinctly show ES!!.
- All twelve later cards were inspected in existing native samples. Punctuation is ...AND (three periods), VICTORY!! (two), ATTACKS!!! and EVER!!! (three), SCENES! (one), SUPERSTAR??? (three).
- Optional PyAV probe failed with ModuleNotFoundError: av. No installation. Recorded existing FFmpeg was used on the same pinned data, not a substitute source. commands.json and per-range logs retain exact commands. Seven sequential bounded seeks, <=2 decoder/output threads, Windows BELOW_NORMAL_PRIORITY_CLASS plus CREATE_NO_WINDOW, video-only, no GPU. The seek may decode keyframe preroll, but output frames are bounded and every PTS maps to prior verified timing.
- 47 overlapping old/new decoded frames compare pixel-identically (all 47/47); PNG byte hashes can differ from compression settings. overlap_pixel_check.json records this. All output PNGs remain 640x480.
- Contact sheets are visual aids only; native PNGs and their frame/PTS/hash records are primary evidence. contacts.py fixes an initially too-short contact-sheet canvas without another decode; the initial cropped sheets are not treated as complete review. Native edge montages preserve 1:1 pixels. Diagnostic crops are labeled and the two onset crops use nearest-neighbor 3x magnification.

## Source cue envelopes (zero-based frame indices; out exclusive)
These are observed visual envelopes, not approved subtitle timings. A start may be a clipped or tiny entering fragment. Fades, overlap, flashes and compression residues are not equivalent to production-layer alpha boundaries. Opening, film-set tail and WANNA tail have explicit residual-pixel uncertainty.
- opening_scroll: A NEW GENERATION OF KUNG FU HEROES!! | f18 to f311 exclusive | 0.700 to 10.477 s. First glyph fades in at f18; last recognizable scrolling punctuation at f310. Near-black compression/background ambiguity at final edge; operational visual boundary, not original production-layer timing.
- lights: LIGHTS | f339 to f369 exclusive | 11.411 to 12.412 s. Tiny zoom-in; overlaps CAMERA from f363 to f368.
- camera: CAMERA | f363 to f392 exclusive | 12.212 to 13.179 s. First tiny overprinted CAMERA at f363; fully clear by f369; glow survives the letters.
- action: ACTION | f406 to f452 exclusive | 13.646 to 15.181 s. Flash at f415-f416 completely occludes lettering; later glow obscures it. This is the full sequence envelope, not uninterrupted readable text.
- four_player: FOUR PLAYER | f633 to f666 exclusive | 21.221 to 22.322 s. Entry/exit includes clipped lettering outside picture and inside black bars.
- kung_fu_action: KUNG FU ACTION | f666 to f700 exclusive | 22.322 to 23.456 s. Starts clipped at top; fully readable by f673; ends on white flash.
- taunt: TAUNT YOUR WAY TO VICTORY!! | f1056 to f1109 exclusive | 35.335 to 37.103 s. Scale/fade entry and shrink exit; punctuation native-size confirmed.
- super_attacks: ...AND SUPER KUNG FU ATTACKS!!! | f1552 to f1623 exclusive | 51.885 to 54.254 s. ...AND appears first; main words enter as a swirl and are clear by f1585. Not all words visible throughout the envelope.
- film_sets: THE MOST DANGEROUS FILM SETS EVER!!! | f2117 to f2174 exclusive | 70.737 to 72.639 s. Exit is last recognizable animated letter fragments; dark compression residues persist in the black bars after f2174. Exact last residual-pixel boundary remains unresolved.
- featuring: FEATURING MANY | f2679 to f2720 exclusive | 89.489 to 90.857 s. Tiny gold tips at y=0 begin at f2679; identifiable letters enter at f2684. Overlaps HIDDEN SCENES! from f2716.
- hidden: HIDDEN SCENES! | f2716 to f2751 exclusive | 90.724 to 91.891 s. Starts as translucent stretched lettering; fully readable by f2724.
- wanna: WANNA BE | f3036 to f3064 exclusive | 101.401 to 102.335 s. Rotation/fade: last recognizable fragments f3063; faint codec residue cannot be equated to a production-layer alpha boundary.
- superstar: A KUNG FU SUPERSTAR??? | f3073 to f3100 exclusive | 102.635 to 103.536 s. Faint small entry; full clear wording by f3075; ends on white flash.

## Coverage
Bounded decode: 1377/3817 frames. Unique decoded union with 001: 1460/3817. Actually displayed/visually inspected in this pass: 428 unique frames; union with prior reported 130-frame review: 537/3817 (14.07%). 3280 source frames remain outside visual review. See coverage.json for exact indices and ranges.
No full movie-text denominator is claimed. The ranges locate known cards; they do not exclude subsecond or environmental text in other ranges. Crate labels and other artwork remain protected and unmodified. No claim about speech is made, and no ASR/audio was run.

## Caption-layout feasibility and limits
Observed: 640x480 raster; most montage picture lies roughly y60..422, leaving nominal ~58px bottom bar. This is not an empty guaranteed subtitle region. FOUR PLAYER exits through the bottom bar; FEATURING MANY puts MANY there; other text/effects cross bars. Opening silhouettes and trails also reach beyond the inner picture. Original English graphics can occupy nearly the full picture.
A separate review sidecar could retain artwork and timed Korean content without touching the WMV, but there is no established game-side sidecar consumer. Burning captions would re-encode pixels and require separate approval, compatibility, timing/audio and runtime checks. No editable mask or text-free background is adopted.
Feasible proposal for a later caption test: one line, roughly 24-28px Hangul with outline within a 560px-wide band, and timing/position changes to avoid entering/exiting English artwork. These are design estimates, not verified font/consumer capacity or adopted layout. At 26px em width, 560px supports roughly 21 full-width glyphs before real font measurement; punctuation/spaces need actual shaping. Two lines need around 60-70px including padding and cannot be assumed to fit a 58px strip. Never silently shorten approved prose to fit this estimate.
Short cues matter: LIGHTS about 1.001s, CAMERA 0.967s, FOUR PLAYER 1.101s, WANNA BE 0.934s, SUPERSTAR 0.901s. Sentence pairs may need a human-selected combined Korean cue, rather than word-by-word English card synchronization. This would be a presentation/timing choice and is not implemented. Maintain approved filming call 라이트! 카메라! 액션! and game title 쿵푸 카오스. First intro subtitles remain untouched.

## Three representative wording proposals only
- A NEW GENERATION OF KUNG FU HEROES!! → 차세대 쿵푸 영웅들!!
  Short promotional noun phrase retaining the new-generation promise; human judgment needed on 차세대 marketing tone. No arrival verb is added.
- TAUNT YOUR WAY TO VICTORY!! → 조롱으로 승리를 거머쥐어라!!
  Preserves taunting as a means of victory and the imperative promotional voice. 조롱 follows current hash-pinned selected development strings, not superseded historical 도발. See terminology_check.json. This new sentence still needs human evaluation.
- THE MOST DANGEROUS FILM SETS EVER!!! → 사상 가장 위험한 영화 촬영장!!!
  Preserves superlative danger and film-set meaning. Korean need not mechanically mark the English plural.
These are unapproved human-evaluation samples under translation-workflow §3.1, not a broad draft or eligible build input. Human wording selection is separate from layout/presentation approval and runtime verification.

## Remaining uncertainty and next step
1. Human evaluates the three sample expressions for meaning and tone and selects the caption-versus-artwork treatment before any broader prose assignment.
2. Define whether cue boundaries mean readable wording, any entering glyph, or every low-level compression residue. Current inventory gives frame-exact operational visual envelopes; it does not falsely claim exact last source-layer alpha pixels. For implementation, inspect/resolve residual tails and choose readable cue durations against the approved presentation.
3. Close remaining visual coverage with a separately bounded plan before claiming complete movie graphics localization. No additional decode is running.
4. Only after approved wording/layout and a consumer decision, test font geometry and a reversible caption PoC. Nothing here authorizes editing the video or protected art.

## Invariants
No original file, paused kfc_logo/title asset, intro subtitle, video, ISO, xemu/HDD/EEPROM/settings, UI/input, audio output, installation or upload changed. No new ISO. All investigation writes were under this new inventory_002. Current evidence is static original-video decoding, not emulator runtime or current game consumer verification.

## Current terminology cross-check
Historical glossary/draft files were insufficient: they retained an older 도발 versus newer 조롱 conflict. The actual selected source asset was then checked: work/integrated_development_image_014/global_en.group SHA-256 f4e1aaf94438e554c1b01983e439a7c663aeaa110ff6acd516cad4da330bff15, as pinned by the inherited015 write graph. Its strings.inf range SHA-256 is8851e33c201446715255c51f82a9328d8072df136c3e7902c4dd47b8ef6decbc. The016 and017 selection records each retain399 non-video logical files; their delta is only the intro movie. This pass did not rehash/redecode the full ISO.
Selected exact terms are IDS_ACTION_TAUNT = 조롱하기, IDS_ACTION_SPECIAL = 필살기, IDS_POWER_UP_TITLE = 조롱으로 파워업, and the selected training description uses 조롱과 필살기. The taunt evaluation sentence therefore uses 조롱, not superseded 도발. No Super Kung Fu Korean prose has been drafted in this three-sample set; a future draft must preserve its promotional kung-fu modifier while checking whether the pictured action is the selected 필살기 mechanic, rather than inventing 슈퍼 공격 as another system term. See terminology_check.json for exact selected lines and pins. The initial local proposal was corrected before delivery; no project translation or build was changed.

## Concrete safe next preview plan (not executed)
After human evaluation of the three expressions, prepare three separate static review panels using existing source frames: opening f293 plus an early phrase frame, taunt f1076, and film-set f2125. Keep each640x480 source frame pixel-for-pixel intact; put Korean wording and timestamp outside the frame in an added80px review margin. Include an adjacent original at1:1 and a pixel-equality check of the640x480 source region. This is a source-and-wording storyboard, explicitly not an in-game-layout preview; no WMV/ISO change, no masks, no painted background, no audio, no decoder rerun required.
Human choices before an in-game presentation PoC: (a) accept/revise the three wording samples and approve the next drafting scope, (b) choose preservation treatment: retain English artwork with additional Korean captions, or investigate text replacement, (c) approve a frame-specific caption region and timing after the short-cue and bar-overlap tradeoffs are shown. Do not ask the user to approve a guessed game geometry. The outside-frame review margin avoids artwork loss for evaluation but is not proposed as a game video geometry change.
Source visual envelopes in inventory.json are distinct from Korean reading windows: the latter remain unselected. The incomplete residual-pixel edge conditions are disclosed, not rounded into false precision. Scope is source-spelling closure and operational cue research, not exhaustive source-frame or production-layer boundary closure.
