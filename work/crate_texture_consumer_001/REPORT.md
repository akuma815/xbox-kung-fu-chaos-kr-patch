# Crate texture consumer 001: source-only result

## Result

The empty earlier DFF-reference lists did not mean the crate texture had no consumer. The earlier walker only collected standard RenderWare texture STRING chunks (type 2 beneath type 6); the game stores this texture binding in a custom material-extension chunk, 0x031E4B03 beneath MATERIAL (7) / EXTENSION (3). Population006 did not even search din_crate: its target set was isl_theend and four stadium diagnostics. Neither result establishes absence.

This pass connects exact stored din_crate bytes to twelve custom material records in two dinosaur models, and connects the ordinary model to four explicit entities in dinosaur's entity data. The executable's registered extension reader resolves those material names against the resident texture-dictionary list and retains the found texture. Actual source/cache choice, successful native decoding, live dictionary identity, final draw, selected mip and transition lifetime remain unresolved. No actual runtime was performed.

## Independent source identity

Read dinosaur.level header and dinosaur.txd directly from the immutable original ISO at the recorded extents, rather than trusting a decoded PNG or proposal filename. Header SHA256 matches 53dc26359595de138933d65720513c4cb2ef839c8e0dca5ac4fd01cb73b1e721. Member0 dinosaur.txd is ISO offset78069760, size4077856, SHA2567ecd49c6b45a8dbc30533aa7cfa3f41df439bd6fe0786d7d06891da12170ff9c. Its native struct at TXD offset733704, length21992 matches d4a8df705a225fd8fbd27fe59964413af5e8d501256e71ec60253c31b197fb29. All eight compressed mip payload hashes match proposal001 source_binding.json. Thus this report applies to the exact128x128 BC3 eight-mip source used by proposal002, not another crate label. No fresh whole-ISO hash is claimed.

The existing level_texture_inventory has one exact din_crate texture name. This is an inventory-scoped observation, not proof against differently cased, dynamically produced, or unenumerated names. The runtime comparator is ASCII case-insensitive. Current014 baseline0be0e23a3783a11c7baa636680d16bee37fe45bca0017ab57d5f5892b18be307 is inherited only; this analysis neither rehashed014 nor assumes its code/cache residency from original-XBE evidence.

## Newly inspected alternate boundary

Parsed the actual chunk tree including extension containers in all101 DFF members of dinosaur.level, not a repetition of the earlier entire-disc standard-texture scan. The custom payload begins with a16-bit version,20-byte material header, count-dependent auxiliary arrays, then for each texture a32-byte name,24-byte descriptor and count-dependent8-byte entries. These boundaries follow reader0x195110 and were checked to consume each nonempty extension exactly. A zero16-bit version is an empty extension. This is not a heuristic substring match.

- dinosaur.level member102 din_ent_crate_13.dff, ISO88266752, length1618: material extension offset1256, name offset1290, slot0 din_crate. Full path: CLUMP -> GEOMETRYLIST -> GEOMETRY -> MATERIALLIST -> MATERIAL -> EXTENSION ->0x031E4B03.
- member47 din_ent_explode_crate.dff, ISO84953088, length37042: eleven distinct material extensions at4972,8542,11488,13386,16844,19994,22944,26066,29088,31630,35568. Every one selects slot0 din_crate. Exact material/geometry ancestor offsets, source member hashes and payload bytes are in material_extensions.json.

No other din_crate custom material was found within this bounded101-DFF population. This is not a global no-other-consumers claim. The explode model has a static material consumer, but its instantiation/activation was not established merely from its filename; no gameplay breakability is asserted.

## Concrete scene/state target

extracted/disc/levels.txt explicitly defines Level(dinosaur), Group(dinosaur), Entity(din_entity.txt), Collision(din_collision.txt), Trigger(din_trigger.txt). This distinguishes the ordinary dinosaur level from separately configured dinosaur_closing_scene and dinosaur_deleted_scene. Source level entry includes StartPos(47.0 10.0 20.0); this is configuration, not a proposed state injection.

dinosaur.level member119 din_entity.txt (ISO89497600, length283751) defines four CAnimEntity instances using Dff(din_ent_crate_13): ent_crate_01_4, ent_crate_01_2, ent_crate_01_1, ent_crate_01_5. Their ParentEntity is the_raft; ParentFrame values are anim_crate_06, anim_crate_02, anim_crate_01 and anim_crate05 respectively. Each has HasAnimation(0), OnceOnly(0), EntAnimFlags {(0 6),(7.5 7)}. These numbers are preserved, not translated into claimed visible/hidden states or wall-clock seconds without the flag consumer. the_raft is CBezierEntity with Dff(din_the_raft), ParentEntity(SCENE), ParentFrame(chunk_10), animated path data. entity_blocks.json preserves exact byte spans and full relevant source blocks.

