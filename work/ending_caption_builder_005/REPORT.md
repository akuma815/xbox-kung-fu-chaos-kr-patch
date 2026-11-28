# Ending caption builder 005: host transaction closure

This package continues checkpoint 058 after the user asked to resume. It is a host-only object builder and bounded static investigation, not a native implementation, injected hook, game-visible caption or release candidate.

## Baseline and preservation

The entire 004 file set was copied byte-for-byte before editing. `source_provenance.json` pins each original file. The original 004 package and frozen consumer 002/003 packages remain authoritative historical evidence. The copied `PAUSED.md` describes historical 004 only, not the current status of 005.

Checkpoint `docs/STATUS.md` matched SHA256 `45af698b1bb4347ea1b5d0b21114b0964ea41db0f851ab593f5b1dd6fe030bd7`. Original 004 `PAUSED.md` matched `95273c2d2968caebd724378431f945c26962ff1329917cfcaeeccbf35dc728b9`.

`bind_assets.py --check` re-read the selected actual ISO017 directory and group extent and reproduced the frozen 998-record SIMPLE font and five diagnostic records. This check is not a new whole-ISO hash or proof of live residency. The source code's independent 280 field/geometry checks still pass.

## Defects reproduced and fixed only in 005

`baseline_regressions.json` records four accepted cases before editing the copied builder:

- ABC descriptor inside the private arena.
- ABC data beginning before the arena but extending into it.
- Texture pointer inside the ABC data extent.
- A second ten-pointer submission while the first submission was still in flight.

005 validates pairwise nonoverlap of the declared arena, ABC data, ABC descriptor and texture descriptor extents, and rejects duplicate resource identities. These are host-side declared extents, not proof of native allocations. A queued object cannot submit again until the fixture reports drain completion. This fits the one-outstanding-queue model; it does not prove native frame cadence.

Eleven direct data stores previously bypassed failure injection: the literal, five packed font fields and five UTF-16 code units. All now use an instrumented raw-byte store. Rollback/reclaim also clears metrics rather than retaining stale layout metadata.

## Concrete questions closed within the host model

`transaction_results.json` records:

1. Every one of ten setup checkpoints and 494 field/raw stores can fail, leaving zero arena bytes, no published token, no ownership and exactly the original resource counts.
2. Declared overlap/identity alias, secondary texture, unstable ownership, pointer overflow and reference-count limits reject before acquisition.
3. A resource refusing acquisition before mutation releases only earlier successful acquisitions. This is not proof of a native callee's failure semantics.
4. One hundred setup/retire/reclaim cycles cover stale stop tokens, failed layout, full or wrong queues, attempted replacement while owned, duplicate submission, retirement while queued, attempted early reclaim, drain, repeated reclaim and reuse. Counts return to their baseline in every complete cycle.

Stop, completion and scene exit are aliases of `retire` in this model. No native event adapter exists. The caller must supply a unique owner/generation token and a truthful drain notification. The tests do not prove token creation, native callback ordering, or atomicity against other threads. Stable external resource ownership throughout the transaction is a prerequisite. A release failure or acquire operation that mutates before reporting failure is outside this host contract.

## Native boundary

See `native_resource_report.md` and `native_resource_evidence.json` for the separate source-instruction investigation and its unresolved edges. In particular, the existing boolean layout fixture must not become a native return-value interpretation. The native layout return is an overflow flag; zero does not necessarily mean failure.

The object remains hidden until an explicit host fixture is invoked. Native layout, x87 equivalence, resource/group ownership, ABI integration, event phases, executable placement, guest loader acceptance and actual Hangul visibility remain unverified. The local Wonk override remains explicit and shared styles are unchanged.

## Next discriminating work, not native readiness

1. Trace actual callers of `0x1375E0` to identify its second stack argument and entry x87 control assumptions. Specify a hidden adapter with exact stack, register, FPU and write-set contracts. Its layout return must be treated as overflow, not success.
2. Follow the group identity returned by ABC lookup through load/unload and reference-count consumers. The missing static contract is whether descriptor+0x16 protects the descriptor and payload against the group's teardown, and what balanced release operation and phase are valid. Current bounded code evidence cannot establish this.
3. The corresponding missing live facts are which loaded group supplies SIMPLE during the closing scene, whether that same allocation remains live through stop/completion/scene exit and the final drain, and whether GPU work still references the retained texture at the proposed release phase. No live observation was attempted. Observed survival alone would not replace an ownership contract.

If group retention cannot be established, feasible design alternatives are (a) constrain the caption to a proved owner-stable phase and retire before group unload, or (b) give it private immutable ABC storage and retarget every glyph pointer after proving the consumer's read extent. Alternative (b) changes the current 2,960-byte arena contract and still does not solve texture/GPU lifetime. Neither is adopted or implemented. Never guess an ABC decrement or restore a saved count.

Only after the caller contract is resolved is a complete IA-32/x87 execution fixture of the actual layout bytes useful. No adequate engine is claimed available. Any required installation needs separate permission. Placement, source writes and game testing remain later reviewed steps.

## Reproduction

Run with Python 3.12 and bytecode writing disabled:

- `python test_transactions.py --check`
- `python verify_fields.py --check`
- `python bind_assets.py --check`
- `python verify_package.py`

The last command verifies exact output pins and original 004 preservation. No test writes a native object binary, XBE or ISO. No UI, input, audio output, emulator, HDD, EEPROM, settings, installation or upload action was performed by this worker. The user-save HDD was not opened.
