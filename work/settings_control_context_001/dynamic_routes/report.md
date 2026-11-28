# Dynamic settings routes 001

Static source-only research. No UI, emulator, process, settings, save, or user-media access. All writes are confined to this directory. No Korean drafting or approvals. Run build_report.py for exact bounded instruction bytes, file offsets, source hashes and source-line bytes in report.json. Original XBE SHA-256: ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635. Readback passed; XBE unchanged.

## Known: action labels and semantic icons

0x13F740 builds two ordered lists with ten entries each: key pointer table 0x360274 contains IDS_ACTION_JUMP, ATTACK, HEAVY_ATTACK, FAST_ATTACK, WIDE_ATTACK, RUNNING_ATTACK, TRIP, BLOCK, TAUNT, SPECIAL; table 0x36029C contains the corresponding IDS_ACTION_BUTT_* in identical order. List bases are object+0x19C and +0x1B0. Both calls to keyed factory 0x137FD0 push style 37 (0x25). Lookup 0x13854C..0x138569 identifies STYLE_CONTROL_ACTION as 37; English fontstyle.txt declares FONT_ORNATE, scale 0.6, left/middle justification. Subsequent 0x13F850 lays out both lists. This establishes an ordered parallel label/token structure, not an observed screenshot or every row's eventual geometry.

The button values are exactly one backslash followed by j,a,h,f,s,r,g,b,t,x, respectively. They are semantic action tokens, not literal physical-button labels. The keyed factory pushes zero into the text constructor's escape-disable argument; shared token mechanisms in docs/inf_escape_policy_001.md apply at construction. Mapping 0xAF630 reads configuration at global object+0xA8+8*controller and chooses one of two tables based on controller-record type. Address index is action*3+configuration. The two 120-byte tables are preserved in JSON. The compiled mapping and earlier token audit support configuration dependence; exact icon appearance, controller device semantics, all paths and changes during play remain unverified.

## Known and conditional: configuration labels and controller headings

Original objects.txt ISO extent 388517888+298937, SHA-256 8be292d919b3c98227e216a89ed28146df0a6fcac36a3ed2d2e73a56fda40406, declares CONTROLLER_CONFIG with ONE/TWO/THREE only. FOUR is absent from this declaration. English strings nevertheless define ONE/TWO/THREE/FOUR as A/B/C/D. This is a bounded membership mismatch, not proof that FOUR is globally unused or a fourth selectable configuration exists. Configuration letters must not be conflated with controller buttons.

Controlleroptions.fes and pausecontrolleroptions.fes bind four cursors to PadOne/Two/Three/FourConfiguration. Their existence does not mean four configuration choices: they are separate controller properties. Parent report handles property enum/registration joins.

Helper 0x15D2F0 selects IDS_CONTROLLER_1/2/3/4 from EDX=0/1/2/3 and passes caller ECX as font style to 0x137FD0. Inspected caller 0x14F440 scans for an object with +0x80==2, obtains its +0x9C index, explicitly clears ECX at 0x14F490, then calls this helper. Therefore this specific header route is style 0 TITLE/FONT_ORNATE, not automatically STYLE_MAIN_CONTROLLER just because its name sounds applicable. Other callers or dynamic dispatch have not been exhaustively excluded.

## Known: built-in music titles versus custom data

FES factory joins SOUNDTRACK to constructor 0x153110 and SOUNDTRACKSONG to 0x1537D0. Soundoptions.fes selects SOUND_AREA_GAME; finalcutoptions.fes uses SOUND_AREA_REPLAY and includes both soundtrack and song controls.

SOUNDTRACK first creates a 0x50-byte record whose UTF-16 name at +0xC comes from lookup IDS_MUSIC_KUNG_FU_CHAOS; +0x4C is zero. It then enumerates external records via 0x1D6F07/0x1D6EE8 and marks +0x4C one. The soundtrack value renderer 0x1536B0 passes current record+0xC directly to raw text factory 0x138060, with last argument one.

SOUNDTRACKSONG constructor stores three key pointers at +0x130/+0x134/+0x138: IDS_MUSIC_KUNG_FU_CHAOS, IDS_MUSIC_ENTER_THE_DRAGON, IDS_MUSIC_KUNG_FU_FIGHTING. Value producer 0x153980 branches on +0x120: zero uses indexed key via 0x137FD0; nonzero requests a song name via 0x1D6FB6, then gives that returned buffer to 0x138060 with last argument one. Both read style from +0xF4. Base constructor sets +0xF4=13; lookup proves 13=STYLE_TOGGLE_VALUE_SELECT, source FONT_ORNATE scale0.7. Parent should consider any state-dependent +0xF4 overrides before treating 13 as invariant.

Raw factory's last argument flows to constructor object+0x3A. It is one on these raw-name calls, disabling action/newline/prefix interpretation under the existing escape analysis. This avoids treating a custom title's literal backslash as a game action token. This does not prove arbitrary Unicode support: glyph coverage remains separate.

## Input, repertoire and persistence boundary

The compiled soundtrack database reader 0x1D6E04 references ASCII VA0x2D3094: \\Device\\Harddisk0\\Partition1\\TDATA\\FFFE0000\\MUSIC\\ST.DB. This is source-binary evidence only; that user's database was never opened. Enumerator 0x1D6E6A copies 0x20 UTF-16 units from database-derived buffer to record+0xC; song reader 0x1D7172 also calls copy with 0x20 units. Those are bounded copy counts, not proof of safe authorable 32-character titles, termination behavior for every malformed record, or a game name-entry limit. No in-game editing/input alphabet was established. User title repertoire is external and cannot be closed by translating IDS_MUSIC_* or counting those keys' Korean syllables.

Commit function 0x153760 writes selected type/ID/count to current state at +0x3C/+0x40/+0x44 for area0 and type/ID at +0x58/+0x5C for area1. This distinguishes selection state from names. The inspected function does not write title text or the soundtrack database. Full settings serialization, final-cut association, reload and failure behavior remain unresolved; do not claim persistence based only on these memory writes.

## Semantic-changing questions and remaining gates

- Are built-in song/work titles preserved as official titles, transliterated, or otherwise localized? This is a terminology/product decision, particularly Kung Fu Chaos as game title versus soundtrack title.
- Preserve configuration letters as labels unless a separately reviewed design changes them. FOUR cannot be promoted into a selectable fourth preset from the string alone.
- Preserve semantic action tokens and label/icon pairing; do not hardcode Xbox buttons into translated action prose.
- Decide whether custom soundtrack title rendering is part of claimed Korean support. It requires an external-input repertoire policy, per-font glyph supply, length/termination/layout and redisplay evidence, not silently replacing or dropping user titles.
- Device-specific mappings, all style overrides, exact caller/controller context, selected/unselected visual states, and runtime clipping remain open. No release-readiness or runtime coverage is claimed.
