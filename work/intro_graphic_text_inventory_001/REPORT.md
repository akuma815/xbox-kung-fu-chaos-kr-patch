# intro_en graphic-text inventory 001

## Result and scope
Ten English graphic-text units were confirmed in the distinct general intro montage. They are production/film credits and character-name cards, not the promotional wording of attract_en. No translation, subtitle sidecar, video edit or product input was made. This is a bounded source inventory, not complete graphic-text localization or an exhaustive movie-text list.

## Source and consumer verified before visual review
- Source: ../intro_en_transcription_001/source_verified.wmv. SHA-256 fe02dd0d864e4c26664ce82f70a07ea2228a88e474ec7103f54c6a394f2b40eb, rehashed before and after. Adopted ISO extent video/intro_en.wmv at 3433689088, length 17388981. No ISO opened or rewritten in this pass.
- specialtrailer.fes SHA-256 c5b8f1c852bc782d2ac31f027e45639fb50d4c89e893525c83abda289e29c40b was rehashed and its VIDEO filename="video\intro" verified. It returns to specialfeatures.fes. This is an explicit non-title consumer declaration.
- attractmovie.fes SHA-256 2e23bdaedcd45a50bd698809dd88c4c3491b9aa7a2fae09047adae76b2d36c68 also reverified against pinned source_identity.json. It selects video\intro. Its named return targets were not opened.
- Static extracted FES evidence is not runtime execution. No kfc_logo, title movie, title-screen asset, XBE, HDD or EEPROM was opened. The introductory production emblem below is embedded in the authorized intro_en source, not the paused kfc_logo asset.
- Existing intro audio classification and attract graphic inventory 002 were method/context only. No attract wording, times or geometry were imported.

## Method and denominator
The eight existing native stills were inspected first. One existing FFmpeg 7.1 video-only decode then sampled the nearest actual native frame to integer time requests 0 through 65 seconds, with duplicate selections removed. This gave 65 unique 640x368 PNGs from the 1544-image decoded source denominator. The decode traverses the movie to select frames; it is not a claim that only 65 frames needed decoder work.

Exact command and script are retained. FFmpeg was started with CREATE_NO_WINDOW and BELOW_NORMAL_PRIORITY_CLASS, two decoder threads, two output threads and one filter thread, no GPU, no audio output. All 65 frames were displayed through six unscaled contact sheets; representative English wording was additionally inspected as native individual PNGs. Contact labels sit outside the source images. No source pixels were edited. All eight prior stills are included in the 65 and compare pixel-identically with new output (8/8); this does not increase the reviewed denominator.

Coverage is 65/1544 = 4.21%; 1479 frames remain outside visual review. This is a deliberately sparse first pass. It cannot exclude short-lived text, environmental markings, or transition-only content elsewhere. Full time span sampling is not full frame coverage.

Native source PTS is nonuniform. For example, consecutive card evidence f204 at 7.273 seconds and f205 at 10.010 seconds has a long timestamp gap. The nearest-frame scheme therefore does NOT provide uniformly spaced observations. A retained frame may be held by playback, but this pass does not prove runtime hold behavior. No cue in/out was fabricated by dividing frame count by nominal fps. Last decoded video PTS is 65.198 seconds; the existing 68.2667-second audio-length result is a different clock and is not a video cue endpoint.

## Confirmed English, with frame/PTS evidence
Case below transcribes small-cap lettering as uppercase; the production line is mixed case. Raster images are authoritative for styling. Listed observations are discrete readable examples, not exact onset/end or a claim of uninterrupted visibility between observations.

