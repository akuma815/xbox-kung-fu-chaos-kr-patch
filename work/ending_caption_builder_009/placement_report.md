# Placement 009: exact ranges, rejected shortcut and blocked write plan

## Result

There is **no adopted safe placement yet**. A new final section remains the lowest-risk structural candidate among the inspected choices because it preserves every existing section's VA, raw extent and resource contents. It still requires a header metadata move whose complete consumer proof is unfinished, and the actual guest loader contract is unverified. The study does not turn those static gaps into presumed runtime passes.

The proposed duplicate-section-table shortcut is rejected by exact header capacity. The remaining end-of-header tail is only 24 bytes, while the duplicated table alone needs 896 bytes.

`placement_analysis.py` now binds the old study to actual017 and computes a complete source-first write graph for an **inert structural fixture in memory only**. It verifies all writes, section digests, final differences and inverse restoration. This fixture contains the unarmed data graph and the reviewed wrapper, but no initialization or live texture. It is not a complete native diagnostic and was never serialized as an XBE, ISO or payload file.

## Baseline

- Original XBE SHA256: ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635.
- Actual017 XBE SHA256: 1cea620c68836001d3d193f41085fc6ba8186cd2cd7852a9ccf585b11442f4ce.
- Actual executable extent: image offset 91,541,504, length 3,653,632 bytes (0x37C000), obtained from the selected actual017 image.
- Existing 15 section descriptors' first nine DWORD fields are identical between original and actual017. The existing patched .text digest differs as expected; all actual section digests independently verify.
- Header metadata from file 0x6B4 through header end 0x1000 is byte-identical between original and actual017.

This is not a new full ISO hash or filesystem traversal. Actual017 is the comparison/Expected-Write baseline for this analysis. A future product build must compose this with the adopted original-source build graph, rather than treating an already patched image as the construction authority.

## Existing sections are not spare storage

Every adjacent virtual gap is 0–28 bytes. In particular:

- .text ends at VA 0x2328E0, exactly where D3DX starts.
- .data ends at VA 0x397A1C; .XAPIX starts at 0x397A20, leaving only four bytes.
- The largest gap is 0x1C bytes after XGRPH, insufficient even for the 115-byte wrapper.
- Virtual-only portions of D3D and .data are existing BSS/owned memory, not demonstrated unused space.
- Raw file alignment gaps have no independently established executable mapping or ownership. They are not adopted from their byte patterns.

The final $$XSIMAGE section has VA 0x3A14A0, size 0x1000 and flags 0x38. It is not presently an executable/preloaded section. Expanding it and changing flags would alter the size, load behavior and permissions of an existing inserted resource and require a different consumer/loader proof. This is not a smaller safe alternative merely because it avoids another descriptor.

### Final comparison: expanding the last existing section

This alternative is now rejected by an actual existing resource consumer, not only by missing loader evidence. The section is an XPR0 resource whose embedded total size is 0x1000 and embedded header size is 0x800. Its raw SHA256 is 0722a719cb176a7cde7b34209ed57aeaeaed6b38691a2f42a5c4016b96f49e46. The section ends at VA 0x3A24A0 and raw offset 0x37B000; the complete XBE still extends through 0x37C000.

The same proposed appended page could be included by expanding this last descriptor's raw and virtual sizes from 0x1000 to 0x3000. Existing bytes and starting addresses could remain unchanged, but the new virtual end would become 0x3A44A0. The appended payload would map at 0x3A34A0 and the wrapper at 0x3A3DA0. That arithmetic alone is feasible. Its semantics are not acceptable for this diagnostic:

- The actual `$$XSIMAGE` literal at VA 0x2D356C is passed to lookup 0x1DC3E4 at 0x1DB999. The resulting section handle is saved at EBP-0x1C.
- At 0x1DBB28..0x1DBB38, that handle and the actual `\SaveImage.xbx` path literal at 0x2D34C8 are passed to helper 0x1DB74D.
- The helper loads the section through 0x1DC44B, obtains its address, calls 0x1DC48A to read the descriptor's virtual-size DWORD at +8, and passes that size/address into the native file-output call at 0x1DB806. It then unloads through 0x1DC46C.
- Therefore increasing the descriptor size changes the bytes consumed by the save-image export path. It would include the diagnostic tail while the embedded XPR total remains 0x1000. Preserving the original prefix does not preserve this consumer's behavior.
- Retaining flags 0x38 gives no preload/executable guarantee and leaves an existing load/unload consumer. Replacing them with 0x07 toggles all six low flag bits, changing inserted-resource, read-only, preload, writable and executable semantics.

