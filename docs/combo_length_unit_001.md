# Combo length unit 001

## Result

**Unresolved: the numerical Four has not been bound to the target combat data.** Do not close the interpretation issue or approve a replacement translation from this audit. No translated prose was authored or changed.

The bounded trace does establish a useful distinction: the inspected combo history and sequence indices count actions including an initial action. They are not simply a successful-hit counter. This favors an action-sequence interpretation, but does not establish whether the tutorial's Four is total actions or a separate follow-on limit.

## Static findings

1. hud_last_combo is at file 0x2CA8D0 / VA 0x2D9550, referenced by constructor instruction 0x1D0D14. hud_combo is at file 0x2D5D14 / VA 0x2E4994; its pointer match is in data at VA 0x35D7DC, not evidence of a code consumer or four-action cap.

2. The constructor publishes this HUD object at global 0x38D7B0 (0x1D0B30), creates six icon objects at object +0x44 (0x1D0B4B..75), stores the hud_last_combo object at +0x40 (0x1D0D3E), initializes history count +8 to zero (0x1D0D7D), and state +0x74 to zero.

3. Recorder 0x1D1000 accepts an action ID, stores it at object +0xC+4*count, initializes its animation age, then increments count once. The shown routine has no count-four comparison; state +0x74 gates recording.

4. Initial action path 0x1B1240 sets EDI=0 at 0x1B125F. At 0x1B12C5 it resets HUD count to zero, clears gate +0x74, pushes action ID 1, and calls recorder at 0x1B12DE. It then resets sequence progress via 0xB2770 and selects entry with arguments (actor, index 0, action 1, offset 0) via 0xB27C0. Thus at least this start path records the initial action, not merely follow-ons.

5. Continuation 0xA3B80 derives an action ID from pending input, passes current attack index +1 to 0xB27C0, and only after successful selection/guards advances attack state at 0xA3C3E and appends the action at 0xA3C5B. This is an action selection/transition path, not a demonstrated collision/hit event counter.

6. Attack-state initializer 0xA2CD0 zeros +0x14; advancement 0xA2D70 increments that field once. Sequence selector 0xB27C0 rejects index >= each sequence length at actor +0x804+12*i, looks up entry [sequence+0x24+4*(index+offset)], and matches entry +0xA0 to requested action ID. For a sequence length N with offset 0, the first action is index 0 and continuation indices must be less than N.

7. The sequence lengths are loaded by 0xB2710 from virtual slot +0x18 of sequence objects reached through actor +0x580, then +0x28, then +0x24+4*i. The current audit does not identify concrete sequence objects or prove their lengths are 4 for the relevant training actor/revision.

8. HUD draw 0x1D11DD reads recorded action IDs and maps them via 0x346668 and controller-dependent 0x369150/0x3691C8 tables to icon geometry. It iterates history count. Six allocated slots are display implementation evidence, not proof the tutorial limit is six or four.

## Source context and claim boundary

All 27 WOOD2 source records are copied intact from the prior hashed evidence into the JSON. SUB13 says “All Unblockable Attacks Will End A Combo!”, SUB14 says “The Maximum Combo Length Is Four!”, and SUB15 says “Combine Attacks Together And Discover MANY More!”. SUB0..12 discuss counters, follow-ons, fast attacks and unblockable attacks. The English source gives Four without an explicit counting unit. Its wording alone does not decide the off-by-one question.

There is no demonstrated four-comparison in the inspected recorder or selector. The selector uses data-driven lengths. The six HUD slots do not prove a six-action gameplay limit. The zero-based index does not independently prove N=4. Uninspected paths, special actions, collision multiplicity and a separate follow-on rule remain outside this claim. No actual displayed combo or attack sequence was observed.

## Practical remaining link

Resolve actor +0x580 -> +0x28 -> sequence objects at +0x24+4*i, obtain each sequence object's virtual slot +0x18 length and entry list, and bind the selected actor/table to this training instruction. If relevant max N=4 is established with offset 0, the inspected indexing supports four total actions, initial included. If another gate caps four continuations independently, follow that gate instead. Do not invent closure from the HUD capacity.

## Reproducibility and boundaries

- Source XBE SHA-256: `ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635`.
- Addresses are translated using the XBE section table; raw offsets are not treated as VAs.
- JSON contains section mappings, both exact string bytes and pointer-byte matches, all source records, and ten bounded ranges with exact bytes and gap-free x86 disassembly. These ranges are not all claimed as whole functions.
- Reproduce with `python work/analysis/analyze_combo_length_unit_001.py` from the project environment. The script rehashes the immutable input and only writes this audit JSON and document.
- No UI, emulator, window, input, running-process inspection, configuration, game source or ISO changes. No aggregate tests or product build.