1. Golden Marvellous Productions: f180, 6.006 s (sample_007). The spelling is Marvellous, with double l. Below the animated yellow emblem on textured red art. Associated non-English characters and the stylized emblem remain protected, untranslated and unclassified for localization treatment.
2. PRESENTS / A / SHAO TING / FILM: f204, 7.273 s; f205, 10.010 s; f206, 11.044 s (samples 009-011). Slash denotes source line breaks, not punctuation. f206 has an incoming circular visual transition over part of SHAO. The clean wording is confirmed at f204/f205. Portrait on left; lettering on right.
3. STARRING / MASTER / SHO-YU: f468, 19.986 s and f470, 21.340 s (020-021). One dash-like separator between SHO and YU. ASCII hyphen records the word separator, not a claim about a source Unicode character. Portrait left, wording right.
4. CANDI ROLL: f697, 28.995 s; f698, 29.028 s; f699, 31.008 s (029-031). Lower left below the blonde character portrait.
5. XUI TAN / SOUR: same evidence frames as CANDI ROLL. Upper right above the purple-haired portrait. XUI is the visible source spelling, not XU or XUI-TAN.
6. NINJA / FU HIYA: f842, 36.002 s and f844, 36.993 s (036-037). Left-side wording, portrait right.
7. CHOP / & / STYX: f1139, 47.180 s (048); f1140, 49.416 s (049) during the moving transition. Complete wording confirmed at f1139; STYX reaches/clips at the bottom edge in f1140. The ampersand is explicit, not the word AND.
8. MONKEY / THE / MONKEY GOD: same evidence as CHOP & STYX. The second MONKEY is part of the source, not accidental duplication. Upper right above the green-clad character portrait.
9. CAPTAIN / WON TON: f1482, 61.127 s (062); f1483, 63.196 s (063). Lower left below the blue/white masked portrait.
10. LUCY / CANNON: same evidence as CAPTAIN WON TON. Upper right above the purple-clad character portrait. f1483 also has a bright effect between the cards; no exact future caption-safe interval is inferred.

inventory.json retains line breaks, representative bounding boxes, exact evidence frame/PTS/file/hash records and unresolved localization status. Boxes are approximate review geometry, not edit masks. These ten units are resolved source wording, not ten approved translations or proof of a closed population. Gold pictographic/non-English production lettering, the stylized emblem, and symbols on costumes remain protected; this English-word inventory neither approves their omission nor a replacement.

## Layout and preservation implications
The encoded raster is 640x368. Sampled frames fill it with red textured graphic cards or fighting scenery; there is no persistent black letterbox inside this source. The FES consumer requests 640x360, but no runtime screenshot was taken, so actual scaling/cropping and any outer screen bars are unresolved. Do not carry over attract_en's 640x480 / roughly 58px lower strip assumption.

Known English generally sits on textured red artwork next to portrait panels, rather than directly over the busy fights. It is still artwork, not an adopted clean fill or guaranteed caption-safe zone. Card motion, circular wipes and explosions overlap or clip content. Specifically f1140 pushes STYX to the bottom source edge. Any retained-English Korean caption would share constrained source space with names and portraits; an external gameplay letterbox is not established. No editable masks, text-free backgrounds or rendering geometry were adopted.

## Concrete next step
First reconcile these eight character-name labels plus SHAO TING against the selected development translation's authoritative name strings and their decision records, retaining this source spelling. This is a targeted terminology lookup, not a broad prose batch. Production-brand treatment still requires a scope decision. Existing current action terms remain 조롱/조롱하기 and 필살기, not historical 도발; they are not translated or used to invent names here.

For timing research, a later bounded pass should inspect source frames around the identified credit/name cards, starting with f170-210 and the long timestamp gaps. Decide whether evidence needs all entering/exit pixels or readable wording, then record native PTS boundaries. The current 65 samples are sufficient to choose those ranges but not to implement subtitles. If a visual wording review is needed, preserve native source pixels and place commentary outside the frame in a clearly labeled review margin; do not present that margin as in-game geometry. Full corpus closure requires a separate explicit coverage plan for the 1479 unreviewed frames.

No original-audio playback or new ASR was performed. Song identity does not settle presence/absence of overlaid speech. The earlier audio uncertainties are unchanged. No artwork erased, title work resumed, installation, UI/input, emulator, settings, upload, video/ISO/XBE change or Korean prose batch occurred. All writes are confined to this new inventory directory; original inputs pass post-work hash checks. These local stills contain source game art and are investigation evidence, not distributable patch files.
