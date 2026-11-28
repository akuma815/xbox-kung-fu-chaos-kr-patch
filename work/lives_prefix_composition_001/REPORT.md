# Lives prefix composition: source decision evidence

## Decision

UNSELECTED and BLOCKED FOR IMPLEMENTATION over the currently established source domain. No XBE, resource, image, ISO, translation ledger, prior evidence, UI, process, emulator, save or input was changed. This packet does not select or draft Korean wording. The word-art proposal supplied by the parent is a separate future decision, not an asset in this packet.

A four-byte order change is structurally possible, and works in the finite 2..99 model, but it is not yet supported as a safe global change: there are TWO consumers of the shared format, and neither gives a complete proof that the integer actually formatted always fits eight graphic tokens. This is a pre-existing source risk, not proof that reorder causes a new ordinary-play failure. Reordering does not increase token count, but existing possible out-of-bounds sprite writes prevent claiming safe behavior over that unconstrained domain. Stop before implementation; no wider hook is proposed.

## Exact candidate write boundary

Original XBE SHA-256: ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635.

VA [0x2DCA78,0x2DCA7C), file [0x2CDDF8,0x2CDDFC): expected 25 64 6C 00, candidate 6C 25 64 00. Both are exactly four bytes. The three non-NUL bytes would change; the final NUL remains at VA0x2DCA7B. No preceding or following padding is authorized. VA0x2DCA7C starts a separate string and has its own reference. The candidate is metadata only; the checker cannot write an XBE.

## Reference scope and two callers

The checker scans every original-XBE byte offset for all exact 32-bit little-endian addresses of the source string and each suffix, including the NUL. It distinguishes physical storage offsets from target VAs. Both whole-format hits are instruction immediates, decoded from established function entry paths:

- push at 0x196B86, immediate storage VA0x196B87 / file0x186B87.
- push at 0x1985AF, immediate storage VA0x1985B0 / file0x1885B0.

No other absolute pointer or absolute table entry to the format was found, and no exact absolute suffix pointers to 0x2DCA79..7B were found. The 47-record graphic alphabet is independently reconstructed in the packet: it maps byte l to hud_lives rather than pointing to this format string. This finite audit is not proof against computed addresses, encoded/relative references, runtime-generated strings, or other executables. No zero-reference whole-program claim is made.

The sibling L source at0x2DCA74 has two instruction-immediate references at0x196BA5 and0x198595. Its two NUL/padding successor bytes and the four-byte format are not a single writable slot.

## Actual numeric conditions and formatting

Caller A, 0x196B20 onward:
- A virtual game-state gate can suppress the route. The shared value *(actor+0x1534) must be nonzero by unsigned comparison, and an actor+0x11E0 floating comparison must pass. Both actor+0x158C and shared value are then decremented.
- It reloads the shared value and uses unsigned comparison against1: >1 formats that shared value; ==1 selects L; ==0 has no lives popup. There is no100 cap here.
- The forwarding function0x196150 suppresses the popup in mode4; otherwise it calls0x17E3C0.

Caller B, 0x198500 onward:
- Initial game-state and actor flags can suppress it. Earlier mode/player guards can skip the decrement; otherwise both fields are decremented.
- It tests actor+0x158C with signed branches. Exactly1 selects L unless mode4; <=0 and >=100 skip this numeric popup; signed2..99 reaches the formatter.
- Crucially, the value passed to %d is reloaded from *(actor+0x1534), NOT the actor+0x158C field tested above. Equality or a finite bound for the formatted field has not been established by this scoped trace.

0x208428 is a sprintf-like wrapper with destination, format and varargs, an effectively unbounded output count (0x7FFFFFFF), and a trailing NUL. The formatter0x20B08B parses %d as a signed 32-bit decimal integer without specified width, precision, padding or grouping. Source conversion branches at0x20B3B8/B3BC establish signed flag/base10;0x20B603..B645 reads a four-byte argument and handles sign. Reordering literal l around the unchanged %d leaves its argument and decimal digits unchanged. There is no space token in either format.

Full int32 can produce up to eleven decimal/sign bytes; l adds one, NUL adds one: maximum13 bytes. The 0x196B20 frame gives the formatting destination128 bytes of allocated local space to frame end; the0x198500 destination has16. These are source stack extents, not recovered C declarations. They suffice for this particular int32 output but do not limit the graphic consumer.

## Graphic consumer capacity and order

