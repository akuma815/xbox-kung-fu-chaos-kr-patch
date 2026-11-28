# Source-only graphics consumer routes 001

## Bounded conclusions

1. isl_theend is not merely an unused-looking filename: the island controller creates and registers an object that resolves that exact texture name, retains the returned texture handles, binds them and has a conditional draw path. However, the object begins with a zero render parameter that skips drawing. No activating write was established in this bounded pass. Do not claim the title actually appears, is unreachable, or is safe to exclude.
2. All19 exact SkyTexture(sky_cubemap.dds) settings feed the same resource-name lookup. The whole known root inventory has exactly ONE matching name/hash: global_common.group member216. No per-level same-name DDS replacement exists in the176-container/6777-member inventory. Prefix-named sky maps are distinct keys, not automatic overrides.
3. Resource lookup returns the first eligible hash match in registry traversal order. The traced registration path appends containers to the tail, so this path gives earlier registered eligible containers precedence, not last-loaded replacement. Since the target hash is unique in the inventory, competing same-name precedence is not needed to choose this source under the static model. Actual residency and final display remain unobserved.

No game, original, artwork, prior population artifact, or pause record changed. No UI, emulator, input, installation, Korean drafting or game execution. Only new files in this analysis directory were added on resume; base.py, probe.py and text_instructions.json were preserved.

## Source identity and exact coverage

Default.xbe SHA256 ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635. Paused text_instructions.json SHA256432b8edc9576485465d0d6a47ff29f7f76a98ec7c367e81a78b0d27a717a827a rechecked before work. source_pins.json records all input file hashes/sizes. XBE addresses below are virtual addresses, not file offsets. Section mapping is in base.py and every saved disassembly slice includes a file offset, raw bytes and SHA256.

The immutable ISO member index has176 containers and6777 members. Reimplemented actual hash at0x194A20: h=129*h+signed_byte, modulo2^32, case-sensitive; every one of6777 calculated name hashes equals its stored header hash. sky_cubemap.dds hash=0x0180DE7C has exactly one stored/calculated match and no collision in this population. See sky_resolution_inventory.json.

Two source members were read again directly from ISO and matched their saved SHA256: global_common.group/sky_cubemap.dds, and island_common.group/island_common.txd. source_bindings.json contains complete indices, ISO offsets, sizes and hashes. Prior whole-ISO identity is unchanged; no fresh whole-ISO rehash is claimed.

## isl_theend: storage to conditional rendering

Pixel evidence was established in006: island_common TXD asset67 ordinal0, original256x128, reading THE END. The original-derived PNG remains work/graphics_text_population_006/decoded/067_000_isl_theend.png. No new visual interpretation was substituted.

- String file offset0x2FB7DC maps to VA0x30A45C.
- Island selection compares literal island at0x72683-0x72693, allocates a0x390-byte controller and invokes constructor0x689B0 at0x726AC. The controller vtable is0x305430; initialization slot+4 points to0x68BB0.
- Inside that initialization,0x68FCD allocates0x100 bytes and0x68FDF calls0x17340. Result is stored at island-controller+0x368 at0x68FF0, then registered with manager[0x38DA54] through0x1E100 at0x68FF6.
- Constructor0x17340 sets vtable0x30A434.0x17521 and0x17527 pass addresses object+F4 and+F0;0x1752D loads isl_theend and0x17532 calls0x19E820.
-0x19E820 zeroes output slots, uses callback0x19E7F0 via0x1EFEB0 to search resident texture dictionaries, and returns handles from a located texture extension. It does not load an arbitrary file itself.0x1EFEB0 stops iteration when callback returns0. Absence leaves null outputs. No independent observation of residency was made.
- Constructor retains references and creates a16-by17 vertex-grid/index setup.0x17503 initializes object+D0 to0, and D4/D8 likewise. Constructor also clears byte+DC.
- Vtable slot+0x10 targets render0x178B0. It first exits if byte+DC is nonzero. It then compares float+D0 with the constant at0x30A9C0 (0.0), executes fnstsw/test ah,0x44/jnp and exits for the initialized equal-zero state. This is NOT evidence for a simple greater-than-zero gate. Earlier conversational shorthand saying positive size was corrected; exact instructions are authoritative.
-0x17980-0x179B5 binds handles from+F0/+F4 through0x2B9FA0/0x2BA160, with state caches.0x17CA1 submits vertex stream state and0x17CB6 calls indexed draw0x2BCC40 with primitive argument6, index pointer+E4 and count+E8. These are static graphics submission paths, not an observed frame.
- Vtable finalizer0x17330 sets+DC=1. Vtable slot+4 is0x44750 (no-op), while slot+8 returns class10 via0x3F910. Registration0x1E100 obtains that class index and adds the object to the relevant manager list.

### Activation remainder

