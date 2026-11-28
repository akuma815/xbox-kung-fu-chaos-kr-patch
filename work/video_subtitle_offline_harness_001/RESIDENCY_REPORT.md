# Bounded font residency and GPU contract audit

## Result

Lookup-only preflight is specified and synthetically checked without adding a reference. Native text creation and native drawing remain **disabled**. Font presence alone does not close safe native creation, balanced ABC ownership, or GPU restoration. No game code was executed or emitted.

`python work/video_subtitle_offline_harness_001/residency_contract.py --check` verifies 21 complete disassembly ranges against source/current009 and 17 synthetic cases. The evidence JSON contains addresses, range hashes, and human-readable listings, not an embedded game binary. Tests are host specification tests, not emulated execution of the game functions.

## Preflight with zero added references

Style font index 2 resolves through the actual tables to `fe_font_simple.abc` and `fe_font_simple`. Existing009 glyph presence is established by the prior design collector; this module verifies the tables and specifies the runtime checks, without asserting the assets are resident during the movie.

ABC lookup: `0x194A60(name, group=0, output_owner=null)`, caller removes 12 argument bytes, result EAX. Its complete body and called hash routine `0x194A20` do not acquire a resource reference. The resource-manager global `0x38D6B4` and its loaded-group list must already be valid. Check returned record and record+0x10 before use. Do not increment record+0x16 during preflight. The model also requires exact, unique matches for the four code units, never record-zero fallback.

Texture lookup: `EAX=name; ESI=&primary; EDI=&secondary; call 0x19E820`, no stack parameters. It initializes both outputs to zero. The traced call chain is `0x19E820 -> 0x1EFEB0 -> callback 0x19E7F0 -> 0x1F00A0 -> 0x1EFD20`. These are list traversal and name comparison, with no reference acquisition. `0x19E820` resolves a found offset through base `0x393670` and copies primary/secondary pointers. The list topology selected by `0x37D804` and `0x393680` must be valid. Require a non-null primary texture; optional secondary may be null.

This is a synchronous borrowed lookup contract, not pinning. Native implementation must establish a valid, stable resident lifetime boundary spanning lookup and consumption. Testing a global for nonzero does not validate arbitrary pointer topology or prevent asynchronous unload. That boundary is not proven by this host model. No speculative decrement or texture-release call is added to preflight, since it acquired nothing.

## Actual native ownership and additional creation blockers

- `0x38950` replaces a sprite's primary/secondary textures. It releases existing non-null values via `0x2BACD0`, looks up the replacement via `0x19E820`, and increments actual resource headers at `0x389D4` and `0x38A5B`. For the zero-reference dependent-resource case it first acquires the parent through `0x2BAC90`. These are concrete game routines, not guessed COM slots.
- Each glyph owns two sprites initialized by `0x136150`. `0x1361F0` resets both through `0x38950` using an empty name, which releases their texture references, then frees their geometry. Text cleanup `0x136DF0 -> 0x138920` walks children and invokes glyph destruction. This establishes the matching texture ownership path for successfully constructed glyphs. It is not a general allocation-failure proof.
- **ABC balance unresolved:** text constructor `0x136C1D` increments WORD `[resource+0x16]`. The descriptor is held in a temporary stack record; glyph construction copies ABC payload fields, not an identified persistent descriptor owner. No matching decrement appears in the complete inspected text/glyph destruction path. Other game code, for example `0x26447`, does decrement the same resource-record field, so it must not simply be dismissed as harmless accounting. This audit does not claim a global absence of every possible release. It does establish that the proposed sidecar cleanup alone is not evidence of a balanced ABC lifetime. Do not invent a compensating decrement or restore a saved count.
- **Allocation failures unsafe in the proposed factory use:** if glyph allocation fails, `0x136CC0` sets EDI=0 and `0x136CC8` dereferences `[EDI]`. The literal factory's manager-list node allocation at `0x1380B0` is used without a null check at `0x1380B8`. Checking the outer factory result does not guard these paths. Constructor string-copy allocation also lacks an observed null guard before its copy call. A free-memory estimate cannot guarantee these allocations succeed.

Therefore this audit keeps creation disabled, even when the read-only residency preflight succeeds. The prior design's suggestion that creation/layout could be enabled before draw needs this qualification.

## Actual sprite GPU behavior

The sprite vtable at `0x3098D0` resolves the draw method directly to `0x38A70`. This routine is not entry-state preserving. Examples from the fully inspected function and its actual vtable callees:

- Calls `0x2B85E0` with native state IDs `0x40304`, `0x40350`, `0x40344`, `0x40348`, `0x40300`, `0x4033C`, `0x40340`, and `0x4035C`, with cached values at `0x2CA7A0..0x2CA7E0` as individually shown in the listing.
- Its epilogue installs fixed defaults, including `0x8006`, `0x302`, `0x303`, and `0x204`, rather than values captured at entry. One narrow state is saved at entry via cache `0x2CA8F4` and restored; that does not cover the others.
- Writes shader constants through `0x2BBE80`, including indices `0x64..0x6A`, and alternative matrix paths through `0x2BBEE0` at `0x60`. It also changes cached global setup data/flags at `0x38E584..0x38E5A4`.
- Vtable methods `0x390E0`/`0x39110` select shaders via `0x2BBD20` and update game cache `0x3865D8`.
- `0x391F0` changes texture bindings via `0x2B9FA0`/`0x2BA160`, game caches at `0x3865B0`/`0x3865A0`, native texture-stage arrays based at `0x2C8460`, and dirty-state bits at `0x2CA6B0`. It also disables another stage depending on the selected stage.
- `0x391C0` submits through `0x2BC850`. Submission is a real GPU side effect, not reversible memory bookkeeping.

This is a demonstrated lower bound on touched state, not a certified complete capture set. Lower-level callees can mutate additional state. No compatible complete native state-block capture/apply API, or complete audited alternative, was established in this bounded pass. A memory snapshot of the caches alone is **not** GPU restoration: already emitted commands remain, and stale caches could suppress corrective commands. Likewise restoring a device state block without reconciling game caches could produce divergent state. `0x2BA300` clip restoration does not solve this.

The required draw-enablement contract is: capture every touched logical device state and relevant game cache, retain any captured resource ownership according to verified native rules, submit the caption, reapply the captured device state through verified native operations, reconcile caches/dirty state, and release only references actually acquired. It also needs the lower-level submission/state-call audit and runtime validation. This artifact intentionally contains no fake implementation that claims to satisfy that contract.

## Smallest feasible next diagnostic

Keep only owner-sidecar lifecycle and the integer timer eligibility signal, with no text factory, layout, draw, ABC increments, or GPU calls. This avoids the newly identified native creation and GPU blockers, but does not prove Korean pixels. Hook preservation, placement, and loader acceptance remain the separate harness's gates. CPU/FPU preservation is not resolved by this audit; no FXSAVE support is assumed.

No operation was denied or had an uncertain external outcome. The unsupported actions are enabling `0x138060` under an asserted fully balanced/failure-safe lifetime and enabling `0x136F60` under an asserted complete GPU capture/restore contract. They were not attempted. All writes are in this new work directory; source/current009 remain read-only inputs.
