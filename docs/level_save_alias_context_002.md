# Saved-film level alias context 002

## Result

All 14 aliases are localized components of a persisted Final Cut name. They are not mere labels and are not literal filesystem filenames. The complete title feeds both UTF-16 SaveMeta.xbx metadata and the hash used for its ASCII directory name. It is displayed immediately after saving and again from metadata in the Final Cut list.

**Conservative storage contract: complete name at most 127 UTF-16 code units (254 bytes plus 2-byte NUL). With a two-digit slot, one-unit separator and one hardcoded space, an alias has at most 123 units. This is not a rendered-width limit and is not enforced by the unbounded concatenation routine.**

Important compatibility result: list construction searches each persisted name for the CURRENT localized aliases to recover stage/mode graphics. Renaming an alias can therefore change recognition of old saves. The loader keeps and displays the old stored title, and playback uses the enumerated directory path; this evidence does not establish that old replay files become unloadable.

File-only analysis. No source/canonical/draft/build edits, game process, UI, emulator, actual save or ISO. Only this report, its JSON and its new generator were created.

## Reproduction and source identity

`python work/analysis/analyze_level_save_alias_context_002.py --check` recomputes both reports and requires byte equality without rewriting them. Omit --check only for first creation; existing outputs cause refusal.

- Original XBE SHA-256: ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635.
- Source JSON SHA-256: 96b91e6ff7ed23badcce6ec275e83284fa0bd3517dae1e3662432cbdcc5ea149.
- JSON: work/analysis/level_save_alias_context_002.json. It contains all 14 unchanged source records, EN/FR/DE line bytes/hashes, 40 pointer-table cells, raw pointer hits, 34 bounded disassembly windows with exact bytes, literals, candidate-title links and explicit unknowns.

## Actual construction and table population

At 0x13a6b2..0x13a6e6, table index = 3 * current-state field +0x3c + field +0x40. Table base is 0x35de88. Its seven populated groups each contain MF, null, DS. All 14 keys have exactly one ASCII occurrence and one raw pointer occurrence, in this table. There were no exact key references in the bounded EN frontend/global/shared FES/TXT domain; this does not prove absence of every indirect consumer.

| Key | Table cell | Level/mode | EN original | Related existing full Korean title (context only) |
|---|---|---|---|---|
| IDS_TITANIC_MF_SAVE | 0x35deac | 3/0 | Gigantic Crack Shoot | 타이타닉 |
| IDS_TITANIC_DS_SAVE | 0x35deb4 | 3/2 | Big Trouble Shoot | 작은 빙산의 큰 소동 |
| IDS_DINOSAUR_MF_SAVE | 0x35deb8 | 4/0 | Enter the Dino Shoot | 공룡의 습격 |
| IDS_DINOSAUR_DS_SAVE | 0x35dec0 | 4/2 | Fish of Fury Shoot | 분노의 물고기 |
| IDS_SCIFI_MF_SAVE | 0x35dec4 | 5/0 | Revengeance Day Shoot | 복수의 날 |
| IDS_SCIFI_DS_SAVE | 0x35decc | 5/2 | Close Encounter Shoot | 최악의 근접 조우 |
| IDS_ADVENTURE_MF_SAVE | 0x35dea0 | 2/0 | Living Fog Shoot | 안개 짙은 밤의 결투 |
| IDS_ADVENTURE_DS_SAVE | 0x35dea8 | 2/2 | Fry Hard Shoot | 죽도록 튀겨라 |
| IDS_FOREST_MF_SAVE | 0x35de94 | 1/0 | Ugly Princess Shoot | 좋은 것과 나쁜 것, 그리고 못생긴 공주 |
| IDS_FOREST_DS_SAVE | 0x35de9c | 1/2 | Four Poles Shoot | 장대 넷과 공주 하나 |
| IDS_KUNGFU_MF_SAVE | 0x35de88 | 0/0 | Drunken Bastards Shoot | 어느 주정뱅이의 전설 |
| IDS_KUNGFU_DS_SAVE | 0x35de90 | 0/2 | Waterwhirl Shoot | 물소용돌이 |
| IDS_WAREHOUSE_MF_SAVE | 0x35ded0 | 6/0 | Critic Shoot | 누구나 평론가 |
| IDS_WAREHOUSE_DS_SAVE | 0x35ded8 | 6/2 | Big End Shoot | 샤오 팅의 대단원 |

The seven level indices are KUNGFU, FOREST, ADVENTURE, TITANIC, DINOSAUR, SCIFI, WAREHOUSE. MF uses mode 0 and DS mode 2. Remaining table cells through index 39 are zero. This maps the actual original keys; it does not infer semantics from the suffix alone.

Construction at 0x13a638..0x13a6f4 is:
1. Decimal selected slot via 0x208a37, copied as words via 0x2088ac.
2. Localized IDS_FINAL_CUT_SEPERATOR, then hardcoded U+0020.
3. Localized table-selected alias, appended by 0x208882.
No player name or timestamp enters this joined chain. IDS_FC_SAVE_NAME is not used here. The normal slot logic scans up to 99 names, reads their first two code units as an integer, and chooses 1..99 using increment or gap logic (0x13a5d5..0x13a628; 0x13aa3a..0x13aa94). Malformed/foreign save behavior is not closed.

## Storage, path identity and limits

