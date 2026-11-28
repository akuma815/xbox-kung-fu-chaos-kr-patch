# Sprite-only diagnostic: bounded native consumer decision

## Result

A fixed sprite-only payload is the smaller useful native diagnostic. The inspected application-layer consumer chain does not require a text object, glyph wrapper, linked list, ABC descriptor, ABC table, setter or native layout. A 64-byte owner plus ten full 0x78-byte sprites and ten 0x68-byte geometry blocks totals **2304 bytes**. The parent has now built its offline relocatable template. This remains a bounded data payload, not generated native code or an installed patch.

Use the pinned five records only at build time to derive dimensions and UVs. Supply an explicitly authored fixed anchor and positions for the neutral diagnostic. Do not claim these coordinates reproduce native centered layout or are suitable for general subtitles. No runtime font lookup remains reachable through the proposed diagnostic entry points, so the six-record runtime table proposed in 006 is not necessary for this narrower design.

This removes the ABC group-unload defect and the native text-layout rounding/exception contract from the diagnostic. It does not remove sprite rendering's own CPU/GPU behavior, texture ownership, native placement, phase or runtime verification gates.

## Exact connected consumer chain

1. The wrapper would append ten already initialized sprite addresses directly to index-one queue storage immediately before the existing drain. Do not call 0x137030 or any text function.
2. Original drain 0x3A420 loads each pointer into ECX, loads its vtable and invokes vtable+8 with three zero arguments. The existing sprite vtable at 0x3098D0 maps +8 to 0x38A70.
3. With exact flags 0x147, the draw routine uses its 2D path. Its reached sprite virtual targets are +0x38 to 0x390E0 (2D shader selection), +0x40 to 0x391F0 (texture stage setup), and +0x48 to 0x391C0 (submission). The actual vtable and all these bounded function bodies are retained in sprite_consumer_evidence.json.
4. Bit 0x100 selects 2D; bit 0x20 clear excludes automatic point conversion; bit 0x10 clear selects four-vertex geometry; bit 0x200 clear excludes rotation; sprite+0x54 zero excludes its optional vectors at +0x58/+0x68. The draw writes +0x54 back to zero. Sprite+0x18 zero and secondary texture+0x44 zero avoid their additional setup branches. Do not allow arbitrary mutations of these fields.
5. Submission 0x391C0 calls 0x2BC850 with arguments (8, 4, geometry+0x18, 0x14). The called native routine prepares the current device state and copies vertex data into command-buffer storage. Its ordinary copy path at 0x2BC993 uses REP MOVSD; the alternate large-copy helper 0x2BC7C0 also copies the source. The exact vertex layout still depends on the existing selected shader/device format.

This closes the application-layer object dependency: there is no call or data-pointer transition from the allowed sprite object to a glyph/text/ABC lookup consumer. Existing graphics/device callees are an explicit boundary. Their full transitive implementation, possible callbacks and global lifetimes are not claimed exhaustively verified. In particular, the evidence is not a whole-program proof that no other code anywhere can touch the arena; that requires the eventual owner and publication implementation to expose only the specified entry points.

The direct objects are never registered with the text manager. No native constructor, destructor, setter or arbitrary vtable method may be invoked. The wrapper's only publication is the ten sprite pointers consumed by the immediately following original drain. This restriction is what makes deleting the text/glyph/table graph sound, rather than merely changing its direct record pointers.

## Payload fields and coordinates

Allocate ten complete native-sized sprite records, zero initialized, and ten complete native-sized geometry blocks. Interleave each sprite and geometry in a 224-byte pair after the 64-byte owner:
- sprite j: offset 64 + 224*j;
- geometry j: offset 184 + 224*j;
- j from 0 through 9; total 2304 bytes.

The evidence JSON records the complete proposed sprite constants. Required live pointers are only the existing sprite vtable, one retained primary texture pointer shared by the ten borrowers, and each sprite's own geometry pointer. The native 2D path reads flags, blend/texture-stage state, geometry and the texture. The conservative full source-derived record also initializes fields unused by this exact branch, including UV scale, rather than inventing a truncated object ABI.

A 0x58-byte sprite extent appears sufficient for the inspected flags and +0x54=0 branch, which would reduce the data to 1984 bytes. Do not choose that optimization now: retaining full 0x78-byte native layout avoids another branch-exclusion dependency for only 320 bytes. There is no need for a separate 0x78-byte texture-owner sprite when ownership is represented explicitly in the 64-byte owner and acquisition/release call native texture APIs directly.

Geometry must contain the owned XYZ position, scaled width/height, whole/per-vertex color, four normalized corners and four UV pairs required by the existing shader. Preserve the fixed source values and exact record UVs. The source shadow constant at 0x30AA3C is float **1.5**, raw bytes **0000c03f**. 0x136400 adds this to foreground X and Y to produce the shadow position. Queue shadow then foreground for each character, matching the original text queue's ordering, including the space's two sprites. No character is silently omitted.

The build-time position formula and anchor are authored diagnostic choices. They must be explicit, bounded and reproducible. Native layout equivalence is not part of the claim. A raster preview can inspect geometry design, but only the game consuming the exact payload can establish actual Hangul visibility.

## CPU and graphics state

Eliminating 0x1375E0/0x1376F0 also eliminates their return-value ambiguity, parameter contract and centered-layout rounding helper. The append wrapper itself can consist of integer checks and pointer stores followed by the original drain, without new layout or floating-point calculations. Its exact native register, flags, stack and control-flow preservation still needs a reviewed insertion-site ABI and final machine-code verification.

