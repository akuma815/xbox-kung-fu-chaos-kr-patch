# English texture residency: bounded static trace 001

## Useful result

The previous missing connection is substantially narrower. The actual current008 global_en.group contains global_en.txd as member 0, type 4. The group worker delivers member buffers to 0x1947A0; its type-4 branch calls TXD reader 0x1F54B0. That reader creates a dictionary through 0x1EFDD0, whose list insertion writes the SAME list head traversed by the shared HUD lookup, and inserts each successfully decoded texture through 0x1F0060. This is code/dataflow evidence, not an observed English load.

Two consequential corrections to earlier shorthand:

- 0x16C700 does not directly call 0x19E820 in the checked loop. It inlines the same algorithm, calling 0x1EFEB0 with callback 0x19E7F0 and using extension offset [0x393670].
- Container-registry append-tail / first-match precedence is NOT texture-dictionary precedence. Dictionary creation inserts at the HEAD; shared texture lookup searches that head first and stops at the first match. A later-created still-resident dictionary can therefore win for a shared texture name. No such competing dictionary was observed at runtime here.

The first unresolved transform edge is the indirect native decoder invoked at 0x1F558C through [0x393730]. Its callback binding and implementation were not established. The other decisive unresolved boundary is actual source/cache selection and successful completion before HUD initialization. This pass does not claim every static edge is closed or that further static analysis is impossible.

## Scope, identity and reproduction

Read only existing project evidence and game files. Wrote only this new directory. No GUI, input, emulator, process inspection, transfers, installation, patch, hook, archive/image edits or runtime execution. No whole-ISO rehash or broad asset inventory was repeated.

Start: existing movie_grade_native_plan_001 report/current008 binding; film/rank plan code; hud_graphics_consumer_context_001; graphics_text_consumer_routes_001 report and bounded evidence. The latter already established queue expansion and generic resource registration, but not the TXD dictionary connection. Its prior instruction listing was used only as a lead index, not complete code coverage.

- Original XBE freshly verified: ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635.
- Actual008 ISO: build/poc_integrated_1010_008/KungFuChaos_Integrated1010_Loading_Locked_HUD11_Dev_008.iso. Inherited independently verified SHA256: 91c008b970035fc2cedeb505d505b02d273c0603aac2d3b4a5c46d52c8c70b56. Independent008 report hash rechecked; whole ISO not rehashed.
- Fresh named-XDVDFS extraction default.xbe: 1cea620c68836001d3d193f41085fc6ba8186cd2cd7852a9ccf585b11442f4ce.
- Fresh named global_en.group: cbbbd6054a2cac3da9d3d396bdb0c78570c6059f4ef472d63eadfca9c85f80b8.
- Named global_en.txd at member offset4096, length3607720: 5a3a007d669833c0d3f7ae1dddb4fc6e546b48a24fe003703ec3a69a0c8723d6. Header type=4, initial reference field=0, same type in original source.

Run `python -B work/english_texture_residency_001/verify.py` from the project. It reconstructs evidence and compares frozen JSON without overwriting it, resolving actual008 named extents again. 28 bounded code slices and 8 data slices are byte-identical between immutable source and actual008. evidence.json includes complete raw bytes, per-slice hashes, VA/file mapping, source section map, native archive member headers and instruction lists. Capstone5.0.7, IA-32 little-endian x86/32 mode. This is bounded disassembly, not a complete call graph, full ISA semantic verification or proof of absence. No executable code was generated.

## 1. Locale and request generation

0x174AC0 starts with two platform-helper calls, storing the first result in ESI. Their operating-system meaning is not independently resolved here. The observed table at0x174DB8 maps ESI1/2/3/4 to en/ja/de/fr respectively. Other values take fallback. en/de/fr/ja and `%sglobal_%s.group` are exact source strings at0x2E4824..44. 0x174B57 stores the candidate pointer in [0x382240]. A filename check via0x1D5469 must not return -1 and the pointer must be nonzero; otherwise0x174B82 selects fallback [0x382234]. Fallback defaults to en, with a guarded ja branch (second platform helper returns2 and formatted file check succeeds). This is not proof of the user's selected language.

