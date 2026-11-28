# Entry audit: bounded result

The producer's relevant compiler-indirect entry is now resolved. The complete two-window reference gate is NOT closed: the fresh draw-window scan finds one unclassified absolute-word candidate in DSOUND at VA 0x265984. This is not evidence of an actual branch, but must be classified before claiming reference completeness.

## Inputs and scope

Read immutable extracted/disc/default.xbe and only the catalogued default.xbe extent in current011. Source SHA256 ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635; current011 XBE SHA256 1cea620c68836001d3d193f41085fc6ba8186cd2cd7852a9ccf585b11442f4ce. Both affected windows, enclosing producer/draw functions, concrete dispatch/constructor and table slot are byte-identical. Evidence records exact bytes. No XBE, ISO, atlas, previous report, runtime or UI was changed.

## Producer window [198B03,198B69)

Whole-file unaligned absolute-u32 scan: no candidates. Every byte position in every file-backed executable section scanned for E8/E9, 0F80..8F, EB/70..7F/E0..E3 relative encodings: sole candidate 198AEC 7C24 ->198B12. Gap-free enclosing function decoding establishes that 198AEC belongs to 198AEB MOV EDI,[ESP+14] (8B7C2414); it is not a branch on the compiler-established entry path. The next valid instruction after MOV ESI,[EDI+C08] at198AFD is the replacement start.

Constructor198290 calls195750 then installs [ESI]=2DBD60 at1982A3 (C70660BD2D00). Vtable slot +54 at2DBDB4 contains198AD0. The actual award call atA917C..A9188 loads ECX=[38DA68], EDX=[ECX], pushes actor EAX and CALLs [EDX+54] atA9185. Thus the relevant virtual dispatch selects function start198AD0, not an interior replacement address. A direct constructor call exists at161D9C. The matching ret4 contract is visible in producer.

The producer's enclosing function has no computed JMP or switch. Its indirect CALLs are scene-vtable call before the region and the two replaced sprite setters; their normal return addresses lie in source code that is itself being deliberately replaced. Retired return sites are not independent compiler entries. Ordinary absolute switch/function tables cannot target this window without being in the absolute-u32 candidate set. No actual unresolved branch into this producer interval was found. Derived arbitrary pointers, corrupted returns or generated code are outside this supported compiler-state argument, not claimed disproved.

## Draw window [131325,13132A)

Original instruction is A110DA3800 (MOV EAX,[38DA10]); no raw relative candidate enters this interval. Draw131200 has concrete direct caller B26E7 after EAX=[EDI+C08]. Its enclosing function contains no computed JMP or switch, and its ordinary source path reaches hook via fallthrough. The producer-style compiler-indirect concern does not arise locally here.

Fresh whole-file absolute-u32 scan has ONE candidate: bytes at VA265984 equal25131300 ->00131325, exactly hook start. This address maps to DSOUND section [24E580,26C26C), not the game .text function or vtable storage. Nearby bytes are dense byte-valued data:

    0D0A080B0C080515545D36C5994A4A27A5002695A51A2298B2A20E98A383018E9214303025131300072A353229262621201B171E201E1E1C140D0D0F0E0B0A0D0B07080B09050316565E30C8974C4A26

It looks like audio coefficients rather than an address table, but section naming and appearance do not establish its consumer. Naive disassembly gives incoherent far data/address operations and is not a valid code-boundary proof. A bounded raw scan for pointers in265000..266000 yields candidates atA4E9D->265C24,1D55B8->2654E8,2B6283->265C40; these are not independently established code references or a schema. No validated CALL/JMP using265984 was found. The candidate remains DATA-REFERENCE UNCLASSIFIED, not an observed computed-branch counterexample.

## Decision

Producer supported entry classification is materially stronger than the earlier report. No actual unresolved local computed branch was found in either enclosing function. However the draw absolute-word candidate is not waived. A supported-state complete gate requires positively classifying that DSOUND data population/consumer, or showing its existing exact-start entry satisfies the wrapper's ESI-owner and ECX-geometry contract. This bounded review stops at that concrete obligation, rather than treating arbitrary corruption as a blocker or claiming a formal all-indirect-address proof. A fitting code layout remains only a development candidate.

No action was denied or uncertain. Blocker is incomplete data-reference classification, not permission or byte budget. audit.py and evidence.json reproduce scans and exact slices; inspection.txt is the earlier verbose trace (script also includes later DSOUND inspection additions, whose console output is reflected here).

### Final bounded classification follow-up

Expanded only the immediately preceding 0x1984-byte target neighborhood [264000,265984): four raw u32 targets were found,2642E8 from721E9;26466B from header offset5D2;264EE8 from17847D;2654E8 from1D55B8. None is an established DSOUND consumer, and no pointer specifically to265984 was found. A schema-free scan cannot infer the table's actual base/stride or whether numeric values are addresses. This extra bounded pass did not close classification. Do not confuse the exact-start target with an interior entry: an actual call/jump there would still need to satisfy original draw's live ESI/ECX contract, and a code-byte reader would need its read effect preserved. No such actual consumer has been demonstrated. Stop without a broader DSOUND reverse-engineering search.
