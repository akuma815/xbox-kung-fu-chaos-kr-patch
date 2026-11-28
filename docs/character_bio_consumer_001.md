# Character biography consumer 001

**Static consumer resolved for the original nine English biographies. Runtime and Korean target layout remain unverified.**

File-only audit. No UI, input, windows, processes, emulator, rendering capture or game-asset writes. New evidence generator: `workspace/scripts/analyze_character_bio_consumer_001.py`; full bounded instruction bytes, addresses, data tables, source row maps and FES joins: `work/analysis/character_bio_consumer_001.json`.

## Decision for the first biography

Shao Ting is `specialcasttextang.inf`, referenced by `specialcasttextwu.fes`, not a same-basename FES. It has 48 physical rows: 3 style declarations plus 45 stored display rows (32 nonempty, 13 blank spacers). There are 13 source style-run markers: name, six labels and six values. These are not 32 independent translation sentences. The game does not join their source lines into logical prose.

For translator context, read contiguous body rows as their full source passage while retaining the original row mapping. Do not feed a concatenated paragraph into the game: the parser has no soft-wrap step. A translated semantic passage needs an explicitly reviewed row layout, source style association, blank-space policy, glyph/width checks and a later runtime check. No translation or reflow was performed here.

## Actual call and data chain

- FES <SCROLLY> → SCROLLY object: 0x14E288 calls 0x152500 after 0x228B8-byte allocation; constructor writes vtable 0x2EB080.
- SCROLLY attribute tokens → textfile handler: 0x14E31E calls object vtable +0x0C; table contains 0x152880. Handler compares textfile then calls 0x153080.
- textfile filename → copied UTF-16 payload: 0x15308A calls resource lookup 0x194A60. Uses resource +0x0C size / +0x10 pointer; copies even byte length, adds NUL, skips one word, calls 0x152E80.
- copied payload → one record per LF-delimited source row: Each iteration calls markup exactly once at row start, copies words except CR until LF/NUL, and emits one NUL-terminated row unless the row was markup-only.
- STYLE_SCROLLYDEFAULT → persistent parser style: 0x137DB1 resolves name at 0x2EF4E8, 0x137DCC stores manager +0xEC; parser reads +0xEC and copies to stack style once before the row loop.
- Tn / tn → saved/restored style: T path 0x138740 copies current ECX to slot EAX; t path 0x13875B copies slot ECX to current EAX. Manager +0x34 contains eight allocated template pointers.
- stored row and copied style → text glyph constructor: 0x152BCB..0x152BCF passes controller 4, row+0xA0 style, and row string to 0x1380E0; it calls 0x136AF0 with copy-string and markup-control flag zero.
- f2 → FONT_SIMPLE assets: f reads one code unit minus 0x30 into template +0x28; constructor copies to object +0x18 and indexes table +2. Names are fe_font_simple.abc and fe_font_simple.
- SCROLLY margins and row scale → rectangle and metrics: Rectangle X is leftmargin..640-rightmargin, Y is 0..20*row-scale. Shared text layout compares measured extents and suppresses/fades right-edge overflow; it does not word-wrap.
- SCROLLY row render object → draw submission: SCROLLY vtable +8 points to 0x152DE0. It loops 512 row pointers and invokes 0x136F60 at scale 1.0. No runtime execution is claimed.

## Brace controls and exact boundaries

- Parser `0x138600` recognizes a block only when the current first UTF-16 word is `{`. It scans through the first `}` and returns immediately after it. It is called once per source row. Spaces before `{` prevent control recognition; a second adjacent block is copied as body text rather than recursively interpreted.
- `h` consumes exactly one following UTF-16 unit: `l` sets horizontal justification 3 (left), `c` 4 (center), `r` 5 (right). `f` consumes exactly one following unit, subtracts `0x30`, and writes the numeric font family. Source `f2` selects SIMPLE.
- `s`, `r`, `g`, `b`, `T` and `t` consume the following maximal sequence of ASCII digits and periods, then convert the copied ASCII number. This is not a general signed/exponent grammar. The local numeric buffer is 16 bytes with no checked bound; do not author arbitrary long or malformed numbers.
- `s` writes scale. `r/g/b` multiply by 255 and truncate through `0x17A630` (`cvttss2si`), so source red 0.5 becomes 127. Existing text alpha, shadow, vertical alignment and other style state are inherited from STYLE_SCROLLYDEFAULT.
- Uppercase `Tn` SAVES current style into scratch slot n. Lowercase `tn` RESTORES slot n into current style. They are not interchangeable. Eight scratch template pointers are allocated at manager `+0x34`. Source uses only 0, 1 and 2, defined before use.
- The current style is initialized once, then persists across rows. A style block by itself does not allocate a displayed row. A plain blank CRLF row does allocate a row and advances its current style spacing. Definition lines and blank rows therefore have different behavior.
- Additional dispatcher cases (`a`, `v`, `w/x/y/z`) are recorded in the machine-readable table but are outside the adopted biography source grammar. Unknown or malformed controls are not supported authoring syntax.

## CRLF, row storage and hard limits