The renderer still uses x87, shader constants, device state and caches. The sprite draw resets several states to conventional defaults rather than restoring arbitrary entry state. Submitting through the existing index-one drain reuses its established rendering phase; it does not prove that ten additional sprites are harmless for every subsequent consumer. Avoid the earlier immediate-draw-after-drain alternative that would require inventing a separate state-capture wrapper. Runtime visual regression and phase validation remain necessary.

Important live globals include the renderer/context at 0x38DA78, shader bundle at 0x38D9CC, device at 0x2CA6A8, native/game state caches and viewport data. A nonzero value alone is not proof of a valid object or stable scene lifetime. No initialized graphics environment is simulated by this static report.

## Texture and retirement boundaries

The one logical owner may retain the primary texture once while ten sprites borrow it. Secondary textures stay unsupported. Preflight must prove identity, validity, a stable external owner and a count in 1..65534 before native 0x2BAC90 acquisition. That routine modifies the packed resource header, not a standalone Python counter. Native 0x2BACD0 release has parent/last-reference paths; retaining an independent external reference until our release avoids those paths only if that lifetime is real.

This pass also inspected final destruction 0x2BABA0. It can call synchronization/resource cleanup helpers and an indirect memory-release target. Those lower paths are not fully verified, so neither manual decrement nor assuming immediate post-drain release is safe is acceptable.

The vertex submission routine copies CPU geometry into command storage before return. In the audited 0x2BC850 body, the advancing source pointer stays in register/stack working state and is not published as a deferred vertex-source pointer. Both the ordinary and alternate large-copy branches perform the copy. This closes that particular deferred-source-pointer question, conditional on the valid established shader/device format and successful return. It is not a GPU fence and does not establish texture lifetime. Texture binding and queued GPU work can outlive the CPU drain. Keep the arena and retained texture owned until the proved lifecycle boundary. Reusing CPU geometry after the drain needs sole ownership/no concurrent consumer proof; releasing the texture additionally needs the native GPU/resource lifetime contract. Never call ten native sprite destructors on borrowed texture pointers.

## Queue transaction and remaining gates

Before writing any queue slot, validate the selected scene/voice epoch, live owner, exact ten object pointers, original queue count and actual capacity. Permit ten entries only when count is valid and count+10 is within capacity. Preserve the existing prefix. Populate the ten suffix entries and publish the increased count only after initialization; invoke original drain once on every success/skip path. Do not attempt a fresh allocation, lookup, layout, teardown or re-layout during rendering.

These stores are a transaction only under a proved sole-producer/consumer phase. The static 003 route supports a late append with no intervening scene producer, but it does not itself prove thread synchronization or live once-per-frame behavior. Stop/completion must suppress future appends immediately; already queued pointers remain owned through drain and any required retirement barrier.

Unresolved native/runtime facts:
- Which phase reliably provides a retained, identity-checked SIMPLE texture before the selected voice and before group/device teardown?
- Does the closing-scene route reach this index-one drain with valid renderer/shader globals, and how often during pause, transition and hidden HUD?
- Which boundary excludes concurrent queue/owner access and safely releases texture references after GPU use?
- Where will the payload/code live, and will the guest loader map it correctly without harming existing consumers?

These are practical adoption gates, not reasons to add more equivalent host tests.

## Exact payload review and next concrete implementation

The parent-produced fixed_sprites.py and fixed_sprite_template.json have been reviewed against the narrowed consumer preconditions. The template is 2304 bytes, with 21 explicit relocations (ten owned geometry pointers and eleven occurrences of the retained primary texture pointer). Its authored anchor is (280, 400). All ten records have the pinned vtable, flags 0x147, +0x18=0, secondary=0, +0x54=0 and zeroed optional tails. Relocatable pointer sites are zero, and the relocation list identifies the proper owned geometry and texture targets. Shadow/foreground order agrees with the direct-drain contract. The evidence pins the exact builder and template hashes and reproduces these consumer-specific artifact checks.

Proceed from that bounded payload to a proposed direct late-append native specification. Derive fixed geometry from the pinned actual017 records, encode an explicit authored anchor and the 1.5 shadow offset, and keep initialization hidden until all pointers/fields are complete. Verify only the newly changed payload/queue invariants and exact field bytes. This work can replace the larger text-builder graph; it should not be advertised as native execution.

Before generating any native executable bytes or an image, review exact storage/placement and hook expected writes, texture-owner setup/teardown and the integer wrapper ABI. Then use an authorized isolated native diagnostic to establish visibility and lifetime behavior. If texture/placement cannot yet be proved, keep the proposed payload uninstalled and report that exact gate. Do not revert to an unsafe ABC retention or factory shortcut.

## Reproduction

python -B work/ending_caption_builder_007/inspect_sprite_consumer.py --check

Seventeen complete bounded ranges decode without skip-data and match both original and actual017 XBE. Direct in-range branch targets are instruction boundaries; virtual targets are resolved only for the pinned sprite vtable and declared flags. Actual017 XBE SHA256: 1cea620c68836001d3d193f41085fc6ba8186cd2cd7852a9ccf585b11442f4ce. Existing image extent was reused; full ISO hash and fresh disc traversal were not repeated.

Only new 007 analysis files were written. No prior package, executable, image, UI, input, speakers, emulator, save HDD, EEPROM, settings, installation or upload was changed or used. No action was denied or has an uncertain external outcome.