0x14880F supplies exact `global`, EAX=0 to0x1944F0. For names without `_online`/`_offline`, that builder iterates five exact formats at0x34F924: `%s_common.group`, `%s.level`, `%s_%s.group`, `%s_common.streams`, `%s_%s.streams`. It supplies [0x382240] as the locale argument, copies each generated filename into queue records at0x382480, stride0x54, increments count0x382478, and ORs flags with0x10 at record+4E. Special online/offline names instead use `%s.group`.

Thus `global_en.group` is a proven conditional request when [0x382240] points to en. global_de/fr/ja requests follow the same selector; there is no unconditional English selection. `_en` is not added by the HUD-name lookup.

## 2. Source/cache selection, loading and record readiness

0x14882F tail-jumps to0x174FB0. A nonempty queue causes thread creation using entry0x175260. Thread API imports and scheduling success remain runtime dependencies.

Worker0x175260 probes queue filenames through0x175C60. That function formats two paths and tests file availability. It sets record+48=size or -1 and returns a source-choice byte stored at record+50. It fills global path buffers0x382268/0x382370. The path literals and platform helpers affect cache/source choice; no assumption that the actual ISO is always the winning source is valid. 0x1759D0 opens0x382370; if record+50 is false, it also opens/initializes a cache destination. 0x175A70 performs bounded chunked reads and optional cache writes, advances IO offsets, checks completion/error results, and returns failure codes. These are static calls only; this investigation never opens the game's runtime cache or invokes those game functions.

For the normal group path,0x175522 reads the first0x800 bytes. Header+4 determines aligned metadata length. The worker allocates and reads that metadata, then relocates container+218/+224 relative pointers and each 0x1C-byte member's name/auxiliary pointer at0x1755E5..175642. It marks record+53 ready under synchronization. Namespace/container field+21C controls alternate treatment: value1 follows a stream-like branch that publishes sentinel -1; otherwise0x175790 walks members, allocates aligned member length(+0C), reads it using0x175A70, and publishes its buffer at member+10. No decompressor is established in this group-member read path. The read loop is sequential with explicit offset updates; it is not a filename hash lookup for each TXD. Exact on-disk member headers remain separately verified.

Main-side0x1750F0 scans queue records. It checks record+52 processed, record+53 ready, flags0x0C, optional0x10/nonzero container, and flag2 before conversion. It appends the loaded container to the resource registry once (record+51). For each0x1C member, a nonzero+10 buffer is required; sentinel -1 becomes null. It clears the buffer field, calls0x1947A0 with EAX=buffer and EBX=member, frees the temporary buffer, and advances record+4C member cursor. 0x175020 pumps this function while the worker is active and on successful completion.

Still not established: complete game-state callers that guarantee this pump succeeds and finishes before0x16C700 for every scene, actual archive bytes selected from cache, failure-route recovery, or ordering against other loads. Flags are reported numerically where no full symbolic contract was proven.

## 3. Member type4 to resident dictionary

0x1947A0 reads signed member+14, subtracts1, and indexes a seven-entry dispatch. Entry3 (type4) targets0x1947BC. Both original and actual008 named English TXD member carry type4.

The type4 branch opens a stream over the supplied buffer/length using0x1F4B80 with arguments3,1; finds chunk0x16 via0x1F4EB0; calls0x1F54B0; stores the returned dictionary at member+10; closes the stream; iterates the dictionary for size accounting through0x19E880; calls0x1F00E0(0); and increments member+16. These are actual instructions, not an inference from the .txd suffix. Stream helper internals and all plugin callbacks are not exhaustively proven here.

0x1F54B0 checks its struct chunk/version range0x31000..0x33002 and read length, creates a dictionary with0x1EFDD0, and loops over native chunks0x15. Native decode is indirect at0x1F558C through [0x393730]; both callback success and output pointer must be nonzero. A plugin-extension read0x1F6330 must succeed before0x1F0060(dictionary,texture). At loop completion dictionary extension parsing must succeed. Failure after creation iterates cleanup callback0x1F5490 and destroys the dictionary via0x1F0940, returning null. Some failures before creation return null directly. Native format/payload BC3 evidence from earlier plans does not resolve this callback's runtime binding or GPU allocation success.

0x1EFDD0 links dictionary+10 into the head of the circular list at `[0x37D804]+0x393680`, initializes dictionary+8's texture-list sentinel and runs plugin initialization. This is the exact list base used by0x1EFEB0. 0x1F0060 links texture+8 into dictionary+8, detaching a prior dictionary link if present and assigning texture+4=owner dictionary.