The island controller update/draw methods0x693E0,0x69440,0x695D0,0x69780 were inspected. They manipulate sequence timing, actors and fades, but this pass did not establish a write into the registered end object's+D0. The explicit controller+368 displacement occurs at construction storage; raw displacement candidate scan is preserved but cannot prove absence of aliases or computed accesses. Nearby controller+364/+36C/+370 fields must not be conflated with end-object+D0 without dataflow evidence.

Finite next question: identify a concrete pointer alias/write that changes end-object+D0 before render, or observe that object's parameter and dispatch on an authorized island ending run. Until then, construction/registration/binding/draw-capability is confirmed statically, activation/actual appearance is unresolved. Do not infer a main-game ending meaning from THE END. alone.

## SkyTexture: exact settings to registry and cube slot

- Parser0x71954 recognizes SkyTexture, reads its value and copies it into level record+58 at0x71985/0x71988. SpecularTexture analogously goes into+5C.
- Level load0x71FB0 reads current record via owner+18.0x71FC4 fetches SkyTexture(+58),0x71FC7 fetches SpecularTexture(+5C), pushes normalization filename and sky value, and calls0xC6270 at0x71FD0.
-0xC6270 loads specular into slot0, sky into slot1 and normalise_cubemap.dds into slot2. Sky invokes0xC5E50 at0xC62B2 with EDI=1.
-0xC5E50 calls0x194A60(name,0,0), retains returned resource and its+10 payload, and stores the wrapper at[0x3821A8+4*slot]. Thus sky goes to0x3821AC. No prefix insertion, level-name substitution or alternate-name fallback appears in this route.
- Resource loader conversion dispatch0x1947A0 reaches0x1948FD for DDS, invokes0xC5EB0, and stores its converted GPU resource at record+10. The source function explicitly recognizes DXT1/3/5,32-bit alpha and16-bit RGB565 headers and builds six faces. This independently reinforces the005 DDS storage contract; it does not add runtime coverage.
- Cleanup0xC62E0 onward releases cube wrappers and clears their cache slots. A later level load can select a different configured sky filename; that is a new selection, not evidence of rewriting the same named source member.

### Lookup and precedence

0x194A60 hashes the exact string, starts from manager[0x38D6B4]+8's next node, traverses forward, considers only containers whose+21C equals requested namespace0, and scans0x1C-byte records from+224. It compares the record's hash and immediately returns the first match. No raw filename comparison after hashing and no last-match overwrite occur in this routine.

Manager initialization0x17648F/0x176499/0x17649C establishes the circular sentinel. Register-loaded-container code0x175191 passes manager+4 to0x181FF0. That helper takes the prior tail from list+8, inserts the new node after that tail and updates the sentinel's previous link. Lookup begins at the head. Therefore this traced path is append-tail / first-head-match. This is registration precedence, not a guarantee about wall-clock IO completion order or every possible list mutation in the entire executable.

Global loading at0x14880F queues global through0x1944F0. Non-_online/_offline base names expand via table0x34F924: %s_common.group, %s.level, %s_%s.group, %s_common.streams, %s_%s.streams. This gives global_common.group as a requested candidate. Actual group residency at each sky load was not dynamically checked.

### All19 settings and competing filenames

sky_route_instances.json preserves the original levels.txt source and exact attribute offsets for all19 settings. All select the same hash; all resolve statically to the one global member if that namespace0 container is resident. They include styletest, multipayoff, stadium, stadium_deleted_scene, dinosaur closing/deleted, scifi_deleted_scene, adventure and its closing/deleted, forest and its closing/deleted, dojo and dojo_deleted_scene, warehouse and survival1/2/3.

Other files such as din_sky_cubemap.dds, isl_sky_cubemap.dds and kung_sky_cubemap.dds have different hashes and require their own selected names. They are not automatically preferred just because a corresponding level loads. The19-setting result is not permission to call the axis-labelled sky cube diagnostic-only or excluded. What remains is final residency, material/render use, camera visibility and any later selection overrides, not an observed duplicate source filename.

## Evidence artifacts and limits

23 bounded disassembly slices are in disassembly_evidence.json, with raw hashes and bytes. Some complete functions contain jump tables; data decoded by a linear disassembler is not treated as executable evidence. Report claims use instruction-aligned verified branches only. text_instructions.json is an initial search aid, not a complete CFG or proof of absence.

finalize_evidence.py reproduces source pins, raw slices, exact hash collision audit and source-member rehashes. It intentionally refuses to overwrite existing outputs; reproduce into an explicitly chosen fresh analysis copy rather than altering originals. It reads existing data and writes only the assigned analysis directory.

The task is complete as a bounded static route report. Remaining dynamic/state questions are explicit above. No localization scope exclusions, game changes or release-completion claims were made.