- Loader `0x153080` copies the resource using its byte length rounded down to an even length, appends a UTF-16 NUL and skips the first word. It assumes rather than validates the BOM. Keep the source BOM and well-formed even length.
- `0x152F3C..0x152FA4` copies until LF or NUL and discards CR. Other spaces, trailing spaces and quotes are copied. There is no INF key/value parser or quote/unescape layer in this path.
- The object contains 512 display records at stride `0x114`. The first text buffer starts at object `+0x7C`; the following embedded template starts at `+0x11C`. This leaves 160 bytes, or 80 UTF-16 units including the terminator. Safe authoring bound: 79 payload units plus NUL per emitted row, at most 512 rows including blanks. The parser itself has no checked bound on either loop.
- The 79-unit storage bound does not establish width or Hangul fit. The downstream glyph consumer reads 16-bit units, not Unicode scalar or grapheme clusters. No surrogate/combining support is claimed.

## Font, row layout and scroll

- Every original biography definition uses `f2`. Direct table reads bind this to `fe_font_simple.abc` and texture key `fe_font_simple`. The previously audited asset report is hash-linked. Original English SIMPLE metric height is 23; the existing SYSTEM-font candidate is not a substitute.
- All nine FES SCROLLY blocks specify leftmargin=80, rightmargin=135, linespacing=4, scrollspeed=10 and userinput=1. Attributes are applied as read, and textfile calls the loader immediately. The source places textfile last; preserve that order because margins/spacing affect parsing and rendering.
- Base row height is 20. Title style 0 uses scale 1.6, left alignment and black text. Label style 1 uses scale 1.0 and RGB (127,0,0). Body style 2 uses scale 1.0 and black text. Both inherit alpha 255 and shadow alpha/RGB 170/(34,34,34).
- Each stored row advances `20 × scale + 4`. Thus ordinary body/blank rows advance 24; title rows advance about 36. The nominal renderer rectangle is X=80..505 (425 wide), Y=0..20×scale. Glyph height and vertical advance are separate quantities.
- `0x1376F0` measures and positions glyphs but does not wrap words or shrink to fit. On overflow it uses left alignment and right-edge alpha suppression/fading (`0x137A2A..0x137A98`, multiplier `0x136470`). Long rows can lose visible content. Exact source-width metrics are retained per row; they are not Korean-layout or runtime proof.
- SCROLLY update uses row-y minus scroll position, creates text objects only in the inspected 0..480 vertical interval, and releases them outside it. Blank slots influence y/scroll range despite not creating glyph objects.
- User-input scrolling updates the position from available controller directions/analog input and scrollspeed, then clamps it to the computed min/max. The min initializes to 0; max is total row advance minus 480. The FES attributes named scrollposmin/max are accepted but are no-ops in the inspected handler. Do not rely on those attributes to repair capacity.
- Shao Ting source model: maximum payload 35 UTF-16 units, maximum summed horizontal metric 338.00 versus 425, total nominal extent 1104.00, derived max scroll 624.00. These are static calculations from original source assets.

## Adopted narrow control policy

- {hl f2 s1.6 r0.0 g0.0 b0.0 T0} / source T1,T2 declarations: `preserve`. Stateful style definition, not a disposable layout comment. Preserve exact source block and definition order.
- {t0}, {t1}, {t2}: `preserve`. Stateful restore with scope through subsequent rows until next change. Preserve source order and association with name/label/value runs.
- physical CRLF and blank rows: `preserve`. Known hard layout, retained for this first-biography baseline. A future reviewed wrap plan may use movable-layout only within the same styled semantic run, with row/width/count and scroll checks; not automatically authorized here.
- other markup, escapes, literal <prefix>, added braces, controls or surrogates: `None`. Outside adopted source grammar. Reject authoring until consumer-specific review; the game itself is not a validator.

## Remaining gates and limits

- Static file-only evidence is conditional on these original English resources being selected and resident. No UI, input, process, window, game or emulator observation was performed.
- No source asset, protected source JSON, translation, font, build or prior report was changed. This report does not make any text distribution eligible.
- The game stores physical rows, not paragraphs. Semantic prose may be reviewed as a grouped source run only while retaining each original row and explicit proposed target wrapping. No reflow was performed or authorized.
- The row parser has no checked per-row or row-count bounds in the bounded complete routine. Limit authored payload to 79 UTF-16 code units plus NUL and at most 512 emitted display rows. These are memory-safety bounds, not visual-fit guarantees.
- Only one brace block is recognized at the initial current pointer. It is not a generic inline rich-text parser. No NUL/EOF check inside markup scanning and no numeric-buffer, font-index or style-slot bounds check were found.
- Malformed-number, unknown-opcode, unsupported glyph, missing resource and allocation-failure behavior must not be treated as supported syntax. The source-only model intentionally rejects grammar beyond these nine original biographies.
- Text factory passes escape parsing enabled, so backslash actions/newline and the separate leading <0.n> scale syntax can be interpreted downstream. They do not occur in the inspected biography payloads and must not be introduced casually.
- Exact Korean wording, glyph coverage, glyph metrics, per-row target wrapping, visual readability, controller scrolling, end-of-text reachability and runtime appearance remain unverified.

## Verification

26 bounded instruction ranges decode in full; dispatch data tables are stored as data, not misrepresented as code. All nine original INF buffers match both protected row bytes and their exact group slices. Every FES textfile property is hash/offset verified. Source hashes are rechecked after analysis. Output writes are create-only and verified by readback.

Reproduce without altering existing output: `python -B workspace/scripts/analyze_character_bio_consumer_001.py --verify`.

Original XBE SHA-256: ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635

Protected long-text JSON SHA-256: d69e1fe98619208069358ccc2ac28f4526df8332c21780d7bade09e70d77478f
