# Original front-end video duration check 001

## Result

Original ASF headers give nominal durations of **71.091 s** for `video/intro_en.wmv`, **133.971 s** for `video/attract_en.wmv`, and **26.199 s** for `video/nc_intro_en.wmv`. These are container durations, not emulator wall time or decoded-frame measurements.

The original FES definitions declare this countdown sequence:

`attractmovie.fes` (`video\intro`) → `attracttitlemovie.fes` (`video\kfc_logo`) → `attractdemo.fes` (`video\attract`) → `attracttitledemo.fes` (`video\kfc_logo`) → `attractmovie.fes`.

Both title screens have `nextscreen="mainmenu.fes"`, but their VIDEO countdown targets continue the attract cycle. `IDS_ATTRACT_BUTTON` is **"Press START To Begin."** Therefore, repeated passive waiting is not an established way to reach the menu. START at the title is evidence-backed; A and host keyboard mappings were not established here. Runtime execution of this graph was not tested by this check.

## Exact evidence

- Source: `original/Kung Fu Chaos (USA, Asia) (En,Fr,De).iso`.
- Recorded source SHA-256: `3056e92c978abe7a3473b1f4d2833f00437c689690c853487583d74f1c8680f2`, from `work/analysis/disc_inventory.json` and `workspace/config/source_profile.json`. Not rehashed in this check.
- Inventory offsets: intro 3433689088 (17388981 bytes), attract 3312746496 (35002159 bytes), nc_intro 3472615424 (5448871 bytes).
- Read only the first 65536 bytes at each offset. ASF File Properties GUID `8cabdca1-a947-11cf-8ee4-00c00c205365` begins at file offset 30. Play duration is the little-endian uint64 at object +64; preroll is the uint64 at object +80.
- Formula: play duration / 10000000 − preroll / 1000 seconds. Intro: 775770000 / 10000000 − 6486 / 1000 = 71.091. Attract: 1404570000 / 10000000 − 6486 / 1000 = 133.971. nc_intro: 326850000 / 10000000 − 6486 / 1000 = 26.199.
- Screen sources: `extracted/jam/front_end_en/attractmovie.fes`, `attracttitlemovie.fes`, `attractdemo.fes`, `attracttitledemo.fes`.
- Prompt source: `workspace/text/source/global_en_strings.json`, lines 6702–6708.
- The only `.xmv` in the inventory is `cdx/blinx/blinx.xmv` at ISO offset 459720704, size 60669952. It is not referenced by these front-end screens.

## Limits and scope

The runtime worker reported progressing scenes over more than three minutes. That is an external elapsed-time observation, not this check's measured duration. The observed scenes have **not** been positively identified as a particular source video. Container duration alone neither establishes emulator playback speed nor proves a stall.

No GUI/process/emulator operation, playback, exhaustive decode, video edit, installation, transfer, or paused/generated mockup inspection was performed. Original game files were not changed. This report and its companion JSON are the only new outputs.