Therefore a later legitimate entry into the ordinary dinosaur level, starting before its loading boundary and observing the raft-attached crate entities, is a concrete observation target. No verified menu navigation, unlock prerequisite, exact camera-visible interval or visibility of the lettering is claimed. Do not substitute the closing/deleted scene or infer which button/action breaks a crate.

## Executable path: material stream to retained texture

Original default.xbe SHA256ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635. Addresses are VAs; disassembly_evidence.json includes file offsets, raw bytes, SHA256 and bounded instruction listings.

1.0x194E70 registers plugin ID0x031E4B03 through0x1DFF90, reserving4 bytes; extension offset is saved at[0x3865CC].0x194EA4..0x194EB8 registers stream callbacks with read callback0x1952D0, write0x195400 and size0x195510 through0x1DFFC0.
2. Reader0x1952D0 invokes0x195110 to consume the payload. For each nonempty texture name it calls0x1EFEB0 with callback0x19E7F0 at0x195376.0x19E7F0 calls0x1F00A0(dictionary,name). That routine traverses dictionary textures and compares texture+0x10 with0x1EFD20, folding ASCII lowercase to uppercase.
3.0x1EFEB0 walks the global resident-dictionary list rooted at[0x37D804]+0x393680 and stops on the first successful callback. This is not the container filename hash lookup. A material string alone does not force loading dinosaur.txd.
4. On success the extension reader writes the returned texture pointer into the slot at0x195384 and increments texture+0x54 at0x195388. It attaches the material descriptor at material+[0x3865CC]. For a nonempty name that fails lookup,0x1953DC frees the descriptor and returns0. Empty names instead get null slots. No successful-null fallback is inferred for din_crate.
5. Descriptor release0x195010 decrements its reference count and eventually invokes0x1EFF60 for retained textures. This establishes a retention/release mechanism, not validity across every actual scene transition.

## Dictionary loading/residency: established conditional route and limits

Freshly inspected generic conversion dispatch0x1947A0 uses member type4 for the0x1947BC branch, opens a memory stream, finds TXD chunk0x16, calls0x1F54B0, stores its result at member+0x10, then clears the separate current-dictionary selector via0x1F00E0(0). The dinosaur.txd member header is type4; DFF members are type1 and dispatch to clump reader0x1DDC60 at0x19484C. Thus there are concrete relevant conversion paths for both resource kinds.

Inherited same-original-XBE evidence from english_texture_residency_001/REPORT.md closes the generic reader/list boundary:0x1F54B0 creates a dictionary through0x1EFDD0 and inserts successful textures through0x1F0060; dictionary creation links it into the same global list searched above. Clearing current dictionary does not unlink it. Dictionary insertion is head-first and lookup first-match, unlike container-registry append-tail semantics. Its native decoder callback[0x393730] at0x1F558C remains an unresolved implementation edge in that prior trace. This report does not falsely reuse that report's actual008 runtime or artifact coverage as014 coverage.

Inherited graphics_text_consumer_routes_001 and english_texture_residency_001 establish generic queue builder0x1944F0 expands a normal base name into %s_common.group, %s.level, locale group and streams. Group(dinosaur) plus this generic mechanism identifies dinosaur.level as a conditional load candidate, but this pass does not prove the exact level-selector callsite passes dinosaur at runtime, or every ordering/success condition. The group worker has source/cache selection; membership in the ISO is not proof that those bytes win over cached data. Dictionary must be decoded/list-resident before the custom material callback attempts din_crate. Actual matching dictionary and successful callback must be observed or further proven.

## Later runtime could prove

Only when separately authorized, begin before the dinosaur load on one exact artifact and join: selected level/group -> actual opened source/cache and member buffer identity -> TXD native callback success and dictionary insertion -> material callback slot selecting that exact dictionary's din_crate -> retained texture used by the raft crate render -> real frame/camera and mip selection. Observe reload/leave/re-enter lifetime separately. Source-matched bytes in memory plus an on-screen label are stronger together than either alone. A save state after load cannot prove that current014 crossed the boundary. No runtime is requested or performed here.

No wording, clean plate, mip data, native structure, container, ISO, original/live HDD, EEPROM, title video, UI, input, emulator or uploaded file was changed. Writes are only in this new directory. Proposal001/002 and selected inputs were hashed before/after unchanged. The report supplies a bounded static consumer route, not artwork adoption, native integration, final GPU submission proof or release eligibility.

## Artifacts

trace.py reproduces fresh source slices,101-DFF alternate-boundary parse, entity spans, executable slices and selected-input before/after hashes. It writes only this directory. source_identity.json, material_extensions.json, member_pins.json, entity_blocks.json and disassembly_evidence.json are the main evidence. Frozen prior artifacts remain untouched.
