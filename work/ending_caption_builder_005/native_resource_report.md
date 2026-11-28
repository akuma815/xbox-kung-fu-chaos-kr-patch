# Native resource and layout audit for ending caption 005

## Result

The actual017 executable confirms the native texture ownership ABI and the specialized object's immediate layout consumers, but it does not yet justify installing or displaying the host builder. A newly identified integration hazard is that the layout return value is **not a success boolean**. A second boundary is x87 exception handling inside the rounding helper, even with finite input. No game code was executed or emitted.

Evidence: native_resource_evidence.json contains 26 fully decoded bounded ranges, direct in-range branch-boundary checks, exact range hashes and instruction listings. Every range matches both extracted original and the XBE read from the actual selected017 image. Actual017 XBE SHA256: 1cea620c68836001d3d193f41085fc6ba8186cd2cd7852a9ccf585b11442f4ce. Original XBE SHA256: ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635. This uses the existing XBE extent at image offset 91,541,504, not a fresh disc traversal or full ISO rehash. The retained source image and executable were read-only.

## Resource contracts actually established

1. ABC lookup 0x194A60 takes name, group and optional owner-output pointer on the stack, returns the descriptor in EAX and uses caller stack cleanup. The descriptor is a 0x1C-byte record; payload is at descriptor+0x10. The lookup itself and hash helper do not acquire. Passing an owner-output pointer can identify the containing loaded group, but does not retain that group. A valid resource manager/list and stable loaded group must already exist.
2. Texture lookup 0x19E820 takes EAX=name, ESI=primary-output, EDI=secondary-output and no stack arguments. Its bounded lookup chain does not add a reference. A returned pointer is borrowed until acquisition under a stable owner boundary.
3. Texture acquisition 0x2BAC90 takes one stack pointer and RET 4. It increments the resource's packed DWORD header, returning the low16 reference count in EAX. If the prior low16 count is zero and type bits 0x70000 equal 0x50000, it may recursively acquire parent+0x14. There is no native overflow guard: a count of 65535 can carry into header flags.
4. Release 0x2BACD0 takes one stack pointer and RET 4. When count is greater than one, it decrements the packed DWORD. At the last reference it may recursively release the parent and call destruction 0x2BABA0, depending on flag bits 0x780000. The destruction path is not audited here. Thus the narrow candidate may avoid parent/destruction branches only if acquisition starts at count 1..65534 and an independently stable external owner keeps at least one reference through our release. A Python counter staying above one is not proof of that external lifetime.
5. Sprite resource replacement 0x38950 takes sprite and name as two stack arguments, RET 8. It releases old primary/secondary first, then performs lookup and direct increments. It is not an atomic, fail-closed transaction suitable for substituting blindly for the host Resource class. With flags 0x147 the optional UV-rescale branch (bit 0x800) is skipped. The one-owner/ten-borrower arena remains a specialized contract, not native sprite ownership equivalence.
6. ABC constructor acquisition is WORD descriptor+0x16 at 0x136C1D. The inspected text destructor, child traversal and glyph destructor do not establish a matching ABC decrement. Another object at 0x26420 decrements its retained descriptor+0x16 at 0x26447; that demonstrates real accounting, not permission to borrow that object's teardown. It neither proves that the group unload honors this count nor establishes an independently safe caption release. No guessed decrement or saved-count restoration is proposed.

These contracts keep secondary textures unsupported and require distinct, validated descriptor/payload/texture storage. They do not justify accepting arbitrary aliases or changing shared resources. Resource identities and counts must be read at a proved owner phase; disk atlas hashes do not prove live residency.

## Layout ABI and read/write consumers

0x1375E0 reads text from stack argument one, ECX=rectangle, EAX=optional width output and EDX=optional height output. It forwards stack argument two to 0x1376F0, then returns with RET 8. That auxiliary argument has not been assigned a semantic meaning here and must be established from actual call sites before an adapter is implemented. ESI/EDI and, on the nonempty path, EBX/EBP are explicitly saved. EAX/ECX/EDX, flags and x87 state must not be assumed preserved.

For at least one node, it copies rectangle into text+0x3C and +0x4C, calls 0x1376F0, and writes text+0x38=1 at 0x13764B. Layout returns AL from a local overflow flag at 0x137AC1. A fitting layout therefore normally returns zero while becoming visible; the zero-node early return also returns zero while remaining hidden. Native code must not interpret AL as success/failure or reproduce the host fixture's boolean semantics. A future candidate should separately validate the expected five-node graph, finite geometry, rectangle fit, intended visibility and supported overflow result before publication. It must not publish from inside native layout merely because the visibility byte was set.

