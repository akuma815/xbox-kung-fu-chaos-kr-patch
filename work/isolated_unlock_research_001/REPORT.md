# Isolated unlock research 001

## Result
Use documented built-in menu button codes in a separate disposable QA runtime/save, rather than an XBE patch or downloaded save. No code has been applied or runtime tested. Runtime003 and its HDD/EEPROM were not read, modified, queried, or controlled.

## Exact artifact identity
Source default.xbe SHA256: ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635, 3,653,632 bytes. Direct certificate parse: Kung Fu Chaos; Title ID 4D530031; certificate version 5; region mask 3. Certificate version is not a verified retail revision label. Original filename labels USA/Asia, En/Fr/De, but filename alone does not establish compatibility.
Directly parsed the XDVDFS root in each existing ISO008 and ISO009, then read only embedded default.xbe at sector 44698, length 3,653,632. Both hash to 1cea620c68836001d3d193f41085fc6ba8186cd2cd7852a9ccf585b11442f4ce. Thus both contain the same patched executable. ISO008 remains runtime baseline; ISO009 is static-only.
Source profile records ISO SHA256 3056e92c978abe7a3473b1f4d2833f00437c689690c853487583d74f1c8680f2. Full ISO was not rehashed in this research; identity is recorded from pinned project evidence.

## Documented entry route (candidate, not target-runtime verified)
At the actual main menu, keep the left analog stick CLICKED IN throughout each sequence, then release. Do not tilt the stick down. U/D/L/R are D-pad directions, W is the original Xbox White button, S is Start, and A/B/X/Y are face buttons. Modern controller White mapping must be verified rather than guessed.

- All characters: BAWDYBALLAD = B, A, White, Down, Y, B, A, Left, Left, A, Down.
- Miniseries: SLYSUBURB = Start, Left, Y, Start, Up, B, Up, Right, B.
- Championship: SLAYDAY = Start, Left, A, Y, Down, A, Y.
- Levels: LADYRADAR = Left, A, Down, Y, Right, A, Down, A, Right.
- Character biographies: BLARBDRAWL = B, Left, A, Right, B, Down, Right, A, White, Left.
- Costumes of already unlocked characters: BADBABY = B, A, Down, B, A, B, Y.
- Island endings: BAYSAWAY = B, A, Y, Start, A, White, A, Y.
- Four-star bonuses: ALLBRAWL = A, Left, Left, B, Right, A, White, Left.
- Broad permanent unlock code: LUXURYLARD = Left, Up, X, Up, Right, Y, Left, A, Right, Down.

Prefer the narrowly scoped character/menu codes first to preserve attributable observations. Avoid visual-style and coop cheats; these change QA conditions. Broad master code is a documented fallback, not proof every text route is reachable.

## Sources and confidence
https://gamefaqs.gamespot.com/xbox/557709-kung-fu-chaos/cheats
Search-index content provides codes and hold-stick instruction. Direct page fetch was restricted, and no alternate direct fetch was attempted. Codes are community contributed, no exact executable revision identified.
https://www.ggmania.com/gimmecheat.php?cheat=7727
Corroborates codes and attributes the list to xbox.com. The original xbox.com page was not located, so this attribution is not treated as independently verified official documentation.
https://www.xboxcore.com/cheats/109.html
Reports permanent effects and deletion of game data as the only undo. Treat as a persistence risk, not a verified target save implementation.
https://megagames.com/de/cheats/kung-fu-chaos-master-cheat
Read-only page opened; corroborates deletion warning. No downloads followed.

## Static limitations and rejected shortcut
Mnemonic ASCII strings were not found in original XBE. This does not disprove codes: their representation may be button IDs or hashes. No cheat routine, complete caller context, persistence writer or unlock branch was established. No machine-code offsets are proposed and no unproven XBE or save edit is justified. An XBE patch is unnecessary while a documented built-in path remains available. Web references alone do not establish behavior on this revision.

## Safe next step
Obtain permission to resume interactive QA if the current noninteractive-only restriction remains. Create/use a separately approved disposable runtime with its own HDD/save and EEPROM/config from a stopped, known baseline, never runtime003's live state. Keep all personal saves and frozen images unchanged. If using ISO009, follow its clean-cache requirement; do not carry ISO008 cached game assets into the test. No Load menu is expected: startup automatically loads and progress autosaves per the user's observation.
Once isolated launch/input is allowed, verify main menu and controller mapping, enter one narrow code, inspect the newly unlocked character/menu, capture Korean text and layout, then test restart persistence only within that disposable environment. Record exact ISO hash, code sequence and before/after state. A cheat-reached screen proves downstream display/access only; it does not verify ordinary progression/acquisition, natural save/load transitions, or locked-state display. Retain a separate locked baseline for those tests. Roll back by switching to an untouched QA baseline, never deleting the user's save.

## Permissions and changes
UI/input permission is needed before the assistant performs the next test under the current restriction. The user's request authorizes cheat intent but does not override the later noninteractive-only work boundary. This research created only this directory's report and static metadata. No game files, frozen artifacts, saves, emulators, settings, or processes were changed. No trainers or saves were downloaded.
