# Fixed sprite diagnostic implementation

## Narrow decision

For the exact immutable text “자막 확인”, precomputed sprite data is a lower-cost first visibility diagnostic than native text layout. It removes the text object, glyph wrappers, list nodes, UTF-16 literal, ABC table, ABC descriptor ownership, text lookup, native layout and its additional x87 exception boundary. It does not claim a general subtitle renderer or native centered-layout equivalence.

The authored position starts at (280, 400), with scale float32(0.9), the actual source glyph advances and UVs, source foreground/shadow colors, and the verified 1.5-pixel shadow offset. This is a diagnostic placement within rectangle (40, 390, 600, 450), not a proposed final subtitle design. All ten foreground/shadow geometries fit after float32 storage rounding.

The original sprite renderer still uses native graphics and floating-point operations. Removing layout means the new initializer/queue wrapper can be integer-only; it does not mean the entire game draw pipeline stops using floating point.

## Implemented data artifact

`fixed_sprites.py` creates a 2304-byte template:

- 64 bytes reserved for event/owner state and the single retained texture pointer.
- Ten interleaved 0x78-byte sprite records and 0x68-byte geometry records, 2240 bytes total.
- Source vtable 0x3098D0, flags 0x147, zero optional secondary texture and zero optional callback/depth fields required by the audited draw route.
- Ten owned geometry relocations and eleven primary texture relocations, including the owner pointer.

`fixed_sprite_template.json` contains the exact data bytes and explicit relocation map. All runtime-owned pointer sites are zero in the template. The source vtable address is revision-specific. The artifact is not executable code, an installed object, or an approved image write plan.

There are no ABC pointers or six-record table because this design never calls the native text/glyph lookup interfaces. The connected sprite draw closure and its limits are recorded separately in this package. Returning to a text/glyph consumer invalidates that exclusion and requires the owned-table design or another proved lifetime contract.

## Bounded future initializer and queue wrapper

The native implementation can be limited to these explicit operations after placement and owner-phase review:

1. Validate the exact supported revision, storage extent, event/scene epoch, primary texture identity and native descriptor state. Reject a secondary texture. Verify the low16 reference count is an integer in 1..65534 and that resource lookup/acquisition occurs in a proved stable phase. Disk hashes alone cannot validate residency.
2. Obtain one 16-byte-aligned 2304-byte private arena, either through a checked allocation or an independently approved loaded section. Neither storage mechanism is adopted here. Copy the 2304-byte template and apply the ten geometry relocations. Precompute/validate the eleven texture relocation destinations before acquiring a reference.
3. Acquire exactly one primary texture reference using the actual native operation. Apply the eleven texture pointers and complete the event token/state. There is no ABC acquisition and no native text/sprite constructor. Publish readiness only after the fully initialized graph is valid. Error handling must release only a reference actually acquired, using an independently verified release phase; do not invent a rollback that can race unload.
4. At the reviewed late index1-drain site, validate the event token, readiness, queue index, capacity, and a single outstanding submission. Preserve the original prefix. Append the ten sprite pointers in the template's shadow-then-foreground order, commit the count, and invoke the original drain exactly once on every path.
5. Stop/completion/scene exit disables future append immediately. Reclaim CPU arena storage only after the last drain has finished and no other CPU owner exists. The audited UP path copies vertex bytes before return, but this does not authorize releasing the retained texture: texture release still requires its own GPU/lifetime proof.

The bounded data construction is now implemented. Machine-code generation is deliberately not performed before exact placement, hook live-state, reference completeness and texture ownership gates are reviewed. The initializer outline is not a claim that those native operations are implemented or safe in an arbitrary frame.

## Targeted corrections and verification

`verify_fixed_sprites.py` compares all 2240 sprite/geometry bytes against the frozen 005 source-derived fields, allowing only the declared authored positions and owned geometry pointer changes. It checks the new graph's zero optional pointers and absence of borrowed ABC addresses.

The three audit findings are corrected in this implementation:

- Fractional or boolean resource counts reject before construction. Integer 65534 is allowed; the proposed acquisition reaches 65535 without carrying into flags.
- Rectangles and geometry are rounded to stored float32 values before strict fit validation. A rectangle that fits only in Python double precision rejects.
- Half-open 32-bit extents may end exactly at 2^32. An arena or texture descriptor crossing that boundary rejects.

These tests concern changed data boundaries, not native execution or another generic lifecycle model. Frozen packages 005 and 006 were not rewritten.

## Remaining native gates

- Live primary texture identity and stable lookup/acquire phase; balanced release including last-reference behavior and GPU use.
- Exact scene/voice token capture, index1 insertion reachability, once-per-frame behavior and stop/replacement ordering.
- Exact wrapper ABI, original-call preservation, queue synchronization and complete exclusion of other CPU owners before reclaim.
- Approved executable/data placement, loader behavior, expected source writes and independent machine-code verification.
- Authorized runtime observation of actual Hangul pixels, queue-prefix preservation, repeated entry, termination and unchanged audio/gameplay.

The next useful work is the texture-specific stable ownership and release path plus the exact integer-only wrapper/placement specification. Reintroducing native text layout or producing more equivalent host lifecycle tests would not address these remaining gates.

## Reproduction

Run Python with `-B`:

- `fixed_sprites.py --check`
- `verify_fixed_sprites.py --check`
- The package's native evidence collector in `--check` mode.
- `verify_package.py`

No ISO/XBE write, runtime/UI/input/audio playback, xemu, save/HDD, settings change, installation or upload was performed.