Five bounded code ranges, freshly matched between original and actual017, record this path in `last_existing_section_alternative` within placement_evidence.json. No save file or runtime was opened or written. The native file-output import is recorded by its exact slot/value; the report does not claim to have audited the whole kernel implementation.

One useful positive result is that this particular section-name lookup reads section count from 0x1011C and section-table address from 0x10120, then walks 0x38-byte records and each descriptor's name pointer. It does not mix a new count with a hardcoded old table base. That proves this one consumer's addressing pattern, not all metadata consumers or loader compatibility.

Changing the exporter to retain the old size, changing the XPR contract, or altering native load/unload behavior would be a broader redesign. Raw-only or virtual-only expansion does not solve mapped initialization and executable ownership while preserving the old resource semantics. This comparison is complete; the last-section shortcut is not adopted and no further search is proposed to force it to work.

## Duplicate section table: exact capacity rejection

SizeOfHeaders is 0x1000. The fixed header's pointer at file 0x13C identifies the preserved DOS/PE region at VA 0x10B80:

- DOS MZ begins at file 0xB80.
- PE signature is at 0xC70.
- PE optional header size is 0xE0.
- The PE image has 16 section records, starting at 0xD68 and ending at 0xFE8.
- The remaining header tail is [0xFE8, 0x1000), only 0x18 bytes.

A duplicate 16-entry XBE section table needs 16×56 = 896 bytes (0x380). Adding a six-byte section name and one shared counter WORD for a single-page section requires at least 904 bytes (0x388). The observed zero interval [0xAB6, 0xB80) is only 202 bytes (0xCA), is separate from the tail and is not proved unowned. A contiguous table cannot be assembled from disjoint gaps. Even discarding ownership concerns would not make either interval large enough.

The region [0xC70, 0x1000) might look numerically large enough, but it contains the live PE signature, optional header and section table. Overwriting it is not the proposed leave-all-old-objects-untouched shortcut. Growing SizeOfHeaders to 0x2000 would make the virtual header [0x10000, 0x12000), overlapping the existing .text start at 0x11000. That requires a much broader relocation and loader proof, not a scalar header-size edit.

Therefore the duplicate-table proposal is rejected on capacity before any hardcoded-old-table consumer audit could help it. A different storage mechanism outside the loaded header would require proof that the actual loader can read that table before loading the described sections; none is established here.

## Concrete new-section candidate

The inert structural layout is:

- New section raw file offset 0x37C000, appended after the entire original file, including its existing trailing bytes.
- New section VA 0x3A3000, beyond the old final virtual end 0x3A24A0 and aligned to 0x1000.
- Proposed flags 0x07 and one page, 0x1000 bytes. These flags are not adopted as a verified loader contract.
- Data owner and ten sprite/geometry pairs: VA 0x3A3000, 2304 bytes (0x900).
- Wrapper: VA 0x3A3900, 115 bytes. Its owner and original-drain references are rebased and all 38 instructions decode at that address.
- Possible initialization code budget: VA 0x3A3980 through 0x3A4000, 0x680 bytes. This is only a budget, not implemented code or evidence that the necessary initializer fits.
- Hypothetical SizeOfImage: 0x394000, measured from image base 0x10000.
- Hypothetical new file length: 3,657,728 bytes (0x37D000).

Only the ten owned geometry pointers are resolved in the embedded data. The eleven primary texture pointer sites remain zero and owner.armed remains zero. The wrapper therefore skips drawing in this inert fixture. No initializer trigger or lifetime choice is silently assumed.

The existing metadata interval [0x6B4, 0xAB6), 0x402 bytes, is moved by 0x38 bytes to make room for the sixteenth descriptor. All 52 declared typed pointers are updated. The composed metadata writer also supplies the new name at 0xAF0 and a shared head/tail counter WORD at 0xAF6. Existing single-page .XAPIX and $$XTINFO descriptors use the same head and tail counter pointer, so the one-page proposal follows that structural relationship. The earlier two-page study used distinct counters; that should not be copied uncritically. New loader counter initialization and behavior remain unverified.

## Exact Expected-Write composition

`placement_evidence.json` records each offset, length, expected source hash, final hash, purpose, and exact bytes for short writes. Strong range hashes identify the composed metadata source without exporting complete header assets or certificate contents.

The inert fixture has 58 nonoverlapping writers:

