# Ending caption 006: lifetime-safe metrics design and native ABI findings

## Decision

Prefer privately owned metrics for this fixed diagnostic instead of attempting to retain the ABC group through its descriptor count. The actual native group unload path can free the ABC payload without consulting that count. The proposed compact table contains **six records**, not five: the original fallback at index 0 and the five selected records sorted at indices 1..5. This requires a 3104-byte aligned arena, including 144 new bytes. It is a design artifact, not an implemented builder or native patch.

The next implementable step is the owned-metrics graph change with no live ABC pointer or ABC acquisition. Then verify the native layout CPU contract on that graph before publication. Texture lifetime, native state preservation, placement and actual rendering remain open; removing ABC borrowing does not make the caption ready to install.

## Actual group lifetime result

Fresh read-only analysis used the XBE from docs/development_selection_017.json, SHA256 1cea620c68836001d3d193f41085fc6ba8186cd2cd7852a9ccf585b11442f4ce. 44 bounded code ranges match the extracted original as well. No fresh full ISO hash or filesystem traversal is claimed.

The actual global_en.group is bound by SHA256 f4e1aaf94438e554c1b01983e439a7c663aeaa110ff6acd516cad4da330bff15. Its SIMPLE ABC directory entry at group offset 0x478 has resource type 7, and the group header type is 0. The ABC bytes match SHA256 f0f78229cbc5262efae1459246716aeddc8a0aae69f929318bb597d4eb6a8941.

Named group unload 0x1946A0 hashes the requested group name, finds the matching loaded group and, for group type 0, calls 0x194930 on every resource descriptor in reverse order. It then unlinks/frees the group. There is no descriptor+0x16 count check in that path. Release dispatch reads descriptor+0x14 type; the actual seven-entry table maps type 7 to 0x19499D. That case passes descriptor+0x10 to 0x208331, decrements WORD descriptor+0x16 and clears the payload pointer. Thus an additional ABC reference count does not prevent this group-unload path. This is stronger than the earlier unresolved matching-decrement observation.

This does not assert that global_en unload occurs during the selected closing voice. The exact runtime gap is whether that containing group remains resident, and who owns it, from lookup through last layout/draw access. A borrowed-ABC option would require that phase guarantee plus correct count accounting. The owned-metrics option eliminates the ongoing ABC lifetime dependency after a stable validated copy. Embedding the exact pinned compact records in owned loaded storage avoids even a live ABC copy; its eventual storage/loader plan still needs review. Both alternatives retain the separate texture residency requirement.

## Compact records and consumer limits

owned_metrics_plan.json gives original indices, individual raw bytes and hashes, compact order, offsets and field changes. The original fallback record is codepoint 127, with raw bytes 00000000000000003c78f03cc1c0403c02000e0011007f00. It is preserved at compact index 0. Selected codepoints 32,47561,51064,51088,54869 occupy indices 1..5. Their raw 24-byte records are unchanged. Native search 0x136330 searches only indices 1..count-1 and returns index 0 on miss. Therefore putting space at index 0 would change fallback semantics; the six-record plan avoids that change.

Required graph edits:
- Append the compact table at offset 2960 and enlarge arena to 3104 bytes, still 16-byte aligned.
- Point each glyph+0x108 to its exact private selected record.
- Point each glyph+0x100 to the compact table and set glyph+0xF8 to 6, never retain count 998.
- Retain copied scalar height at+0xF4 and scalar header field at+0xFC. Neither is a borrowed pointer. A full private ABC header is not required by the allowed consumers.
- Clear owner+0x14 and remove ABC Resource acquisition/release entirely. No descriptor or payload pointer may remain anywhere in the published graph.

This is deliberately not a general font replacement. Unknown text is rejected. No native setter/search API is exposed, even though the compact table is internally coherent for the selected codes and fallback. The original full repertoire is not preserved. Native control glyph 0x136570 writes beyond the 0x118 plain-glyph allocation, so control mode, native string replacement, manager registration, native constructors and native destructors are forbidden. Native destructors would also free arena interiors and release ten borrowed texture references incorrectly.

### Connected read and write boundary

