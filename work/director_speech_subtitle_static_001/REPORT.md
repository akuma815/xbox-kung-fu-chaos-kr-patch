# Director speech subtitles, static 001

2026-11-11 · **STATIC_ANALYSIS_ONLY.** Input: the actual017 XBE (`1cea620c…f4ce`). No xemu was run.

The target is corrected per the user: these are audio-only lines by the director (Ang) during stages, especially at stage start and stage end. They are not a game ending.

## 1. Director speech population (XBE strings)

- `ang_intro_*`: stage-start lines, per stage family (adv, din, for, kun, sci, tit, each with cs/ds variants), plus challenge, survival and flashback lines.
- `ang_outro_*`: stage-end lines by star grade, plus critic, bigend, survival and nolives variants.
- `ang_ass_*`: lines in the middle of a stage.
- `ang_pl_*`: lights, camera and action cues, plus 10 s and 30 s cues.
- `ang_boss_*`, `ang_unlock_*`, `ang_rep_*`, `ang_audition_*`: other director lines.

## 2. One speech request entry

All of these reach the request `0xB4B60(manager, name, …)`, which has 7 direct callers.

- **Stage-start selector `0xB5FE0`** (called from the director state machine at `0x12D63B`):
  - finds the row for the current scene IDs `[0x38D9F8]+0x1C/+0x20` in the table at `0x364910`;
  - rotates through the row's alternatives (`ang_intro_adv_10…13`, and so on);
  - calls `0xB4B60([0x38D9B4], name, [0x38D73C]+0xCC)` at `0xB6052`.
- **Stage-end selector `0xB6070`** is called from `0x12D20C`. See `closing_speech_path_001`.

So a single hook point carries the exact file name of every director line.

## 3. The game already has a HUD subtitle display

| Item | Address |
|---|---|
| Object | `[[0x38DA3C]+0x230]`, 0xA0 bytes, constructor `0x16FE70`, destructor `0x16FF90` |
| Update | `0x170040`, called from the HUD at `0x16B5D4` |
| Render | `0x170230`, called at `0x16C2CB` |
| Set API | `0x16FFE0`: EDI = object, ESI = string-table key, one stack argument stored at +0x54, `RET 4` |

How the set API and display behave:

1. **Set API.** It looks the key up in the game string table (`[0x38D6E0]+0x68` through `0x136A20`). If the text exists but is empty, it stores an empty key. Otherwise it copies the key to +0x14. If a subtitle is currently shown (state 1), it moves to state 2 (fade).
2. **Update states:**
   - state 0 with a key: creates the text (`0x137FD0`), lays it out (`0x1375E0`), plays `hud_subtitleappear_01`, and goes to state 1;
   - state 1: fully visible until the next set call;
   - state 2: fades out over time, then frees the text.
3. **Clearing.** Setting a key whose text is empty clears the subtitle.
4. **Current users.** There are 19 call sites, all in training and hint code: `IDS_TRAIN_*_SUB`, `IDS_TRAIN_WOOD1/2_SUB%d`, `IDS_REDNINJA/BLINDNINJA_HINT_SUB`. The training stage therefore already shows on-screen subtitles drawn by the game itself.

## 4. Implication

Director lines can probably be subtitled by reusing this game-owned display instead of building a new renderer:

- add one Korean string per speech file to the string table;
- add a small hook at the speech request that maps the file name to its key and calls `0x16FFE0`;
- clear the subtitle when the speech ends.

This avoids most of the open work in packages 008/009 and trial 006: a private font atlas, the native texture lifetime, the drain injection and the frame-owner proof.

## 5. Open questions

1. **HUD presence.** Is the HUD object `[0x38DA3C]` non-null when stage-start and stage-end lines play? It is a HUD object, so it may not exist during outro or menus.
2. **Font and text path.** Which font does `0x137FD0` use for this subtitle? Does the ISO017 Korean font path cover it? Are the training subtitles already translated in the ISO017 build? The draft `ko_strings.json` lists the 162 `IDS_*_SUB` entries as untranslated, so the build manifest must be checked.
3. **Meaning of the +0x54 argument.** Nonzero sets the flag at +8. Which mode does that select?
4. **Menu setting.** Is the display gated by the menu SUBTITLE setting?
5. **End of speech.** Where is the end of speech detected for clearing? Candidates are the manager handle (+0x208) and actor +0x5D4. The playback-end path is known only partially (see `closing_speech_path_001`).
6. **Text length.** Long lines need a length and line-break check.

## 6. Proposed runtime check (needs user play)

The user plays manually: first the training stage, to see the built-in subtitles, then the start of a story stage. The observer would record only:
- the name passed to `0xB4B60`;
- calls to `0x16FFE0`;
- the HUD pointer;
- subtitle state changes.

It would not write anything. This answers questions 1, 3 and 5 directly. Question 2 can be checked by looking at the screen.
