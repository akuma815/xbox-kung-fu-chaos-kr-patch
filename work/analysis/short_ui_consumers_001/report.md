# Short UI consumers 001

Source-only reassessment of the13 unresolved audit012 records. No canonical audit or product was changed.

## Result

-12 enum labels now have exact conditional key-to-font joins to FONT_ORNATE through TOGGLE styles11/13.
-The three difficulty prefixes <0.8> are commands on this proven initial factory path: +0x3A=0, prefix pointer advances10 bytes, nominal scale0.7×0.8=0.56. Source and draft tokens stay unchanged.
-IDS_BUTTON_PLAY still lacks a grounded producer. The9 film-button tags pass IDS_BUTTON_PLAY_FILM unchanged, so they cannot resolve PLAY.

## Evidence chain

- types.txt CEnumType Enum -> cloned CEnumType object named Enum, vtable 0x2F07F0.
- Specific descriptor constructors bind name+0xC, value-pair pointer+4 and Enum type pointer+8. Complete44/26-entry table constructors establish descriptor array membership and count.
- Object parser 0x111C70 dispatches descriptor.type+0x18; CEnumType parser 0x110A30 resolves named CEnum and exact value token index.
- CEnum parser 0x1142B0 copies names (31 bytes plus NUL) and appends linked nodes in source order; serializer 0x110B00 follows index links and formats node+8 using %s.
- FES globalproperty/gameproperty parser resolves exact descriptor via 0x113BA0 and writes TOGGLE+0x80.
- TOGGLE defaults +0xC4 to 0; all32 inspected tags omit type overrides. Its serializer output is the nonboolean key at 0x155FB4, style +0xF4=11/13.
- Keyed factory 0x137FD0 resolves the key, uses style manager slot, then constructor 0x136AF0 sets +0x3A=0 before calling initial prefix parser 0x136E50.
- Styles11 and13 resolve to ORNATE, both source scales0.7; difficulty <0.8> is consumed on this initial path and multiplies the scale to nominal0.56.

## What changed in the investigation

- Audit010 tested exact literals/FES attribute matches, enum membership,32 property tags and generic serializer dispatch; audit009 proved boolean routes and styles11/13.
- Specific descriptor constructors, CEnumType cloning/naming, enum value parse, list token insertion and exact serializer implementation.
- Unseen other consumers/writers, runtime selection differences, and unused-source PLAY remain open; static absence does not prove nonuse.
- The enum path must build key names by concatenating a prefix: rejected for this path, which emits stored node names.
- A32-byte serializer argument proves truncation: rejected for CEnumType0x110B00, which does not read that argument. Target output names still fit32 bytes with NUL.
- SPECIAL_DIFFICULTY chooses a different text type or disables prefix parsing: the inspected special handler writes+0x100=1, whereas the type field is+0xC4 and factory initial control flag is0.
- PLAY_FILM supplies a PLAY consumer: rejected for these9 FES tags; parser passes the full attribute string unchanged.

## Remaining exact boundaries

- At0x155032,155D50,155DC7 record dynamic session [0x38D9F8], its vtable+0x44 target, toggle+0x84 property address, candidate enum index and returned AL. Base vtable0x2EB8F8 has accept-all0x2D1B0, but derived session selection/overrides are not exhaustively joined. 0x155CE0 probes future accepted values and can restore the original index; do not treat probe as rendered selection.
- 0x154FC0 tests+0x88 lock state before its correction loop; later accepted value and current screen state remain conditional.
- SPECIAL_DIFFICULTY stores+0x100=1; AVAILABILITY_PAD_AI stores+0xBC=1; relativeverticalposition can set+0x104=1. These do not prove the AI slot is visible. Observe the actual AI-slot control and its+0xE8 text object after value creation.
- No grounded PLAY key producer is known. At a future authorized playback/film screen observation, capture the complete key at0x14F9C7/0x137FD0 and any subsequent writer of screen+0x1D4. A PLAY_FILM-only trace only rejects that route, not global PLAY reachability.

## Next bounded runtime question

Across Battle/Championship speed and AI-difficulty controls, and the combat-rule toggle: capture TOGGLE+80 descriptor name/type/value pair, enum token at node+8, dispatch target+10,32-byte output buffer at155F5D, factory key/style at155FB4, returned object+3A/+14/+5C, and visible result. Include accepted-state callback+44 for combat/difficulty.

This was not run. Runtime work remains deferred under the background-only restriction.

## Reproduce

python -B work/analysis/short_ui_consumers_001/build_report.py --check
python -B work/analysis/short_ui_consumers_001/test_report.py

--write creates missing report.json/report.md only and refuses overwrite. The original disc is checked only at the5 named immutable member slices, not rehashed as a whole.

## Limits

- No complete loader chronology, original hardware run, actual current state, resident font allocation, clipping, ink, GPU dimensions or visual appearance is proven.
- Conditional family joins are exact for the recorded route and source bindings; they are not all-route family exclusivity, guaranteed screen reachability, or permission to alter the canonical audit.
- The x86 ranges are gap-free bounded decoding with explicit bytes, not whole-program CFG coverage; pointer claims use exact vtable slots.
- No GUI, emulator, game process, window, focus or input action occurred. No font, translation, canonical catalog or ISO was edited.
- The Python enum model is a regression check of the documented source semantics, not emulation or runtime execution.
