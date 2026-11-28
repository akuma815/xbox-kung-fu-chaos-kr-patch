# GLOBAL ending/outro inventory 001

## Result
35 additional English GLOBAL alternatives cover the generic 3/4/5-star branch: ang_outro_3star_01..15, ang_outro_4star_01..15, ang_outro_5star_01..05. All 35 resolve to exact type-8 archive records and RIFF files. Their encoded total is 125.152653061 seconds. These are alternatives, not a consecutive speech. The five already transcribed adventure-specific clips are not repeated.

Deterministic next batch: the five GLOBAL five-star alternatives, numerical suffix order 01..05. This is a small complete grade family, not evidence they will all play during one completion. No ASR, playback, direct hearing, transcription or translation occurred.

## Consumer-defined denominator
The six 20-byte rows at VA 0x364C10 contain token, folder path, bare-name prefix, runtime count and rotating counter. Counts are ZERO in the executable, not hard-coded population counts. At B4718..B4756, the constructor calls 194D20 for each folder, reads the found folder record +8 count and writes row +0xC. At 194D20 the archive type-1 metadata lookup hashes the full folder with 194A20 (unmasked h=h*129+signed byte), finds the post-member-list folder table and traverses 12+4*count byte records. The actual global_en.streams folder records and their member indices establish 5/15/15, not a filename scan. All indices were resolved and compared with the exact code-built contiguous suffix sets.

At B626D..B62A0 the selector finds the row matching the token. B6354..B639A formats prefix plus old counter+1 with %s%02d, then stores (old+1) modulo initialized count and requests one stream through B4B60. No successive whole-family playback is implied.

At B6221 the global byte 38D778 is inverted. Newly nonzero plus grade 3..5 plus a matching scene row selects scene-specific; newly zero, unsupported grade or missing scene row selects the GLOBAL token table. Adventure-closing row (2,1) has scene counts 2/2/1 as previously established. Calls in other scenes can advance shared global counters/toggle; initial suffix order does not establish the next actual runtime clip.

The prior bridge evidence connects both global and scene families: 1A4C9F loads global descriptors through 1A54B0, which admits type 8; 1A27C0 strips directories/.wav, hashes the bare name for resident lookup, and retains the archive-backed file/member location. All new bare names fit that name limit. Reused bridge findings are static, not new runtime observations.

## Separate branches and limits
The same six-row generic table also has two_star=20, one_star=12, lost_lives=40. These 72 were structurally counted and their metadata pinned alongside the 35 in inventory.json during the one archive pass; they are NOT the assigned next transcription set and no further branch investigation was performed. The caller 12D0C0 state +CC=0x20 uses grade dispatch, with grades 0 and 1 both mapping to one_star; state +CC=0x10 maps to lost_lives except critic/final special cases. Whether adventure-closing legitimately reaches those lower-grade/lost-lives states remains unestablished.

Critic/final branches precede the toggle and depend on specific tokens. The caller tests scene family 6, subscene 0/2 for these tokens; survival families 10/11/12 bypass the generic selector. Archive-only counts for these separate families are retained, but their full reachable population and timing are outside this pass. They are not added to the 35. No whole-game or whole-ending speech coverage claim is made. Scene setup/grade-state runtime reachability and actual audio/caption synchronization remain gates.

## Source identity and verification
Source: original/Kung Fu Chaos (USA, Asia) (En,Fr,De).iso; recorded SHA-256 3056e92c978abe7a3473b1f4d2833f00437c689690c853487583d74f1c8680f2. Baseline ISO014 recorded SHA-256 0be0e23a3783a11c7baa636680d16bee37fe45bca0017ab57d5f5892b18be307. Full ISO hashes were not recomputed. Exact analyzed executable ranges were independently read from original and ISO014 and byte-compared to extracted default.xbe; all equal (code_evidence.json).
GLOBAL archive: global_en.streams, ISO offset 111947776, size 19644416, SHA-256 7f06bbe0d9ec6126ad10f5ccffa60d749a71bcea4b3eec4b4afcfc5fd1dee64c. Disc directory identity, all 485 28-byte member records and 28 folder records were checked against source; selected member type, full-path hash, sector offset, size, RIFF extent and format were asserted. inventory.json supplies exact archive-relative/ISO offsets, directory offsets, SHA-256, resident hashes and chunk boundaries for each inventoried member.

All selected files: Xbox IMA ADPCM tag 0x69, mono, 22050 Hz, 36-byte blocks, 4 bits, 64 samples/block. Duration is encoded block samples / 22050, not an inferred average-byte-rate duration, decoder measurement, audible onset or runtime cursor. RIFF additional chunks are retained in metadata; no WAV files were written.

## Priority five-star batch
- ang_outro_5star_01.wav: ISO 128157696, archive +16209920, 47388 bytes, 3.808072562 s, SHA-256 7678fdaf2dd9bf759ddeb87268618699eccb7b5acb0ad6b66fda72fcf76fae53.
- ang_outro_5star_02.wav: ISO 124835840, archive +12888064, 46232 bytes, 3.715192744 s, SHA-256 6afd1810cbfbcac1120d29bb3f7f06f44e926470e9b8e8874a673a23e55f4455.
- ang_outro_5star_03.wav: ISO 121124864, archive +9177088, 48264 bytes, 3.877732426 s, SHA-256 b830d0e93b592aa8f0feaca923b0c1b0788fa5410282a129a98dc4bd5aeabda4.
- ang_outro_5star_04.wav: ISO 117628928, archive +5681152, 49804 bytes, 4.002539683 s, SHA-256 c7e81142ddb3651dad786745e2c5228721b2b2ebd5e78440e9b646e3f3854ac6.
- ang_outro_5star_05.wav: ISO 113876992, archive +1929216, 49256 bytes, 3.959002268 s, SHA-256 e9c36e0531e5be4b42d53f747c56dd9f5a2381402f70bb63e4d824b1caa6ab36.

## Next discriminating evidence
For new dialogue work, transcribe only next_5star_batch.json, one pass per source member under a separately authorized transcription task, and preserve machine-only status until hearing review. For implementation, map the selected bare name/returned handle to this verified identity at the already established success boundary; the existing two scene-specific caption IDs do not cover this global set. Actual selected variant, audible start/end, stop, pause and caption clearance require a later authorized runtime test. Do not repeat pointer scans to substitute for that evidence.

Reproduce source assertions: python -B work/global_ending_speech_inventory_001/inventory.py. Only this output directory was written. No UI/focus/input, emulator, HDD/EEPROM, media edits, installs/downloads/uploads or ISO changes. Crate labels untouched. Earlier artifacts read-only.