For the five plain UTF-16 code units:
- 0x137330 reads the literal, list nodes, glyph+0xF4 height, glyph+0x108 ABC record and record+0x10/+0x14 advance components, with text+0x60 scale and text+0x28 line spacing. 0x1374E0 returns false immediately when text+0x3A is one, so control-sequence interpretation is bypassed.
- 0x1376F0 reads alignment at text+0x1C/+0x20, rectangles and scale, and computes x87 positions. It writes glyph+0x10C/+0x110 and calls 0x136400.
- 0x136400 writes position XYZ into foreground geometry through glyph+0x54 and shadow geometry through glyph+0xCC, adding the source shadow offset constant to the shadow X/Y. Those pointers are therefore writable consumer dependencies, not merely constructor decoration.
- Wonk at text+0x24 must remain locally zero. Otherwise 0x137913..0x137998 updates shared RNG 0x34668C. The zero branch skips those RNG stores. Shared styles are not changed.
- Overflow can call 0x136470 and its virtual color setters. The narrow candidate should reject overflow before use, but proving it unreachable requires actual x87 layout or a valid equivalence argument, not Python float checks alone.

### Newly exposed rounding boundary

Centered alignment calls 0x2088C8, which reads the configured control value at 0x345530 (source DWORD 0x173F), saves/replaces x87 control through 0x20C432, and calls FRNDINT helper 0x20C2CD for finite inputs. It compares the rounded result to the input. When they differ and the original precision-mask bit 0x20 is clear, it can enter exception handling 0x20C22D. Nonfinite branches can invoke 0x20C30A/0x20C1DA. Those exception callees are not audited here. Thus finite rectangles alone do not establish an allocation-free, side-effect-free layout call; caller x87 mask/control and exceptional routes remain part of the ABI proof. No host F32 calculation is claimed equivalent to x87 execution.

## Queue consumption and teardown

0x137030 with alpha 1.0 skips scale/re-layout paths and appends shadow+foreground pointers from each glyph. Capacity is not checked natively. The previous003 late-append-before-index1-drain proposal remains preferable to early HUD submission: validate the five-node graph and ten free slots, preserve the original prefix, then call original drain exactly once on every path. 0x3A420 snapshots the count, invokes draw methods, and clears the count after drawing.

That count reset proves CPU queue traversal completed for the inspected call, not global thread synchronization, absence of another pointer owner, or GPU resource retirement. Do not use the host drain_done_fixture as a proved destruction callback. Font/group lifetime, scene teardown ordering, outstanding GPU use and owner-epoch event capture remain adoption gates. Native text/glyph/sprite destructors must never be called on arena interiors.

## Smallest next step and decision criteria

The next useful implementation step is a **non-publishing native-layout adapter specification and CPU test fixture**, still outside the game and with no executable/ISO writes. First audit real 0x1375E0 call sites to resolve stack argument two and caller x87 controls; close or explicitly reject overflow and exception routes. Separately trace the loaded group's teardown and descriptor reference consumers to establish the ABC owner's lifetime. These are narrower, discriminating questions than more equivalent host counter tests.

The fixture should execute the actual pinned layout bytes under a supported complete IA-32/x87 execution engine, with the exact005 arena, pinned real ABC records, guard pages/canaries and instrumented writes/calls. Compare the predeclared write set (text rectangles/visibility, glyph offsets and geometry positions), keep the object unpublished, and reject any allocation, resource mutation, RNG write, unexpected indirect call, out-of-arena write, nonfinite output or unbalanced stack/x87 state. A successful host-native-byte fixture would prove this constrained CPU/data contract, not loader compatibility, live resources, gameplay timing or on-screen pixels. No adequate emulator is claimed installed and no installation is requested or attempted here.

Pass permits independent review of a tiny guarded adapter and placement plan, still without an ISO. Failure identifies the offending field/ABI/side effect and blocks integration. Unresolved execution tooling or owner lifetime leaves visibility disabled. An eventual game diagnostic needs a separately reviewed exact write plan, loader/storage proof and actual runtime validation. This report is not authorization for those actions.

No UI, input, speakers, xemu, save HDD, EEPROM, settings, installations or uploads were accessed. No previous package was modified. No action was denied or has an uncertain outcome.