The allowed graph is one immutable plain text object, initial layout, queue submission with exactly 1.0 and original drain:
- Layout measure 0x137330 and layout 0x1376F0 read glyph+0x108 records and copied height+0xF4. They do not invoke glyph search 0x136330 on this path. Plain text+0x3A=1 causes0x1374E0 to reject control parsing.
- Position 0x136400 writes through glyph+0x54 and+0xCC to owned geometry. It does not consult an ABC descriptor or table.
- Optional layout overflow color adjustment 0x136470 reaches float conversion 0x17A630 and sprite color vtable+0xC. The pinned sprite vtable resolves that method to 0x14E00, which writes geometry colors and does not search ABC. This closes the local data dependency, not permission to accept overflow.
- Queued draw 0x137030 at multiplier 1.0 skips rescale/re-layout. Nonunit paths call 0x136390, which reads the direct record pointer, but they remain outside the approved narrow design.
- Drain consumes embedded sprite addresses. The pinned sprite draw 0x38A70 and its inspected shader/texture/submission methods use sprite fields, owned geometry and retained texture resources. They have no demonstrated edge to ABC lookup/search and do not receive the glyph wrapper as such. Lower native graphics internals are not claimed exhaustively audited; texture/GPU lifetime is still open.

The evidence includes the actual setter 0x136240 and search 0x136330 to document why stale 998 bounds are unsafe, rather than assuming direct-record repointing is enough. Complete program-wide absence of arbitrary calls is not claimed. The eventual adapter must enforce its allowed entry points and never register this object with a manager that can invoke unsupported methods.

## Layout entry contract clarified

The exact entry is EAX=optional width output, EDX=optional height output, ECX=rectangle pointer, stack argument 1=text, stack argument 2=an unused input on the audited implementation; RET 8. Complete caller 0x140210..0x14027A and three additional call-setup blocks explicitly push zero for argument 2.0x1375E0 forwards it to 0x1376F0, but the layout body does not consume its incoming value. Stack storage is also used for local/output scratch, so a source-level semantic name is not inferred. A candidate adapter must pass zero, matching observed callers.

Return AL is an overflow indicator, not boolean success. A fitting nonempty layout returns zero and sets text+0x38=1; zero-node return is also zero and leaves visibility unset. Validate the expected graph, fit and finite geometry independently. Keep logical publication separate from the internal visibility byte. Unsupported overflow must reject the diagnostic rather than use AL as success.

## x87 requirements, not solved by finite inputs alone

Centered alignment calls 0x2088C8. It saves/replaces control through 0x20C432, using configured value 0x173F at 0x345530, then rounds finite input with FRNDINT 0x20C2CD. If rounding changes a value and original control has precision exception mask 0x20 clear, it can enter0x20C22D. That dispatch calls further error/exception helpers, so it is not a harmless allocation-free path. The new evidence includes that complete dispatch; its deeper exception machinery is intentionally outside the permitted path.

A minimum fail-closed adapter precondition is finite bounded data and all original x87 exception mask bits 0x3F set, including precision, plus adequate x87 stack capacity and an explicitly reviewed precision/rounding environment. This is a proposed guard, not a measured game state. Reject a mismatching environment rather than silently changing the game's control policy. Even on the nonexception path, status flags and temporaries can change. Full CPU/flags/x87 preservation around the chosen hook, plus any SSE/MXCSR effects if color conversion becomes reachable, need independent execution verification. Merely restoring the control word is insufficient. No FXSAVE support or suitable native-byte execution tool is assumed.

## Practical implementation sequence

1. Implement the 3104-byte host builder in a new package from frozen 005, with six owned records, coherent count/base/direct pointers, no ABC acquisition, and precise checks that no borrowed ABC pointer remains. Use targeted validation for this changed graph, not more equivalent lifecycle counter batches.
2. Specify a non-publishing native layout adapter: exact five-node immutable graph, Wonk 0, control mode 1, argument 2=0, finite rectangle, accepted x87 state, bounded outputs and explicit overflow rejection. Do not expose setters or destructors.
3. Execute pinned native layout bytes under an adequate complete IA-32/x87 environment with write/call instrumentation, or obtain an authorized equivalent native observation. Verify the exact owned graph and state-preservation contract. If execution tooling is unavailable, retain this as a blocked native verification gate rather than substitute a Python float model.
4. Separately prove primary texture stable ownership, acquisition/release count bounds, actual scene/voice epoch and post-drain retirement. Then review executable placement and the exact image write plan. No ISO/XBE generation is authorized here.

An eventual runtime diagnostic must establish actual pixels, loader acceptance, closing-scene render reachability, texture lifetime through queued/GPU use, stop/replacement and repeated entry. None is supplied by this static package.

## Reproduction and boundaries

Run python -B work/ending_caption_builder_006/collect_native.py --check. It reads source/current 017 and pinned prior metadata, then compares only 006 JSON outputs. inspect_native.py is a read-only bounded disassembly helper. The scripts do not import previous project modules or write pycache. No UI, input, speakers, xemu, save HDD, EEPROM, settings, installations, uploads, XBE or ISO writes occurred. Previous packages were untouched. No action was denied or has uncertain outcome.
