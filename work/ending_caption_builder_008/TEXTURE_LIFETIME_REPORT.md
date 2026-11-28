# Native texture ownership and controlled first visibility

## Result

The SIMPLE atlas's native GPU resource can be retained independently of its named texture wrapper, raster and source group on the audited actual017 loading path. Its native header and texel storage are separately allocated; it does not use the group blob as long-lived pixel backing. Native Release includes device-hold accounting and completion synchronization before final destruction. The previous requirement to keep an external/group reference until our release is therefore unnecessarily restrictive for this native API.

The current resource gate is **stable live lookup-to-AddRef plus exact native resource identity**, followed by balanced Release while the graphics device remains operational. A count of one at teardown is not itself a blocker. Do not manually decrement packed counts, invent an external GPU fence or confuse a wrapper reference with a native resource reference.

This is static evidence, not a native initializer, installed hook or runtime success. Thirty-three bounded ranges match both original and the actual017 XBE. The selected atlas and dictionary were reread from actual017. No image or runtime state changed.

## Four distinct ownership layers

- JAM dictionary descriptor: its WORD+0x16 is group accounting. It is not the GPU texture reference count.
- Named texture wrapper: name is at +0x10, raster pointer at +0, dictionary pointer at +4, wrapper count at +0x54. This is the object found by dictionary name lookup.
- Raster: a separate object. Runtime extension offset stored at 0x393670 locates its primary and optional secondary native GPU pointers.
- Native GPU resource: sprite+0x40 points here. Its packed first DWORD contains low16 application references plus native device/internal holds. Header and GPU texel backing have their own native allocation/free paths.

0x19E820 first finds the named wrapper through 0x1EFEB0 -> 0x19E7F0 -> 0x1F00A0. It then follows wrapper+0 to raster, adds the extension offset at 0x393670 and returns extension+0/+4 primary/secondary native pointers. No reference is acquired by lookup. The caller must not pass the wrapper or raster to 0x2BAC90 by mistake.

## Connected actual asset and load path

The actual global_en.group entry at offset 556 describes global_en.txd as resource type 4. Its release-table entry selects 0x194945. The retained asset binds to native texture SHA256 44058be04bc38c6a9f4bc067bea4182a7eabc47567363d7371e4f84e62d2ce30 and source group SHA256 f4e1aaf94438e554c1b01983e439a7c663aeaa110ff6acd516cad4da330bff15.

The actual native texture header identifies Xbox platform 5, name fe_font_simple, dimensions 512x2048, 32 bits per pixel, one mip, raster type 4 and compressed format 15 (BC3). Pixel payload is 1,048,576 bytes. The full native header is preserved in the evidence, not inferred from the font name.

Connected handlers:
1. Group type-4 load at 0x1947BC opens its in-memory resource stream and calls dictionary reader 0x1F54B0. That reader dispatches native texture reading through slot 0x393730, then inserts wrappers into the dictionary with 0x1F0060.
2. Platform callback initializer 0x200470 assigns index 26 to native reader 0x207220 and index 5 to raster destructor 0x1F2880. Initialization request at 0x1F12C9 supplies table base 0x3936C8 and operation 11; the platform operation-11 handler at 0x2008A8 calls this table initializer. Thus the expected slots are 0x393730 and 0x3936DC respectively. Runtime table identity remains a live precondition, not assumed from an unexecuted initializer.
3. Native reader 0x207220 consumes the source header. Its nonzero compressed-format branch creates the raster through 0x1F2B10, then calls 0x1F2540 with the dimensions/mip/format information. 0x1F2540 calls native texture allocation 0x2BAA10 and stores its returned pointer in the raster extension.
4. 0x2BAA10 separately allocates a native header through 0x1D8DAC and texel storage through the allocation import at 0x2D2CA8. It places the allocation address at native+4, dimensions/format metadata at +0x10/+0xC, initializes native+0 to 0x01040001 and native+8 to zero. This is a regular type-0x40000 resource, not the dependent type-0x50000 parent-reference case.
5. The reader locks each mip through 0x1F2BA0, copies streamed pixel bytes into that destination using 0x1F4690 and unlocks through 0x1F2A00. It then creates the named wrapper with 0x1EFF00. The group stream is an input to the copy, not the native allocation's retained backing pointer.

The specific header/allocation path establishes independence from the source group blob. It does not authorize applying this conclusion to an arbitrary texture pointer or a shared/parent-backed resource of another type.

## Group unload and why direct native retention works

Named group unload 0x1946A0 invokes its per-resource release handler. Type 4 at 0x194945 calls dictionary traversal with a no-op callback, then 0x1F0940 to destroy the dictionary. Dictionary destruction traverses wrappers with 0x1EFF60. That function decrements wrapper+0x54 and calls 0x1EFCB0 when it reaches zero.

Wrapper destruction runs plugin cleanup, unlinks the wrapper, destroys its raster via 0x1F2A40 and frees the wrapper. Raster destruction runs raster plugin cleanup, calls platform destructor through 0x3936DC and frees raster storage. Expected platform destructor 0x1F2880 releases primary and any applicable secondary native resources via 0x2BACD0. It does not unconditionally free the primary's texel allocation behind the native reference count.

Therefore one successful native AddRef can keep the regular native header/backing alive after wrapper/raster/group destruction. The caption must retain only that native pointer and its own state. It must not later dereference the old wrapper, raster, dictionary or name-list links. Merely incrementing the wrapper count is not an equivalent solution: dictionary destruction can still free its container while retained wrappers have dictionary/list associations. No wrapper-retention strategy is adopted here.

## Native application references, device holds and completion

Acquire 0x2BAC90 takes one native pointer on the stack, returns with RET 4 and increments the packed header. Guard low16 count in 1..65534 before acquisition, under stable ownership, to avoid zero-reference special cases and overflow into flags. Retain exactly one logical application reference for the ten sprite borrowers.