- The stack title buffer at stable ESP+0xc8 is initialized as 256 bytes: one word + 63 dwords + final word. Wide copy/concat operate on 16-bit words through NUL and do not accept a capacity argument. Do not treat longer input as safely truncated.
- Save wrapper 0x19ed30 calls 0x1d76c6 with U:\, the complete name, creation mode 4, flag 1, a 0x104-byte output path buffer, and capacity 0x104. The resulting directory is then combined with fixed \replay.dat. Alias prose is not placed directly in an ASCII path.
- Directory helper 0x1d7283 consumes each unsigned UTF-16 unit: h=(h*65536+unit) mod (2^48-59). It writes 12 uppercase hex digits and NUL. Changed title/slot/separator generally changes directory identity, subject to hash collisions. JSON examples are host arithmetic models only, not created saves.
- Metadata writer emits UTF-16LE BOM + Name= + complete_name + CRLF + NoCopy=1 + CRLF into SaveMeta.xbx. Flag 1 selects the NoCopy line. Its formatter count is 0x98 code units (0x209446 doubles it to bytes). At a 127-unit name, metadata has 145 units before NUL, within that buffer.
- Enumeration allocates/copies 0x344-byte records. Name occupies +0x244..+0x343, 256 bytes. 0x1d75b9 passes count 0x80 to the reader. 0x1d7492..0x1d74b1 copies min(value_length, count-1) and explicitly writes a word NUL. This independently establishes 127-unit persisted-name readback.
- Maximum alias formula: 127 - decimal_slot_units - separator_units - 1. All three source separators and exact code-unit counts are recorded in JSON. 123 is the conservative two-digit/one-unit-separator value, not a universal byte cap.
- BMP Hangul takes one 16-bit unit; supplementary characters take two. There is no grapheme-based or surrogate-aware display claim. Raw CRLF/NUL would interfere with this metadata protocol; literal backslash+n remains two ordinary stored units.

## Redisplay, fonts and compatibility

Immediate saved-title display at 0x13aceb passes the composed buffer to raw-text factory 0x138060 with style 20. The loaded-list title at 0x15b180..0x15b1b8 passes record+0x244 directly to 0x136af0 using manager+0xbc. Loader 0x137cc1..0x137cdc binds that slot to STYLE_FINAL_CUT_TITLE: FONT_SIMPLE, scale 0.9. Font-table cells 0x3608c8/0x3608d8 resolve fe_font_simple and fe_font_simple.abc. The existing font asset audit supplies the conditional language/TXD binding, not actual residency.

Both constructors initially enable escapes (disable flag zero). The INF parser and save routines do not unescape or remove characters. All French aliases include one literal backslash+n opcode, stored verbatim and interpreted only by the renderer; the first JSON/Python escape layer must not be mistaken for additional slashes. Inner quotes and the SCIFI MF trailing space are preserved exactly in the source context.

Layout correction to context001: follow the retained x87 X/Y values, not just the final constants. With X=640*widget[+0x0c], Y=480*widget[+0x10], the immediate four fields are (X-320+75, Y-240+135, X+395, Y+375). List fields are (X-320+75, Y-240+120+68*row, X+395, Y+360+68*row). Their differences are 640 and 480, not 320 and 240. These values are written to text-object +0x3c/+0x4c; final clipping/visible region and field semantics are not fully audited. Neither those differences nor source constants establish visible text capacity. context001 remains preserved as superseded evidence for this numeric-layout claim.

Reload chain: 0x19edd0 -> 0x1d79f9/0x1d7b00 -> 0x1d74e8 reads Name from SaveMeta.xbx into +0x244 while retaining the actual ASCII directory at +0x140. The list sorts by the first two title code units parsed as a number, then displays the stored title itself. It does not replace that title with the current translation.

At 0x15aec0..0x15af6a, the list looks up each current MF/DS alias and calls case-sensitive wide substring search 0x208bdc against the stored Name. A match supplies stage/mode for graphic-name tables at 0x35e068 and 0x35dfc8. Record defaults at 0x153b80 are stage/mode 0/0; the no-match branch leaves them unchanged. Thus an old-language or differently worded title can receive default graphics. This is a static consequence, not a tested runtime symptom.

Playback 0x15c713 uses the enumerated +0x140 path, and 0x19ec90 appends replay.dat. Do not exaggerate the recognition issue into proven replay-load failure. The deletion caller uses stored +0x244 name; comprehensive hash/delete compatibility, collision and foreign-save cases still need audit. Renaming saved aliases also creates a persistent text population whose old wording must remain supported or be deliberately scoped out by a future human decision.

## Open gates

- No actual save, reset, reload, Xbox dashboard display, rendering, glyph residency, controller operation or emulator test was performed.
- 127 full-name code units is the safe storage contract from construction/readback buffers. No runtime graceful overlength handling or rendered maximum has been established.
- Korean glyph coverage and ink/metrics, clipping, line wrapping and menu row overlap need separate candidate-specific checks; source rectangle is not layout approval.
- Current localized substring recognition is joined to graphics selection, not every consumer of stage/mode fields. Full old-save and cross-language compatibility remains unverified.
- Malformed/foreign saved names, embedded raw CRLF/NUL, collisions, directory errors and all name-hash deletion paths were not exhaustively audited.
- The 14 exact keys and all 40 table cells were checked, but raw-pointer scans are not exhaustive indirect-writer or dynamic-reference proofs.
- Existing full Korean film-title candidates are copied only as context. No saved-film alias has been translated or approved, and no build selection changed.
- No user-entered name was found in the joined composition chain; this is not a whole-game name-entry audit.
- Actual enum field writers and every natural level/mode entry route are not exhaustively traced; mapping is supported by table key identities and the current-state indexing arithmetic.

Existing Korean full-title candidates remain unapproved context, not proposed SAVE translations. No automatic abbreviation, title substitution, migration, or prose edits were made.