The popup constructor0xB0440 creates four popup slots, each with two graphic strings. Each receives EAX=8 and ECX=1 at calls0xB0477/0xB0488. The factory0x16FB10 allocates eight sprites and stores capacity8 and alignment1. The pool0x17E3C0 and splitter0x17D8B0 select the same structures. A string without LF clears the first line and puts its complete contents on the second line. The split temporary has16 local bytes, enough for the13-byte int32 case.

0x16FBD0 iterates every input byte until NUL; it searches the47 records in source order and binds the FIRST matching record. It has no pre-write capacity guard: the comparison to capacity is only after the input loop, for clearing unused sprites. Therefore >8 tokens are not safe. A missing token also reaches a null record dereference, rather than a supported fallback. This candidate uses only established l, decimal digits and possibly minus; none is shadowed. l is row15, L row16, digits rows0..9, minus row11. L remains a distinct one-token LAST LIFE graphic.

For positive integers the eight-token limit permits at most seven digits (through9,999,999). For negative values it permits at most six digits plus minus (through-999,999). These are mechanical representation bounds, NOT observed life ranges or proposed gameplay limits. Examples10,000,000 and-1,000,000 need9 tokens; INT_MIN needs12. Caller A's unsigned >1 accepts bit patterns whose signed %d interpretation is negative. Caller B's separate guarded field does not exclude them from its formatted argument.

## Width, centering and appearance

Existing digit and minus records are width1/height1; l is width4/height1; L is width8/height1. 0x16FBD0 sums widths. The draw routine uses scale*width*0.8 for horizontal advance; alignment1 subtracts half the total advance using0.5 before positioning the sprites. Reordering the same records preserves total width and the centered starting extent. The label moves to the first position and the decimal digit sequence stays in its original internal order.

Thus all98 finite values2..99 can mechanically display the l word graphic BEFORE the number, with the same two or three tokens and same total width as before, and without a new glyph or space. This is not proof of typographically acceptable spacing: horizontal advance is0.8 times sprite width, so adjacent sprite rectangles can overlap. The renderer submits sprites in reverse order after assigning positions; moving the label changes which overlapping graphic is drawn last. Transparent margins, pixel ink, overlap, background contrast, animation and clipping need real visual review. No automatic blank gap is supplied by the proposed format. A future localized word asset must fit its adopted protected-pixel/container policy and be checked in both caller routes. The unchanged English asset alone would display the English label before the digits, not Korean.

## Tests, limits and required correction to earlier summaries

154 deterministic source-model cases include all0..100, all98 values2..99, decimal boundaries, signs and INT_MIN/MAX. Twenty signed-int32 decimal-width classes exhaustively partition token-length behavior without pretending to execute all2^32 values or the game. Both formats have equal byte count, equal total source width, identical digit sequence and the same capacity result in every modeled case. Output JSON contains every test and gap-free byte-bound disassembly of the scoped regions. The checker does not execute the game or its formatter; its decimal model is grounded in the retained formatter trace.

Correct the following prior scope statements in future prose, without rewriting frozen artifacts:
1. hud_graphics_consumer_context_001/REPORT.md section1 states that the numeric path supplies L for1 and %dl for greater values below100. Restrict that statement to the actor-field branch at0x19857F and explicitly separate its formatted shared value.
2. The same paragraph/next-trace description does not inventory the additional direct format caller0x196B86. Include it in any shared-format write impact scope.
3. Any proposed claim that2..99 exhausts the %dl domain, or that the actor gate bounds the actual %d argument, is unsupported. Preserve the finite2..99 result only as a conditional/model result.
4. Existing context.json format identity,47-token table, and first-match claims remain valid; this packet adds actual capacity, second consumer and domain limits rather than changing those frozen facts.

Before selection, establish legitimate runtime/shared-field bounds and field relationships for both routes, or obtain an explicit human scope decision backed by sufficient evidence. Even a bounded candidate would still require asset review, normal-play visibility in both routes, one/two-digit transitions, LAST LIFE transition, popup overlap/clearing and unchanged-consumer regression checks. Static source reachability is not proof of texture-container lifecycle, GPU output or user-visible quality. No runtime testing was requested or performed here.

## Reproduce

From project root: python -B work/lives_prefix_composition_001/check_source.py --verify

This reads original files, rechecks the fixed XBE hash, retains hashes of inherited context/report and original global_en.txd, rebuilds the entire deterministic evidence object, and compares it byte-for-byte with evidence.json. --verify writes nothing. The original TXD hash remains07b06f2876aa6841adcbc7c6dca2e8a4d0fd49870b3385ba1590d8cf414fb194. The only created files are in this new analysis directory.