Release 0x2BACD0 also takes one pointer and RET 4. It can legitimately receive the last application reference:
- If other application references exist, it decrements the count.
- If the application count is one but device/internal hold bits 0x780000 remain, it decrements the application count without freeing the resource.
- With no remaining device hold, it invokes final destruction 0x2BABA0 as appropriate for the resource type.

Device texture binding 0x2B9FA0 has a distinct hold: installing a texture adds 0x80000 to the header and stores it in device stage state. Replacing/unbinding the old texture subtracts that hold and records the current device completion serial in resource+8. It calls final destruction only when the combined application/device mask 0x78FFFF is zero. The sprite path reaches this binding function through 0x391F0.

Final destruction for the ordinary type-0x40000 texture calls 0x2BD810 before freeing. That function consults native holds and resource+8/device serial bookkeeping, then calls completion wait 0x2BD430. The wait compares requested and completed serials, flushes/waits where needed, and only returns after its native completion condition or normal device wait mechanism. It can invoke device callbacks and kernel wait machinery. Final destruction then runs native private-data cleanup 0x2BAB50, frees the texel allocation through the import at 0x2D2CB4 and frees the header through 0x1D8DC9.

This is concrete GPU-safe release sequencing supplied by the native API, not an unimplemented generic GPU-retirement gap. Do not replace it with raw header decrements or forced idle. Under the stated initialized-device/native-resource preconditions, use exactly one matching native Release when the private owner is retired and no CPU queue path can submit it again. The call may wait or run callbacks, so perform it at a reviewed main-thread owner boundary, not while mutating queue state or holding a new unreviewed lock. Device loss/reset, process exit ordering and corrupted bookkeeping are outside this static contract.

The 007 geometry result remains separate: vertex data are copied before draw submission returns, so CPU arena reuse after completed drain needs CPU/queue ownership exclusion, not a new texture fence. Release still uses the native texture API.

## Options and practical recommendation

1. **Balanced native retention, preferred.** At an established resource-stable initialization point, uniquely identify the expected native atlas, validate the regular resource shape/header, acquire once, initialize the private sprites and publish only after completion. Logical stop suppresses submission. At a reviewed owner boundary after the last CPU drain, call native Release once, even if the group has already dropped its reference. This avoids both leaks and dependence on wrapper/group survival.
2. **Process-lifetime native pin.** One acquisition could intentionally be kept until a proven process/device teardown boundary. It avoids some early retirement integration but retains roughly one MiB of texels plus native overhead and does not survive arbitrary device reset by magic. Choosing that persistence/resource tradeoff is a human scope choice, not a technical fix silently adopted by this analysis. It still needs stable initial lookup-to-acquire and no stale pointers.
3. **Borrow within an existing frame owner.** Possible only if an actual live owner guarantees the atlas remains valid through submission. This removes a new application acquisition but requires a stronger lifetime/exclusion proof than currently available. A nonzero pointer, a single observed stable count or resource name alone does not establish that proof. This is not currently the cheapest dependable option.

## Exact current gate and one discriminating observation

The static code establishes ownership mechanisms but does not select a safe new owner boundary. The stable frame loop and post-update/pre-render interval established by 003 are candidates; they do not prove that every loaded-dictionary manager operation is confined to that thread or that no asynchronous unload can race a borrowed lookup. No exact existing callback with demonstrated exclusive global_en ownership has been adopted here.

The next useful authorized read-only observation is one trace of a selected stable closing-scene frame from post-update to index-one drain. Capture:
- current thread/call stack and loader/unloader activity relevant to the dictionary;
- fe_font_simple wrapper, containing dictionary, raster, extension offset and primary/secondary native pointers;
- expected native callback slots, regular texture header/type, dimensions/format and application/device count fields;
- scene, renderer, shader and device identities and the queue count/capacity at the proposed append boundary.

This discriminates missing/ambiguous atlas identity, wrong pointer layer, device mismatch and an active unload against the proposed stable boundary. A quiet sample alone does not prove universal exclusion. If that observation cannot establish a stable lookup-to-acquire interval, the next action is to identify a load-complete/owner callback or synchronization mechanism, not install a racy AddRef. No such runtime observation is performed or authorized by this report.

## Separate first visibility from voice synchronization

The first native diagnostic can be a controlled single owner cycle: initialize/retain at the reviewed boundary, submit the fixed ten sprites on one qualified drain, disable further submission, then Release at the reviewed owner boundary. This tests the fixed renderer path without implementing per-voice generation/epoch handling. It must retain the diagnostic label and cannot be presented as translated speech.

Per-voice start/stop/completion/replacement, late-event identity and repeated scene entry remain a later integration question. They should not block specification of the small visibility diagnostic or be claimed solved by it. The separate wrapper review artifacts in this package do not implement initialization or approve placement. Native initializer/retirement integration, adopted placement/relocation and the exact final image-write plan remain unimplemented/unapproved.

## Evidence and reproduction

python -B work/ending_caption_builder_008/inspect_texture_lifetime.py --check

Actual017 XBE SHA256: 1cea620c68836001d3d193f41085fc6ba8186cd2cd7852a9ccf585b11442f4ce. Thirty-three bounded ranges decode completely, with in-range direct branch targets checked. Raw jump tables and relevant headers are represented as data. The existing XBE extent was reused; full ISO hash and fresh disc traversal were not repeated. Native function return success, live callback values and runtime resource identity were not fabricated from the source.

Only new 008 analysis files were written. No UI, input, audio, emulator, image, XBE, save HDD, EEPROM, settings, installation or upload action occurred. Prior packages remain unchanged. No operation was denied or has uncertain outcome.