0x1F00E0 only writes the separate current-dictionary slot `[0x37D804]+0x393690`. Clearing it after conversion does NOT remove the dictionary from the global list or make it invisible to the HUD lookup. Conversely merely assigning current dictionary is not the activation prerequisite for this lookup: list membership is.

## 4. Lookup, precedence and consumer retention

0x1EFEB0 traverses head-forward and calls the supplied callback until it returns0. 0x19E7F0 calls0x1F00A0(dictionary,name), stores a found texture and returns0 on success. That helper traverses dictionary+8, compares texture+10 names through0x1EFD20, which folds ASCII lowercase to uppercase. This is a name comparison, unlike the container resource hash-only lookup. Dictionary insertion is head-first; texture insertion is also head-first. First matching resident dictionary wins on this path. This does not establish actual competing loads or actual English precedence.

0x19E820 initializes output slots to0, performs that search, and retrieves two handles from `texture->raster + [0x393670]`. The actual HUD banner initializer0x16C700 inlines that same search, reads all27 name pointers from0x2D8030..0x2D81E0, stores first handles at owner+D4 and second handles at owner+140, and increments their reference fields. It conditionally calls0x2BAC90 for a specific resource flag pattern before incrementing. Later draw binding/queue evidence remains the independently checked film/movie reports.

Important failure prerequisite: after an unsuccessful lookup,0x16C789 loads first handle and0x16C78C dereferences it without a null test. The second handle has a null guard. Therefore all required first handles being available before this loop is a concrete initialization requirement, not a harmless missing-texture fallback established by this code. This is a static risk, NOT a report of an observed crash.

## 5. Release and lifetime boundary

0x148840 requests release of global via0x194600. That release builder uses the current locale and same format table;0x1946A0 hashes the expanded group name and finds matching registered containers. For namespace0 it walks members backward and calls0x194930. Other namespaces skip this conversion-release loop before container removal. Type4 release dispatch targets0x194945: iterate dictionary callback0x1DCD00, destroy dictionary via0x1F0940, decrement member+16, and clear member+10.

0x1F0940 clears current-dictionary only if it equals the dictionary being destroyed, invokes texture cleanup0x1EFF60 and plugin teardown, unlinks dictionary+10/+14 from the global list, and frees it through an indirect allocator. This closes the list-removal edge. The full texture/GPU reference-release implementation, caller ordering against cached HUD handles and all destruction paths remain unresolved. The mere increment at HUD initialization is not proof of safe lifetime through every transition.

This release builder reads the current locale, rather than an independently captured load-time locale in the checked expansion. If locale were changed between load/release, selection correspondence would need verification; no actual mid-session change is claimed. A direct caller of0x148840 was found at0x177CF4 as a lead, but a complete state-transition/lifetime graph was not constructed.

## Exact remaining questions and next discriminating evidence

Static opportunity, if needed before runtime: resolve the installed callback at [0x393730] and its initialization, then verify how the Xbox native texture result obtains the two raster-extension handles. This would close the transform implementation gap, but would still not prove selected file/cache content or successful execution. Do not repeat English literal searches or entire archive inventories.

When runtime work is separately authorized, begin before global loading, on exact008, and capture a small joined sequence:

1. [0x382240] locale and the actual generated global queue record.
2. record+50 source choice, opened path0x382370 and the resulting member buffer identity, distinguishing ISO from a preexisting cache.
3. Type4 entry0x1947BC and decoder slot [0x393730], success output, dictionary pointer/list insertion, and actual texture name/raster handles.
4. Before0x16C736, verify all27 first handles resolve; record which dictionary supplied one representative edited English HUD texture and one unedited movie grade. Same static lookup class supports shared coverage, but all27 initialization prerequisites remain relevant.
5. Follow that dictionary and retained handles through release/reload transitions; observe which same-name dictionary wins and whether the handles remain valid. Only then assess on-screen output separately.

A state captured after this loading boundary cannot prove the actual008 archive was crossed. No runtime action, cache clearing, debugger hook or emulator launch is authorized or performed by this report. Current outcome: meaningful static edges established; English runtime selection, native callback implementation, load success/order and transition lifetime remain UNRESOLVED. No tool access denial.