1. 52 declared metadata pointer DWORDs.
2. Section count and image extent DWORDs.
3. One composed header metadata/new-descriptor writer. The overlapping move and new descriptor are deliberately not competing writers.
4. The complete five-byte CALL at VA 0x1833FD, expected source E8 1E 70 EB FF, redirected to the candidate wrapper.
5. The .text section digest, computed from its planned final bytes before applying any writer.
6. One appended page with data, wrapper and inert unused initialization reservation. The new section digest is incorporated into the already composed descriptor.

All expected bytes are checked against the unchanged baseline. The simulation covers all 5,200 differing bytes, including the appended extent; all writers are nonoverlapping. Inverse application restores actual017 exactly. All 15 old raw extents remain unchanged except the planned CALL in .text, and all 16 hypothetical section digests verify. The preserved PE region and original RSA signature bytes remain exact. Retaining signature bytes does not preserve their authenticated relationship after header/content changes.

No executable file or image was written. The candidate hash is evidence of a discarded in-memory structural fixture, not the identity of an available or tested game build.

## Header consumer gap, narrowed without claiming closure

The fresh actual017 numeric audit reproduces 499 unclassified DWORD-looking values in the metadata/residual range, in addition to the declared pointers and the known section-size nonpointer at file 0x494. Numeric equality is not pointer evidence.

Thirteen candidates numerically address residual [0x10AEE, 0x10B80). Eleven are immediately preceded by E8/E9 bytes in .text; relative interpretation resolves to non-header code targets such as 0x38750 and 0x15D0A0. This is recorded as byte-pattern evidence, not a complete instruction-boundary/CFG classification. The two others remain at file offsets 0x24D284 and 0x2A65D7. The earlier linear-sweep audit's DSOUND displacement at VA 0x25C802 remains unresolved; its data-like surroundings do not constitute a proof that it is unreachable data.

Most importantly, eliminating these numeric matches would still not prove absence of header-base-plus-offset or other computed consumers. The six bytes in the two untyped original gaps, [0x735,0x738) and [0x801,0x804), and residual header ownership also remain unproved. No whole-program reference-completeness claim is made.

## What remains before a real native diagnostic plan

Static, not merely runtime, gates:

- Establish or explicitly redesign around consumers of moved metadata, untyped gaps and residual header bytes.
- Choose and implement texture ownership, initialization, arming/disarming and its trigger. Bind any additional hook to exact source bytes and calling convention. The present 58-write set does not include those unknown writes.
- Verify the final initializer fits its reserved extent; enlarge/re-plan the new section if it does not.
- Integrate a larger XBE into the original-source XDVDFS build graph, including file size/extent and directory entry changes. This study does not authorize overwriting the existing ISO extent in place.
- Independently verify all final placed machine code and data relocations and complete the full final-diff audit.

Actual guest-loader/runtime gates:

- Acceptance of the modified header/signature relationship and sixteenth section by the configured BIOS/kernel.
- Loading/zeroing, writable/executable permissions and single-page reference-counter behavior.
- Valid graphics/texture ownership at the first diagnostic dispatch and actual visible pixels.

First visibility does not require implementing full per-voice ending synchronization. It does require safe storage, valid initialized data, one bounded render opportunity and a lifetime/observation plan. These placement facts cannot be bypassed by narrowing synchronization scope.

## Next discriminating work and independent verification plan

The duplicate-table idea is conclusively too large; do not spend more consumer-audit effort on that exact header-tail layout. The new-section candidate should remain unadopted while the narrow metadata-consumer and initialization questions are investigated. If a stable loaded allocator-backed code/storage route is proposed instead, it needs its own executable permission, trigger and lifetime evidence; no such route is assumed here.

An independent checker should parse actual017 without importing this producer, confirm all old/new extents and typed pointers, verify metadata object identity after the shift, compare every old raw section, recompute every final section digest, decode the placed wrapper/hook, and reconstruct the final diff from the source-first manifest. It must deliberately reject an overlap, an omitted digest/length write, a mismatched expected source and any unresolved initializer write. A passing structural check still does not supply reference completeness or loader acceptance.

Once the static plan is complete and authorized, a separately staged loader/storage observation can distinguish loader rejection from renderer failure. This assignment neither authorizes nor performs that test, and does not label the present static gaps as runtime-only uncertainties.

## Reproduction and preservation

Run `python -B work/ending_caption_builder_009/placement_analysis.py --check`.

Only placement-prefixed files in 009 were written. Frozen packages, source executable, all ISO files, runtime/UI/input/audio, xemu, save/HDD, EEPROM, settings and installations were not modified or used. A failed attempt to use an unavailable text-search command was replaced with native read-only inspection; no protected action was denied and no write outcome is uncertain.
