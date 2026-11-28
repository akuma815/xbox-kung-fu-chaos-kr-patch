# Four unresolved label routes 001

## Outcome

No font route is promoted. All four labels retain unknown consumer/style/font status. Current audit018 remains 1,010 known and 22 unknown; this report does not edit the audit, catalog017, resource006, or any prior artifact. It supplies a discriminating hash/lookup investigation rather than another exact-string search.

- IDS_TRAIN_WOOD_SUB: hash 0xC3674C1E. Storage and the shared hash contract are verified, but no producer of this generic key is joined. The inherited WOOD1/WOOD2 integer formats cannot create it. Do not borrow their SIMPLE HUD style.
- IDS_ACTION_TITLE: hash 0x94A867DE. Storage/hash verified; no heading-specific argument to factory 0x137FD0 or another text constructor is established. Individual action labels and controller icons do not establish this heading's style.
- IDS_INSTRUCT_TITLE: hash 0x96B99D1C. Storage/hash verified; no heading-specific producer/constructor/style edge is established. Instruction body selection does not establish the title.
- IDS_C_RESULTS_LIFE_STAR: hash 0x7D8C7BAB. Storage/hash verified; the rechecked closing-result constructor/replacement ranges describe stars and life-delta labels, not a joined request for this caption. No neighboring result font is assigned.

These conclusions do not label any record globally unused, obsolete, or safe to omit.

## New machine-code result

The actual runtime hash is H = (129 * H + signed_byte) mod 2^32, initially zero. The ASCII source keys here contain no negative byte. This is not a guessed CRC or a source-row ordinal.

- Loader 0x1366A0 opens literal strings.inf at 0x2EF854. At 0x136823 it copies each UTF-16 key's low bytes into a temporary narrow buffer. Its 0x136850..0x13685E loop hashes those bytes with signed extension and multiplier 0x81.
- At 0x136874 the hash is stored at map + index*8; 0x1368AC stores the UTF-16 value pointer at +4. Sort 0x136940 orders the 8-byte pairs using unsigned comparisons. These are created at load time, not a demonstrated precompiled numeric localization-ID table.
- Resolver 0x136A20 takes a narrow key, calls hash function 0x1369E0 at 0x136A2F and binary-searches those pairs. It compares only the hash, not a retained key string. On equality, 0x136AD8 returns pair+4. Thus a collision would be a relevant alternate explanation, but each of the four target hashes is unique among all 1,115 original English keys.
- None of the four numeric hash values occurs as a raw little-endian dword anywhere in the original XBE, including unaligned offsets. This excludes that particular stored-immediate/table representation in this XBE, not hashes computed at runtime, split values, external data or other lookup code.
- Factory 0x137FD0 supplies the key to the resolver through manager+0x68 at 0x137FDD. It independently selects a style by supplied index at 0x137FE8, then invokes constructor 0x136AF0 at 0x138008. Recovering a hash or finding a source row cannot supply this missing style argument.

## Bounded caller census

A bytewise E8/E9 relative-target census across every file-backed executable XBE section found one candidate for hash 0x1369E0 (0x136A2F) and 14 for resolver 0x136A20. Every candidate is a call and has exact bytes and coordinates recorded; the immediate argument slices decode without gaps. This is a census of relative encodings, not a complete control-flow or whole-program caller proof. Indirect transfers, interior entries, dynamically loaded/generated code and alternate lookup implementations remain outside it.

The 14 resolver calls are:

- 0x137FDD: generic key-text factory, upstream key/style not globally enumerated.
- 0x13A68D: IDS_FINAL_CUT_SEPERATOR.
- 0x13A6E6: key from table 0x35DE88 using selected state. The bounded slice proves table-derived input, not every reachable state/table row.
- 0x14581A and 0x15233A: IDS_PERCENTAGE.
- 0x145859 and 0x152387: IDS_UNLOCKED.
- 0x15316C: IDS_MUSIC_KUNG_FU_CHAOS.
- 0x15AED8 and 0x15AF12: key pointers from [esi-8] and [esi]. These immediate slices do not establish all upstream table contents or writer aliases and are not promoted as routes to the four targets.
- 0x16FFF1: queued key in esi. It tests resolved text emptiness and retains the narrow key in object+0x14, not a numeric ID. The inherited specific wooden-man producers remain separate from the unknown generic producer.
- 0x1C142C: IDS_FRACTION_SEPERATOR.
- 0x1C14F3: IDS_TIME_SEPERATOR.
- 0x1C15CC: IDS_STARS_OUT_OF, explicitly a distinct source key from IDS_C_RESULTS_LIFE_STAR.

The literal arguments positively distinguish nine call sites from the four targets. The remaining five are generic/table inputs, not closed against every upstream producer. This bound is important: a lack of hash literals cannot close a runtime string route.

## Evidence and verification

The new evidence.json pins original XBE ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635, catalog017 85298eac111c6227e3f2066fbfb5e56ac615aacf2efd721006f47755bee70ec8, and audit018 a611d7885dbe05aad607f2c9c3c1d152ee4cc8a672c5ddacfb8d068fab593f55. It records exact original INF line offsets/raw bytes, 14 new gap-free bounded instruction ranges, 36 inherited training/results instruction ranges rechecked against the XBE, literal bytes, section coordinates and call candidates. Prior 500-file literal results are inherited with their original domain, not represented as a new or broader scan.

analyze.py --check reproduces the evidence without writing. verify.py uses a separately implemented XBE section mapping and polynomial expansion, compares all captured source/code bytes, checks hand-selected hash/resolver instruction anchors, verifies call targets and rejects wrong-multiplier/changed-instruction fixtures. Both pass. This is an independently implemented bytecheck, not a second human/agent review or runtime validation.

Only NEW work/unresolved_label_routes_001 was written. All read inputs were rehashed unchanged. No game, emulator, GUI, input, process control, font build, Korean prose or prior artifact was changed. The source INF/XBE are extracted immutable inputs; this pass did not rehash the full disc image or independently re-extract its extents.

## Next useful boundary

A complete static next step would need a bounded upstream producer proof at the generic factory/queue or table-key sites, including construction/mutation of the actual key and its supplied style. Generic factory calls are not all closed in this pass. If runtime inspection is later permitted, observe actual key strings and caller/style at 0x137FD0, plus 0x16FFE0 for training, through returned text-object layout/draw. A negative observation remains specific to its selected artifact/path/state. Runtime work is not authorized or started here.
